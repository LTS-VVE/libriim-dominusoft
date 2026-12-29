from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("librat/", views.book_list, name="book_list"),
    path("librat/<slug:slug>/", views.book_detail, name="book_detail"),
    path("kategorite/", views.category_list, name="categories"),
    path("autoret/<int:pk>/", views.author_detail, name="author_detail"),
]
