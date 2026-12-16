from django.shortcuts import render

from catalog.models import Book, Category


def home(request):
    context = {
        "categories": Category.objects.all()[:5],
        "new_books": Book.objects.visible()[:5],
        "featured_books": Book.objects.visible().filter(is_featured=True)[:5],
    }
    return render(request, "core/home.html", context)


def about(request):
    return render(request, "core/about.html")
