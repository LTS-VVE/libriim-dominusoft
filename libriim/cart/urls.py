from django.urls import path

from . import views

app_name = "cart"

urlpatterns = [
    path("", views.cart_detail, name="detail"),
    path("shto/<int:book_id>/", views.cart_add, name="add"),
    path("ndrysho/<int:book_id>/", views.cart_update, name="update"),
    path("hiq/<int:book_id>/", views.cart_remove, name="remove"),
]
