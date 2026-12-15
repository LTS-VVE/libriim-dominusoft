from dataclasses import dataclass
from django.core.management.base import BaseCommand
from catalog.models import Book
from orders.models import Order
from orders.services import place_order

@dataclass
class Line:
    book: Book
    quantity: int
    available: bool = True

class Command(BaseCommand):
    def handle(self, *args, **opts):
        book = Book.objects.visible().filter(stock__gte=1).first()
        order = Order(first_name="Arta", last_name="Hoxha", city="Tiranë",
                      address="Rruga e Durrësit 12", phone="0691234567",
                      email="arta.hoxha@example.com")
        place_order(order, [Line(book, 1)])
        Order.objects.filter(pk=order.pk).update(status=Order.Status.SHIPPED)