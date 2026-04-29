from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Setup
    path('setup/', views.setup_interview, name='setup_interview'),

    # Interview flow
    path('interview/<int:pk>/', views.interview_room, name='interview_room'),
    path('interview/<int:pk>/send/', views.send_message, name='send_message'),
    path('interview/<int:pk>/abandon/', views.abandon_interview, name='abandon_interview'),

    # Report
    path('report/<int:pk>/', views.interview_report, name='interview_report'),
    path('report/<int:pk>/pdf/', views.download_report_pdf, name='download_report_pdf'),

    # History
    path('history/', views.interview_history, name='interview_history'),
]