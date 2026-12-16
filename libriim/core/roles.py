"""The "Staf" group: runs the shop day to day, but cannot manage users."""
from django.contrib.auth.models import Group, Permission

STAFF_GROUP = "Staf"

# app -> model -> allowed actions. No "delete" anywhere: books are hidden
# with is_active, and orders and messages stay in the history.
STAFF_PERMISSIONS = {
    "catalog": {
        "book": ["view", "add", "change"],
        "author": ["view", "add", "change"],
        "publisher": ["view", "add", "change"],
        "category": ["view", "add", "change"],
    },
    "orders": {
        "order": ["view", "change"],
        "orderitem": ["view"],
    },
    "contact": {
        "contactrequest": ["view", "change"],
    },
}


def setup_staff_group(**kwargs):
    """Runs after every migrate. Safe to run many times."""
    group, _ = Group.objects.get_or_create(name=STAFF_GROUP)
    for app, models in STAFF_PERMISSIONS.items():
        for model, actions in models.items():
            perms = Permission.objects.filter(
                content_type__app_label=app,
                codename__in=[f"{action}_{model}" for action in actions],
            )
            group.permissions.add(*perms)
