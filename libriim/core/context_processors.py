from django.conf import settings

from cart.cart import Cart


def shop(request):
    """Variables available in every template."""
    return {"SHOP": settings.SHOP, "cart_count": Cart(request).count()}
