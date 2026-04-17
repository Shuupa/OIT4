from .models import Cart

def cart_context(request):
    cart_data = {'cart_total_price': 0, 'cart_total_items': 0}
    
    if request.session.session_key:
        try:
            cart = Cart.objects.get(session_key=request.session.session_key)
            cart_data = {
                'cart_total_price': cart.get_total_price(),
                'cart_total_items': cart.get_total_items(),
            }
        except Cart.DoesNotExist:
            pass
    
    return cart_data