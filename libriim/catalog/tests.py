from django.test import TestCase

from .models import Book, Category


def make_book(title="Fëmijët e detit", stock=5, price=1200, **extra):
    category, _ = Category.objects.get_or_create(name="Roman")
    return Book.objects.create(category=category, title=title, author="Arta Leka",
                               price=price, stock=stock, **extra)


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
