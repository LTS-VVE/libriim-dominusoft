"""All stock changes caused by orders happen here, and nowhere else."""
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from catalog.models import Book
from core.templatetags.shop_tags import lek

from .models import Order, OrderItem


class OutOfStock(Exception):
    def __init__(self, errors):
        self.errors = errors
        super().__init__(" ".join(errors))


def stock_errors(lines):
    errors = []
    for line in lines:
        if not line.available:
            errors.append(f"“{line.book.title}” nuk është më i disponueshëm. "
                          "Hiqeni nga shporta.")
        elif line.quantity > line.book.stock:
            errors.append(f"Për “{line.book.title}” ka vetëm {line.book.stock} "
                          "kopje. Ndryshoni sasinë në shportë.")
    return errors


@transaction.atomic
def place_order(order, lines):
    """Save the order and take the books from stock. All or nothing."""
    order.save()
    total = 0
    for line in lines:
        # One atomic UPDATE: succeeds only if enough copies are still there,
        # so two customers can never buy the same last copy.
        updated = Book.objects.filter(
            pk=line.book.pk, is_active=True, stock__gte=line.quantity
        ).update(stock=F("stock") - line.quantity)
        if not updated:
            line.book.refresh_from_db()
            # raising inside atomic() undoes everything above
            raise OutOfStock(stock_errors([line]))

        book = Book.objects.get(pk=line.book.pk)  # current price
        OrderItem.objects.create(
            order=order, book=book, title=book.title,
            price=book.price, quantity=line.quantity,
        )
        total += book.price * line.quantity

    order.total = total
    order.code = f"LI-{timezone.localdate().year}-{order.pk:04d}"
    order.save(update_fields=["total", "code"])
    transaction.on_commit(lambda: send_confirmation(order))
    return order


def move_orders(queryset, allowed, new_status):
    """Move orders to the next status and record when. Returns how many moved."""
    return queryset.filter(status__in=allowed).update(
        status=new_status, **{Order.DATE_FIELD[new_status]: timezone.now()}
    )


@transaction.atomic
def cancel_order(order, reason=""):
    """Cancel and return books to stock. Returns False if not allowed."""
    updated = Order.objects.filter(
        pk=order.pk, status__in=Order.CANCELLABLE
    ).update(status=Order.Status.CANCELLED, cancel_reason=reason,
             cancelled_at=timezone.now())
    if not updated:
        return False  # already shipped or already cancelled: do not restock twice
    for item in order.items.all():
        Book.objects.filter(pk=item.book_id).update(stock=F("stock") + item.quantity)
    return True


def send_confirmation(order):
    items = "\n".join(f"{i.title} x{i.quantity}: {lek(i.total)}"
                      for i in order.items.all())
    send_mail(
        subject=f"LibriIm: porosia {order.code}",
        message=(f"Faleminderit {order.first_name}!\n\n{items}\n\n"
                 f"Për t'u paguar në dorëzim: {lek(order.total)}\n"
                 f"Ndiqni porosinë me kodin {order.code} dhe këtë email te "
                 f"{settings.SITE_URL}/porosia/gjurmo/"),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[order.email],
        fail_silently=True,  # a mail problem must not break checkout
    )
