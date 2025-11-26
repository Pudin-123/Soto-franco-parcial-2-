from django.db import models
from django.contrib.auth.models import User


class Alumno(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=200)
    email = models.EmailField(blank=True, null=True)
    edad = models.PositiveIntegerField()
    curso = models.CharField(max_length=200)
    # Archivo PDF del proyecto del alumno
    project_pdf = models.FileField(upload_to='projects/', blank=True, null=True)
    # Foto opcional del alumno
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} ({self.curso})"
