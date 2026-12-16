from django.conf import settings
from django.db import migrations


def create_profiles(apps, schema_editor):
    """Users made before accounts existed (e.g. the superuser) get a profile too."""
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    Profile = apps.get_model("accounts", "Profile")
    for user in User.objects.filter(profile__isnull=True):
        Profile.objects.create(user=user)


def fill_order_dates(apps, schema_editor):
    """Old orders have no step dates. Use the order date, so the timeline shows them as reached."""
    Order = apps.get_model("orders", "Order")
    reached = {"confirmed": ["confirmed_at"],
               "shipped": ["confirmed_at", "shipped_at"],
               "delivered": ["confirmed_at", "shipped_at", "delivered_at"]}
    for order in Order.objects.all():
        fields = reached.get(order.status, [])
        if order.status == "cancelled":
            fields = ["cancelled_at"]
        for field in fields:
            setattr(order, field, order.created_at)
        if fields:
            order.save(update_fields=fields)


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0001_initial"),
        ("orders", "0003_tracking_dates_and_user"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(create_profiles, migrations.RunPython.noop),
        migrations.RunPython(fill_order_dates, migrations.RunPython.noop),
    ]
