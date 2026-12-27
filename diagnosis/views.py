import csv
import json
import uuid
from collections import Counter
from datetime import timedelta
from pathlib import Path

import cv2
from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.core.files.base import ContentFile
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_GET, require_POST

from . import knowledge, paper
from .forms import ContactForm, FeedbackForm, SignupForm, crop_choices
from .models import Diagnosis
from .services.checks import check_and_save, open_upload
from .services.engine import BadPhoto, ModelNotReady, engine, read_photo, to_jpeg
from .services.limits import too_many
from .services.parts import parts_map

NOTES = {
    "small": lambda: _("The photo is very small. Small spots may be lost."),
    "long": lambda: _("The photo is very long. Trim it to the leaf."),
    "dark": lambda: _("The photo is dark. Try again in daylight."),
    "bright": lambda: _("The photo is very bright. Avoid direct sun on the leaf."),
    "blurry": lambda: _("The photo looks blurry. Hold the phone still and touch the leaf on the screen to focus."),
    "no_leaf": lambda: _("There is little plant color in this photo. Is a leaf in the middle of it?"),
}
SAMPLES = {"potato-late-blight": "potato", "corn-leaf-blight": "corn", "apple-healthy": "apple"}


# ---------- who may see what
def visitor_id(request):
    if "visitor" not in request.session:
        request.session["visitor"] = str(uuid.uuid4())
    return request.session["visitor"]


def own(request):
    """The checks of this person: of the account or of this browser."""
    q = Q(user=request.user) if request.user.is_authenticated else Q(user=None, visitor=request.session.get("visitor") or "-")
    return Diagnosis.objects.filter(q)


def is_owner(request, d):
    if d.user_id:
        return d.user_id == request.user.id
    return bool(d.visitor) and d.visitor == request.session.get("visitor")


def visible(request, pk):
    d = get_object_or_404(Diagnosis, pk=pk)
    if d.shared or is_owner(request, d) or request.user.is_staff:
        return d
    raise Http404


def owned(request, pk):
    d = get_object_or_404(Diagnosis, pk=pk)
    if is_owner(request, d):
        return d
    raise Http404


# ---------- pages
@require_GET
def home(request):
    return render(request, "pages/home.html", {"crops": knowledge.crops(), "paper": paper, "crop_choices": crop_choices(), "max_photos": settings.MAX_PHOTOS, "max_mb": settings.MAX_PHOTO_MB})


def check(request):
    if request.method != "POST":
        crop = request.GET.get("crop", "")
        return render(request, "pages/check.html", {"crop_choices": crop_choices(), "crop": crop if crop in knowledge.CROPS else "", "samples": samples(),
                                                    "max_photos": settings.MAX_PHOTOS, "max_mb": settings.MAX_PHOTO_MB})
    wants_json = request.headers.get("X-Requested-With") == "fetch"

    def stop(text, status=400):
        if wants_json:
            return JsonResponse({"error": text}, status=status)
        messages.error(request, text)
        return redirect("check")

    files = request.FILES.getlist("photos")[:settings.MAX_PHOTOS]
    sample = request.POST.get("sample", "")
    crop = request.POST.get("crop", "")
    crop = crop if crop in knowledge.CROPS else ""
    if not files and sample not in SAMPLES:
        return stop(_("Choose a photo first."))
    if too_many(request, max(1, len(files))):
        return stop(_("Too many checks in a short time. Wait ten minutes and try again."), 429)
    try:
        engine.load()
        if files:
            photos = [open_upload(f) for f in files]
        else:
            photos = [read_photo((settings.BASE_DIR / "static/img/samples" / f"{sample}.jpg").read_bytes())]
        batch = uuid.uuid4() if len(photos) > 1 else None
        who = dict(user=request.user if request.user.is_authenticated else None, visitor=visitor_id(request))
        done = [check_and_save(p, batch=batch, crop=crop, may_use=bool(files) and request.POST.get("may_use") == "on", **who) for p in photos]
    except BadPhoto as error:
        return stop(str(error))
    except ModelNotReady:
        return stop(_("The model file is not installed yet. The person who runs this site has to add it."), 503)
    url = f"/checks/{batch}/" if batch else done[0].get_absolute_url()
    return JsonResponse({"url": url}) if wants_json else redirect(url)


def samples():
    return [{"key": k, "crop": knowledge.CROPS[c]} for k, c in SAMPLES.items()]


