from django.conf import settings
from django.core.cache import cache


def too_many(request, amount=1):
    """True if this address has made too many checks in the last ten minutes."""
    address = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[-1].strip() or request.META.get("REMOTE_ADDR", "")
    key = f"checks:{address}"
    cache.add(key, 0, 600)
    try:
        return cache.incr(key, amount) > settings.CHECKS_PER_10_MINUTES
    except ValueError:
        return False
