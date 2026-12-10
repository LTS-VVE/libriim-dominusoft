"""The cart lives in the session as {"book_id": quantity}. No database table."""
from dataclasses import dataclass

from catalog.models import Book

SESSION_KEY = "cart"


@dataclass
class Line:
    book: Book
    quantity: int

    @property
    def available(self):
        return self.book.is_active and self.book.stock > 0

    @property
    def total(self):
        return self.book.price * self.quantity


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.items = self.session.get(SESSION_KEY, {})

    def save(self):
        self.session[SESSION_KEY] = self.items
        self.session.modified = True

    def get(self, book_id):
        return self.items.get(str(book_id), 0)

    def set(self, book_id, quantity):
        if quantity > 0:
            self.items[str(book_id)] = quantity
        else:
            self.items.pop(str(book_id), None)
        self.save()

    def remove(self, book_id):
        self.set(book_id, 0)

    def clear(self):
        self.items = {}
        self.save()

    def count(self):
        return sum(self.items.values())

    def lines(self):
        books = Book.objects.in_bulk([int(pk) for pk in self.items])
        # forget books that were deleted from the database
        for pk in [pk for pk in self.items if int(pk) not in books]:
            del self.items[pk]
            self.save()
        return [Line(books[int(pk)], qty) for pk, qty in self.items.items()]

    def adjust_to_stock(self):
        """Lower quantities that exceed stock. Returns messages for the user."""
        notices = []
        for line in self.lines():
            if line.available and line.quantity > line.book.stock:
                self.set(line.book.pk, line.book.stock)
                notices.append(
                    f"Sasia e “{line.book.title}” u ndryshua sepse ka vetëm "
                    f"{line.book.stock} kopje."
                )
        return notices


def subtotal(lines):
    return sum(line.total for line in lines if line.available)
