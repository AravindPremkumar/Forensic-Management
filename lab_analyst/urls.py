from django.urls import path
from . import views

app_name = 'lab_analyst'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('receive/', views.receive_evidence, name='receive_evidence'),
    path('analyze/<int:evidence_id>/', views.start_analysis, name='start_analysis'),
    path('download_report/<int:report_id>/', views.download_report, name='download_report'),
]
