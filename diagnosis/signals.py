from django.contrib.auth.signals import user_logged_in
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import Diagnosis


@receiver(user_logged_in)
def keep_guest_checks(sender, request, user, **kwargs):
    """Checks made before signing in move to the account."""
    visitor = request.session.get("visitor") if request else None
    if visitor:
        Diagnosis.objects.filter(visitor=visitor, user=None).update(user=user)


@receiver(post_delete, sender=Diagnosis)
def delete_files(sender, instance, **kwargs):
    for f in (instance.photo, instance.parts_map):
        if f:
            f.delete(save=False)
