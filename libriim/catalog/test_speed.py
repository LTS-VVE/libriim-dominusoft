import tempfile
from io import BytesIO

from django.core.files.base import ContentFile
from django.test import TestCase, override_settings
from PIL import Image

from .tests import make_book


def photo(width, height):
    """A test image made in memory, so the tests don't need a real file."""
    buf = BytesIO()
    Image.new("RGB", (width, height), "#9c2f2f").save(buf, "JPEG")
    return ContentFile(buf.getvalue(), name="big.jpg")


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())  # don't fill the real media/ folder
class SpeedTest(TestCase):
    # Lesson 3: big uploads are shrunk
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

    # Lesson 2: covers below the first screen wait, the big one doesn't
    def test_covers_in_lists_load_lazily(self):
        book = make_book()
        book.cover.save("c.jpg", photo(300, 400))
        self.assertContains(self.client.get("/librat/"), 'loading="lazy"')
        self.assertContains(self.client.get(book.get_absolute_url()), 'fetchpriority="high"')

    # Lesson 4: no extra query per book (the N+1 problem)
    def test_book_list_query_count_does_not_grow_with_books(self):
        for i in range(3):
            make_book(f"Libri {i}")
        with self.assertNumQueries(QUERIES):
            self.client.get("/librat/")
        for i in range(3, 12):
            make_book(f"Libri {i}")
        with self.assertNumQueries(QUERIES):  # 12 books now, same number of queries
            self.client.get("/librat/")


# Measured on this project: 4 with prefetch_related("authors").
# Without it: 6 with 3 books and 15 with 12, one extra query per book.
QUERIES = 4