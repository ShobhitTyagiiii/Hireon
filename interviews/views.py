from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.contrib import messages
from django.views.decorators.http import require_POST
import json

from .models import (
    Interview,
    InterviewMessage,
    COMPANY_CHOICES,
    STAGE_CHOICES,
    DIFFICULTY_CHOICES,
    STAGE_QUESTION_COUNTS
)
from .ai_service import ai_service
from .pdf_service import generate_interview_pdf


# ================================
# DASHBOARD
# ================================
@login_required
def dashboard(request):
    user = request.user
    interviews = user.interviews.all()
    completed = interviews.filter(status='completed')

    context = {
        'total_interviews': interviews.count(),
        'completed_count': completed.count(),
        'avg_score': user.get_avg_score(),
        'recent_interviews': interviews[:6],
        'score_data': json.dumps([
            {'date': str(i.completed_at)[:10], 'score': i.overall_score}
            for i in completed if i.overall_score
        ]),
    }
    return render(request, 'interviews/dashboard.html', context)


# ================================
# SETUP
# ================================
@login_required
def setup_interview(request):
    if request.method == 'POST':
        company = request.POST.get('company')
        job_role = request.POST.get('job_role', '').strip()
        hiring_stage = request.POST.get('hiring_stage')
        difficulty = request.POST.get('difficulty')
        interview_type = request.POST.get('interview_type', 'text')

        if not all([company, job_role, hiring_stage, difficulty]):
            messages.error(request, 'Please fill all fields')
            return redirect('setup_interview')

        interview = Interview.objects.create(
            user=request.user,
            company=company,
            job_role=job_role,
            hiring_stage=hiring_stage,
            difficulty=difficulty,
            interview_type=interview_type,
            total_questions=STAGE_QUESTION_COUNTS.get(hiring_stage, 5),
            status='pending',
        )

        return redirect('interview_room', pk=interview.pk)

    roles = [
        "Software Engineer", "Data Analyst", "Product Manager",
        "Data Scientist", "DevOps Engineer", "Frontend Developer",
        "Backend Developer", "Full Stack Developer", "ML Engineer",
        "Business Analyst", "HR Manager",
    ]

    return render(request, 'interviews/setup.html', {
        'companies': COMPANY_CHOICES,
        'stages': STAGE_CHOICES,
        'difficulties': DIFFICULTY_CHOICES,
        'roles': roles,
    })


# ================================
# INTERVIEW ROOM
# ================================
@login_required
def interview_room(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)

    if interview.status == 'completed':
        return redirect('interview_report', pk=pk)

    # Start interview
    if interview.status == 'pending':
        interview.status = 'in_progress'
        interview.started_at = timezone.now()
        interview.save()

        first_question = ai_service.get_ai_response(interview, request.user)

        InterviewMessage.objects.create(
            interview=interview,
            role='ai',
            content=first_question,
            question_number=0,
        )

    messages_qs = interview.messages.all().order_by('timestamp')

    progress = int((interview.current_question_index / interview.total_questions) * 100)

    return render(request, 'interviews/room.html', {
        'interview': interview,
        'messages': messages_qs,
        'progress': min(progress, 100),
    })


# ================================
# SEND MESSAGE (CHAT API)
# ================================
@login_required
@require_POST
def send_message(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)

    if interview.status != 'in_progress':
        return JsonResponse({'error': 'Interview not active'}, status=400)

    data = json.loads(request.body)
    user_message = data.get('message', '').strip()

    if not user_message:
        return JsonResponse({'error': 'Empty message'}, status=400)

    # Save user message
    InterviewMessage.objects.create(
        interview=interview,
        role='user',
        content=user_message,
        question_number=interview.current_question_index,
    )

    # Increment question
    interview.current_question_index += 1
    interview.save()

    # Get AI response
    ai_response = ai_service.get_ai_response(interview, request.user, user_message)

    is_complete = "INTERVIEW_COMPLETE" in ai_response
    ai_response = ai_response.replace("INTERVIEW_COMPLETE", "").strip()

    # Save AI message
    InterviewMessage.objects.create(
        interview=interview,
        role='ai',
        content=ai_response,
        question_number=interview.current_question_index,
    )

    # ================================
    # COMPLETE INTERVIEW
    # ================================
    if is_complete:
        evaluation = ai_service.generate_evaluation(interview)

        interview.status = 'completed'
        interview.completed_at = timezone.now()
        interview.overall_score = evaluation.get('overall_score')
        interview.save()

        return JsonResponse({
            'ai_message': ai_response,
            'is_complete': True,
            'redirect_url': f'/dashboard/report/{pk}/'
        })

    progress = int((interview.current_question_index / interview.total_questions) * 100)

    return JsonResponse({
        'ai_message': ai_response,
        'is_complete': False,
        'progress': min(progress, 100),
        'question_number': interview.current_question_index,
    })


# ================================
# REPORT
# ================================
@login_required
def interview_report(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)

    if interview.status != 'completed':
        return redirect('interview_room', pk=pk)

    return render(request, 'interviews/report.html', {
        'interview': interview,
        'report': interview.report_data or {},
        'messages': interview.messages.all(),
    })


# ================================
# PDF
# ================================
@login_required
def download_report_pdf(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)

    pdf = generate_interview_pdf(interview)

    return HttpResponse(pdf.getvalue(), content_type='application/pdf')


# ================================
# HISTORY
# ================================
@login_required
def interview_history(request):
    return render(request, 'interviews/history.html', {
        'interviews': request.user.interviews.all()
    })


# ================================
# ABANDON
# ================================
@login_required
def abandon_interview(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)

    if interview.status == 'in_progress':
        interview.status = 'completed'
        interview.save()

    return redirect('dashboard')