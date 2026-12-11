from django.core import mail
from django.test import TestCase

from .models import ContactRequest

DATA = {"name": "Ana", "email": "ana@example.com", "subject": "Pyetje",
        "message": "A keni libra për fëmijë?"}


class ContactTest(TestCase):
    def test_message_saved_and_success_shown(self):
        response = self.client.post("/kontakt/", DATA, follow=True)
        self.assertContains(response, "Mesazhi u dërgua.")
        self.assertEqual(ContactRequest.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_short_message_rejected(self):
        response = self.client.post("/kontakt/", {**DATA, "message": "hi"})
        self.assertContains(response, "të paktën 10 karaktere")

    def test_bot_is_ignored(self):
        self.client.post("/kontakt/", {**DATA, "website": "spam"})
        self.assertFalse(ContactRequest.objects.exists())
