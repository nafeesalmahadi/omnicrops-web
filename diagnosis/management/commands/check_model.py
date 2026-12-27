from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from diagnosis import knowledge
from diagnosis.services.engine import ModelNotReady, engine, read_photo


class Command(BaseCommand):
    help = "Checks that the model files are there and work. Give a photo to test it: check_model leaf.jpg"

    def add_arguments(self, parser):
        parser.add_argument("photo", nargs="?")

    def handle(self, *args, photo=None, **options):
        try:
            engine.load()
        except ModelNotReady as error:
            raise CommandError(f"The model is not ready. {error}")
        i = engine.info
        self.stdout.write(self.style.SUCCESS(f"{i.get('model')} is ready ({settings.MODEL_FILE}, {len(i['classes'])} classes)"))
        self.stdout.write(f"lab test {i.get('lab_test_accuracy')}% | field photos, 3-fold test {i.get('field_accuracy_3fold')}% | safe answers from {engine.limit:.0%} confidence")
        path = photo or settings.BASE_DIR / "static/img/samples/potato-late-blight.jpg"
        r = engine.predict(read_photo(open(path, "rb").read()))
        self.stdout.write(f"test photo: {path}")
        for key, p in r["top"]:
            self.stdout.write(f"  {p:6.1%}  {knowledge.get(key)['name']}")
        self.stdout.write(f"  {r['time_ms']:.0f} ms, sure: {'yes' if r['sure'] else 'no'}")
