from django.test import TestCase
from django.urls import reverse

from catalog.models import Book
from catalog.tests import make_book


class PagesTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        make_book()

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

class ExtrasTest(TestCase):
    def test_faq_on_contact_page(self):
        response = self.client.get("/kontakt/")
        self.assertContains(response, "Pyetje të shpeshta")
        self.assertContains(response, "Si ta anuloj porosinë?")

    def test_forms_carry_browser_checks(self):
        self.assertContains(self.client.get("/kontakt/"), 'minlength="10"')
        self.assertContains(self.client.get("/kontakt/"), "data-validate")
        self.assertContains(self.client.get("/kontakt/"), "form-validation.js")
        self.assertContains(self.client.get("/porosia/anulo/"), "data-validate")

    def test_staff_group_has_shop_rights_only(self):
        from django.contrib.auth.models import Group
        perms = set(Group.objects.get(name="Staf").permissions
                    .values_list("codename", flat=True))
        self.assertIn("add_book", perms)
        self.assertIn("change_order", perms)
        self.assertIn("change_contactrequest", perms)
        self.assertNotIn("delete_book", perms)
        self.assertNotIn("add_user", perms)
        self.assertNotIn("change_user", perms)
