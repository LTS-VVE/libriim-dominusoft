from django import template

register = template.Library()


@register.filter
def num(value):
    """1200 becomes 1 200 (with a non breaking space)."""
    return f"{int(value):,}".replace(",", " ")


@register.filter
def lek(value):
    return f"{num(value)} lekë"
