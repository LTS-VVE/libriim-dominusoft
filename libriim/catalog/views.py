from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from .forms import SORT_CHOICES, BookFilterForm
from .models import Book, Category
from .utils import normalize

BOOKS_PER_PAGE = 12
ORDERING = {
    "new": ["-created_at", "-pk"],
    "price_asc": ["price", "pk"],
    "price_desc": ["-price", "pk"],
    "title": ["search_text", "pk"],
}


def book_list(request):
    form = BookFilterForm(request.GET)
    form.is_valid()  # invalid fields are simply left out of cleaned_data
    data = form.cleaned_data

    books = Book.objects.visible()
    for word in normalize(data.get("q", "")).split():
        books = books.filter(search_text__contains=word)
    if data.get("kategoria"):
        books = books.filter(category__in=data["kategoria"])
    if data.get("min") is not None:
        books = books.filter(price__gte=data["min"])
    if data.get("max") is not None:
        books = books.filter(price__lte=data["max"])
    if data.get("stok"):
        books = books.filter(stock__gt=0)

    sort = data.get("rendit") or "new"
    paginator = Paginator(books.order_by(*ORDERING[sort]), BOOKS_PER_PAGE)

    context = {
        "page": paginator.get_page(request.GET.get("page")),
        "categories": Category.objects.all(),
        "selected": request.GET.getlist("kategoria"),
        "sort_choices": SORT_CHOICES,
        "sort": sort,
        "q": data.get("q", ""),
    }
    return render(request, "catalog/book_list.html", context)


def detail_context(book, quantity=1, error=""):
    similar = Book.objects.visible().filter(category=book.category)
    return {
        "book": book,
        "similar": similar.exclude(pk=book.pk)[:5],
        "quantity": quantity,
        "error": error,
    }


def book_detail(request, slug):
    book = get_object_or_404(Book.objects.visible(), slug=slug)
    return render(request, "catalog/book_detail.html", detail_context(book))


def category_list(request):
    # annotate() ignores the model's default ordering, so repeat it here
    categories = Category.objects.annotate(
        total=Count("books", filter=Q(books__is_active=True))
    ).order_by("order", "name")
    return render(request, "catalog/categories.html", {"categories": categories})
