from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    """Delivery details a customer saves once, so checkout fills itself in."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name="profile")
    phone = models.CharField("telefon", max_length=20, blank=True)
    city = models.CharField("qyteti", max_length=60, blank=True)
    address = models.CharField("adresa", max_length=200, blank=True)

    class Meta:
        verbose_name = "profil"
        verbose_name_plural = "profilet"

    def __str__(self):
        return f"Profili i {self.user}"


class WishlistItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="wishlist")
    book = models.ForeignKey("catalog.Book", on_delete=models.CASCADE,
                             related_name="wished_by")
    added_at = models.DateTimeField("shtuar më", auto_now_add=True)

    class Meta:
        ordering = ["-added_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "book"], name="one_wish_per_book"),
        ]
        verbose_name = "dëshirë"
        verbose_name_plural = "lista e dëshirave"

    def __str__(self):
        return f"{self.user} - {self.book}"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    """Every user gets a profile, also those made with createsuperuser."""
    if created:
        Profile.objects.get_or_create(user=instance)
