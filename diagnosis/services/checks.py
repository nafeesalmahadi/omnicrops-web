"""From an uploaded file to a saved answer. The website and the API use the same steps."""
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils.translation import gettext as _

from ..models import Diagnosis
from . import quality
from .engine import BadPhoto, engine, read_photo, to_jpeg

KINDS = {b"\xff\xd8\xff": "jpg", b"\x89PNG": "png", b"RIFF": "webp"}


def open_upload(file):
    """Checks the size and the real type of the file and returns the picture."""
    if file.size > settings.MAX_PHOTO_MB * 1024 * 1024:
        raise BadPhoto(_("This photo is larger than %(mb)s MB. Choose a smaller one.") % {"mb": settings.MAX_PHOTO_MB})
    data = file.read()
    if not any(data.startswith(k) for k in KINDS):
        raise BadPhoto(_("This file is not a JPG, PNG or WEBP photo."))
    try:
        photo = read_photo(data)
    except Exception as error:
        raise BadPhoto(_("This photo could not be opened. Try another one.")) from error
    if min(photo.shape[:2]) < 32:
        raise BadPhoto(_("This photo is too small."))
    return photo


def check_and_save(photo, *, user=None, visitor="", batch=None, crop="", may_use=False):
    d = Diagnosis(user=user, visitor=visitor, batch=batch, crop_given=crop, may_use=may_use, photo_notes=quality.notes(photo), **engine.predict(photo, crop))
    d.photo.save("leaf.jpg", ContentFile(to_jpeg(photo)), save=False)
    d.save()
    return d
