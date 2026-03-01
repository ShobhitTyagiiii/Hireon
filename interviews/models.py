from django.db import models
from django.conf import settings
import json


COMPANY_CHOICES = [
    ('amazon', 'Amazon'),
    ('google', 'Google'),
    ('microsoft', 'Microsoft'),
    ('meta', 'Meta'),
    ('apple', 'Apple'),
    ('netflix', 'Netflix'),
    ('uber', 'Uber'),
    ('infosys', 'Infosys'),
    ('tcs', 'TCS'),
    ('wipro', 'Wipro'),
    ('accenture', 'Accenture'),
    ('ibm', 'IBM'),
    ('startup', 'Startup'),
    ('custom', 'Custom Company'),
]

STAGE_CHOICES = [
    ('screening', 'Screening Round'),
    ('technical', 'Technical Interview'),
    ('managerial', 'Managerial Interview'),
    ('hr', 'HR Interview'),
    ('behavioral', 'Behavioral Interview'),
]

DIFFICULTY_CHOICES = [
    ('beginner', 'Beginner'),
    ('intermediate', 'Intermediate'),
    ('advanced', 'Advanced'),
]
STAGE_QUESTION_COUNTS = {
    "Screening": 5,
    "Technical": 10,
    "HR": 3,
}

TYPE_CHOICES = [
    ('text', 'Text-based (Chat)'),
    ('voice', 'Voice-based'),
]

STATUS_CHOICES = [
    ('setup', 'Setup'),
    ('in_progress', 'In Progress'),
    ('completed', 'Completed'),
    ('abandoned', 'Abandoned'),
]

READINESS_CHOICES = [
    ('not_ready', 'Not Ready'),
    ('partially_ready', 'Partially Ready'),
    ('interview_ready', 'Interview Ready'),
    ('highly_recommended', 'Highly Recommended'),
]


class Interview(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='interviews')
    
    # Setup fields
    company = models.CharField(max_length=100, choices=COMPANY_CHOICES)
    custom_company = models.CharField(max_length=200, blank=True)
    job_role = models.CharField(max_length=200)
    hiring_stage = models.CharField(max_length=50, choices=STAGE_CHOICES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)
    interview_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='text')
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='setup')
    current_question_index = models.IntegerField(default=0)
    total_questions = models.IntegerField(default=10)
    
    # Scores (out of 100)
    overall_score = models.FloatField(null=True, blank=True)
    technical_score = models.FloatField(null=True, blank=True)
    communication_score = models.FloatField(null=True, blank=True)
    problem_solving_score = models.FloatField(null=True, blank=True)
    confidence_score = models.FloatField(null=True, blank=True)
    role_readiness = models.CharField(max_length=30, choices=READINESS_CHOICES, blank=True)
    
    # Report data (stored as JSON)
    report_data = models.JSONField(null=True, blank=True)
    ai_context = models.JSONField(default=dict, blank=True)  # stores conversation context
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # PDF report path
    report_pdf = models.FileField(upload_to='reports/', blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_company_display()} {self.job_role} ({self.status})"

    def get_company_name(self):
        if self.company == 'custom':
            return self.custom_company
        return self.get_company_display()

    def get_duration(self):
        if self.started_at and self.completed_at:
            delta = self.completed_at - self.started_at
            minutes = int(delta.total_seconds() / 60)
            return f"{minutes} min"
        return "N/A"

    def get_score_color(self):
        if self.overall_score is None:
            return 'gray'
        if self.overall_score >= 80:
            return 'green'
        elif self.overall_score >= 60:
            return 'yellow'
        elif self.overall_score >= 40:
            return 'orange'
        return 'red'


class InterviewMessage(models.Model):
    ROLE_CHOICES = [
        ('ai', 'AI Interviewer'),
        ('user', 'Candidate'),
        ('system', 'System'),
    ]
    
    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    question_number = models.IntegerField(null=True, blank=True)
    is_question = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"[{self.role}] Q{self.question_number}: {self.content[:50]}..."
