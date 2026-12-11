import time

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from catalog import google_books
from catalog.models import Book


class Command(BaseCommand):
    help = "Fetch covers (and missing year) from Google Books by ISBN"

    def add_arguments(self, parser):
        parser.add_argument("--all", action="store_true",
                            help="also replace existing covers")

    def handle(self, *args, **opts):
        books = Book.objects.exclude(isbn="")
        if not opts["all"]:
            books = books.filter(cover="")

        for book in books:
            try:
                info = google_books.lookup(book.isbn)
            except Exception as e:
                self.stderr.write(f"{book}: {e}")
                continue
            if not info:
                self.stdout.write(f"not found: {book} ({book.isbn})")
                continue

            url = google_books.cover_url(info)
            if url:
                name = f"{google_books.clean_isbn(book.isbn)}.jpg"
                book.cover.save(name, ContentFile(google_books.get(url)), save=False)
            book.year = book.year or google_books.year(info)
            book.save()
            self.stdout.write(self.style.SUCCESS(f"ok: {book}"))
            time.sleep(0.3)
