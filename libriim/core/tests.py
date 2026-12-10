from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from catalog.models import Book


class PagesTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", verbosity=0)

    def test_every_page_opens(self):
        book = Book.objects.first()
        urls = ["/", "/rreth-nesh/", "/librat/", book.get_absolute_url(),
                "/kategorite/", "/shporta/", "/porosia/anulo/", "/kontakt/"]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_new_section_hidden_without_books(self):
        Book.objects.all().update(is_active=False)
        self.assertNotContains(self.client.get(reverse("core:home")), "Të rejat")

    def test_custom_404(self):
        response = self.client.get("/nuk-ekziston/")
        self.assertContains(response, "Kjo faqe nuk ekziston.", status_code=404)
