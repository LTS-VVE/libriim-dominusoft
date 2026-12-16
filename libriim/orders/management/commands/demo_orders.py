"""A few demo orders for showing the admin: python manage.py demo_orders"""
import random
from dataclasses import dataclass

from django.core.management.base import BaseCommand

from catalog.models import Book
from orders.models import Order
from orders.services import cancel_order, move_orders, place_order

# Made-up customers. example.com is reserved, so no real person gets an email.
CUSTOMERS = [
    ("Arta", "Hoxha", "Tiranë", "Rruga e Durrësit 12", "0691234567"),
    ("Erion", "Shehu", "Durrës", "Lagjja 4, Pallati 7", "0682345678"),
    ("Mira", "Gjoka", "Shkodër", "Rruga Kolë Idromeno 3", "0673456789"),
    ("Klodian", "Dervishi", "Vlorë", "Lungomare, Pallati 2", "0694567890"),
    ("Ana", "Leka", "Korçë", "Bulevardi Republika 21", "0685678901"),
    ("Besnik", "Marku", "Elbasan", "Rruga Qemal Stafa 8", "0676789012"),
]
# How far along each demo order gets
STATUSES = [Order.Status.PENDING, Order.Status.PENDING, Order.Status.CONFIRMED,
            Order.Status.SHIPPED, Order.Status.DELIVERED, Order.Status.CANCELLED]


PATH = [(Order.Status.PENDING, Order.Status.CONFIRMED),
        (Order.Status.CONFIRMED, Order.Status.SHIPPED),
        (Order.Status.SHIPPED, Order.Status.DELIVERED),
        (Order.Status.DELIVERED, None)]


@dataclass
class Line:
    book: Book
    quantity: int
    available: bool = True


class Command(BaseCommand):
    help = "Create demo orders from books that are in stock"

    def handle(self, *args, **opts):
        made = 0
        for (first, last, city, address, phone), status in zip(CUSTOMERS, STATUSES):
            books = list(Book.objects.visible().filter(stock__gte=2))
            if not books:
                self.stdout.write(self.style.WARNING("No books in stock. Run seed first."))
                break
            picked = random.sample(books, k=min(len(books), random.randint(1, 3)))
            order = Order(first_name=first, last_name=last, city=city, address=address,
                          phone=phone, email=f"{first.lower()}.{last.lower()}@example.com")
            place_order(order, [Line(book, random.randint(1, 2)) for book in picked])

            if status == Order.Status.CANCELLED:
                cancel_order(order, "Demo: klienti ndryshoi mendje")
            else:
                # walk through each step, so every date gets filled in
                for allowed, step in PATH:
                    if status == allowed:
                        break
                    move_orders(Order.objects.filter(pk=order.pk), [allowed], step)
            made += 1
            self.stdout.write(self.style.SUCCESS(f"ok: {order.code} ({status})"))

        self.stdout.write(f"Created {made} demo orders.")
