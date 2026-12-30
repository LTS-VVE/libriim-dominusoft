from django.contrib.auth import get_user_model
from django.test import TestCase

from catalog.tests import make_book

from .models import WishlistItem

User = get_user_model()


class WishlistTest(TestCase):
    def setUp(self):
        self.book = make_book()
        self.user = User.objects.create_user("ana", password="pass12345!")
        self.toggle = f"/llogaria/deshirat/{self.book.pk}/"

    def test_guest_is_sent_to_login_and_back_to_the_book(self):
        response = self.client.post(self.toggle, {"next": self.book.get_absolute_url()})
        self.assertRedirects(response, f"/llogaria/hyr/?next={self.book.get_absolute_url()}",
                             fetch_redirect_response=False)
        self.assertFalse(WishlistItem.objects.exists())

    def test_get_is_not_allowed(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.toggle).status_code, 405)

    def test_first_click_adds_second_click_removes(self):
        self.client.force_login(self.user)
        self.client.post(self.toggle)
        self.assertTrue(WishlistItem.objects.filter(user=self.user, book=self.book).exists())
        self.client.post(self.toggle)
        self.assertFalse(WishlistItem.objects.exists())

    def test_page_shows_only_my_books(self):
        other = User.objects.create_user("beni", password="pass12345!")
        theirs = make_book(title="Libri i Benit")
        WishlistItem.objects.create(user=self.user, book=self.book)
        WishlistItem.objects.create(user=other, book=theirs)
        self.client.force_login(self.user)
        response = self.client.get("/llogaria/deshirat/")
        self.assertContains(response, self.book.title)
        self.assertNotContains(response, "Libri i Benit")

    def test_hidden_books_cannot_be_added(self):
        hidden = make_book(title="I fshehur", is_active=False)
        self.client.force_login(self.user)
        response = self.client.post(f"/llogaria/deshirat/{hidden.pk}/")
        self.assertEqual(response.status_code, 404)

    def test_heart_is_filled_on_the_book_page(self):
        WishlistItem.objects.create(user=self.user, book=self.book)
        self.client.force_login(self.user)
        response = self.client.get(self.book.get_absolute_url())
        self.assertContains(response, 'aria-pressed="true"')

    def test_outside_next_url_is_ignored(self):
        self.client.force_login(self.user)
        response = self.client.post(self.toggle, {"next": "https://evil.example/"})
        self.assertRedirects(response, "/llogaria/deshirat/")

    def test_wishlist_page_needs_login(self):
        response = self.client.get("/llogaria/deshirat/")
        self.assertRedirects(response, "/llogaria/hyr/?next=/llogaria/deshirat/",
                             fetch_redirect_response=False)
