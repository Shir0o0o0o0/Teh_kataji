from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import TeaProduct
from core.seed import ensure_seeded
from orders.views import create_pending_order_from_lines


def _format_idr(amount):
    return f'Rp {amount:,.0f}'.replace(',', '.')


def cart_detail(request):
    """Display shopping cart matching Image 4 (Keranjang Anda)."""
    ensure_seeded()
    session_cart = request.session.get(settings.CART_SESSION_ID, {})
    items = []
    subtotal = 0

    products_by_slug = {
        p.slug: p
        for p in TeaProduct.objects.filter(slug__in=list(session_cart.keys()), is_active=True)
    }

    for slug, entry in session_cart.items():
        tea = products_by_slug.get(slug)
        if not tea:
            continue
        quantity = max(1, int(entry.get('quantity', 1)))
        line_total = tea.price * quantity
        subtotal += line_total
        items.append({
            'tea': tea,
            'quantity': quantity,
            'line_total': line_total,
            'line_total_display': _format_idr(line_total),
        })

    cart_count = sum(item['quantity'] for item in items)
    return render(request, 'cart/cart_detail.html', {
        'shell_mode': 'customer',
        'active_page': 'cart',
        'items': items,
        'subtotal': subtotal,
        'subtotal_display': _format_idr(subtotal),
        'cart_count': cart_count,
        'search_action': '/shop/',
    })


@require_POST
def cart_add(request):
    """Add product to session cart, or trigger immediate pending checkout on Buy Now."""
    ensure_seeded()
    slug = request.POST.get('slug', '').strip()
    tea = TeaProduct.objects.filter(slug=slug, is_active=True).first()
    if tea is None:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'ok': False, 'error': 'Produk tidak ditemukan.'}, status=404)
        return redirect('core:home')

    try:
        quantity = max(1, min(20, int(request.POST.get('quantity', 1))))
    except (TypeError, ValueError):
        quantity = 1

    # Direct "Buy Now" from Product Detail creates a pending order without deducting stock
    if request.POST.get('buy_now') == '1':
        try:
            order = create_pending_order_from_lines(request, [(tea, quantity)])
            messages.success(
                request,
                f'Pesanan {order.order_code} dibuat dengan status Pending. Stok akan berkurang setelah dikonfirmasi Admin.',
            )
            return redirect('orders:order_list')
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect('catalog:product_detail', slug=tea.slug)

    cart = request.session.get(settings.CART_SESSION_ID, {})
    existing = cart.get(slug, {'quantity': 0})
    existing['quantity'] = existing.get('quantity', 0) + quantity
    cart[slug] = existing
    request.session[settings.CART_SESSION_ID] = cart
    request.session.modified = True

    cart_count = sum(item.get('quantity', 0) for item in cart.values())

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'ok': True,
            'tea_name': tea.name,
            'cart_count': cart_count,
        })

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or '/'
    return redirect(next_url)


@require_POST
def cart_update(request):
    """Increment, decrement, or remove a tea item from the session cart."""
    slug = request.POST.get('slug', '').strip()
    action = request.POST.get('action', '').strip()
    cart = request.session.get(settings.CART_SESSION_ID, {})

    if slug in cart:
        qty = int(cart[slug].get('quantity', 1))
        if action == 'increment':
            cart[slug]['quantity'] = min(20, qty + 1)
        elif action == 'decrement':
            if qty > 1:
                cart[slug]['quantity'] = qty - 1
            else:
                del cart[slug]
        elif action == 'remove':
            del cart[slug]
        request.session[settings.CART_SESSION_ID] = cart
        request.session.modified = True

    return redirect('cart:cart_detail')
