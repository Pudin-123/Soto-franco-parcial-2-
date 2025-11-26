from django.contrib import admin
from .models import Alumno


@admin.register(Alumno)
class AlumnoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'email', 'curso', 'edad', 'owner', 'created_at')
    search_fields = ('nombre', 'curso', 'owner__username')
