from django.contrib.auth.models import Group, User
from django.test import TestCase

from catalog.tests import make_book
from orders.models import Order

from .models import Profile

SIGNUP = {"first_name": "Ana", "last_name": "Kola", "email": "Ana@Example.com",
          "password1": "lexoj-libra-77", "password2": "lexoj-libra-77"}


class AccountTest(TestCase):
    def signup(self, **changes):
        return self.client.post("/llogaria/regjistrohu/", {**SIGNUP, **changes})

    def test_signup_logs_in_with_email_as_username(self):
        response = self.signup()
        self.assertRedirects(response, "/llogaria/")
        user = User.objects.get()
        self.assertEqual((user.username, user.email), ("ana@example.com", "ana@example.com"))
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_email_can_only_be_used_once(self):
        self.signup()
        self.client.logout()
        self.assertContains(self.signup(email="ana@EXAMPLE.com"), "Ka tashmë një llogari")
        self.assertEqual(User.objects.count(), 1)

    def test_login_ignores_email_capitals(self):
        self.signup()
        self.client.logout()
        response = self.client.post("/llogaria/hyr/", {
            "username": "ANA@example.com", "password": SIGNUP["password1"]})
        self.assertRedirects(response, "/llogaria/")

    def test_profile_needs_login(self):
        self.assertRedirects(self.client.get("/llogaria/"), "/llogaria/hyr/?next=/llogaria/")

    def test_profile_saves_details_and_checks_phone(self):
        self.signup()
        bad = self.client.post("/llogaria/", {
            "u-first_name": "Ana", "u-last_name": "Kola", "u-email": "ana@example.com",
            "p-phone": "123", "p-city": "", "p-address": ""})
        self.assertContains(bad, "telefoni të vlefshëm")
        self.client.post("/llogaria/", {
            "u-first_name": "Ana", "u-last_name": "Kola", "u-email": "ana@example.com",
            "p-phone": "069 123 4567", "p-city": "Durrës", "p-address": "Rruga 2"})
        profile = User.objects.get().profile
        self.assertEqual((profile.phone, profile.city), ("0691234567", "Durrës"))

    def test_checkout_is_filled_in_and_order_saved_on_the_account(self):
        self.signup()
        book = make_book(stock=5)
        self.client.post(f"/shporta/shto/{book.pk}/", {"quantity": 1})
        page = self.client.get("/porosia/")
        self.assertContains(page, 'value="ana@example.com"')
        self.client.post("/porosia/", {
            "first_name": "Ana", "last_name": "Kola", "email": "ana@example.com",
            "phone": "0691234567", "city": "Tiranë", "address": "Rruga 1"})
        order = Order.objects.get()
        user = User.objects.get()
        self.assertEqual(order.user, user)
        self.assertEqual(user.profile.city, "Tiranë")  # remembered for next time
        self.assertContains(self.client.get("/llogaria/"), order.code)
        self.assertContains(self.client.get(f"/llogaria/porosite/{order.code}/"), "Porosia u pranua")

    def test_nobody_sees_another_customers_order(self):
        self.signup()
        book = make_book(stock=5)
        self.client.post(f"/shporta/shto/{book.pk}/", {"quantity": 1})
        self.client.post("/porosia/", {
            "first_name": "Ana", "last_name": "Kola", "email": "ana@example.com",
            "phone": "0691234567", "city": "Tiranë", "address": "Rruga 1"})
        code = Order.objects.get().code
        other = User.objects.create_user("beni@example.com", "beni@example.com", "x-y-z-123")
        self.client.force_login(other)
        self.assertEqual(self.client.get(f"/llogaria/porosite/{code}/").status_code, 404)

    def test_staff_see_the_staff_panel_customers_do_not(self):
        make_book("Pak kopje", stock=1)
        self.signup()
        self.assertNotContains(self.client.get("/llogaria/"), "Paneli i stafit")
        staff = User.objects.create_user("punonjes", "p@libriim.al", "x-y-z-123", is_staff=True)
        staff.groups.add(Group.objects.get(name="Staf"))
        self.client.force_login(staff)
        page = self.client.get("/llogaria/")
        self.assertContains(page, "Paneli i stafit")
        self.assertContains(page, "Pak kopje")
        self.assertContains(page, "Staf")

    def test_logout_is_a_post(self):
        self.signup()
        self.assertRedirects(self.client.post("/llogaria/dil/"), "/")
        self.assertRedirects(self.client.get("/llogaria/"), "/llogaria/hyr/?next=/llogaria/")
