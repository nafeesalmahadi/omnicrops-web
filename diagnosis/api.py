"""A small JSON interface, for example for a phone app. Photos sent here are not saved."""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from . import knowledge
from .services import quality
from .services.checks import open_upload
from .services.engine import BadPhoto, ModelNotReady, engine
from .services.limits import too_many


def _class(key):
    k = knowledge.get(key)
    return {"class": key, "crop": k["crop"], "name": k["name"], "healthy": k["healthy"]}


@csrf_exempt
@require_POST
def predict(request):
    file, crop = request.FILES.get("photo"), request.POST.get("crop", "")
    if not file:
        return JsonResponse({"error": "Send one photo in the form field 'photo'."}, status=400)
    if crop and crop not in knowledge.CROPS:
        return JsonResponse({"error": f"Unknown crop. Use one of: {', '.join(knowledge.CROPS)}"}, status=400)
    if too_many(request):
        return JsonResponse({"error": "Too many requests. Wait ten minutes."}, status=429)
    try:
        photo = open_upload(file)
        r = engine.predict(photo, crop)
    except BadPhoto as error:
        return JsonResponse({"error": str(error)}, status=400)
    except ModelNotReady as error:
        return JsonResponse({"error": "The model file is not installed on the server."}, status=503)
    k = knowledge.get(r["class_key"])
    return JsonResponse({
        "model": r["model_name"], "answer": {**_class(r["class_key"]), "confidence": round(r["confidence"], 4)},
        "sure": r["sure"], "field_tested": r["field_tested"], "top": [{**_class(c), "confidence": p} for c, p in r["top"]],
        "photo_notes": quality.notes(photo), "advice": {"signs": k["signs"], "cause": k["cause"], "now": k["now"], "prevent": k["prevent"]}, "time_ms": r["time_ms"],
    }, json_dumps_params={"ensure_ascii": False})


@require_GET
def classes(request):
    return JsonResponse({"classes": [_class(k) for k in knowledge.KEYS]}, json_dumps_params={"ensure_ascii": False})


@require_GET
def health(request):
    ready = engine.ready
    return JsonResponse({"site": "ok", "model": engine.info.get("model") if ready else None, "ready": ready}, status=200 if ready else 503)
