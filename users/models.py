from django.contrib.auth.models import AbstractUser
from django.db import models


EDUCATION_CHOICES = [
    ('high_school', 'High School'),
    ('diploma', 'Diploma'),
    ('bachelors', "Bachelor's Degree"),
    ('masters', "Master's Degree"),
    ('phd', 'PhD'),
    ('other', 'Other'),
]


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    education_level = models.CharField(max_length=50, choices=EDUCATION_CHOICES, blank=True)
    years_of_experience = models.FloatField(default=0)
    skills = models.TextField(blank=True, help_text="Comma-separated skills")
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    is_admin_user = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    resume_text = models.TextField(blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    def get_skills_list(self):
        if self.skills:
            return [s.strip() for s in self.skills.split(',') if s.strip()]
        return []

    def get_interview_count(self):
        return self.interviews.count()

    def get_avg_score(self):
        interviews = self.interviews.filter(status='completed')
        if not interviews.exists():
            return 0
        total = sum(i.overall_score for i in interviews if i.overall_score)
        return round(total / interviews.count(), 1)
