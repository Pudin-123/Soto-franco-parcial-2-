from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('alumnos/create/', views.create_alumno, name='create_alumno'),
    path('alumnos/<int:pk>/', views.detalle, name='detalle'),
    path('alumnos/<int:pk>/send_pdf/', views.send_pdf, name='send_pdf'),
    path('alumnos/<int:pk>/edit/', views.edit_alumno, name='edit_alumno'),
    path('alumnos/<int:pk>/delete/', views.delete_alumno, name='delete_alumno'),
]
