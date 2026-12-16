from django.test import TestCase

from .models import Author, Book, Category, Publisher


def make_book(title="Fëmijët e detit", stock=5, price=1200, author="Arta Leka", **extra):
    category, _ = Category.objects.get_or_create(name="Roman")
    book = Book.objects.create(category=category, title=title,
                               price=price, stock=stock, **extra)
    book.authors.add(Author.objects.get_or_create(name=author)[0])
    return book


class CatalogTest(TestCase):
    def test_search_ignores_accents_and_case(self):
        make_book()
        for query in ["femijet", "FËMIJËT", "leka"]:
            with self.subTest(query=query):
                response = self.client.get("/librat/", {"q": query})
                self.assertContains(response, "Fëmijët e detit")

    def test_empty_search_repeats_the_word(self):
        response = self.client.get("/librat/", {"q": "xyzqw"})
        self.assertContains(response, "Nuk u gjet asnjë libër për “xyzqw”")

    def test_filters_and_sorting(self):
        make_book("Lirë", price=500)
        make_book("Shtrenjtë", price=3000)
        make_book("Mbaruar", stock=0)
        response = self.client.get("/librat/", {"stok": "1", "rendit": "price_asc"})
        titles = [b.title for b in response.context["page"]]
        self.assertEqual(titles, ["Lirë", "Shtrenjtë"])
        response = self.client.get("/librat/", {"min": "1000", "max": "2000"})
        self.assertEqual([b.title for b in response.context["page"]], ["Mbaruar"])

    def test_bad_filter_values_do_not_crash(self):
        make_book()
        bad = {"min": "abc", "page": "999", "rendit": "zzz", "kategoria": "nope"}
        self.assertEqual(self.client.get("/librat/", bad).status_code, 200)

    def test_twelve_books_per_page(self):
        for n in range(13):
            make_book(f"Libri {n}")
        self.assertEqual(len(self.client.get("/librat/").context["page"]), 12)

    def test_hidden_book_is_404(self):
        book = make_book(is_active=False)
        self.assertEqual(self.client.get(book.get_absolute_url()).status_code, 404)

    def test_same_title_gets_a_different_address(self):
        self.assertNotEqual(make_book().slug, make_book().slug)


class NewFieldsTest(TestCase):
    def test_search_finds_second_author_and_renamed_author(self):
        book = make_book()
        second = Author.objects.create(name="Ëndri Bërxholi")
        book.authors.add(second)
        self.assertContains(self.client.get("/librat/", {"q": "endri"}), "Fëmijët e detit")
        second.name = "Zana Hoxha"
        second.save()
        self.assertContains(self.client.get("/librat/", {"q": "zana"}), "Fëmijët e detit")

    def test_isbn_year_and_language_filters(self):
        make_book("Shqip", isbn="978-9928-1-0001-1", year=2020)
        make_book("English", language="en", year=1997)
        page = lambda **q: [b.title for b in self.client.get("/librat/", q).context["page"]]
        self.assertEqual(page(isbn="9789928100011"), ["Shqip"])
        self.assertEqual(page(viti_deri="2000"), ["English"])
        self.assertEqual(page(gjuha="en"), ["English"])

    def test_detail_shows_publisher_and_language(self):
        publisher = Publisher.objects.create(name="Botimet Toena")
        book = make_book(publisher=publisher, year=2021)
        response = self.client.get(book.get_absolute_url())
        for text in ["Botimet Toena", "2021", "Shqip", "Arta Leka"]:
            self.assertContains(response, text)

    def test_featured_books_on_home(self):
        make_book("I zgjedhuri", is_featured=True)
        self.assertContains(self.client.get("/"), "Të përzgjedhurat")


