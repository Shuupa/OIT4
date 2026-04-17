from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from .models import Category, Product, Cart, CartItem, Order
from .forms import OrderForm
import json

def get_cart(request):
    if not request.session.session_key:
        request.session.create()
    cart, created = Cart.objects.get_or_create(session_key=request.session.session_key)
    return cart

def index(request):
    categories = Category.objects.filter(is_active=True)
    popular_products = list(Product.objects.filter(is_active=True, is_popular=True)[:6])
    all_products = Product.objects.filter(is_active=True)
    cart = get_cart(request)
    
    context = {
        'categories': categories,
        'popular_products': popular_products,
        'all_products': all_products,
        'hero_product': popular_products[0] if popular_products else None,
        'cart_total_price': cart.get_total_price(),
        'cart_total_items': cart.get_total_items(),
    }
    return render(request, 'index.html', context)

@require_http_methods(['POST'])
def add_to_cart(request):
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        product = get_object_or_404(Product, id=product_id)
        cart = get_cart(request)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart, product=product,
            defaults={'quantity': 1}
        )
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        
        return JsonResponse({
            'success': True,
            'total_items': cart.get_total_items(),
            'total_price': float(cart.get_total_price()),
            'message': f'{product.name} добавлен в корзину'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

def checkout(request):
    cart = get_cart(request)
    
    if cart.get_total_items() == 0:
        messages.warning(request, 'Корзина пуста')
        return redirect('index')
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.total_price = cart.get_total_price()
            order.save()
            cart.items.all().delete()
            messages.success(request, f'Заказ #{order.order_number} оформлен!')
            return redirect('order_success', order_id=order.id)
    else:
        form = OrderForm()
    
    context = {
        'form': form,
        'cart_items': cart.items.all(),
        'cart_total_price': cart.get_total_price(),
        'cart_total_items': cart.get_total_items(),
    }
    return render(request, 'checkout.html', context)

def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'order_success.html', {'order': order})

def all_products(request):
    products = Product.objects.filter(is_active=True)
    cart = get_cart(request)
    context = {
        'products': products,
        'cart_total_price': cart.get_total_price(),
        'cart_total_items': cart.get_total_items(),
    }
    return render(request, 'all_products.html', context)

def products_by_category(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    products = category.products.filter(is_active=True)
    cart = get_cart(request)
    context = {
        'category': category,
        'products': products,
        'cart_total_price': cart.get_total_price(),
        'cart_total_items': cart.get_total_items(),
    }
    return render(request, 'category_products.html', context)