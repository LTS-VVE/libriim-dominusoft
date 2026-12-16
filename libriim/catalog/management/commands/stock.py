"""Change stock quickly, without the admin or the CSV.

    python manage.py stock 9780747532699 12      set to 12
    python manage.py stock 9780747532699 +5      5 new copies arrived
    python manage.py stock 9780747532699 -1      one copy damaged
    python manage.py stock 978... +5 978... 0    several at once
    python manage.py stock --low                 books with 2 copies or fewer
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import F
from django.db.models.functions import Greatest

from catalog.models import Book

from .seed import find_book

LOW = 2


class Command(BaseCommand):
    help = "Set or change the stock of books by ISBN"

    def add_arguments(self, parser):
        parser.add_argument("changes", nargs="*", metavar="ISBN AMOUNT",
                            help="pairs of ISBN and amount: 12 sets, +5 or -1 changes")
        parser.add_argument("--low", action="store_true",
                            help=f"list books with {LOW} copies or fewer")

    def handle(self, *args, changes, low, **opts):
        if low:
            return self.list_low()
        if not changes or len(changes) % 2:
            raise CommandError("Give pairs of ISBN and amount, e.g. 9780747532699 +5")

        pairs = list(zip(changes[::2], changes[1::2]))
        with transaction.atomic():  # all changes or none
            for isbn, amount in pairs:
                self.change(isbn.replace("-", ""), amount)

    def change(self, isbn, amount):
        book = find_book(isbn)
        if book is None:
            raise CommandError(f"No book with ISBN {isbn}. Nothing was changed.")
        try:
            number = int(amount)
        except ValueError:
            raise CommandError(f"'{amount}' is not a number. Use 12, +5 or -1.")

        before = book.stock
        books = Book.objects.filter(pk=book.pk)
        if amount[0] in "+-":
            # done in the database, so an order placed at the same time is not lost
            books.update(stock=Greatest(F("stock") + number, 0))
        elif number < 0:
            raise CommandError("Stock cannot be negative.")
        else:
            books.update(stock=number)
        book.refresh_from_db()
        self.stdout.write(self.style.SUCCESS(f"{book.title}: {before} -> {book.stock}"))

    def list_low(self):
        books = Book.objects.filter(is_active=True, stock__lte=LOW).order_by("stock", "title")
        if not books:
            self.stdout.write(f"No books with {LOW} copies or fewer.")
        for book in books:
            self.stdout.write(f"{book.stock:>3}  {book.isbn}  {book.title}")
