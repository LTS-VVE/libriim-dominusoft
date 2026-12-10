from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from catalog.models import Book
from catalog.views import detail_context

from .cart import Cart, subtotal


def read_quantity(request):
    try:
        return int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        return 0


def stock_message(book):
    return f"Kemi vetëm {book.stock} kopje në stok."


def go_back(request):
    url = request.POST.get("next", "")
    safe = url_has_allowed_host_and_scheme(
        url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    )
    return redirect(url if safe else "cart:detail")


def cart_detail(request):
    cart = Cart(request)
    notices = cart.adjust_to_stock()
    lines = cart.lines()
    context = {
        "lines": lines,
        "notices": notices,
        "subtotal": subtotal(lines),
        "cart_count": cart.count(),  # refresh the badge after adjusting
    }
    return render(request, "cart/cart.html", context)


@require_POST
def cart_add(request, book_id):
    book = get_object_or_404(Book.objects.visible(), pk=book_id)
    cart = Cart(request)
    quantity = read_quantity(request)

    error = ""
    if quantity < 1:
        error = "Sasia duhet të jetë të paktën 1."
    elif book.stock == 0:
        error = "Ky libër nuk ka stok."
    elif cart.get(book.pk) + quantity > book.stock:
        error = stock_message(book)
        if cart.get(book.pk):
            error += f" Në shportë keni {cart.get(book.pk)}."

    if error:
        if request.POST.get("source") == "detail":
            context = detail_context(book, quantity, error)
            return render(request, "catalog/book_detail.html", context)
        messages.warning(request, error)
    else:
        cart.set(book.pk, cart.get(book.pk) + quantity)
        messages.success(request, f"“{book.title}” u shtua në shportë.")
    return go_back(request)


@require_POST
def cart_update(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    cart = Cart(request)
    if cart.get(book.pk):
        quantity = max(read_quantity(request), 0)
        if quantity > book.stock:
            messages.warning(request, stock_message(book))
            quantity = book.stock
        cart.set(book.pk, quantity)
    return redirect("cart:detail")


@require_POST
def cart_remove(request, book_id):
    Cart(request).remove(book_id)
    return redirect("cart:detail")
