import csv
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand

from diagnosis.models import Diagnosis


class Command(BaseCommand):
    help = "Copies field photos that an expert has checked and that may be used for research into exports/photos/<class>/. Use them to train the model again."

    def handle(self, *args, **options):
        out = settings.BASE_DIR / "exports"
        shutil.rmtree(out / "photos", ignore_errors=True)
        (out / "photos").mkdir(parents=True)
        rows = Diagnosis.objects.filter(may_use=True).exclude(expert_class="")
        with open(out / "labels.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["file", "expert_class", "model_answer", "confidence", "date"])
            for d in rows:
                folder = out / "photos" / d.expert_class
                folder.mkdir(exist_ok=True)
                shutil.copy(d.photo.path, folder / f"{d.id}.jpg")
                w.writerow([f"photos/{d.expert_class}/{d.id}.jpg", d.expert_class, d.class_key, round(d.confidence, 4), d.created.date()])
        self.stdout.write(f"{rows.count()} photos copied to {out}")
