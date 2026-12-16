from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase

from catalog.tests import make_book

from .models import Order

CUSTOMER = {"first_name": "Ana", "last_name": "Kola", "email": "ana@example.com",
            "phone": "069 123 4567", "city": "Tiranë", "address": "Rruga 1"}


class OrderHelpers:
    """A book in the cart, and shortcuts to order and cancel it."""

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


class OrderTest(OrderHelpers, TestCase):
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


class DemoOrdersTest(TestCase):
    def test_demo_orders_take_stock_and_get_statuses(self):
        from io import StringIO
        from django.core.management import call_command
        from catalog.tests import make_book
        for i in range(4):
            make_book(f"Libri {i}", stock=50)
        call_command("demo_orders", stdout=StringIO())
        statuses = set(Order.objects.values_list("status", flat=True))
        self.assertEqual(Order.objects.count(), 6)
        self.assertIn(Order.Status.CANCELLED, statuses)
        self.assertIn(Order.Status.DELIVERED, statuses)


class TrackingTest(OrderHelpers, TestCase):
    def track(self, code, email="ana@example.com"):
        return self.client.post("/porosia/gjurmo/", {"code": code, "email": email})

    def move(self, *actions):
        self.client.force_login(User.objects.create_superuser("s", "s@s.al", "x"))
        for action in actions:
            self.client.post("/admin/orders/order/", {
                "action": action, "_selected_action": [Order.objects.get().pk]})
        self.client.logout()

    def test_track_needs_code_and_matching_email(self):
        self.order()
        code = Order.objects.get().code
        self.assertContains(self.track(code), "Porosia u pranua")
        self.assertContains(self.track(code.lower()), "Porosia u pranua")
        self.assertContains(self.track(code, "tjeter@example.com"), "Nuk gjetëm asnjë porosi")

    def test_admin_steps_fill_the_dates(self):
        self.order()
        self.move("confirm", "ship")
        order = Order.objects.get()
        self.assertEqual(order.status, Order.Status.SHIPPED)
        self.assertIsNotNone(order.confirmed_at)
        self.assertIsNotNone(order.shipped_at)
        self.assertIsNone(order.delivered_at)
        steps = order.timeline()
        self.assertEqual([s["done"] for s in steps], [True, True, True, False])
        self.assertTrue(steps[2]["current"])
        self.assertContains(self.track(order.code), "te korrieri")

    def test_cancelled_order_shows_where_it_stopped(self):
        self.order()
        self.move("confirm")
        self.cancel(Order.objects.get().code)
        steps = Order.objects.get().timeline()
        self.assertEqual([s["label"] for s in steps],
                         ["Porosia u pranua", "Porosia u konfirmua", "Porosia u anulua"])
        self.assertTrue(steps[-1]["cancelled"])

    def test_confirmation_links_to_tracking(self):
        self.order()
        code = Order.objects.get().code
        self.assertContains(self.client.get(f"/porosia/{code}/sukses/"),
                            f"/porosia/gjurmo/?kodi={code}")
