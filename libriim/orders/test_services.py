from django.test import TestCase

from cart.cart import Line
from catalog.models import Book
from catalog.tests import make_book

from .models import Order
from .services import OutOfStock, place_order


class RaceTest(TestCase):
    def test_all_or_nothing_when_stock_vanishes(self):
        """Another customer buys the last copy between page load and submit."""
        first = make_book("A", stock=5)
        second = make_book("B", stock=1)
        lines = [Line(first, 2), Line(second, 1)]
        Book.objects.filter(pk=second.pk).update(stock=0)

        order = Order(first_name="A", last_name="B", email="a@b.al",
                      phone="0691234567", city="C", address="D")
        with self.assertRaises(OutOfStock):
            place_order(order, lines)

        first.refresh_from_db()
        self.assertEqual(first.stock, 5)
        self.assertFalse(Order.objects.exists())
