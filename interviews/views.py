from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.contrib import messages
from django.views.decorators.http import require_POST
import json

from .models import Interview, InterviewMessage, COMPANY_CHOICES, STAGE_CHOICES, DIFFICULTY_CHOICES, STAGE_QUESTION_COUNTS
from .ai_service import ai_service
from .pdf_service import generate_interview_pdf


@login_required
def dashboard(request):
    user = request.user
    interviews = user.interviews.all()
    completed = interviews.filter(status='completed')
    
    # Stats
    total_interviews = interviews.count()
    completed_count = completed.count()
    avg_score = user.get_avg_score()
    
    # Recent interviews
    recent_interviews = interviews[:6]
    
    # Score trend for chart
    score_data = list(completed.order_by('completed_at').values_list('completed_at', 'overall_score')[:10])
    
    context = {
        'user': user,
        'total_interviews': total_interviews,
        'completed_count': completed_count,
        'avg_score': avg_score,
        'recent_interviews': recent_interviews,
        'score_data': json.dumps([{'date': str(d[0])[:10], 'score': d[1]} for d in score_data if d[1]]),
    }
    return render(request, 'interviews/dashboard.html', context)


@login_required
def setup_interview(request):
    if request.method == 'POST':
        company = request.POST.get('company')
        custom_company = request.POST.get('custom_company', '')
        job_role = request.POST.get('job_role', '').strip()
        hiring_stage = request.POST.get('hiring_stage')
        difficulty = request.POST.get('difficulty')
        interview_type = request.POST.get('interview_type', 'text')
        
        if not all([company, job_role, hiring_stage, difficulty]):
            messages.error(request, 'Please fill in all required fields.')
            return redirect('setup_interview')
        
        interview = Interview.objects.create(
            user=request.user,
            company=company,
            custom_company=custom_company if company == 'custom' else '',
            job_role=job_role,
            hiring_stage=hiring_stage,
            difficulty=difficulty,
            interview_type=interview_type,
            total_questions=STAGE_QUESTION_COUNTS.get(hiring_stage, 10),
            status='setup',
        )
        
        return redirect('interview_room', pk=interview.pk)
    
    context = {
        'companies': COMPANY_CHOICES,
        'stages': STAGE_CHOICES,
        'difficulties': DIFFICULTY_CHOICES,
    }
    return render(request, 'interviews/setup.html', context)


@login_required
def interview_room(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)
    
    if interview.status == 'completed':
        return redirect('interview_report', pk=pk)
    
    if interview.status in ('setup', 'in_progress'):
        if interview.status == 'setup':
            interview.status = 'in_progress'
            interview.started_at = timezone.now()
            interview.save()
            
            # Get AI opening message
            ai_response = ai_service.get_ai_response(interview, request.user)
            InterviewMessage.objects.create(
                interview=interview,
                role='ai',
                content=ai_response,
                question_number=0,
                is_question=True,
            )
        
        messages_qs = interview.messages.all()
        context = {
            'interview': interview,
            'messages': messages_qs,
            'progress': min(100, int((interview.current_question_index / interview.total_questions) * 100)),
        }
        return render(request, 'interviews/room.html', context)
    
    return redirect('dashboard')


@login_required
@require_POST
def send_message(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)
    
    if interview.status != 'in_progress':
        return JsonResponse({'error': 'Interview not in progress'}, status=400)
    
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
    
    # Update question index
    interview.current_question_index += 1
    interview.save()
    
    # Get AI response
    ai_response = ai_service.get_ai_response(interview, request.user, user_message)
    
    # Check if interview is complete
    is_complete = 'INTERVIEW_COMPLETE' in ai_response
    if is_complete:
        ai_response = ai_response.replace('INTERVIEW_COMPLETE', '').strip()
    
    # Save AI response
    InterviewMessage.objects.create(
        interview=interview,
        role='ai',
        content=ai_response,
        question_number=interview.current_question_index,
        is_question=not is_complete,
    )
    
    if is_complete:
        # Generate evaluation
        evaluation = ai_service.generate_evaluation(interview)
        
        interview.status = 'completed'
        interview.completed_at = timezone.now()
        interview.overall_score = evaluation.get('overall_score')
        interview.technical_score = evaluation.get('technical_score')
        interview.communication_score = evaluation.get('communication_score')
        interview.problem_solving_score = evaluation.get('problem_solving_score')
        interview.confidence_score = evaluation.get('confidence_score')
        interview.role_readiness = evaluation.get('role_readiness', '')
        interview.report_data = evaluation
        interview.save()
    
    progress = min(100, int((interview.current_question_index / interview.total_questions) * 100))
    
    return JsonResponse({
        'ai_message': ai_response,
        'is_complete': is_complete,
        'progress': progress,
        'question_number': interview.current_question_index,
        'redirect_url': f'/dashboard/report/{pk}/' if is_complete else None,
    })


@login_required
def interview_report(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)
    
    if interview.status != 'completed':
        return redirect('interview_room', pk=pk)
    
    report = interview.report_data or {}
    messages_qs = interview.messages.filter(role__in=['ai', 'user'])
    
    context = {
        'interview': interview,
        'report': report,
        'messages': messages_qs,
        'strengths': report.get('strengths', []),
        'weaknesses': report.get('weaknesses', []),
        'improvement_areas': report.get('key_improvement_areas', []),
        'recommended_skills': report.get('recommended_skills', []),
        'question_feedback': report.get('question_feedback', []),
    }
    return render(request, 'interviews/report.html', context)


@login_required
def download_report_pdf(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)
    
    if interview.status != 'completed':
        messages.error(request, 'Interview not completed yet.')
        return redirect('dashboard')
    
    pdf_buffer = generate_interview_pdf(interview)
    
    response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="hireon_report_{interview.pk}.pdf"'
    return response


@login_required
def interview_history(request):
    interviews = request.user.interviews.all()
    context = {'interviews': interviews}
    return render(request, 'interviews/history.html', context)


@login_required
def abandon_interview(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)
    if interview.status == 'in_progress':
        interview.status = 'abandoned'
        interview.save()
    return redirect('dashboard')
