"""Run with: python manage.py test   (the real model file is not needed)"""
import shutil
import tempfile
from unittest.mock import patch

import cv2
import numpy as np
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from . import knowledge
from .models import ContactMessage, Diagnosis
from .services.engine import Engine, engine

MEDIA = tempfile.mkdtemp()
KEYS = knowledge.KEYS
INFO = {"model": "OmniNet-LG", "classes": KEYS, "min_confidence": .77, "field_tested_classes": [k for k in KEYS if k not in knowledge.NOT_FIELD_TESTED]}


def answer(**p):
    """Fake model: gives these probabilities."""
    v = np.full(38, 1e-6)
    for k, x in p.items():
        v[KEYS.index(k)] = x
    return lambda image: v / v.sum()


def leaf(name="leaf.jpg", size=(400, 300)):
    picture = np.full((size[1], size[0], 3), (40, 140, 60), np.uint8)
    cv2.circle(picture, (150, 150), 40, (20, 60, 120), -1)
    return SimpleUploadedFile(name, cv2.imencode(".jpg", picture)[1].tobytes(), "image/jpeg")


@override_settings(MEDIA_ROOT=MEDIA, CHECKS_PER_10_MINUTES=1000,
                   STORAGES={"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"}, "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
class SiteTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        for p in (patch.object(engine, "session", object()), patch.object(engine, "info", INFO), patch.object(engine, "run", answer(Potato___Late_blight=.93, Tomato___Late_blight=.05))):
            p.start()
            self.addCleanup(p.stop)

    def check(self, client=None, **data):
        r = (client or self.client).post(reverse("check"), {"photos": leaf(), **data})
        return r, Diagnosis.objects.first()

    def test_all_pages_open_in_both_languages(self):
        for lang in ("en", "bn"):
            for name in ("home", "check", "history", "library", "research", "developers", "contact", "privacy", "login", "signup", "manifest", "api_classes", "api_health"):
                self.assertEqual(self.client.get(reverse(name), headers={"accept-language": lang}).status_code, 200, name)
            for slug in knowledge.BY_SLUG:
                self.assertEqual(self.client.get(reverse("library_item", args=[slug]), headers={"accept-language": lang}).status_code, 200, slug)

    def test_sure_answer_shows_advice(self):
        r, d = self.check()
        self.assertRedirects(r, d.get_absolute_url())
        self.assertEqual((d.class_key, d.sure, d.field_tested, d.state), ("Potato___Late_blight", True, True, "sure"))
        self.assertContains(self.client.get(d.get_absolute_url()), "Pull out the sick plants")

    def test_unsure_answer_shows_no_treatment(self):
        with patch.object(engine, "run", answer(Potato___Late_blight=.5, Tomato___Late_blight=.4)):
            _, d = self.check()
        page = self.client.get(d.get_absolute_url())
        self.assertEqual(d.state, "unsure")
        self.assertContains(page, "No safe answer for this photo")
        self.assertNotContains(page, "Pull out the sick plants")

    def test_class_without_field_test_gets_a_warning(self):
        with patch.object(engine, "run", answer(Tomato___Target_Spot=.95)):
            _, d = self.check()
        self.assertEqual(d.state, "untested")
        self.assertContains(self.client.get(d.get_absolute_url()), "never on field photos")

    def test_given_crop_limits_the_answers(self):
        _, d = self.check(crop="tomato")
        self.assertEqual(d.class_key, "Tomato___Late_blight")
        self.assertEqual(d.free_class_key, "Potato___Late_blight")
        self.assertFalse(d.sure)          # the model itself believes in another crop
        self.assertContains(self.client.get(d.get_absolute_url()), "does not fit the crop")

    def test_results_are_private_until_shared(self):
        _, d = self.check()
        other = self.client_class()
        for url in (d.get_absolute_url(), reverse("photo", args=[d.id])):
            self.assertEqual(other.get(url).status_code, 404)
        self.assertEqual(other.post(reverse("share", args=[d.id]), {"shared": "1"}).status_code, 404)
        self.assertEqual(other.post(reverse("delete", args=[d.id])).status_code, 404)
        self.client.post(reverse("share", args=[d.id]), {"shared": "1"})
        self.assertEqual(other.get(d.get_absolute_url()).status_code, 200)

    def test_wrong_files_are_refused(self):
        for f in (SimpleUploadedFile("a.jpg", b"not a photo"), SimpleUploadedFile("a.jpg", b"\xff\xd8\xffbroken"), SimpleUploadedFile("a.svg", b"<svg onload='x'/>")):
            self.client.post(reverse("check"), {"photos": f})
        with override_settings(MAX_PHOTO_MB=0):
            self.client.post(reverse("check"), {"photos": leaf()})
        self.assertEqual(Diagnosis.objects.count(), 0)

    def test_several_photos(self):
        r = self.client.post(reverse("check"), {"photos": [leaf("a.jpg"), leaf("b.jpg"), leaf("c.jpg")]})
        self.assertContains(self.client.get(r.url), "3 of 3 photos")

    def test_checks_move_into_the_new_account(self):
        _, d = self.check()
        self.client.post(reverse("signup"), {"username": "rahim", "password1": "Sobuj-pata-77", "password2": "Sobuj-pata-77"})
        d.refresh_from_db()
        self.assertEqual(d.user.username, "rahim")
        self.assertContains(self.client.get(reverse("history")), "Late blight of potato")

    def test_history_table_and_delete(self):
        _, d = self.check()
        photo = d.photo.path
        self.assertIn("Late blight of potato", self.client.get(reverse("history_csv")).content.decode())
        self.client.post(reverse("history_clear"))
        self.assertFalse(Diagnosis.objects.exists())
        with self.assertRaises(FileNotFoundError):
            open(photo)

    def test_feedback(self):
        _, d = self.check()
        self.client.post(reverse("feedback", args=[d.id]), {"feedback": "no", "feedback_class": "Tomato___Late_blight", "may_use": "on"})
        d.refresh_from_db()
        self.assertEqual((d.feedback, d.feedback_class, d.may_use), ("no", "Tomato___Late_blight", True))

    def test_limit_of_checks(self):
        from django.core.cache import cache
        cache.clear()
        with override_settings(CHECKS_PER_10_MINUTES=2):
            codes = [self.client.post(reverse("api_predict"), {"photo": leaf()}).status_code for _ in range(3)]
        cache.clear()
        self.assertEqual(codes, [200, 200, 429])

    def test_api(self):
        r = self.client.post(reverse("api_predict"), {"photo": leaf()}).json()
        self.assertEqual((r["answer"]["class"], r["sure"], len(r["top"])), ("Potato___Late_blight", True, 3))
        self.assertEqual(Diagnosis.objects.count(), 0)
        self.assertEqual(self.client.post(reverse("api_predict")).status_code, 400)

    def test_contact(self):
        data = {"name": "Karim", "email": "k@example.com", "subject": "Photos", "message": "I have field photos."}
        self.client.post(reverse("contact"), {**data, "website": "spam"})
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.client.post(reverse("contact"), data)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_numbers_are_only_for_staff(self):
        self.check()
        self.assertEqual(self.client.get(reverse("insights")).status_code, 302)
        self.client.force_login(User.objects.create_superuser("boss", "b@example.com", "x"))
        self.assertContains(self.client.get(reverse("insights")), "Late blight of potato")
        self.assertEqual(self.client.get(reverse("admin:diagnosis_diagnosis_changelist")).status_code, 200)


class MissingModelTests(TestCase):
    @override_settings(MODEL_DIR=__import__("pathlib").Path(MEDIA) / "nothing",
                       STORAGES={"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"}, "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
    def test_site_says_that_the_model_is_missing(self):
        with patch("diagnosis.context.engine", Engine()), patch("diagnosis.views.engine", Engine()):
            self.assertContains(self.client.get(reverse("check")), "model file is not installed")
            self.client.post(reverse("check"), {"photos": leaf()})
            self.assertEqual(Diagnosis.objects.count(), 0)
