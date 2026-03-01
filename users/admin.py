from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['email', 'first_name', 'last_name', 'education_level', 'years_of_experience', 'is_admin_user', 'created_at']
    list_filter = ['education_level', 'is_admin_user', 'is_staff']
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['-created_at']
    fieldsets = UserAdmin.fieldsets + (
        ('Profile', {'fields': ('education_level', 'years_of_experience', 'skills', 'bio', 'profile_picture', 'is_admin_user')}),
    )
