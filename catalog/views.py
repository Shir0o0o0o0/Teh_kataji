from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from core.seed import ensure_seeded

from .models import TeaProduct

PRESET_IMAGES = [
    ('images/tea-garut-green.jpg', 'Garut Highland Green Tin'),
    ('images/tea-kerinci-oolong.jpg', 'Kerinci Volcanic Oolong Caddy'),
    ('images/tea-java-jasmine.jpg', 'Java Silver Jasmine Tin'),
    ('images/tea-malabar-black.jpg', 'Malabar Reserve Black Tin'),
    ('images/tea-ice-melati.jpg', 'Es Teh Kataji Melati Glass'),
    ('images/tea-ice-rosella.jpg', 'Es Teh Kataji Rosella Glass'),
]


def _get_cart_count(request):
    cart = request.session.get(settings.CART_SESSION_ID, {})
    return sum(item.get('quantity', 0) for item in cart.values())


def product_list(request):
    """Display the Indonesian tea collection inside the Customer App-Shell."""
    ensure_seeded()
    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', 'all')
    sort = request.GET.get('sort', 'az')

    teas = TeaProduct.objects.filter(is_active=True)
    if query:
        teas = teas.filter(
            Q(name__icontains=query)
            | Q(origin__icontains=query)
            | Q(tasting_notes__icontains=query)
        )
    if selected_category in (TeaProduct.CATEGORY_COLD_ICE, TeaProduct.CATEGORY_WARM, TeaProduct.CATEGORY_LOOSE_LEAF):
        teas = teas.filter(category=selected_category)
    elif selected_category != 'all':
        teas = teas.filter(tea_type=selected_category)

    if sort == 'za':
        teas = teas.order_by('-name')
    elif sort == 'price_asc':
        teas = teas.order_by('price')
    elif sort == 'price_desc':
        teas = teas.order_by('-price')
    else:
        teas = teas.order_by('name')

    return render(request, 'catalog/product_list.html', {
        'shell_mode': 'customer',
        'active_page': 'products',
        'teas': teas,
        'selected_category': selected_category,
        'sort': sort,
        'search_query': query,
        'search_action': request.path,
        'cart_count': _get_cart_count(request),
    })


def product_detail(request, slug):
    """Display product detail matching Image 6 with thumbnail gallery, reviews, and Buy Now."""
    ensure_seeded()
    tea = get_object_or_404(TeaProduct, slug=slug, is_active=True)
    wishlist = request.session.get('teh_kataji_wishlist', [])
    is_wishlisted = tea.slug in wishlist

    top_reviews = [
        {
            'author': 'Nadia P.',
            'rating': 5,
            'comment': 'Aroma daunnya bersih dan seimbang, sangat nikmat diseduh pagi maupun sore.',
        },
        {
            'author': 'Raka W.',
            'rating': 5,
            'comment': 'Kualitas teh Indonesia terbaik. Kemasan rapi dan cepat sampai.',
        },
    ]

    return render(request, 'catalog/product_detail.html', {
        'shell_mode': 'customer',
        'active_page': 'products',
        'tea': tea,
        'gallery_urls': tea.gallery_urls,
        'top_reviews': top_reviews,
        'is_wishlisted': is_wishlisted,
        'cart_count': _get_cart_count(request),
        'search_action': '/shop/',
    })


def toggle_wishlist(request, slug):
    """Toggle product slug in session wishlist (progressive POST)."""
    if request.method == 'POST':
        wishlist = request.session.get('teh_kataji_wishlist', [])
        if slug in wishlist:
            wishlist.remove(slug)
        else:
            wishlist.append(slug)
        request.session['teh_kataji_wishlist'] = wishlist
        request.session.modified = True
    return redirect('catalog:product_detail', slug=slug)


@login_required(login_url='core:auth')
def admin_products(request):
    """Admin Edit Produk view matching Image 2 (sort, category filters, create/update/delete)."""
    if not request.user.is_staff:
        messages.warning(request, 'Akses khusus Admin.')
        return redirect('core:auth')

    ensure_seeded()

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action in ('create', 'update'):
            product_id = request.POST.get('product_id')
            name = request.POST.get('name', '').strip()
            category = request.POST.get('category', TeaProduct.CATEGORY_WARM)
            tea_type = request.POST.get('tea_type', 'green').strip() or 'green'
            origin = request.POST.get('origin', 'West Java · 1,450m').strip()
            weight = request.POST.get('weight', '75g Loose Leaf Tin').strip()
            tasting_notes = request.POST.get('tasting_notes', '').strip()
            description = request.POST.get('description', '').strip()
            image_path = request.POST.get('image_path', 'images/tea-garut-green.jpg').strip()
            uploaded_image = request.FILES.get('uploaded_image')

            try:
                price = max(1000, int(request.POST.get('price', 0)))
                cost_price = max(0, int(request.POST.get('cost_price', 0)))
                stock = max(0, int(request.POST.get('stock', 0)))
            except (TypeError, ValueError):
                messages.error(request, 'Harga, modal, dan stok harus berupa angka valid.')
                return redirect('core:admin_products')

            if not name:
                messages.error(request, 'Nama produk wajib diisi.')
                return redirect('core:admin_products')

            if action == 'create':
                product = TeaProduct(
                    name=name,
                    category=category,
                    tea_type=tea_type,
                    origin=origin,
                    weight=weight,
                    tasting_notes=tasting_notes,
                    description=description,
                    price=price,
                    cost_price=cost_price,
                    stock=stock,
                    image_path=image_path,
                    uploaded_image=uploaded_image,
                )
                product.save()
                messages.success(request, f'Produk "{product.name}" berhasil ditambahkan.')
            else:
                product = get_object_or_404(TeaProduct, pk=product_id)
                product.name = name
                product.category = category
                product.tea_type = tea_type
                product.origin = origin
                product.weight = weight
                product.tasting_notes = tasting_notes
                product.description = description
                product.price = price
                product.cost_price = cost_price
                product.stock = stock
                if image_path:
                    product.image_path = image_path
                if uploaded_image:
                    product.uploaded_image = uploaded_image
                product.save()
                messages.success(request, f'Produk "{product.name}" berhasil diperbarui.')

        elif action == 'delete':
            product = get_object_or_404(TeaProduct, pk=request.POST.get('product_id'))
            product.is_active = False
            product.save(update_fields=['is_active', 'updated_at'])
            messages.info(request, f'Produk "{product.name}" diarsipkan dari etalase.')

        return redirect('core:admin_products')

    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', 'all')
    sort = request.GET.get('sort', 'az')

    products = TeaProduct.objects.filter(is_active=True)
    if query:
        products = products.filter(Q(name__icontains=query) | Q(origin__icontains=query))
    if selected_category in (TeaProduct.CATEGORY_COLD_ICE, TeaProduct.CATEGORY_WARM, TeaProduct.CATEGORY_LOOSE_LEAF):
        products = products.filter(category=selected_category)

    products = products.order_by('-name' if sort == 'za' else 'name')

    return render(request, 'catalog/admin_products.html', {
        'shell_mode': 'admin',
        'active_page': 'admin_products',
        'products': products,
        'selected_category': selected_category,
        'sort': sort,
        'search_query': query,
        'search_action': request.path,
        'preset_images': PRESET_IMAGES,
        'category_choices': TeaProduct.CATEGORY_CHOICES,
    })
