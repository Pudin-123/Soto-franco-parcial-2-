from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.conf import settings

from alumnos.models import Alumno
from alumnos.utils import generate_pdf_bytes
from django.core.mail import EmailMessage


class Command(BaseCommand):
    help = 'Crear un alumno de prueba y enviar su PDF al correo configurado (console en dev).'

    def handle(self, *args, **options):
        User = get_user_model()
        user, created = User.objects.get_or_create(username='sampleuser', defaults={'email': 'sample@example.com'})
        alumno, _ = Alumno.objects.get_or_create(owner=user, nombre='Alumno Prueba', defaults={'edad': 20, 'curso': 'Matemáticas', 'email': 'alumno@example.com'})

        pdf = generate_pdf_bytes(alumno)
        subject = f'Ficha PDF: {alumno.nombre}'
        body = 'Adjunto la ficha de prueba.'
        teacher_email = getattr(settings, 'TEACHER_EMAIL', None)
        # Enviar al alumno y copiar al docente si está disponible
        recipients = [alumno.email] if alumno.email else ([teacher_email] if teacher_email else [user.email])
        cc_list = [teacher_email] if teacher_email and alumno.email else []
        email = EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, recipients, cc=cc_list)
        email.attach(f'alumno_{alumno.pk}.pdf', pdf, 'application/pdf')
        email.send()
        self.stdout.write(self.style.SUCCESS(f'Enviado PDF para alumno {alumno.nombre} a {recipients}'))
