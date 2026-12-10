from django.shortcuts import render

from catalog.models import Book, Category


def home(request):
    context = {
        "categories": Category.objects.all()[:5],
        "new_books": Book.objects.visible()[:4],
    }
    return render(request, "core/home.html", context)


def about(request):
    return render(request, "core/about.html")
