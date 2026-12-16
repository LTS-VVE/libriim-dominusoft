from django.http import Http404
from django.shortcuts import redirect, render

from cart.cart import Cart, subtotal

from .forms import CancelForm, CheckoutForm, TrackForm
from .models import Order
from .services import OutOfStock, cancel_order, place_order, stock_errors


def checkout(request):
    cart = Cart(request)
    lines = cart.lines()
    if not lines:
        return redirect("cart:detail")

    errors = stock_errors(lines)
    form = CheckoutForm(request.POST or None, initial=saved_details(request.user))

    # form.is_valid() runs first so field errors show even with stock errors
    if request.method == "POST" and form.is_valid() and not errors:
        order = form.save(commit=False)
        if request.user.is_authenticated:
            order.user = request.user
        try:
            order = place_order(order, lines)
        except OutOfStock as problem:
            errors = problem.errors
        else:
            remember_details(request.user, order)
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


def saved_details(user):
    """What a logged-in customer already told us, to fill in the checkout form."""
    if not user.is_authenticated:
        return {}
    profile = getattr(user, "profile", None)
    details = {"first_name": user.first_name, "last_name": user.last_name,
               "email": user.email}
    if profile:
        details.update(phone=profile.phone, city=profile.city, address=profile.address)
    return details


def remember_details(user, order):
    """After a first order, save the delivery details the profile is still missing."""
    profile = getattr(user, "profile", None) if user.is_authenticated else None
    if profile is None:
        return
    changed = [field for field in ["phone", "city", "address"]
               if not getattr(profile, field)]
    for field in changed:
        setattr(profile, field, getattr(order, field))
    if changed:
        profile.save(update_fields=changed)


# What the customer reads under the timeline, for each status
STATUS_NOTES = {
    Order.Status.PENDING: "E morëm porosinë dhe po e kontrollojmë stokun.",
    Order.Status.CONFIRMED: "Librat po paketohen. Do t'ju njoftojmë kur të nisen.",
    Order.Status.SHIPPED: "Porosia është te korrieri. Ju telefonon para se të vijë.",
    Order.Status.DELIVERED: "Porosia u dorëzua. Shpresojmë t'ju pëlqejnë librat!",
    Order.Status.CANCELLED: "Kjo porosi u anulua dhe librat u kthyen në stok.",
}


def track(request):
    form = TrackForm(request.POST or None, initial={"code": request.GET.get("kodi", "")})
    order = None
    error = ""
    if request.method == "POST" and form.is_valid():
        # code AND email must both match, so nobody can look up others' orders
        order = Order.objects.prefetch_related("items").filter(
            code__iexact=form.cleaned_data["code"].strip(),
            email__iexact=form.cleaned_data["email"],
        ).first()
        if order is None:
            error = "Nuk gjetëm asnjë porosi me këto të dhëna."
    context = {"form": form, "order": order, "error": error,
               "note": STATUS_NOTES.get(order.status) if order else ""}
    return render(request, "orders/track.html", context)


def confirmation(request, code):
    if code not in request.session.get("orders", []):
        raise Http404
    order = Order.objects.prefetch_related("items").get(code=code)
    return render(request, "orders/confirmation.html",
                  {"order": order, "note": STATUS_NOTES[order.status]})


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
