from django.urls import path
from . import views

app_name = 'evidence_collector'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('cases/', views.case_list, name='case_list'),
    path('collect/<int:case_id>/', views.collect_evidence, name='collect_evidence'),
    path('transfer/', views.transfer_evidence, name='transfer_evidence'),
]
