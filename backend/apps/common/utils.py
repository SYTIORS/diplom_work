from django.utils import timezone


def get_current_datetime():
    return timezone.now()


def is_overdue(deadline, closed_at=None):
    if not deadline:
        return False

    if closed_at:
        return closed_at > deadline

    return timezone.now() > deadline


def safe_strip(value):
    if value is None:
        return ""

    return str(value).strip()