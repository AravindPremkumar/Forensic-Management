from django.urls import path
from . import views

app_name = 'court'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dossier/<int:case_id>/', views.generate_court_report, name='generate_court_report'),
]
