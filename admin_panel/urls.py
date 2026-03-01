from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('users/', views.admin_users, name='admin_users'),
    path('interviews/', views.admin_interviews, name='admin_interviews'),
    path('analytics/', views.admin_analytics, name='admin_analytics'),
]
