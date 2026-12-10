from django.http import Http404
from django.shortcuts import redirect, render

from cart.cart import Cart, subtotal

from .forms import CancelForm, CheckoutForm
from .models import Order
from .services import OutOfStock, cancel_order, place_order, stock_errors


def checkout(request):
    cart = Cart(request)
    lines = cart.lines()
    if not lines:
        return redirect("cart:detail")

    errors = stock_errors(lines)
    form = CheckoutForm(request.POST or None)

    # form.is_valid() runs first so field errors show even with stock errors
    if request.method == "POST" and form.is_valid() and not errors:
        try:
            order = place_order(form.save(commit=False), lines)
        except OutOfStock as problem:
            errors = problem.errors
        else:
            cart.clear()
            # remember who placed it, so only they can open the success page
            request.session["orders"] = [*request.session.get("orders", []), order.code]
            return redirect("orders:confirmation", code=order.code)

    context = {
        "form": form,
        "lines": lines,
        "subtotal": subtotal(lines),
        "stock_errors": errors,
    }
    return render(request, "orders/checkout.html", context)


def confirmation(request, code):
    if code not in request.session.get("orders", []):
        raise Http404
    order = Order.objects.prefetch_related("items").get(code=code)
    return render(request, "orders/confirmation.html", {"order": order})


def cancel(request):
    form = CancelForm(request.POST or None, initial={"code": request.GET.get("kodi", "")})
    error = ""
    done = False

    if request.method == "POST" and form.is_valid():
        # code AND email must both match
        order = Order.objects.filter(
            code__iexact=form.cleaned_data["code"].strip(),
            email__iexact=form.cleaned_data["email"],
        ).first()
        if order is None:
            error = "Nuk gjetëm asnjë porosi me këto të dhëna."
        elif cancel_order(order, form.cleaned_data["reason"]):
            done = True
        else:
            order.refresh_from_db()
            if order.status == Order.Status.CANCELLED:
                error = "Kjo porosi është anuluar më parë."
            else:
                error = "Kjo porosi është dërguar. Na kontaktoni për ta anuluar."

    context = {"form": form, "error": error, "done": done}
    return render(request, "orders/cancel.html", context)
