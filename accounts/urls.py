from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('profile/', RedirectView.as_view(pattern_name='dashboard'), name='profile'),
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
]
