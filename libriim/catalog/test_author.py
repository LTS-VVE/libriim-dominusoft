import tempfile
from io import BytesIO

from django.core.files.base import ContentFile
from django.test import TestCase, override_settings
from PIL import Image

from .models import Author
from .tests import make_book


class AuthorPageTest(TestCase):
    def setUp(self):
        self.book = make_book()
        self.author = Author.objects.get(name="Arta Leka")
        self.url = f"/autoret/{self.author.pk}/"

    def test_author_page_lists_their_books(self):
        response = self.client.get(self.url)
        self.assertContains(response, "Arta Leka")
        self.assertContains(response, "Fëmijët e detit")

    def test_hidden_books_are_not_listed(self):
        make_book(title="Libri i fshehur", is_active=False)
        self.assertNotContains(self.client.get(self.url), "Libri i fshehur")

    def test_other_authors_books_are_not_listed(self):
        make_book(title="Libri tjeter", author="Ismail Kadare")
        self.assertNotContains(self.client.get(self.url), "Libri tjeter")

    def test_unknown_author_is_404(self):
        self.assertEqual(self.client.get("/autoret/9999/").status_code, 404)

    def test_book_page_links_to_author(self):
        response = self.client.get(self.book.get_absolute_url())
        self.assertContains(response, f'href="{self.url}"')

    def test_first_letter_is_shown_without_photo(self):
        self.assertContains(self.client.get(self.url), "<span>A</span>")

    def test_layout_has_bootstrap_and_one_header(self):
        html = self.client.get("/").content.decode()
        self.assertIn("bootstrap.min.css", html)
        self.assertEqual(html.count("<header>"), 1)
        self.assertEqual(html.count("</head>"), 1)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class AuthorPhotoTest(TestCase):
    def test_photo_is_shown_when_uploaded(self):
        make_book()
        author = Author.objects.get(name="Arta Leka")
        buf = BytesIO()
        Image.new("RGB", (200, 200), "#333").save(buf, "JPEG")
        author.photo = ContentFile(buf.getvalue(), name="arta.jpg")
        author.save()
        response = self.client.get(author.get_absolute_url())
        self.assertContains(response, 'class="author-photo"')
        self.assertContains(response, author.photo.url)