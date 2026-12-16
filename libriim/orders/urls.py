from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("", views.checkout, name="checkout"),
    path("anulo/", views.cancel, name="cancel"),
    path("gjurmo/", views.track, name="track"),
    path("<str:code>/sukses/", views.confirmation, name="confirmation"),
]
