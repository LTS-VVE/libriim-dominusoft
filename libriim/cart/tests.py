from django.test import TestCase

from catalog.tests import make_book


class CartTest(TestCase):
    def add(self, book, quantity=1, **extra):
        data = {"quantity": quantity, **extra}
        return self.client.post(f"/shporta/shto/{book.pk}/", data)

    def cart(self):
        return self.client.session.get("cart", {})

    def test_cannot_add_more_than_stock(self):
        book = make_book(stock=3)
        response = self.add(book, 8, source="detail")
        self.assertContains(response, "Kemi vetëm 3 kopje në stok.")
        self.assertEqual(self.cart(), {})

    def test_repeated_adds_cannot_pass_stock(self):
        book = make_book(stock=3)
        self.add(book, 2)
        self.add(book, 2)
        self.assertEqual(self.cart(), {str(book.pk): 2})

    def test_lower_stock_adjusts_cart_with_notice(self):
        book = make_book(stock=5)
        self.add(book, 3)
        book.stock = 2
        book.save()
        response = self.client.get("/shporta/")
        self.assertContains(response, "u ndryshua sepse ka vetëm 2 kopje")
        self.assertEqual(self.cart(), {str(book.pk): 2})

    def test_update_and_remove(self):
        book = make_book()
        self.add(book)
        self.client.post(f"/shporta/ndrysho/{book.pk}/", {"quantity": 4})
        self.assertEqual(self.cart(), {str(book.pk): 4})
        self.client.post(f"/shporta/hiq/{book.pk}/")
        self.assertContains(self.client.get("/shporta/"), "Shporta juaj është bosh")

    def test_no_redirect_to_other_sites(self):
        response = self.add(make_book(), next="https://evil.example/")
        self.assertEqual(response.url, "/shporta/")

    def test_add_requires_post(self):
        book = make_book()
        self.assertEqual(self.client.get(f"/shporta/shto/{book.pk}/").status_code, 405)
