from django.apps import AppConfig


class DiagnosisConfig(AppConfig):
    name = "diagnosis"
    verbose_name = "Leaf checks"

    def ready(self):
        from . import signals  # noqa: F401
