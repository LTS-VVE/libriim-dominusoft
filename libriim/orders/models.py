from django.db import models

from catalog.models import Book


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Në pritje"
        CONFIRMED = "confirmed", "Konfirmuar"
        SHIPPED = "shipped", "Dërguar"
        DELIVERED = "delivered", "Dorëzuar"
        CANCELLED = "cancelled", "Anuluar"

    CANCELLABLE = [Status.PENDING, Status.CONFIRMED]

    code = models.CharField("kodi", max_length=20, unique=True, null=True)
    first_name = models.CharField("emri", max_length=60)
    last_name = models.CharField("mbiemri", max_length=60)
    email = models.EmailField("email")
    phone = models.CharField("telefon", max_length=20)
    city = models.CharField("qyteti", max_length=60)
    address = models.CharField("adresa", max_length=200)
    note = models.TextField("shënim për dorëzimin", blank=True)
    status = models.CharField(
        "statusi", max_length=10, choices=Status, default=Status.PENDING
    )
    total = models.DecimalField("totali", max_digits=12, decimal_places=2, default=0)
    cancel_reason = models.TextField("arsyeja e anulimit", blank=True)
    created_at = models.DateTimeField("krijuar më", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "porosi"
        verbose_name_plural = "porositë"

    def __str__(self):
        return self.code or f"#{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(Book, on_delete=models.PROTECT, verbose_name="libri")
    # Copies of title and price, so old orders never change when a book does
    title = models.CharField("titulli", max_length=200)
    price = models.DecimalField("çmimi", max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField("sasia")

    class Meta:
        verbose_name = "artikull"
        verbose_name_plural = "artikujt"

    def __str__(self):
        return f"{self.title} x{self.quantity}"

    @property
    def total(self):
        return self.price * self.quantity
