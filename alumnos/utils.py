from io import BytesIO
from reportlab.pdfgen import canvas
import hashlib


def initials_for(name):
    """Return up to 2 initials for a given full name."""
    if not name:
        return "?"
    parts = str(name).strip().split()
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[1][0]).upper()


def avatar_color_for(name):
    """Return a deterministic hex color for a given name."""
    if not name:
        return "#6c757d"
    h = hashlib.md5(str(name).encode('utf-8')).hexdigest()
    return f"#{h[:6]}"


def generate_pdf_bytes(alumno):
    buffer = BytesIO()
    p = canvas.Canvas(buffer)
    p.drawString(100, 800, f"Ficha de alumno: {alumno.nombre}")
    p.drawString(100, 780, f"Edad: {alumno.edad}")
    p.drawString(100, 760, f"Curso: {alumno.curso}")
    p.drawString(100, 740, f"Creado por: {alumno.owner.username}")
    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer.getvalue()
