from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase

from catalog.tests import make_book

from .models import Order

CUSTOMER = {"first_name": "Ana", "last_name": "Kola", "email": "ana@example.com",
            "phone": "069 123 4567", "city": "Tiranë", "address": "Rruga 1"}


class OrderTest(TestCase):
    def setUp(self):
        self.book = make_book(stock=5, price=1200)
        self.client.post(f"/shporta/shto/{self.book.pk}/", {"quantity": 2})

    def order(self):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post("/porosia/", CUSTOMER)

    def stock(self):
        self.book.refresh_from_db()
        return self.book.stock

    def cancel(self, code, email="ana@example.com"):
        return self.client.post("/porosia/anulo/", {"code": code, "email": email})

    def test_order_takes_stock_and_sends_email(self):
        response = self.order()
        order = Order.objects.get()
        self.assertRedirects(response, f"/porosia/{order.code}/sukses/")
        self.assertRegex(order.code, r"^LI-\d{4}-\d{4}$")
        self.assertEqual((order.total, self.stock()), (2400, 3))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(self.client.session["cart"], {})

    def test_field_errors(self):
        response = self.client.post(
            "/porosia/", {"email": "emri@", "phone": "06"})
        for text in ["email të vlefshëm", "telefoni të vlefshëm", "e detyrueshme"]:
            self.assertContains(response, text)
        self.assertFalse(Order.objects.exists())

    def test_sold_out_book_blocks_the_order(self):
        self.book.stock = 0
        self.book.save()
        self.assertContains(self.order(), "nuk është më i disponueshëm")
        self.assertFalse(Order.objects.exists())

    def test_stranger_cannot_see_confirmation(self):
        self.order()
        self.client.cookies.clear()
        url = f"/porosia/{Order.objects.get().code}/sukses/"
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_cancel_returns_stock_only_once(self):
        self.order()
        code = Order.objects.get().code
        self.assertContains(self.cancel(code), "Librat u kthyen në stok")
        self.assertEqual(self.stock(), 5)
        self.assertContains(self.cancel(code), "anuluar më parë")
        self.assertEqual(self.stock(), 5)

    def test_cancel_needs_matching_email(self):
        self.order()
        response = self.cancel(Order.objects.get().code, "other@example.com")
        self.assertContains(response, "Nuk gjetëm asnjë porosi")
        self.assertEqual(self.stock(), 3)

    def test_shipped_order_cannot_be_cancelled(self):
        self.order()
        Order.objects.update(status=Order.Status.SHIPPED)
        response = self.cancel(Order.objects.get().code)
        self.assertContains(response, "Kjo porosi është dërguar")
        self.assertEqual(self.stock(), 3)

    def test_admin_cancel_action_returns_stock(self):
        self.order()
        self.client.force_login(User.objects.create_superuser("a", "a@a.al", "x"))
        self.client.post("/admin/orders/order/", {
            "action": "cancel", "_selected_action": [Order.objects.get().pk]})
        self.assertEqual(self.stock(), 5)
