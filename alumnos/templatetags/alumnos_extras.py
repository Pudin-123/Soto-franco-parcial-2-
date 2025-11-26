from django import template
import hashlib

register = template.Library()


@register.filter
def initials(value):
    """Devuelve las iniciales (hasta 2 letras) del nombre completo."""
    if not value:
        return "?"
    parts = str(value).strip().split()
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[1][0]).upper()


@register.filter
def avatar_color(value):
    """Genera un color hexadecimal determinista a partir del nombre."""
    if not value:
        return "#6c757d"
    # Usar hash MD5 y tomar primeros 6 hexadecimales
    h = hashlib.md5(str(value).encode('utf-8')).hexdigest()
    color = f"#{h[:6]}"
    return color
