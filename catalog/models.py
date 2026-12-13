from django.db import models
from django.templatetags.static import static
from django.utils.text import slugify


class TeaProduct(models.Model):
    """Indonesian artisan tea product stored in SQLite for both Customer and Admin views."""

    CATEGORY_COLD_ICE = 'cold_ice'
    CATEGORY_WARM = 'warm'
    CATEGORY_LOOSE_LEAF = 'loose_leaf'

    CATEGORY_CHOICES = [
        (CATEGORY_COLD_ICE, 'Cold Ice'),
        (CATEGORY_WARM, 'Warm'),
        (CATEGORY_LOOSE_LEAF, 'Loose Leaf'),
    ]

    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    category = models.CharField(
        max_length=24,
        choices=CATEGORY_CHOICES,
        default=CATEGORY_WARM,
        db_index=True,
    )
    tea_type = models.CharField(max_length=32, default='green')
    origin = models.CharField(max_length=120, default='West Java · 1,450m')
    tasting_notes = models.CharField(max_length=220, blank=True)
    weight = models.CharField(max_length=80, default='75g Loose Leaf Tin')
    price = models.PositiveIntegerField(help_text='Selling price in IDR')
    cost_price = models.PositiveIntegerField(default=0, help_text='Unit cost (modal) in IDR')
    stock = models.PositiveIntegerField(default=40)
    badge = models.CharField(max_length=50, blank=True)
    steep_temp = models.CharField(max_length=30, default='85°C')
    steep_time = models.CharField(max_length=30, default='3 min')
    description = models.TextField(blank=True)
    image_path = models.CharField(max_length=255, blank=True, default='images/tea-garut-green.jpg')
    uploaded_image = models.ImageField(upload_to='products/', blank=True, null=True)
    gallery_images = models.JSONField(default=list, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=5.0)
    review_count = models.PositiveIntegerField(default=48)
    is_featured = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or 'teh-kataji'
            candidate = base
            counter = 1
            while TeaProduct.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                counter += 1
                candidate = f'{base}-{counter}'
            self.slug = candidate
        super().save(*args, **kwargs)

    @property
    def price_display(self):
        return f'Rp {self.price:,.0f}'.replace(',', '.')

    @property
    def price_short(self):
        if self.price >= 1000 and self.price % 1000 == 0:
            return f'{self.price // 1000}K'
        return self.price_display

    @property
    def image_url(self):
        if self.uploaded_image:
            return self.uploaded_image.url
        return static(self.image_path or 'images/tea-garut-green.jpg')

    @property
    def gallery_urls(self):
        urls = [self.image_url]
        for path in (self.gallery_images or []):
            resolved = static(path)
            if resolved not in urls:
                urls.append(resolved)
        return urls

    @property
    def category_tags(self):
        tags = [self.get_category_display()]
        if self.tea_type:
            tags.append(self.tea_type.replace('_', ' ').title())
        return tags
