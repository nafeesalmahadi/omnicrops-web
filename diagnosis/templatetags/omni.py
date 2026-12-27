from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from ..leaves import LEAVES

register = template.Library()

ICONS = {   # 24 x 24, drawn with lines
    "camera": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.6"/>',
    "photo": '<path d="M4 5h16v14H4z"/><path d="m4 16 5-5 5 5 2-2 4 4"/><circle cx="15.5" cy="9" r="1.3"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6h1M4 12h1M4 18h1"/>',
    "leaf": '<path d="M5 19C4 9 10 4 20 4c0 10-5 16-15 15Z"/><path d="M4 21c2-6 6-9 10-11"/>',
    "book": '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11"/>',
    "chart": '<path d="M4 20h16"/><path d="M7 20v-6M12 20V6M17 20v-9"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="m6 6 12 12M18 6 6 18"/>',
    "check": '<path d="m5 13 4.5 4.5L19 7"/>',
    "alert": '<path d="M12 4 2.8 20h18.4z"/><path d="M12 10v4.5M12 17.4v.1"/>',
    "ask": '<circle cx="12" cy="12" r="9"/><path d="M9.3 9.5a2.8 2.8 0 1 1 4 2.6c-.9.4-1.3 1-1.3 2"/><path d="M12 17.2v.1"/>',
    "phone": '<path d="M6 3h4l1.5 5-2.3 1.8a13 13 0 0 0 5 5L16 12.500l5 1.500v4c0 1.500-1.200 3-3 3A15 15 0 0 1 3 6c0-1.800 1.500-3 3-3Z"/>',
    "sound": '<path d="M4 10v4h4l5 4V6L8 10z"/><path d="M16.500 9a4 4 0 0 1 0 6M19 6.500a8 8 0 0 1 0 11"/>',
    "print": '<path d="M7 9V4h10v5M7 17H4V9h16v8h-3"/><path d="M7 14h10v6H7z"/>',
    "share": '<circle cx="6" cy="12" r="2.500"/><circle cx="17.500" cy="6" r="2.500"/><circle cx="17.500" cy="18" r="2.500"/><path d="m8.300 10.800 7-3.600M8.300 13.200l7 3.600"/>',
    "trash": '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>',
    "crop": '<path d="M7 3v14h14M3 7h14v14"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.500v2M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M18.700 5.300l-1.400 1.400M6.700 17.300l-1.400 1.400"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c.6-4.500 3.800-7 8-7s7.400 2.500 8 7"/>',
    "search": '<circle cx="11" cy="11" r="6.500"/><path d="m16 16 5 5"/>',
    "download": '<path d="M12 4v11m-4.500-4.500L12 15l4.500-4.500M4 20h16"/>',
    "eye": '<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12Z"/><circle cx="12" cy="12" r="2.800"/>',
}


@register.simple_tag
def icon(name):
    return format_html('<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{}</svg>', mark_safe(ICONS[name]))


@register.simple_tag
def leaf(crop):
    outline, veins, stalk = LEAVES[crop]
    return format_html('<svg class="leaf" viewBox="0 0 100 100" aria-hidden="true"><path class="blade" d="{}"/><path class="veins" d="{}"/><path class="stalk" d="{}"/></svg>', outline, veins, stalk)


@register.simple_tag(takes_context=True)
def with_page(context, number):
    query = context["request"].GET.copy()
    query["page"] = number
    return query.urlencode()


@register.filter
def pair(names, language):
    return names[1 if language == "bn" else 0]


@register.filter
def field_type(field):
    return field.field.widget.__class__.__name__.lower()
