import tempfile
from io import BytesIO

from django.core.files.base import ContentFile
from django.test import TestCase, override_settings
from PIL import Image

from .tests import make_book


def photo(width, height):
    # Memory Test, no file will be destroyed. It is advised not to change the following
    # Unless you want to keep the alias.
    buf = BytesIO()
    Image.new("RGB", (width, height), "#9c2f2f").save(buf, "JPEG")
    return ContentFile(buf.getvalue(), name="big.jpg")


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class SpeedTest(TestCase):
    def test_big_cover_is_shrunk_on_save(self):
        book = make_book()
        book.cover.save("big.jpg", photo(3000, 4000))
        with Image.open(book.cover.path) as img:
            self.assertLessEqual(img.width, 600)
            self.assertLessEqual(img.height, 900)

    def test_small_cover_is_left_alone(self):
        book = make_book()
        book.cover.save("small.jpg", photo(300, 400))
        with Image.open(book.cover.path) as img:
            self.assertEqual(img.size, (300, 400))

    def test_covers_in_lists_load_lazily(self):
        book = make_book()
        book.cover.save("c.jpg", photo(300, 400))
        self.assertContains(self.client.get("/librat/"), 'loading="lazy"')
        self.assertContains(self.client.get(book.get_absolute_url()), 'fetchpriority="high"')

    def test_book_list_query_count_does_not_grow_with_books(self):
        for i in range(3):
            make_book(f"Libri {i}")
        with self.assertNumQueries(QUERIES):
            self.client.get("/librat/")
        for i in range(3, 12):
            make_book(f"Libri {i}")
        with self.assertNumQueries(QUERIES):
            self.client.get("/librat/")

QUERIES = 4