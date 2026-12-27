from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import ContactMessage, Diagnosis


@admin.register(Diagnosis)
class DiagnosisAdmin(admin.ModelAdmin):
    """An expert can look at the photos and set the right class. The command export_photos uses it."""
    list_display = ["small_photo", "class_key", "percent", "sure", "feedback", "feedback_class", "may_use", "expert_class", "created"]
    list_display_links = ["small_photo", "class_key"]
    list_editable = ["expert_class"]
    list_filter = ["sure", "feedback", "may_use", "field_tested", ("expert_class", admin.EmptyFieldListFilter), "created", "class_key"]
    readonly_fields = ["large_photo", "id", "created", "user", "class_key", "confidence", "sure", "field_tested", "top", "crop_given", "free_class_key", "photo_notes", "model_name", "time_ms", "feedback", "feedback_class", "feedback_note", "may_use", "shared"]
    fields = ["large_photo", "expert_class", *readonly_fields[1:]]
    list_per_page = 30
    date_hierarchy = "created"

    def has_add_permission(self, request):
        return False

    def _img(self, d, height):
        return format_html('<img src="{}" alt="" style="height:{}px;border-radius:4px">', reverse("photo", args=[d.pk]), height)

    @admin.display(description="photo")
    def small_photo(self, d):
        return self._img(d, 64)

    @admin.display(description="photo")
    def large_photo(self, d):
        return self._img(d, 420)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ["subject", "name", "email", "created", "answered"]
    list_editable = ["answered"]
    list_filter = ["answered"]
    readonly_fields = ["name", "email", "subject", "message", "created"]

    def has_add_permission(self, request):
        return False
