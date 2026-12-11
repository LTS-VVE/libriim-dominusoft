from django import forms
from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile

from . import google_books
from .models import Author, Book, Category, Publisher


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "order"]
    list_editable = ["order"]


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]


def fill_from_google(data, info):
    """Fill only the fields the admin left empty."""
    data["title"] = data.get("title") or info.get("title", "")[:200]
    if not data.get("authors"):
        data["authors"] = [Author.objects.get_or_create(name=name[:150])[0]
                           for name in info.get("authors", [])]
    if not data.get("publisher") and info.get("publisher"):
        data["publisher"] = Publisher.objects.get_or_create(
            name=info["publisher"][:150])[0]
    data["description"] = data.get("description") or info.get("description", "")
    data["year"] = data.get("year") or google_books.year(info)
    if data.get("language") == Book.Language.ALBANIAN:  # still the default
        data["language"] = google_books.language(info)


class BookAdminForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Title and authors can come from Google instead
        self.fields["title"].required = False
        self.fields["authors"].required = False
        self.fields["isbn"].help_text = (
            "Shkruani ISBN dhe lini bosh titullin/autorët: plotësohen nga Google Books."
        )

    def clean(self):
        data = super().clean()
        isbn = data.get("isbn", "")
        self.google_info = None

        if isbn and not (data.get("title") and data.get("authors")):
            try:
                info = google_books.lookup(isbn)
            except Exception:
                raise ValidationError("Google Books nuk u arrit. Plotësoni të dhënat me dorë.")
            if not info:
                raise ValidationError("Ky ISBN nuk u gjet në Google Books. "
                                      "Plotësoni të dhënat me dorë.")
            self.google_info = info
            fill_from_google(data, info)

        if not data.get("title") or not data.get("authors"):
            raise ValidationError("Shkruani titullin dhe autorët, ose një ISBN.")
        return data


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    form = BookAdminForm
    list_display = ["title", "author_names", "category", "language", "year",
                    "price", "stock", "is_featured", "is_active"]
    list_editable = ["price", "stock", "is_featured", "is_active"]
    list_filter = ["category", "language", "is_featured", "is_active"]
    search_fields = ["title", "authors__name", "isbn"]
    autocomplete_fields = ["authors", "publisher"]
    actions = ["fetch_covers"]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("authors")

    @admin.display(description="autorët")
    def author_names(self, book):
        return book.author_names

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.isbn and not obj.cover:
            self.try_cover(request, obj, form.google_info)

    def try_cover(self, request, book, info=None):
        try:
            url = google_books.cover_url(info or google_books.lookup(book.isbn))
            if not url:
                return False
            name = f"{google_books.clean_isbn(book.isbn)}.jpg"
            book.cover.save(name, ContentFile(google_books.get(url)), save=True)
            return True
        except Exception as e:
            self.message_user(request, f"{book}: kopertina dështoi ({e})", messages.WARNING)
            return False

    @admin.action(description="Merr kopertinat nga Google Books")
    def fetch_covers(self, request, queryset):
        done = sum(self.try_cover(request, b) for b in queryset.exclude(isbn="").filter(cover=""))
        self.message_user(request, f"U shtuan {done} kopertina.")
