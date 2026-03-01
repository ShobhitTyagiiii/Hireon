from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
import json

from users.models import CustomUser
from interviews.models import Interview


def admin_required(view_func):
    """Decorator to require admin access"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not (request.user.is_admin_user or request.user.is_staff):
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_dashboard(request):
    # User stats
    total_users = CustomUser.objects.count()
    new_users_week = CustomUser.objects.filter(
        created_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    # Interview stats
    total_interviews = Interview.objects.count()
    completed_interviews = Interview.objects.filter(status='completed').count()
    avg_score = Interview.objects.filter(status='completed').aggregate(
        avg=Avg('overall_score')
    )['avg'] or 0
    
    # Top companies
    top_companies = Interview.objects.values('company').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # Top roles
    top_roles = Interview.objects.values('job_role').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # Recent activity
    recent_interviews = Interview.objects.select_related('user').order_by('-created_at')[:10]
    
    # Stage distribution
    stage_data = Interview.objects.values('hiring_stage').annotate(count=Count('id'))
    
    # Daily interviews last 7 days
    daily_data = []
    for i in range(7):
        day = timezone.now().date() - timedelta(days=6-i)
        count = Interview.objects.filter(created_at__date=day).count()
        daily_data.append({'date': str(day), 'count': count})
    
    context = {
        'total_users': total_users,
        'new_users_week': new_users_week,
        'total_interviews': total_interviews,
        'completed_interviews': completed_interviews,
        'avg_score': round(avg_score, 1),
        'top_companies': top_companies,
        'top_roles': top_roles,
        'recent_interviews': recent_interviews,
        'stage_data': json.dumps(list(stage_data)),
        'daily_data': json.dumps(daily_data),
    }
    return render(request, 'admin_panel/dashboard.html', context)


@admin_required
def admin_users(request):
    search = request.GET.get('search', '')
    users = CustomUser.objects.all().order_by('-created_at')
    
    if search:
        users = users.filter(
            Q(email__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )
    
    context = {'users': users, 'search': search}
    return render(request, 'admin_panel/users.html', context)


@admin_required
def admin_interviews(request):
    interviews = Interview.objects.select_related('user').order_by('-created_at')
    context = {'interviews': interviews}
    return render(request, 'admin_panel/interviews.html', context)


@admin_required
def admin_analytics(request):
    # Score distribution
    score_ranges = {
        '0-20': Interview.objects.filter(overall_score__lt=20, status='completed').count(),
        '20-40': Interview.objects.filter(overall_score__range=(20, 40), status='completed').count(),
        '40-60': Interview.objects.filter(overall_score__range=(40, 60), status='completed').count(),
        '60-80': Interview.objects.filter(overall_score__range=(60, 80), status='completed').count(),
        '80-100': Interview.objects.filter(overall_score__gte=80, status='completed').count(),
    }
    
    # Readiness distribution
    readiness_data = Interview.objects.filter(
        status='completed'
    ).values('role_readiness').annotate(count=Count('id'))
    
    context = {
        'score_ranges': json.dumps(score_ranges),
        'readiness_data': json.dumps(list(readiness_data)),
    }
    return render(request, 'admin_panel/analytics.html', context)
