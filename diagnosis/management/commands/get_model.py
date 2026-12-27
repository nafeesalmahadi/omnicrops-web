import shutil
import urllib.error
import urllib.request

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Downloads the model files into the folder 'model'. The address is in model/MODEL_URL.txt."

    def add_arguments(self, parser):
        parser.add_argument("--again", action="store_true", help="download also if the files are already there")

    def handle(self, *args, again=False, **options):
        folder, note = settings.MODEL_DIR, settings.BASE_DIR / "model" / "MODEL_URL.txt"
        lines = note.read_text(encoding="utf-8").splitlines() if note.exists() else []
        base = next((s.strip() for s in lines if s.strip() and not s.startswith("#")), "")
        names = [settings.MODEL_FILE, "model_info.json"]
        missing = [n for n in names if again or not (folder / n).exists()]
        if not missing:
            return self.stdout.write("The model files are already there.")
        if not base.startswith("https://"):
            raise CommandError("Write the address of the GitHub release into model/MODEL_URL.txt first.")
        folder.mkdir(parents=True, exist_ok=True)
        for name in [*missing, *([settings.MODEL_FILE + ".data"] if settings.MODEL_FILE in missing else [])]:
            self.stdout.write(f"Downloading {name} ...")
            part = folder / (name + ".part")
            try:
                with urllib.request.urlopen(f"{base.rstrip('/')}/{name}", timeout=60) as source, open(part, "wb") as target:
                    shutil.copyfileobj(source, target, 1 << 20)
                    size = source.headers.get("Content-Length")
                if size and part.stat().st_size != int(size):
                    raise CommandError(f"The download of {name} stopped too early. Try again.")
                part.replace(folder / name)
            except (urllib.error.URLError, TimeoutError) as error:
                part.unlink(missing_ok=True)
                if name.endswith(".data") and getattr(error, "code", 0) == 404:
                    self.stdout.write("  not needed for this model")
                    continue
                raise CommandError(f"{name} could not be downloaded: {error}")
        self.stdout.write(self.style.SUCCESS("The model is ready."))
