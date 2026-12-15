from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = "core"

def ready(self):
    from django.db.models.signals import post_migrate
    from .roles import setup_staff_group
    post_migrate.connect(setup_staff_group, dispatch_uid="staff_group")