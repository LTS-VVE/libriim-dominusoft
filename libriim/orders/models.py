from django.conf import settings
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
    # The steps a customer sees on the tracking page, in order
    STEPS = [
        (Status.PENDING, "created_at", "Porosia u pranua"),
        (Status.CONFIRMED, "confirmed_at", "Porosia u konfirmua"),
        (Status.SHIPPED, "shipped_at", "U nis me korrier"),
        (Status.DELIVERED, "delivered_at", "U dorëzua dhe u pagua"),
    ]
    # The date field that each status fills in
    DATE_FIELD = {status: field for status, field, _ in STEPS[1:]}
    DATE_FIELD[Status.CANCELLED] = "cancelled_at"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="orders", verbose_name="llogaria",
    )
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
    confirmed_at = models.DateTimeField("konfirmuar më", null=True, blank=True)
    shipped_at = models.DateTimeField("dërguar më", null=True, blank=True)
    delivered_at = models.DateTimeField("dorëzuar më", null=True, blank=True)
    cancelled_at = models.DateTimeField("anuluar më", null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "porosi"
        verbose_name_plural = "porositë"

    def __str__(self):
        return self.code or f"#{self.pk}"

    @property
    def book_count(self):
        """Copies in the order: 2 x one book counts as 2."""
        return sum(item.quantity for item in self.items.all())

    @property
    def is_cancellable(self):
        return self.status in self.CANCELLABLE

    def timeline(self):
        """The tracking steps, each with its label, date and whether it is reached."""
        statuses = [status for status, _, _ in self.STEPS]
        if self.status == self.Status.CANCELLED:
            # how far it got before it was cancelled
            reached = max((i for i, (_, field, _) in enumerate(self.STEPS)
                           if getattr(self, field)), default=0)
        else:
            reached = statuses.index(self.status)

        steps = [{"label": label, "when": getattr(self, field),
                  "done": i <= reached, "current": i == reached}
                 for i, (_, field, label) in enumerate(self.STEPS)]
        if self.status == self.Status.CANCELLED:
            steps = steps[:reached + 1]
            steps[-1]["current"] = False
            steps.append({"label": "Porosia u anulua", "when": self.cancelled_at,
                          "done": True, "current": True, "cancelled": True})
        return steps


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
