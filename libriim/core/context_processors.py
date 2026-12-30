from django.conf import settings

from cart.cart import Cart


def shop(request):
    """Variables available in every template."""
    wished_ids = set()
    if request.user.is_authenticated:
        wished_ids = set(request.user.wishlist.values_list("book_id", flat=True))
    return {
        "SHOP": settings.SHOP,
        "cart_count": Cart(request).count(),
        "wished_ids": wished_ids,
    }
