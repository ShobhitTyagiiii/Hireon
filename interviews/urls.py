from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('setup/', views.setup_interview, name='setup_interview'),
    path('interview/<int:pk>/', views.interview_room, name='interview_room'),
    path('interview/<int:pk>/send/', views.send_message, name='send_message'),
    path('interview/<int:pk>/abandon/', views.abandon_interview, name='abandon_interview'),
    path('report/<int:pk>/', views.interview_report, name='interview_report'),
    path('report/<int:pk>/pdf/', views.download_report_pdf, name='download_report_pdf'),
    path('history/', views.interview_history, name='interview_history'),
]
