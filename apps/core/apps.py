from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Configuration for the core app, providing shared abstract models."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
