from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import LoginForm

app_name = "accounts"

urlpatterns = [
    path("hyr/", auth_views.LoginView.as_view(
        template_name="accounts/login.html", authentication_form=LoginForm,
        redirect_authenticated_user=True), name="login"),
    path("dil/", auth_views.LogoutView.as_view(), name="logout"),
    path("regjistrohu/", views.signup, name="signup"),
    path("", views.profile, name="profile"),
    path("fjalekalimi/", views.PasswordChange.as_view(), name="password_change"),
    path("deshirat/", views.wishlist, name="wishlist"),
    path("deshirat/<int:book_id>/", views.wishlist_toggle, name="wishlist_toggle"),
    path("porosite/<str:code>/", views.order_detail, name="order_detail"),
]
