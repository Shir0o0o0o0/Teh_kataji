from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import TeaProduct
from core.seed import ensure_seeded

from .models import Order, OrderItem


def _ensure_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def _get_cart_count(request):
    cart = request.session.get(settings.CART_SESSION_ID, {})
    return sum(item.get('quantity', 0) for item in cart.values())


def create_pending_order_from_lines(request, product_qty_pairs):
    """Create a Pending order without deducting TeaProduct.stock."""
    if not product_qty_pairs:
        raise ValueError('Tidak ada produk yang dipilih untuk checkout.')

    session_key = _ensure_session_key(request)
    customer_name = (
        request.POST.get('customer_name', '').strip()
        or (request.user.get_full_name() if request.user.is_authenticated else '')
        or (request.user.username if request.user.is_authenticated else 'Pelanggan Teh Kataji')
    )
    customer_phone = request.POST.get('customer_phone', '').strip()
    shipping_address = request.POST.get('shipping_address', '').strip()

    with transaction.atomic():
        for product, qty in product_qty_pairs:
            if product.stock < qty:
                raise ValueError(
                    f'Stok {product.name} saat ini hanya tersisa {product.stock}.'
                )

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            session_key=session_key,
            customer_name=customer_name,
            customer_phone=customer_phone,
            shipping_address=shipping_address,
            status=Order.STATUS_PENDING,
        )

        total_amount = 0
        total_cost = 0
        for product, qty in product_qty_pairs:
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                unit_price=product.price,
                unit_cost=product.cost_price,
                quantity=qty,
            )
            total_amount += product.price * qty
            total_cost += product.cost_price * qty

        order.total_amount = total_amount
        order.total_cost = total_cost
        order.save(update_fields=['total_amount', 'total_cost'])

    return order


def order_list(request):
    """Customer Pesanan Anda page matching Image 3."""
    ensure_seeded()
    session_key = _ensure_session_key(request)
    query = request.GET.get('q', '').strip()

    if request.user.is_authenticated:
        orders = Order.objects.filter(Q(user=request.user) | Q(session_key=session_key))
    else:
        orders = Order.objects.filter(session_key=session_key)

    orders = orders.prefetch_related('items__product').distinct()
    if query:
        orders = orders.filter(
            Q(order_code__icontains=query) | Q(items__product_name__icontains=query)
        ).distinct()

    return render(request, 'orders/order_list.html', {
        'shell_mode': 'customer',
        'active_page': 'orders',
        'orders': orders,
        'search_query': query,
        'search_action': request.path,
        'cart_count': _get_cart_count(request),
    })


@require_POST
def order_checkout(request):
    """Checkout one cart item (Beli Sekarang) or full cart into Pending Order."""
    ensure_seeded()
    session_cart = request.session.get(settings.CART_SESSION_ID, {})
    target_slug = request.POST.get('slug', '').strip()

    if target_slug:
        if target_slug not in session_cart:
            messages.error(request, 'Item tidak ditemukan di keranjang.')
            return redirect('cart:cart_detail')
        product = get_object_or_404(TeaProduct, slug=target_slug, is_active=True)
        qty = max(1, int(session_cart[target_slug].get('quantity', 1)))
        lines = [(product, qty)]
        checked_out_slugs = [target_slug]
    else:
        if not session_cart:
            messages.error(request, 'Keranjang belanja masih kosong.')
            return redirect('cart:cart_detail')
        products_by_slug = {
            p.slug: p
            for p in TeaProduct.objects.filter(slug__in=list(session_cart.keys()), is_active=True)
        }
        lines = []
        checked_out_slugs = []
        for slug, entry in session_cart.items():
            product = products_by_slug.get(slug)
            if product:
                lines.append((product, max(1, int(entry.get('quantity', 1)))))
                checked_out_slugs.append(slug)

    try:
        order = create_pending_order_from_lines(request, lines)
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect('cart:cart_detail')

    for slug in checked_out_slugs:
        session_cart.pop(slug, None)
    request.session[settings.CART_SESSION_ID] = session_cart
    request.session.modified = True

    messages.success(
        request,
        f'Pesanan {order.order_code} berhasil dibuat (Status: Belum diterima Driver). Menunggu konfirmasi Admin.',
    )
    return redirect('orders:order_list')


@require_POST
def order_cancel(request, order_id):
    """Customer cancels their pending order; stock remains untouched."""
    session_key = _ensure_session_key(request)
    if request.user.is_authenticated:
        order = get_object_or_404(
            Order,
            Q(user=request.user) | Q(session_key=session_key),
            pk=order_id,
        )
    else:
        order = get_object_or_404(Order, pk=order_id, session_key=session_key)

    try:
        order.cancel_order()
        messages.info(request, f'Pesanan {order.order_code} telah dibatalkan. Stok produk tidak berubah.')
    except ValueError as exc:
        messages.error(request, str(exc))

    return redirect('orders:order_list')


@login_required(login_url='core:auth')
def admin_orders(request):
    """Admin Order Management to confirm (deduct stock) or reject pending orders."""
    if not request.user.is_staff:
        messages.warning(request, 'Akses khusus Admin.')
        return redirect('core:auth')

    ensure_seeded()

    if request.method == 'POST':
        order = get_object_or_404(Order, pk=request.POST.get('order_id'))
        action = request.POST.get('action', '')
        try:
            if action == 'confirm':
                order.confirm_order()
                messages.success(
                    request,
                    f'Pesanan {order.order_code} dikonfirmasi (Telah diterima Driver) dan stok otomatis berkurang.',
                )
            elif action == 'reject':
                order.reject_order()
                messages.info(
                    request,
                    f'Pesanan {order.order_code} ditolak. Stok produk tetap aman.',
                )
        except ValueError as exc:
            messages.error(request, str(exc))
        return redirect('core:admin_orders')

    status_filter = request.GET.get('status', 'all')
    query = request.GET.get('q', '').strip()

    orders = Order.objects.prefetch_related('items__product')
    if status_filter in (
        Order.STATUS_PENDING,
        Order.STATUS_CONFIRMED,
        Order.STATUS_REJECTED,
        Order.STATUS_CANCELLED,
    ):
        orders = orders.filter(status=status_filter)
    if query:
        orders = orders.filter(
            Q(order_code__icontains=query)
            | Q(customer_name__icontains=query)
            | Q(items__product_name__icontains=query)
        ).distinct()

    return render(request, 'orders/admin_orders.html', {
        'shell_mode': 'admin',
        'active_page': 'admin_orders',
        'orders': orders,
        'status_filter': status_filter,
        'search_query': query,
        'search_action': request.path,
    })
