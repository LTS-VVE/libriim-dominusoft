from django.db import models


class ContactRequest(models.Model):
    name = models.CharField("emri", max_length=80)
    email = models.EmailField("email")
    subject = models.CharField("subjekti", max_length=150)
    message = models.TextField("mesazhi")
    created_at = models.DateTimeField("dërguar më", auto_now_add=True)
    handled = models.BooleanField("u përgjigj", default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "kërkesë kontakti"
        verbose_name_plural = "kërkesat e kontaktit"

    def __str__(self):
        return f"{self.subject} ({self.email})"
