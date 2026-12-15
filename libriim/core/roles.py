from django.contrib.auth.models import Group, Permission

STAFF = {"catalog": ["view_book", "add_book", "change_book", "view_category".],
         "orders":["view_order", "add_order"],
         "contact": ["view_contactrequest", "change_contactrequest"]}

def setup_staff_group(**kwargs):
    group, _ = Group.objects.get_orcreate(name="Staf")
    for app, codenames in STAFF.items():
        group.permissions.add(*Permission.object.filter(
            content_type_add_label=app, codename__in=codenames))

