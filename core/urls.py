from django.urls import path

from catalog import views as catalog_views
from orders import views as order_views

from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('help/', views.help_page, name='help'),
    path('auth/', views.auth_view, name='auth'),
    path('logout/', views.logout_view, name='logout'),
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/products/', catalog_views.admin_products, name='admin_products'),
    path('admin-panel/orders/', order_views.admin_orders, name='admin_orders'),
]
