import traceback
from django.core.management.base import BaseCommand
from django.core.mail import EmailMessage
from django.conf import settings


class Command(BaseCommand):
    help = 'Enviar un email de prueba usando la configuración de EMAIL_* en settings.'

    def add_arguments(self, parser):
        parser.add_argument('--to', help='Dirección destino (por defecto DEFAULT_FROM_EMAIL)', default=None)

    def handle(self, *args, **options):
        to = options.get('to') or getattr(settings, 'DEFAULT_FROM_EMAIL', None)
        subject = 'Email de prueba desde proyecto Django'
        body = 'Este es un email de prueba.'
        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', None)

        try:
            msg = EmailMessage(subject, body, from_email, [to])
            msg.send()
            self.stdout.write(self.style.SUCCESS(f'Email enviado correctamente a {to} (revisa backend).'))
        except Exception as e:
            self.stderr.write(self.style.ERROR('Error al enviar email:'))
            self.stderr.write(self.style.ERROR(str(e)))
            tb = traceback.format_exc()
            self.stderr.write(tb)