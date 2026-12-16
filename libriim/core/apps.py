from django.apps import AppConfig
from django.db.models.signals import post_migrate


class CoreConfig(AppConfig):
    name = "core"

    def ready(self):
        from .roles import setup_staff_group
        post_migrate.connect(setup_staff_group, dispatch_uid="core_staff_group")
