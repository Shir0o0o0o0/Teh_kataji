from django.urls import path

from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.order_list, name='order_list'),
    path('checkout/', views.order_checkout, name='order_checkout'),
    path('<int:order_id>/cancel/', views.order_cancel, name='order_cancel'),
]
