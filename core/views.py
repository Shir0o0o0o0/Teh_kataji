import json
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from catalog.models import TeaProduct
from orders.models import Order, OrderItem

from .data import TEA_BENEFITS, TESTIMONIALS
from .seed import ensure_seeded


def _get_cart_count(request):
    cart = request.session.get(settings.CART_SESSION_ID, {})
    return sum(item.get('quantity', 0) for item in cart.values())


def _format_idr_number(amount):
    return f'{int(amount):,}'.replace(',', '.')


def home(request):
    """Customer Storefront & Catalog Home inside the App-Shell."""
    ensure_seeded()
    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', 'all')

    teas = TeaProduct.objects.filter(is_active=True)
    if query:
        teas = teas.filter(
            Q(name__icontains=query)
            | Q(origin__icontains=query)
            | Q(tasting_notes__icontains=query)
            | Q(tea_type__icontains=query)
        )
    if selected_category in (TeaProduct.CATEGORY_COLD_ICE, TeaProduct.CATEGORY_WARM, TeaProduct.CATEGORY_LOOSE_LEAF):
        teas = teas.filter(category=selected_category)
    elif selected_category != 'all':
        teas = teas.filter(tea_type=selected_category)

    return render(request, 'core/home.html', {
        'shell_mode': 'customer',
        'active_page': 'home',
        'featured_teas': teas,
        'tea_benefits': TEA_BENEFITS,
        'testimonials': TESTIMONIALS,
        'selected_category': selected_category,
        'search_query': query,
        'search_action': request.path,
        'cart_count': _get_cart_count(request),
    })


def about(request):
    """Customer About / Heritage page."""
    ensure_seeded()
    return render(request, 'core/about.html', {
        'shell_mode': 'customer',
        'active_page': 'about',
        'tea_benefits': TEA_BENEFITS,
        'cart_count': _get_cart_count(request),
    })


def help_page(request):
    """Customer Brewing Guide & Ordering Help page."""
    return render(request, 'core/help.html', {
        'shell_mode': 'customer',
        'active_page': 'help',
        'cart_count': _get_cart_count(request),
    })


def auth_view(request):
    """Combined Login/Register page matching the split organic green reference."""
    ensure_seeded()
    next_url = request.GET.get('next') or request.POST.get('next') or ''

    if request.method == 'POST':
        demo_role = request.POST.get('demo_role', '').strip()
        if demo_role == 'admin':
            user = authenticate(request, username='admin', password=request.POST.get('demo_pass', 'tehkataji123'))
            if user:
                login(request, user)
                return redirect(next_url or 'core:admin_dashboard')
        elif demo_role == 'customer':
            user = authenticate(request, username='pelanggan', password=request.POST.get('demo_pass', 'tehkataji123'))
            if user:
                login(request, user)
                return redirect(next_url or 'core:home')

        identifier = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not identifier or not password:
            messages.error(request, 'Masukkan username/email dan password Anda.')
        else:
            User = get_user_model()
            lookup_user = User.objects.filter(Q(username=identifier) | Q(email__iexact=identifier)).first()
            if lookup_user:
                user = authenticate(request, username=lookup_user.username, password=password)
                if user is None:
                    messages.error(request, 'Password tidak sesuai untuk akun tersebut.')
                else:
                    login(request, user)
                    if next_url:
                        return redirect(next_url)
                    return redirect('core:admin_dashboard' if user.is_staff else 'core:home')
            else:
                if len(password) < 6:
                    messages.error(request, 'Untuk akun baru, password minimal 6 karakter.')
                else:
                    clean_username = identifier.split('@')[0][:30] or 'pelanggan'
                    base_username = clean_username
                    idx = 1
                    while User.objects.filter(username=clean_username).exists():
                        idx += 1
                        clean_username = f'{base_username}{idx}'
                    email = identifier if '@' in identifier else ''
                    new_user = User.objects.create_user(
                        username=clean_username,
                        email=email,
                        password=password,
                        first_name=clean_username.title(),
                    )
                    login(request, new_user)
                    messages.success(request, f'Selamat datang di Teh Kataji, {new_user.first_name or new_user.username}!')
                    return redirect(next_url or 'core:home')

    return render(request, 'core/auth.html', {
        'next_url': next_url,
    })


