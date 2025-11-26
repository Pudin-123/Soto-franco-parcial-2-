from django.urls import path
from . import views

urlpatterns = [
    path('', views.search_view, name='scraper_search'),
    path('send/', views.send_results_email, name='scraper_send'),
]
