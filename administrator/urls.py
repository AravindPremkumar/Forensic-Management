from django.urls import path
from . import views

app_name = 'administrator'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('users/', views.manage_users, name='manage_users'),
    path('users/toggle/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
    path('cases/', views.monitor_cases, name='monitor_cases'),
    path('logs/', views.view_audit_logs, name='view_audit_logs'),
]
