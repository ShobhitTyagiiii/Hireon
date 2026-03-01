from django.contrib import admin
from .models import Interview, InterviewMessage

@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'company', 'job_role', 'hiring_stage', 'difficulty', 'status', 'overall_score', 'created_at']
    list_filter = ['company', 'hiring_stage', 'difficulty', 'status']
    search_fields = ['user__email', 'job_role']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'started_at', 'completed_at']

@admin.register(InterviewMessage)
class InterviewMessageAdmin(admin.ModelAdmin):
    list_display = ['interview', 'role', 'question_number', 'timestamp']
    list_filter = ['role']
    ordering = ['timestamp']
