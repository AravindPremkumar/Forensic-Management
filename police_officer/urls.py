from django.urls import path
from . import views

app_name = 'police_officer'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('register-case/', views.register_case, name='register_case'),
    path('case/<str:case_id>/', views.case_detail, name='case_detail'),
    path('case/<str:case_id>/assign/', views.assign_case, name='assign_case'),
    path('case/<str:case_id>/edit/', views.edit_case, name='edit_case'),
    path('lab-results/', views.lab_results, name='lab_results'),
    path('lab-report/<int:report_id>/', views.view_lab_report, name='view_lab_report'),
    path('case/<str:case_id>/update-findings/', views.update_findings, name='update_findings'),
]
