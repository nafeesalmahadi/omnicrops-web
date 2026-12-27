import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse

from . import knowledge


def photo_path(instance, filename):
    return f"leaves/{instance.id}.jpg"


def parts_path(instance, filename):
    return f"parts/{instance.id}.jpg"


CLASS_CHOICES = [(k, k.replace("___", ": ").replace("_", " ")) for k in knowledge.KEYS]


class Diagnosis(models.Model):
    """One photo and the answer of the model."""
    FEEDBACK = [("", "No answer"), ("yes", "User says right"), ("no", "User says wrong"), ("unsure", "User does not know")]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    batch = models.UUIDField(null=True, blank=True, db_index=True, editable=False)
    created = models.DateTimeField(auto_now_add=True, db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE, related_name="checks")
    visitor = models.CharField(max_length=36, blank=True, db_index=True, editable=False)
    shared = models.BooleanField(default=False, help_text="Anyone with the link can open the result.")

    photo = models.ImageField(upload_to=photo_path)
    parts_map = models.ImageField(upload_to=parts_path, blank=True)
    photo_notes = models.JSONField(default=list, blank=True, help_text="Problems of the photo: blurry, dark, ...")

    class_key = models.CharField("model answer", max_length=80, choices=CLASS_CHOICES, db_index=True)
    confidence = models.FloatField()
    sure = models.BooleanField("model is sure", default=False)
    field_tested = models.BooleanField(default=False)
    top = models.JSONField(default=list)
    crop_given = models.CharField(max_length=30, blank=True)
    free_class_key = models.CharField(max_length=80, blank=True, help_text="Answer without the crop given by the user, if it is different.")
    model_name = models.CharField(max_length=60, blank=True)
    time_ms = models.FloatField(default=0)

    feedback = models.CharField(max_length=6, choices=FEEDBACK, blank=True, default="", db_index=True)
    feedback_class = models.CharField("class named by the user", max_length=80, choices=CLASS_CHOICES, blank=True)
    feedback_note = models.TextField(max_length=500, blank=True)
    may_use = models.BooleanField("photo may be used for research", default=False, db_index=True)
    expert_class = models.CharField("class checked by an expert", max_length=80, choices=CLASS_CHOICES, blank=True, db_index=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "leaf check"
        verbose_name_plural = "leaf checks"

    def __str__(self):
        return f"{self.get_class_key_display()} ({self.confidence:.0%})"

    def get_absolute_url(self):
        return reverse("result", args=[self.id])

    @property
    def info(self):
        return knowledge.get(self.class_key)

    @property
    def percent(self):
        return round(100 * self.confidence, 1)

    @property
    def state(self):
        """The three kinds of messages of the paper."""
        if not self.sure:
            return "unsure"
        return "sure" if self.field_tested else "untested"


class ContactMessage(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    name = models.CharField(max_length=80)
    email = models.EmailField()
    subject = models.CharField(max_length=120)
    message = models.TextField(max_length=3000)
    answered = models.BooleanField(default=False)

    class Meta:
        ordering = ["answered", "-created"]

    def __str__(self):
        return f"{self.subject} ({self.name})"
