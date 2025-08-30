# apps/console/templatetags/compat.py
from django import template

register = template.Library()

@register.filter
def length_is(value, arg):
    """
    Replacement for the legacy Django template filter removed in Django 5.1.
    Returns True when len(value) equals the integer arg.
    """
    try:
        return len(value) == int(arg)
    except Exception:
        return False
