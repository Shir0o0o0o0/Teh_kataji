"""Initial curated Indonesian tea catalog and editorial content for Teh Kataji.

Structured so it can later be replaced seamlessly by Django ORM queries
once the catalog database models are introduced.
"""

FEATURED_TEAS = [
    {
        'slug': 'garut-highland-green',
        'name': 'Garut Highland Green',
        'category': 'green',
        'category_label': 'Green Tea',
        'origin': 'Garut, West Java · 1,450m',
        'tasting_notes': 'Steamed bamboo shoot, sweet chestnut, crisp dew finish',
        'weight': '75g Loose Leaf Tin',
        'price_idr': 145000,
        'price_display': 'Rp 145.000',
        'steep_temp': '78°C',
        'steep_time': '2–3 min',
        'image': 'images/tea-garut-green.jpg',
        'image_alt': 'Matte forest-green canister of Teh Kataji Garut Highland Green tea with loose leaves on cream stone',
        'badge': 'Spring Flush',
        'description': (
            'Hand-plucked from misty family-tended slopes in Garut, West Java. '
            'Lightly pan-fired to preserve vibrant chlorophyll sweetness and smooth umami without bitterness.'
        ),
    },
    {
        'slug': 'kerinci-volcanic-oolong',
        'name': 'Kerinci Volcanic Oolong',
        'category': 'oolong',
        'category_label': 'Oolong Tea',
        'origin': 'Mount Kerinci, Jambi · 1,600m',
        'tasting_notes': 'Roasted orchid, wild mountain honey, warm mineral spice',
        'weight': '75g Stoneware Caddy',
        'price_idr': 185000,
        'price_display': 'Rp 185.000',
        'steep_temp': '90°C',
        'steep_time': '3–4 min',
        'image': 'images/tea-kerinci-oolong.jpg',
        'image_alt': 'Warm beige stoneware caddy of Teh Kataji Kerinci Volcanic Oolong beside twisted dark-jade tea leaves',
        'badge': 'Single Estate',
        'description': (
            'Grown in mineral-rich volcanic loam at the foot of Sumatra’s highest peak. '
            'Semi-oxidized and gently charcoal-rested for layered floral aromatics across multiple infusions.'
        ),
    },
    {
        'slug': 'java-silver-jasmine',
        'name': 'Java Silver Jasmine',
        'category': 'white',
        'category_label': 'White Tea',
        'origin': 'Pekalongan & Dieng, Central Java · 1,350m',
        'tasting_notes': 'Night-blooming melati, white peach, silken nectar',
        'weight': '50g Reserve Tin',
        'price_idr': 195000,
        'price_display': 'Rp 195.000',
        'steep_temp': '82°C',
        'steep_time': '3 min',
        'image': 'images/tea-java-jasmine.jpg',
        'image_alt': 'Sage-green tea tin of Teh Kataji Java Silver Jasmine with silver-needle leaves and fresh ivory jasmine blossoms',
        'badge': 'Limited Harvest',
        'description': (
            'Delicate downy buds naturally scented over five consecutive evenings with fresh Central Javanese melati blossoms, '
            'yielding a luminous, calming infusion.'
        ),
    },
    {
        'slug': 'malabar-reserve-black',
        'name': 'Malabar Reserve Black',
        'category': 'black',
        'category_label': 'Black Tea',
        'origin': 'Pangalengan, Bandung · 1,550m',
        'tasting_notes': 'Palm sugar, cacao husk, dried tamarind warmth',
        'weight': '100g Orthodox Tin',
        'price_idr': 135000,
        'price_display': 'Rp 135.000',
        'steep_temp': '95°C',
        'steep_time': '3–4 min',
        'image': 'images/tea-malabar-black.jpg',
        'image_alt': 'Forest-green canister of Teh Kataji Malabar Reserve Black tea beside copper-black leaves and a glass cup',
        'badge': 'House Classic',
        'description': (
            'Orthodox whole-leaf black tea crafted in the historic Malabar highlands south of Bandung. '
            'Rich, grounding, and naturally sweet—equally suited to quiet mornings or afternoon rituals.'
        ),
    },
]

TEA_BENEFITS = [
    {
        'icon': 'leaf',
        'title': 'Volcanic Highland Terroir',
        'description': (
            'Cultivated between 1,300m and 1,650m across Java and Sumatra, where mineral-dense volcanic soil '
            'and cool mountain mist concentrate polyphenols and complex natural aromatics.'
        ),
    },
    {
        'icon': 'spark',
        'title': 'Calm, Sustained Clarity',
        'description': (
            'Whole-leaf shade-kissed harvests retain high L-theanine alongside gentle natural caffeine, '
            'supporting steady mental focus without the sudden spike or crash.'
        ),
    },
    {
        'icon': 'sun',
        'title': 'Pure Whole-Leaf Integrity',
        'description': (
            'Zero artificial flavorings, dust-grade fillers, or bleached bags. Every tin holds intact, '
            'sun-withered leaves packed at peak seasonal freshness.'
        ),
    },
    {
        'icon': 'hands',
        'title': 'Direct Farmer Stewardship',
        'description': (
            'Partnering directly with multi-generational smallholder cooperatives in Garut, Pangalengan, '
            'and Kerinci to ensure transparent harvest pricing and regenerative soil care.'
        ),
    },
]

TESTIMONIALS = [
    {
        'quote': (
            'The Kerinci Volcanic Oolong completely changed how I experience Indonesian tea. '
            'It brews three times effortlessly—first floral, then warm mountain honey.'
        ),
        'author': 'Nadia Pramesti',
        'location': 'Jakarta Selatan',
        'tea_purchased': 'Kerinci Volcanic Oolong',
    },
    {
        'quote': (
            'Every detail feels unhurried and intentional, from the forest-green tins to the aroma '
            'when hot water hits the Garut green leaves. It has become my daily 6 a.m. ritual.'
        ),
        'author': 'Raka Wiratama',
        'location': 'Bandung',
        'tea_purchased': 'Garut Highland Green',
    },
    {
        'quote': (
            'We serve Teh Kataji’s Java Silver Jasmine to guests at our studio. '
            'The natural melati fragrance is soft and lingering—never synthetic.'
        ),
        'author': 'Sari Kusumawardhani',
        'location': 'Yogyakarta',
        'tea_purchased': 'Java Silver Jasmine',
    },
]


def get_tea_by_slug(slug):
    """Return a single curated tea dictionary by slug, or None."""
    for tea in FEATURED_TEAS:
        if tea['slug'] == slug:
            return tea
    return None