class CoverCheckTest(TestCase):
    def check(self, name, size):
        from django.core.exceptions import ValidationError
        from django.core.files.uploadedfile import SimpleUploadedFile
        field = Book._meta.get_field("cover")
        upload = SimpleUploadedFile(name, b"x" * size)
        try:
            for validator in field.validators:
                validator(upload)
            return None
        except ValidationError as e:
            return e.messages[0]

    def test_allowed_and_refused_covers(self):
        self.assertIsNone(self.check("cover.jpg", 1000))
        self.assertIsNone(self.check("cover.webp", 1000))
        self.assertIn("JPG, PNG ose WebP", self.check("cover.gif", 1000))
        self.assertIn("2 MB", self.check("cover.png", 3 * 1024 * 1024))


class SeedAndStockTest(TestCase):
    INFO = {"title": "Libri i ri", "authors": ["Ana Kola"], "publisher": "Toena",
            "publishedDate": "2020", "language": "sq", "description": "Përshkrim."}

    def csv(self, *rows):
        import tempfile
        from pathlib import Path
        path = Path(tempfile.mkdtemp()) / "books.csv"
        path.write_text("isbn,category,price,stock,featured,note\n"
                        + "\n".join(rows) + "\n", encoding="utf-8")
        return path

    def run_seed(self, path, *args):
        from io import StringIO
        from unittest import mock
        from django.core.management import call_command
        out = StringIO()
        with mock.patch("catalog.google_books.lookup", return_value=self.INFO) as lookup, \
                mock.patch("time.sleep"):
            call_command("seed", "--file", str(path), *args, stdout=out)
        return out.getvalue(), lookup

    def test_existing_book_is_updated_without_google(self):
        book = make_book(isbn="978-1-111-11111-1", stock=2, price=1000)
        out, lookup = self.run_seed(self.csv("9781111111111,Roman,1500,9,yes,"))
        book.refresh_from_db()
        self.assertEqual((book.stock, book.price, book.is_featured), (9, 1500, True))
        lookup.assert_not_called()
        self.assertIn("stock 2 -> 9", out)

    def test_new_book_comes_from_google_and_dry_run_changes_nothing(self):
        path = self.csv("9782222222222,Roman,1200,4,no,Libri i ri")
        out, lookup = self.run_seed(path, "--dry-run")
        self.assertFalse(Book.objects.exists())
        lookup.assert_not_called()
        self.run_seed(path)
        book = Book.objects.get()
        self.assertEqual((book.title, book.author_names, book.stock), ("Libri i ri", "Ana Kola", 4))

    def test_unchanged_row_is_left_alone(self):
        make_book(isbn="9781111111111", stock=3, price=1200)
        out, _ = self.run_seed(self.csv("9781111111111,Roman,1200,3,no,"))
        self.assertIn("updated 0, 1 unchanged", out)

    def test_bad_row_says_which_line(self):
        from django.core.management.base import CommandError
        with self.assertRaisesMessage(CommandError, "Line 3"):
            self.run_seed(self.csv("9781111111111,Roman,1200,3,no,", "9782,Roman,shtrenjtë,1,no,"))

    def stock(self, *args):
        from io import StringIO
        from django.core.management import call_command
        out = StringIO()
        call_command("stock", *args, stdout=out)
        return out.getvalue()

    def test_stock_command_sets_adds_and_never_goes_below_zero(self):
        book = make_book(isbn="978-1-111-11111-1", stock=3)
        self.assertIn("3 -> 8", self.stock("9781111111111", "+5"))
        self.assertIn("8 -> 2", self.stock("978-1-111-11111-1", "2"))
        self.stock("9781111111111", "-10")
        book.refresh_from_db()
        self.assertEqual(book.stock, 0)

    def test_stock_command_changes_nothing_if_one_isbn_is_wrong(self):
        from django.core.management.base import CommandError
        book = make_book(isbn="9781111111111", stock=3)
        with self.assertRaises(CommandError):
            self.stock("9781111111111", "+5", "9789999999999", "1")
        book.refresh_from_db()
        self.assertEqual(book.stock, 3)

    def test_the_shipped_csv_is_valid(self):
        from catalog.management.commands.seed import DEFAULT_FILE, read_rows
        rows = read_rows(DEFAULT_FILE)
        self.assertEqual(len(rows), 20)
