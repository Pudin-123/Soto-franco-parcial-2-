from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.conf import settings
from django.contrib import messages
from .utils import generate_pdf_bytes, initials_for, avatar_color_for
import os
import logging
import datetime

from .models import Alumno
from .forms import AlumnoForm


@login_required
def dashboard(request):
    alumnos = list(Alumno.objects.filter(owner=request.user))
    # Anotar cada instancia con los datos del avatar para evitar templatetags
    for a in alumnos:
        a.avatar_initials = initials_for(a.nombre)
        a.avatar_color = avatar_color_for(a.nombre)
    return render(request, 'alumnos/dashboard.html', {'alumnos': alumnos})


@login_required
def create_alumno(request):
    if request.method == 'POST':
        form = AlumnoForm(request.POST, request.FILES)
        if form.is_valid():
            a = form.save(commit=False)
            a.owner = request.user
            a.save()
            return redirect('dashboard')
    else:
        form = AlumnoForm()
    return render(request, 'alumnos/create.html', {'form': form})


@login_required
def detalle(request, pk):
    try:
        alumno = Alumno.objects.get(pk=pk, owner=request.user)
        # Añadir datos del avatar para la plantilla
        alumno.avatar_initials = initials_for(alumno.nombre)
        alumno.avatar_color = avatar_color_for(alumno.nombre)
        return render(request, 'alumnos/detail.html', {'alumno': alumno})
    except Alumno.DoesNotExist:
        messages.error(request, "El alumno no existe.")
        return redirect('dashboard')


@login_required
def edit_alumno(request, pk):
    alumno = get_object_or_404(Alumno, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = AlumnoForm(request.POST, request.FILES, instance=alumno)
        if form.is_valid():
            form.save()
            messages.success(request, 'Alumno actualizado correctamente.')
            return redirect('detalle', pk=alumno.pk)
    else:
        form = AlumnoForm(instance=alumno)
    return render(request, 'alumnos/create.html', {'form': form, 'is_edit': True})


@login_required
def delete_alumno(request, pk):
    alumno = get_object_or_404(Alumno, pk=pk, owner=request.user)
    # Confirmación por GET, borrado por POST
    if request.method == 'POST':
        # eliminar archivo asociado si existe
        if alumno.project_pdf:
            try:
                alumno.project_pdf.delete(save=False)
            except Exception:
                pass
        alumno.delete()
        messages.success(request, 'Alumno eliminado.')
        return redirect('dashboard')
    return render(request, 'alumnos/confirm_delete.html', {'alumno': alumno})


@login_required
def send_pdf(request, pk):
    alumno = get_object_or_404(Alumno, pk=pk, owner=request.user)

    # Solo aceptar POST desde el formulario del detalle
    if request.method != 'POST':
        return redirect('detalle', pk=alumno.pk)

    # Generar PDF con la ficha del alumno
    pdf_bytes = generate_pdf_bytes(alumno)

    subject = f'Ficha PDF: {alumno.nombre}'
    # Incluir todos los datos del alumno en el cuerpo del correo
    body_lines = [
        'Datos del alumno:',
        f'Nombre: {alumno.nombre}',
        f'Email: {alumno.email or "(sin email)"}',
        f'Edad: {alumno.edad}',
        f'Curso: {alumno.curso}',
        f'Creado: {alumno.created_at}',
    ]
    body = "\n".join(body_lines)

    # Determinar destinatarios: si alumno tiene email, enviado al alumno
    if alumno.email:
        recipients = [alumno.email]
    else:
        teacher_email = getattr(settings, 'TEACHER_EMAIL', None)
        if teacher_email:
            recipients = [teacher_email]
        else:
            recipients = [request.user.email]

    # ¿El usuario pidió copiar al docente?
    cc_list = []
    cc_flag = request.POST.get('cc_teacher') == 'on'
    teacher_email = getattr(settings, 'TEACHER_EMAIL', None)
    if cc_flag and teacher_email:
        # Si alumno no tiene email y cc se pidió, teacher ya está en recipients (fallback), evitar duplicado
        if teacher_email not in recipients:
            cc_list = [teacher_email]

    email = EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, recipients, cc=cc_list)
    # Adjuntar la ficha generada
    email.attach(f'alumno_{alumno.pk}_ficha.pdf', pdf_bytes, 'application/pdf')

    # Si el alumno subió un proyecto PDF, adjuntarlo también
    if getattr(alumno, 'project_pdf', None):
        proj_file = alumno.project_pdf
        attach_ok = False
        try:
            # Intentar abrir usando el storage API y comprobar cabecera PDF
            with proj_file.open('rb') as f:
                head = f.read(4)
                f.seek(0)
                if head.startswith(b'%PDF'):
                    proj_data = f.read()
                    proj_name = os.path.basename(proj_file.name)
                    email.attach(proj_name, proj_data, 'application/pdf')
                    attach_ok = True
        except Exception:
            attach_ok = False

        if not attach_ok:
            # Fallback: intentar leer desde path si está disponible
            try:
                proj_path = proj_file.path
                with open(proj_path, 'rb') as f:
                    head = f.read(4)
                    f.seek(0)
                    if head.startswith(b'%PDF'):
                        proj_data = f.read()
                        proj_name = os.path.basename(proj_path)
                        email.attach(proj_name, proj_data, 'application/pdf')
                        attach_ok = True
            except Exception:
                attach_ok = False

        if not attach_ok:
            messages.warning(request, 'El archivo del proyecto no es un PDF válido y no fue adjuntado.')

    try:
        email.send()
    except Exception as exc:
        # Registrar detalle del error en el log para depuración
        logging.exception('Error al enviar email para alumno %s', alumno.pk)

        # Fallback: guardar el PDF generado en MEDIA_ROOT/projects/ para descarga manual
        try:
            media_root = getattr(settings, 'MEDIA_ROOT', None)
            if media_root:
                projects_dir = os.path.join(media_root, 'projects')
                os.makedirs(projects_dir, exist_ok=True)
                timestamp = datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
                filename = f'alumno_{alumno.pk}_ficha_{timestamp}.pdf'
                file_path = os.path.join(projects_dir, filename)
                with open(file_path, 'wb') as fh:
                    fh.write(pdf_bytes)

                media_url = getattr(settings, 'MEDIA_URL', '/media/')
                # Construir URL usando separador URL (/) en lugar de os.path.join
                file_url = f"{media_url.rstrip('/')}/projects/{filename}"
                # Informar al usuario del fallback: email falló, pero PDF guardado localmente
                messages.warning(request, f'No fue posible enviar el correo. Se guardó la ficha en: {file_url}')
                return redirect('detalle', pk=alumno.pk)
        except Exception:
            # Si también falla el guardado local, informar al usuario de forma genérica
            messages.error(request, 'Ocurrió un error al enviar el correo y no se pudo guardar el PDF localmente. Revisa el registro de errores.')
            return redirect('detalle', pk=alumno.pk)

    # Mensaje informativo
    dests = recipients + cc_list
    messages.success(request, f'PDF enviado a: {", ".join(dests)}')
    return redirect('detalle', pk=alumno.pk)
