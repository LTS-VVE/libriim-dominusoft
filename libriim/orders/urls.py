from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("", views.checkout, name="checkout"),
    path("anulo/", views.cancel, name="cancel"),
    path("<str:code>/sukses/", views.confirmation, name="confirmation"),
]
