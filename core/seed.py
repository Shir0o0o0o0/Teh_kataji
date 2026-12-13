"""Idempotent database seed helper for Teh Kataji."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from catalog.models import TeaProduct
from orders.models import Order, OrderItem


SEED_PRODUCTS = [
    {
        'slug': 'garut-highland-green',
        'name': 'Garut Highland Green',
        'category': TeaProduct.CATEGORY_WARM,
        'tea_type': 'green',
        'origin': 'Garut, West Java · 1,450m',
        'tasting_notes': 'Steamed bamboo shoot, sweet chestnut, crisp dew finish',
        'weight': '75g Loose Leaf Tin',
        'price': 145000,
        'cost_price': 68000,
        'stock': 55,
        'badge': 'Spring Flush',
        'steep_temp': '78°C',
        'steep_time': '2–3 min',
        'image_path': 'images/tea-garut-green.jpg',
        'gallery_images': ['images/hero-tea-ceremony.jpg', 'images/story-highland-garden.jpg'],
        'rating': 5.0,
        'review_count': 124,
        'description': (
            'Hand-plucked from misty family-tended slopes in Garut, West Java. '
            'Lightly pan-fired to preserve vibrant chlorophyll sweetness and smooth umami without bitterness.'
        ),
    },
    {
        'slug': 'kerinci-volcanic-oolong',
        'name': 'Kerinci Volcanic Oolong',
        'category': TeaProduct.CATEGORY_WARM,
        'tea_type': 'oolong',
        'origin': 'Mount Kerinci, Jambi · 1,600m',
        'tasting_notes': 'Roasted orchid, wild mountain honey, warm mineral spice',
        'weight': '75g Stoneware Caddy',
        'price': 185000,
        'cost_price': 85000,
        'stock': 38,
        'badge': 'Single Estate',
        'steep_temp': '90°C',
        'steep_time': '3–4 min',
        'image_path': 'images/tea-kerinci-oolong.jpg',
        'gallery_images': ['images/hero-tea-ceremony.jpg', 'images/story-highland-garden.jpg'],
        'rating': 5.0,
        'review_count': 96,
        'description': (
            'Grown in mineral-rich volcanic loam at the foot of Sumatra’s highest peak. '
            'Semi-oxidized and gently charcoal-rested for layered floral aromatics across multiple infusions.'
        ),
    },
    {
        'slug': 'java-silver-jasmine',
        'name': 'Java Silver Jasmine',
        'category': TeaProduct.CATEGORY_WARM,
        'tea_type': 'white',
        'origin': 'Pekalongan & Dieng · 1,350m',
        'tasting_notes': 'Night-blooming melati, white peach, silken nectar',
        'weight': '50g Reserve Tin',
        'price': 195000,
        'cost_price': 92000,
        'stock': 32,
        'badge': 'Limited Harvest',
        'steep_temp': '82°C',
        'steep_time': '3 min',
        'image_path': 'images/tea-java-jasmine.jpg',
        'gallery_images': ['images/tea-ice-melati.jpg', 'images/story-highland-garden.jpg'],
        'rating': 4.9,
        'review_count': 81,
        'description': (
            'Delicate downy buds naturally scented over five consecutive evenings with fresh Central Javanese melati blossoms, '
            'yielding a luminous, calming infusion.'
        ),
    },
    {
        'slug': 'malabar-reserve-black',
        'name': 'Malabar Reserve Black',
        'category': TeaProduct.CATEGORY_WARM,
        'tea_type': 'black',
        'origin': 'Pangalengan, Bandung · 1,550m',
        'tasting_notes': 'Palm sugar, cacao husk, dried tamarind warmth',
        'weight': '100g Orthodox Tin',
        'price': 135000,
        'cost_price': 60000,
        'stock': 90,
        'badge': 'House Classic',
        'steep_temp': '95°C',
        'steep_time': '3–4 min',
        'image_path': 'images/tea-malabar-black.jpg',
        'gallery_images': ['images/hero-tea-ceremony.jpg', 'images/story-highland-garden.jpg'],
        'rating': 4.9,
        'review_count': 142,
        'description': (
            'Orthodox whole-leaf black tea crafted in the historic Malabar highlands south of Bandung. '
            'Rich, grounding, and naturally sweet—equally suited to quiet mornings or afternoon rituals.'
        ),
    },
    {
        'slug': 'es-teh-kataji-melati',
        'name': 'Es Teh Kataji Melati',
        'category': TeaProduct.CATEGORY_COLD_ICE,
        'tea_type': 'jasmine',
        'origin': 'Central Java Melati Cold Brew',
        'tasting_notes': 'Chilled jasmine blossom, wildflower honey, crisp finish',
        'weight': '350ml Signature Bottle',
        'price': 28000,
        'cost_price': 11000,
        'stock': 64,
        'badge': 'Cold Brew',
        'steep_temp': '4°C Chilled',
        'steep_time': '12 hr cold steep',
        'image_path': 'images/tea-ice-melati.jpg',
        'gallery_images': ['images/tea-java-jasmine.jpg', 'images/tea-ice-rosella.jpg'],
        'rating': 5.0,
        'review_count': 215,
        'description': (
            'Slow-steeped for 12 hours in cool mountain spring water with organic Javanese jasmine buds and a whisper of forest nectar.'
        ),
    },
    {
        'slug': 'es-teh-kataji-rosella-strawberry',
        'name': 'Es Teh Kataji Rosella Berry',
        'category': TeaProduct.CATEGORY_COLD_ICE,
        'tea_type': 'botanical',
        'origin': 'Dieng Plateau & Ciwidey',
        'tasting_notes': 'Ruby hibiscus, Ciwidey strawberry, garden mint',
        'weight': '350ml Signature Bottle',
        'price': 32000,
        'cost_price': 13000,
        'stock': 48,
        'badge': 'Best Seller',
        'steep_temp': '4°C Chilled',
        'steep_time': 'Cold infusion',
        'image_path': 'images/tea-ice-rosella.jpg',
        'gallery_images': ['images/tea-ice-melati.jpg', 'images/hero-tea-ceremony.jpg'],
        'rating': 5.0,
        'review_count': 298,
        'description': (
            'Vibrant cold-infused Dieng rosella petals balanced with crushed Ciwidey highland strawberries and cooling mint leaves.'
        ),
    },
]


def ensure_seeded():
    """Populate initial products, demo accounts, and historical orders when empty."""
    User = get_user_model()
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@tehkataji.id', 'tehkataji123')
    if not User.objects.filter(username='pelanggan').exists():
        User.objects.create_user('pelanggan', 'nadia@tehkataji.id', 'tehkataji123', first_name='Nadia', last_name='Pramesti')

    if TeaProduct.objects.exists():
        return

    products = {}
    for item in SEED_PRODUCTS:
        products[item['slug']] = TeaProduct.objects.create(**item)

    if Order.objects.exists():
        return

    customer = User.objects.filter(username='pelanggan').first()
    now = timezone.now()

    # Seed historical confirmed orders across the past 6 days for realistic Dashboard analytics
    historical_batches = [
        (5, [('garut-highland-green', 6), ('es-teh-kataji-melati', 10)]),
        (4, [('malabar-reserve-black', 4), ('es-teh-kataji-rosella-strawberry', 8)]),
        (3, [('kerinci-volcanic-oolong', 7), ('es-teh-kataji-melati', 12)]),
        (2, [('java-silver-jasmine', 5), ('garut-highland-green', 5)]),
        (1, [('kerinci-volcanic-oolong', 8), ('es-teh-kataji-rosella-strawberry', 14)]),
        (0, [('malabar-reserve-black', 6), ('es-teh-kataji-melati', 9)]),
    ]

    for days_ago, lines in historical_batches:
        order = Order.objects.create(
            user=customer,
            customer_name='Nadia Pramesti',
            customer_phone='+62 812 9001 4412',
            shipping_address='Jl. Senopati No. 18, Jakarta Selatan',
            status=Order.STATUS_CONFIRMED,
            confirmed_at=now - timedelta(days=days_ago),
        )
        total_amount = 0
        total_cost = 0
        for slug, qty in lines:
            p = products[slug]
            OrderItem.objects.create(
                order=order,
                product=p,
                product_name=p.name,
                unit_price=p.price,
                unit_cost=p.cost_price,
                quantity=qty,
            )
            total_amount += p.price * qty
            total_cost += p.cost_price * qty

        order.total_amount = total_amount
        order.total_cost = total_cost
        order.save(update_fields=['total_amount', 'total_cost'])
        Order.objects.filter(pk=order.pk).update(created_at=now - timedelta(days=days_ago))

    # Also seed 1 pending order for customer so Pesanan Anda & Admin Orders showcase both states
    pending_product = products['es-teh-kataji-rosella-strawberry']
    pending_order = Order.objects.create(
        user=customer,
        customer_name='Nadia Pramesti',
        customer_phone='+62 812 9001 4412',
        shipping_address='Jl. Cisangkuy No. 28, Bandung',
        status=Order.STATUS_PENDING,
        total_amount=pending_product.price * 2,
        total_cost=pending_product.cost_price * 2,
    )
    OrderItem.objects.create(
        order=pending_order,
        product=pending_product,
        product_name=pending_product.name,
        unit_price=pending_product.price,
        unit_cost=pending_product.cost_price,
        quantity=2,
    )
