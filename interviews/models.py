from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

# ================================
# CONSTANTS
# ================================

COMPANY_CHOICES = [
    ('google', 'Google'),
    ('amazon', 'Amazon'),
    ('microsoft', 'Microsoft'),
    ('meta', 'Meta'),
    ('startup', 'Startup'),
]

STAGE_CHOICES = [
    ('screening', 'Screening'),
    ('technical', 'Technical'),
    ('hr', 'HR'),
]

DIFFICULTY_CHOICES = [
    ('easy', 'Easy'),
    ('medium', 'Medium'),
    ('hard', 'Hard'),
]

STAGE_QUESTION_COUNTS = {
    'screening': 5,
    'technical': 8,
    'hr': 4,
}

# ================================
# INTERVIEW MODEL
# ================================

class Interview(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    INTERVIEW_TYPE_CHOICES = [
        ('text', 'Text'),
        ('voice', 'Voice'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='interviews'
    )

    company = models.CharField(max_length=100, choices=COMPANY_CHOICES)
    job_role = models.CharField(max_length=255)
    hiring_stage = models.CharField(max_length=50, choices=STAGE_CHOICES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)

    # ✅ NEW (important)
    interview_type = models.CharField(
        max_length=10,
        choices=INTERVIEW_TYPE_CHOICES,
        default='text'
    )

    # ✅ NEW (progress tracking)
    current_question_index = models.IntegerField(default=0)
    total_questions = models.IntegerField(default=5)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    overall_score = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def is_completed(self):
        return self.current_question_index >= self.total_questions

    def __str__(self):
        return f"{self.get_company_display()} - {self.job_role} ({self.user})"


# ================================
# INTERVIEW MESSAGE MODEL
# ================================

class InterviewMessage(models.Model):
    ROLE_CHOICES = [
        ('ai', 'AI'),
        ('user', 'User'),
    ]

    interview = models.ForeignKey(
        Interview,
        on_delete=models.CASCADE,
        related_name='messages'
    )

    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    question_number = models.IntegerField(default=1)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.role} - Q{self.question_number} ({self.interview})"