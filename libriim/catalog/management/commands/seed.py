""" guide
Keep the catalog in step with catalog/data/books.csv.

    python manage.py seed               add new ISBNs, update the rest
    python manage.py seed --dry-run     only show what would change
    python manage.py seed --file x.csv  use another file

Each row is: isbn, category, price, stock, featured (yes/no), note.
A new ISBN is looked up on Google Books for its title, authors, cover and so on.
A book that is already in the shop only gets its category, price, stock and
featured flag updated from the file: no Google call, nothing else changes.
The note column is for you (e.g. the title) and is not read.
"""
import csv
import time
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Value
from django.db.models.functions import Replace

from catalog import google_books
from catalog.models import Author, Book, Category, Publisher

DEFAULT_FILE = Path(__file__).resolve().parents[2] / "data" / "books.csv"
YES = {"yes", "po", "true", "1", "x"}


def find_book(isbn):
    """The same ISBN may be saved with or without dashes."""
    return (Book.objects.annotate(isbn_clean=Replace("isbn", Value("-"), Value("")))
            .filter(isbn_clean=isbn).first())


def read_rows(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    except FileNotFoundError:
        raise CommandError(f"File not found: {path}")

    clean = []
    for number, row in enumerate(rows, start=2):
        isbn = google_books.clean_isbn(row.get("isbn") or "")
        if not isbn:
            continue
        try:
            clean.append({
                "line": number,
                "isbn": isbn,
                "category": row["category"].strip(),
                "price": Decimal(row["price"].strip()),
                "stock": int(row["stock"].strip()),
                "featured": (row.get("featured") or "").strip().lower() in YES,
            })
        except (KeyError, InvalidOperation, ValueError, AttributeError):
            raise CommandError(f"Line {number} of {path.name} is not valid: {row}")
        if clean[-1]["stock"] < 0:
            raise CommandError(f"Line {number}: stock cannot be negative.")
    return clean


class Command(BaseCommand):
    help = "Add new books from books.csv and update stock and prices of existing ones"

    def add_arguments(self, parser):
        parser.add_argument("--file", type=Path, default=DEFAULT_FILE)
        parser.add_argument("--dry-run", action="store_true",
                            help="show what would change, change nothing")

    def handle(self, *args, **opts):
        rows = read_rows(opts["file"])
        dry = opts["dry_run"]
        added = updated = 0

        for row in rows:
            book = find_book(row["isbn"])
            if book:
                updated += self.update(book, row, dry)
            else:
                added += self.add(row, dry)

        prefix = "Would add" if dry else "Added"
        self.stdout.write(f"{prefix} {added}, updated {updated}, "
                          f"{len(rows) - added - updated} unchanged.")

    def update(self, book, row, dry):
        category = Category.objects.filter(name=row["category"]).first()
        new = {"price": row["price"], "stock": row["stock"], "is_featured": row["featured"]}
        changes = [f"{field} {getattr(book, field)} -> {value}"
                   for field, value in new.items() if getattr(book, field) != value]
        if category is None or category != book.category:
            changes.append(f"category {book.category} -> {row['category']}")
        if not changes:
            return 0

        self.stdout.write(f"update: {book.title} ({', '.join(changes)})")
        if not dry:
            for field, value in new.items():
                setattr(book, field, value)
            book.category = category or Category.objects.create(name=row["category"])
            book.save()
        return 1

    def add(self, row, dry):
        isbn = row["isbn"]
        if dry:
            self.stdout.write(f"new: {isbn} (would look it up on Google Books)")
            return 1
        try:
            info = google_books.lookup(isbn)
        except Exception as e:
            self.stderr.write(f"error: {isbn} ({e})")
            return 0
        if not info:
            self.stdout.write(self.style.WARNING(
                f"not found on Google Books: {isbn} (line {row['line']}), add it in the admin"))
            return 0

        publisher = None
        if info.get("publisher"):
            publisher = Publisher.objects.get_or_create(name=info["publisher"][:150])[0]
        book = Book.objects.create(
            category=Category.objects.get_or_create(name=row["category"])[0],
            isbn=isbn,
            title=info.get("title", "")[:200],
            publisher=publisher,
            description=info.get("description", ""),
            year=google_books.year(info),
            language=google_books.language(info),
            price=row["price"],
            stock=row["stock"],
            is_featured=row["featured"],
        )
        names = info.get("authors") or ["I panjohur"]
        book.authors.set([Author.objects.get_or_create(name=n[:150])[0] for n in names])

        url = google_books.cover_url(info)
        if url:
            try:
                book.cover.save(f"{isbn}.jpg", ContentFile(google_books.get(url)), save=True)
            except Exception as e:
                self.stderr.write(f"no cover: {book} ({e})")

        self.stdout.write(self.style.SUCCESS(f"new: {book}"))
        time.sleep(0.3)  # Set it to as much as you like, Note that pulling large amounts of data can result in rate limiting.
        return 1
