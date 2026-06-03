from django.apps import AppConfig


class SignalsDemoConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "signals_demo"

    def ready(self):
        # Importing signals.py here causes the @receiver decorators to run,
        # which connects all three handlers to their respective signals.
        import signals_demo.signals  # noqa: F401
