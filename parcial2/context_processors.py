from django.conf import settings


def teacher_email(request):
    return {'TEACHER_EMAIL': getattr(settings, 'TEACHER_EMAIL', None)}