@require_GET
def result(request, pk):
    d = visible(request, pk)
    top = [dict(info=knowledge.get(k), percent=round(100 * p, 1), p=p) for k, p in d.top]
    return render(request, "pages/result.html", {
        "d": d, "info": d.info, "top": top, "owner": is_owner(request, d), "notes": [NOTES[n]() for n in d.photo_notes if n in NOTES],
        "crop_name": knowledge.CROPS[d.crop_given][1 if request.LANGUAGE_CODE == "bn" else 0] if d.crop_given else "",
        "free": knowledge.get(d.free_class_key) if d.free_class_key in knowledge.DATA else None,
        "crops": knowledge.crops(), "share_url": request.build_absolute_uri(d.get_absolute_url()), "limit": round(100 * engine.limit) if engine.info else 77,
    })


@require_GET
def batch(request, pk):
    items = [d for d in Diagnosis.objects.filter(batch=pk).order_by("created") if d.shared or is_owner(request, d) or request.user.is_staff]
    if not items:
        raise Http404
    sure = [d for d in items if d.sure]
    common = [c for c in Counter(d.class_key for d in sure).most_common(1) if 2 * c[1] > len(items)]      # more than one half must agree
    return render(request, "pages/batch.html", {"items": items, "sure": len(sure), "common": knowledge.get(common[0][0]) if common else None, "common_n": common[0][1] if common else 0})


@require_GET
def photo(request, pk, kind="photo"):
    d = visible(request, pk)
    f = d.parts_map if kind == "parts" else d.photo
    if not f or not Path(f.path).exists():
        raise Http404
    response = FileResponse(open(f.path, "rb"), content_type="image/jpeg")
    response["Cache-Control"] = "private, max-age=3600"
    return response


@require_POST
def parts(request, pk):
    d = visible(request, pk)
    if not d.parts_map:
        if too_many(request, 4):
            return JsonResponse({"error": _("Too many checks in a short time. Wait ten minutes and try again.")}, status=429)
        try:
            picture, top = parts_map(cv2.cvtColor(cv2.imread(d.photo.path), cv2.COLOR_BGR2RGB), d.class_key)
        except ModelNotReady:
            return JsonResponse({"error": _("The model file is not installed yet. The person who runs this site has to add it.")}, status=503)
        if top < .02:
            return JsonResponse({"error": _("No single part of the photo matters much for this answer. The model uses the whole picture.")}, status=200)
        d.parts_map.save("parts.jpg", ContentFile(to_jpeg(picture, 1000)), save=True)
    return JsonResponse({"url": f"/photo/{d.id}/parts/"})


@require_POST
def share(request, pk):
    d = owned(request, pk)
    d.shared = request.POST.get("shared") == "1"
    d.save(update_fields=["shared"])
    messages.success(request, _("The link is open now. Anyone with the link can see this result.") if d.shared else _("The result is private again."))
    return redirect(d)


@require_POST
def feedback(request, pk):
    d = owned(request, pk)
    form = FeedbackForm(request.POST, instance=d)
    if form.is_valid():
        form.save()
        messages.success(request, _("Thank you. Your answer is saved."))
    else:
        messages.error(request, _("Your answer could not be saved. Check the form."))
    return redirect(f"{d.get_absolute_url()}#feedback")


@require_POST
def delete(request, pk):
    owned(request, pk).delete()
    messages.success(request, _("The photo and its result are deleted."))
    return redirect("history")


@require_GET
def history(request):
    items, q = own(request), {k: request.GET.get(k, "") for k in ("crop", "state")}
    counts = {"all": items.count(), "sure": items.filter(sure=True).count(), "healthy": items.filter(sure=True, class_key__endswith="healthy").count()}
    if q["crop"] in knowledge.CROPS:
        items = items.filter(class_key__in=[k for k, v in knowledge.DATA.items() if v["crop"] == q["crop"]])
    if q["state"] == "sick":
        items = items.filter(sure=True).exclude(class_key__endswith="healthy")
    elif q["state"] == "healthy":
        items = items.filter(sure=True, class_key__endswith="healthy")
    elif q["state"] == "unsure":
        items = items.filter(sure=False)
    page = Paginator(items, 12).get_page(request.GET.get("page"))
    return render(request, "pages/history.html", {"page": page, "counts": counts, "sick": counts["sure"] - counts["healthy"], "unsure": counts["all"] - counts["sure"], "q": q, "crop_choices": crop_choices()})


@require_POST
def history_clear(request):
    n = own(request).count()
    for d in own(request):
        d.delete()
    messages.success(request, _("%(n)s results are deleted.") % {"n": n})
    return redirect("history")


