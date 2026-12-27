from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from diagnosis.models import Diagnosis


class Command(BaseCommand):
    help = "Deletes checks of guests that are older than GUEST_PHOTO_DAYS and may not be used for research. Run it once a day."

    def handle(self, *args, **options):
        n = 0
        for d in Diagnosis.objects.filter(user=None, may_use=False, created__lt=timezone.now() - timedelta(days=settings.GUEST_PHOTO_DAYS)).iterator():
            d.delete()
            n += 1
        self.stdout.write(f"{n} old checks deleted")
