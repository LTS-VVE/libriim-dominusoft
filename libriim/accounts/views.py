from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from catalog.models import Book
from contact.models import ContactRequest
from orders.models import Order

from .forms import ProfileForm, SignupForm, StyledPasswordChangeForm, UserForm
from .models import Profile

LOW_STOCK = 2


def signup(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Mirë se erdhët, {user.first_name}!")
        return redirect(request.GET.get("next") or "accounts:profile")
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)
    user_form = UserForm(request.POST or None, instance=user, prefix="u")
    profile_form = ProfileForm(request.POST or None, instance=profile, prefix="p")

    if request.method == "POST" and user_form.is_valid() and profile_form.is_valid():
        with transaction.atomic():
            user_form.save()
            profile_form.save()
        messages.success(request, "Të dhënat u ruajtën.")
        return redirect("accounts:profile")

    context = {
        "user_form": user_form,
        "profile_form": profile_form,
        "orders": user.orders.prefetch_related("items")[:20],
        "staff": staff_panel(user) if user.is_staff else None,
    }
    return render(request, "accounts/profile.html", context)


def staff_panel(user):
    """What needs doing today, for staff only."""
    S = Order.Status
    return {
        "role": "Administrator" if user.is_superuser
                else ", ".join(user.groups.values_list("name", flat=True)) or "Staf",
        "pending": Order.objects.filter(status=S.PENDING).count(),
        "to_ship": Order.objects.filter(status=S.CONFIRMED).count(),
        "on_the_way": Order.objects.filter(status=S.SHIPPED).count(),
        "messages": ContactRequest.objects.filter(handled=False).count(),
        "low_stock": Book.objects.filter(is_active=True, stock__lte=LOW_STOCK)
                                 .order_by("stock", "title")[:8],
        "low_stock_limit": LOW_STOCK,
    }


@login_required
def order_detail(request, code):
    # only the owner sees it, so no email is needed here
    order = get_object_or_404(request.user.orders.prefetch_related("items"), code=code)
    return render(request, "accounts/order_detail.html", {"order": order})


class PasswordChange(SuccessMessageMixin, PasswordChangeView):
    form_class = StyledPasswordChangeForm
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("accounts:profile")
    success_message = "Fjalëkalimi u ndryshua."