def logout_view(request):
    """Log out current user and return to the customer storefront."""
    logout(request)
    return redirect('core:home')


@login_required(login_url='core:auth')
def admin_dashboard(request):
    """Admin Dashboard with live SQLite sales charts, donut breakdown, and KPIs."""
    if not request.user.is_staff:
        messages.warning(request, 'Silakan masuk menggunakan akun Admin untuk mengakses Dashboard Admin.')
        return redirect('core:auth')

    ensure_seeded()
    period_days = 14 if request.GET.get('period') == '14' else 6
    search_query = request.GET.get('q', '').strip()

    confirmed_orders = Order.objects.filter(status=Order.STATUS_CONFIRMED)
    aggregates = confirmed_orders.aggregate(
        total_sales=Sum('total_amount'),
        total_cost=Sum('total_cost'),
    )
    total_sales = aggregates['total_sales'] or 0
    total_cost = aggregates['total_cost'] or 0
    profit_pct = round(((total_sales - total_cost) / total_sales) * 100) if total_sales > 0 else 0

    total_stock = (
        TeaProduct.objects.filter(is_active=True).aggregate(total=Sum('stock'))['total'] or 0
    )
    pending_orders_count = Order.objects.filter(status=Order.STATUS_PENDING).count()

    # Build daily bar-chart series (6 days or 14 days)
    today = timezone.localdate()
    daily_totals = []
    for offset in range(period_days - 1, -1, -1):
        day = today - timedelta(days=offset)
        day_sales = (
            confirmed_orders.filter(confirmed_at__date=day).aggregate(s=Sum('total_amount'))['s'] or 0
        )
        daily_totals.append({
            'label': day.strftime('%d %b').lstrip('0'),
            'amount': day_sales,
        })

    max_amount = max((d['amount'] for d in daily_totals), default=1) or 1
    for d in daily_totals:
        d['height_pct'] = max(18, round((d['amount'] / max_amount) * 100)) if d['amount'] > 0 else 12
        d['amount_display'] = _format_idr_number(d['amount'])

    # Build top sold products for donut legend
    sold_rows = list(
        OrderItem.objects.filter(order__status=Order.STATUS_CONFIRMED)
        .values('product_name')
        .annotate(qty=Sum('quantity'), revenue=Sum('unit_price'))
        .order_by('-qty')[:4]
    )
    total_sold_qty = sum(r['qty'] for r in sold_rows) or 1
    palette = ['#9AB04B', '#B6C96E', '#798F36', '#D2DF9B']
    donut_segments = []
    offset_pct = 0.0
    for idx, row in enumerate(sold_rows):
        share = round((row['qty'] / total_sold_qty) * 100, 1)
        donut_segments.append({
            'name': row['product_name'],
            'qty': row['qty'],
            'share': share,
            'color': palette[idx % len(palette)],
            'offset': offset_pct,
        })
        offset_pct += share

    return render(request, 'core/admin_dashboard.html', {
        'shell_mode': 'admin',
        'active_page': 'dashboard',
        'total_modal_display': _format_idr_number(total_cost),
        'total_sales_display': _format_idr_number(total_sales),
        'profit_pct': profit_pct,
        'total_stock': total_stock,
        'pending_orders_count': pending_orders_count,
        'daily_totals': daily_totals,
        'period_days': str(period_days),
        'donut_segments': donut_segments,
        'donut_json': json.dumps(donut_segments),
        'search_query': search_query,
        'search_action': '/admin-panel/products/',
    })
