import uuid

from django.conf import settings
from django.db import models, transaction
from django.utils import timezone

from catalog.models import TeaProduct


class Order(models.Model):
    """Customer order whose stock deduction happens strictly on admin confirmation."""

    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_REJECTED = 'rejected'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Belum diterima Driver'),
        (STATUS_CONFIRMED, 'Telah diterima Driver'),
        (STATUS_REJECTED, 'Ditolak Admin'),
        (STATUS_CANCELLED, 'Dibatalkan'),
    ]

    order_code = models.CharField(max_length=32, unique=True, blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='orders',
    )
    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    customer_name = models.CharField(max_length=120, default='Pelanggan Teh Kataji')
    customer_phone = models.CharField(max_length=40, blank=True)
    shipping_address = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    total_amount = models.PositiveIntegerField(default=0)
    total_cost = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.order_code} ({self.get_status_display()})'

    def save(self, *args, **kwargs):
        if not self.order_code:
            stamp = timezone.now().strftime('%Y%m%d')
            token = uuid.uuid4().hex[:5].upper()
            self.order_code = f'TK-{stamp}-{token}'
        super().save(*args, **kwargs)

    @property
    def total_display(self):
        return f'Rp {self.total_amount:,.0f}'.replace(',', '.')

    @property
    def can_cancel(self):
        return self.status == self.STATUS_PENDING

    @property
    def first_item(self):
        return self.items.select_related('product').first()

    def confirm_order(self):
        """Confirm a pending order and atomically deduct product stock."""
        with transaction.atomic():
            locked_order = Order.objects.select_for_update().get(pk=self.pk)
            if locked_order.status != self.STATUS_PENDING:
                raise ValueError('Hanya pesanan berstatus pending yang dapat dikonfirmasi.')

            items = list(locked_order.items.select_related('product'))
            if not items:
                raise ValueError('Pesanan tidak memiliki item.')

            product_ids = [item.product_id for item in items]
            products_by_id = {
                p.pk: p
                for p in TeaProduct.objects.select_for_update().filter(pk__in=product_ids)
            }

            for item in items:
                product = products_by_id[item.product_id]
                if product.stock < item.quantity:
                    raise ValueError(
                        f'Stok {product.name} tidak mencukupi (tersisa {product.stock}, diminta {item.quantity}).'
                    )

            for item in items:
                product = products_by_id[item.product_id]
                product.stock -= item.quantity
                product.save(update_fields=['stock', 'updated_at'])

            locked_order.status = self.STATUS_CONFIRMED
            locked_order.confirmed_at = timezone.now()
            locked_order.save(update_fields=['status', 'confirmed_at'])
            self.status = locked_order.status
            self.confirmed_at = locked_order.confirmed_at

    def cancel_order(self):
        """Cancel a pending order without deducting product stock."""
        with transaction.atomic():
            locked_order = Order.objects.select_for_update().get(pk=self.pk)
            if locked_order.status != self.STATUS_PENDING:
                raise ValueError('Pesanan yang sudah diproses tidak dapat dibatalkan.')
            locked_order.status = self.STATUS_CANCELLED
            locked_order.save(update_fields=['status'])
            self.status = locked_order.status

    def reject_order(self):
        """Reject a pending order as admin without deducting product stock."""
        with transaction.atomic():
            locked_order = Order.objects.select_for_update().get(pk=self.pk)
            if locked_order.status != self.STATUS_PENDING:
                raise ValueError('Hanya pesanan pending yang dapat ditolak.')
            locked_order.status = self.STATUS_REJECTED
            locked_order.save(update_fields=['status'])
            self.status = locked_order.status


class OrderItem(models.Model):
    """Line item belonging to an Order."""

    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(TeaProduct, related_name='order_items', on_delete=models.PROTECT)
    product_name = models.CharField(max_length=140)
    unit_price = models.PositiveIntegerField()
    unit_cost = models.PositiveIntegerField(default=0)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f'{self.quantity}x {self.product_name}'

    @property
    def line_total(self):
        return self.unit_price * self.quantity

    @property
    def line_total_display(self):
        return f'Rp {self.line_total:,.0f}'.replace(',', '.')
