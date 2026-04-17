from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-success/<int:order_id>/', views.order_success, name='order_success'),
    path('products/', views.all_products, name='all_products'),
    path('category/<slug:category_slug>/', views.products_by_category, name='products_by_category'),
    path('api/add-to-cart/', views.add_to_cart, name='add_to_cart'),
]