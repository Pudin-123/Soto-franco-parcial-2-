import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'parcial2.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from alumnos.models import Alumno
from django.conf import settings

User = get_user_model()

# Crear o obtener usuario de prueba
username = 'test_sender'
email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com')
user, created = User.objects.get_or_create(username=username, defaults={'email': email})
if created:
    user.set_password('testpassword')
    user.save()
    print('Usuario test creado')

# Asegurar que exista un alumno con pk=2
pk = 2
try:
    alumno = Alumno.objects.get(pk=pk)
    alumno.owner = user
    alumno.save()
    print(f'Alumno existente {alumno} asignado a {user.username}')
except Alumno.DoesNotExist:
    alumno = Alumno.objects.create(owner=user, nombre='Alumno Prueba', email='azcagorta800@gmail.com', edad=20, curso='PRUEBA')
    pk = alumno.pk
    print(f'Alumno creado con pk={pk}')

client = Client()
client.force_login(user)

print('Enviando POST a /alumnos/{}/send_pdf/'.format(pk))
resp = client.post(f'/alumnos/{pk}/send_pdf/', {'cc_teacher': 'on'}, follow=True)
print('Status code:', resp.status_code)
print('Final URL:', resp.request.get('PATH_INFO'))

# Mostrar mensajes
for m in get_messages(resp.wsgi_request):
    print('Mensaje:', m)

print('--- Response content (truncated) ---')
print(resp.content.decode('utf-8')[:2000])

print('Terminado')
