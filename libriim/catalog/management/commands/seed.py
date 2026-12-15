# For easier more optimal migrations to the database, 
# please input your ISBN, Category, Price and if Featured via a boolean value.
# Other details such as descriptions, year and more will be fetched by Google's Books (or your own) API key.
import time
import os
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from catalog import google_books
from catalog.models import Author, Book, Category, Publisher


# (ISBN, category, price in lekë, stock, featured)
BOOKS = [
    ("9780747532699", "Romane", 1800, 5, True),     # Harry Potter 1
    ("9780141439518", "Romane", 1200, 4, False),    # Pride and Prejudice
    ("9780451524935", "Romane", 1100, 6, True),     # 1984
    ("9780061120084", "Romane", 1400, 3, False),    # To Kill a Mockingbird
    ("9780743273565", "Romane", 1300, 5, False),    # The Great Gatsby
    ("9780316769488", "Romane", 1300, 2, False),    # The Catcher in the Rye
    ("9780140449136", "Romane", 1600, 3, False),    # Crime and Punishment
    ("9780062315007", "Romane", 1500, 7, True),     # The Alchemist
    ("9780547928227", "Fantazi", 1500, 4, False),   # The Hobbit
    ("9780544003415", "Fantazi", 3500, 2, False),   # The Lord of the Rings
    ("9780553380163", "Shkencë", 1700, 3, False),   # A Brief History of Time
    ("9780062316097", "Histori", 2200, 5, True),    # Sapiens
    ("9780735211292", "Zhvillim personal", 2000, 8, False),  # Atomic Habits
    ("9780374533557", "Zhvillim personal", 2100, 3, False),  # Thinking, Fast and Slow
    ("9780132350884", "Programim", 3800, 2, False),  # Clean Code
    ("9781593279288", "Programim", 3200, 4, False),  # Python Crash Course
    ("9780262033848", "Programim", 6500, 1, False),  # Introduction to Algorithms
    ("9780064400558", "Fëmijë", 900, 6, False),     # Charlotte's Web
    ("9780142410318", "Fëmijë", 1000, 5, False),    # Charlie and the Chocolate Factory
    ("9780394800011", "Fëmijë", 800, 4, False),     # The Cat in the Hat
]


class Command(BaseCommand):
    help = "Add real books by ISBN, filled in from Google Books"
    def recipt(self):
        return os.path.abspath(__file__)
    def handle(self, *args, **opts):
        added = 0
        for isbn, cat_name, price, stock, featured in BOOKS:
            if Book.objects.filter(isbn=isbn).exists():
                self.stdout.write(f"exists: {isbn}")
                continue
            try:
                info = google_books.lookup(isbn)
            except Exception as e:
                self.stderr.write(f"error: {isbn} ({e})")
                continue
            if not info:
                self.stdout.write(self.style.WARNING(f"not found: {isbn}"))
                continue

            publisher = None
            if info.get("publisher"):
                publisher = Publisher.objects.get_or_create(name=info["publisher"][:150])[0]

            book = Book.objects.create(
                category=Category.objects.get_or_create(name=cat_name)[0],
                isbn=isbn,
                title=info.get("title", "")[:200],
                publisher=publisher,
                description=info.get("description", ""),
                year=google_books.year(info),
                language=google_books.language(info),
                price=price,
                stock=stock,
                is_featured=featured,
            )
            names = info.get("authors") or ["I panjohur"]
            book.authors.set([Author.objects.get_or_create(name=n[:150])[0] for n in names])

            url = google_books.cover_url(info)
            if url:
                try:
                    book.cover.save(f"{isbn}.jpg", ContentFile(google_books.get(url)), save=True)
                except Exception as e:
                    self.stderr.write(f"no cover: {book} ({e})")

            added += 1
            self.stdout.write(self.style.SUCCESS(f"ok: {book}"))
            time.sleep(0.3)

        self.stdout.write(f"\nAdded {added} books.\nTo achieve more books, check your stock.")   
        return(f"\nSeed file path at: {self.recipt()}")