@require_GET
def history_csv(request):
    response = HttpResponse("\ufeff", content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="omnicrops_history.csv"'
    w = csv.writer(response)
    w.writerow(["date", "crop", "answer", "confidence_percent", "model_is_sure", "tested_on_field_photos", "your_feedback"])
    for d in own(request):
        w.writerow([timezone.localtime(d.created).strftime("%Y-%m-%d %H:%M"), d.info["crop_name"], d.info["name"], d.percent, "yes" if d.sure else "no", "yes" if d.field_tested else "no", d.feedback])
    return response


@require_GET
def library(request):
    return render(request, "pages/library.html", {"crops": knowledge.crops(), "crop": request.GET.get("crop", ""), "n": len(knowledge.KEYS)})


@require_GET
def library_item(request, slug):
    if slug not in knowledge.BY_SLUG:
        raise Http404
    key = knowledge.BY_SLUG[slug]
    info = knowledge.get(key)
    tested = key in engine.info.get("field_tested_classes", []) if engine.info else key not in knowledge.NOT_FIELD_TESTED
    others = [knowledge.get(k) for k, v in knowledge.DATA.items() if v["crop"] == info["crop"] and k != key]
    return render(request, "pages/library_item.html", {"info": info, "tested": tested, "others": others})


@require_GET
def research(request):
    return render(request, "pages/research.html", {"paper": paper})


@require_GET
def developers(request):
    return render(request, "pages/developers.html", {"base": request.build_absolute_uri("/").rstrip("/"), "crop_keys": list(knowledge.CROPS)})


@require_GET
def privacy(request):
    return render(request, "pages/privacy.html", {"days": settings.GUEST_PHOTO_DAYS})


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if not form.cleaned_data["website"] and not too_many(request):
            m = form.save()
            if settings.CONTACT_EMAIL and settings.EMAIL_HOST:
                send_mail(f"OmniCrops: {m.subject}".replace("\n", " "), f"{m.name} <{m.email}>\n\n{m.message}", settings.EMAIL_HOST_USER, [settings.CONTACT_EMAIL], fail_silently=True)
        messages.success(request, _("Your message is saved. We will answer by email."))
        return redirect("contact")
    return render(request, "pages/contact.html", {"form": form})


def signup(request):
    if request.user.is_authenticated:
        return redirect("history")
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        messages.success(request, _("Your account is ready. Your earlier checks are in it."))
        return redirect("history")
    return render(request, "account/signup.html", {"form": form})


@staff_member_required(login_url="login")
def insights(request):
    """Numbers for the people who run the site."""
    items, since = Diagnosis.objects.all(), timezone.localdate() - timedelta(days=29)
    per_day = dict(items.filter(created__date__gte=since).annotate(day=TruncDate("created")).values_list("day").annotate(n=Count("id")))
    days = [dict(day=since + timedelta(days=i), n=per_day.get(since + timedelta(days=i), 0)) for i in range(30)]
    top_day = max([d["n"] for d in days] + [1])
    for d in days:
        d["height"] = round(100 * d["n"] / top_day)
    n = items.count()
    a = {"sure": items.filter(sure=True).count(), "yes": items.filter(feedback="yes").count(), "no": items.filter(feedback="no").count(),
         "may": items.filter(may_use=True).count(), "expert": items.exclude(expert_class="").count()}
    classes = [dict(info=knowledge.get(k), n=c) for k, c in items.values_list("class_key").annotate(c=Count("id")).order_by("-c")[:8]]
    wrong = [dict(answer=knowledge.get(x["class_key"]), said=knowledge.get(x["feedback_class"]), n=x["c"])
             for x in items.filter(feedback="no").exclude(feedback_class="").values("class_key", "feedback_class").annotate(c=Count("id")).order_by("-c")[:8]]
    return render(request, "pages/insights.html", {"n": n, "a": a, "days": days, "classes": classes, "most": classes[0]["n"] if classes else 1, "wrong": wrong,
                                                   "judged": a["yes"] + a["no"], "sure_share": round(100 * a["sure"] / n) if n else 0, "right_share": round(100 * a["yes"] / (a["yes"] + a["no"])) if a["yes"] + a["no"] else 0})


@require_GET
def manifest(request):
    from django.templatetags.static import static
    data = {"name": "OmniCrops", "short_name": "OmniCrops", "start_url": "/check/", "display": "standalone", "background_color": "#123524", "theme_color": "#123524",
            "icons": [{"src": static(f"img/icon-{s}.png"), "sizes": f"{s}x{s}", "type": "image/png"} for s in (192, 512)]}
    return HttpResponse(json.dumps(data), content_type="application/manifest+json")


def not_found(request, exception=None):
    return render(request, "pages/404.html", status=404)


def server_error(request):
    return HttpResponse("<h1>Something went wrong on the server</h1><p>Go back and try again.</p><p><a href='/'>OmniCrops</a></p>", status=500)
