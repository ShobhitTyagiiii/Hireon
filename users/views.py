from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import SignUpForm, ProfileUpdateForm
from .resume_parser import extract_resume_text

User = get_user_model()


def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    companies = ['Amazon', 'Google', 'Microsoft', 'Meta', 'Apple', 'Netflix',
                 'Infosys', 'TCS', 'Wipro', 'IBM', 'Uber', 'Accenture']
    return render(request, 'users/landing.html', {'companies': companies})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'🎉 Welcome to Hireon, {user.first_name}! Your account has been created successfully.')
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, error)
                    else:
                        messages.error(request, f'{field.replace("_", " ").title()}: {error}')
    else:
        form = SignUpForm()

    features = [
        'Realistic AI interviewers for 50+ companies',
        'Detailed performance reports & scoring',
        'Question-by-question feedback',
        'Personalized improvement roadmap',
        'Unlimited practice sessions',
    ]
    return render(request, 'users/signup.html', {'form': form, 'features': features})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    error_message = None

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        if not email or not password:
            error_message = 'Please enter both email and password.'
        else:
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', '')
                return redirect(next_url if next_url else 'dashboard')
            else:
                if User.objects.filter(email=email).exists():
                    error_message = 'Incorrect password. Please try again.'
                else:
                    error_message = 'No account found with this email. Please sign up first.'

    return render(request, 'users/login.html', {'error_message': error_message})


def logout_view(request):
    logout(request)
    return redirect('landing')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'users/profile.html', {'form': form})


@login_required
def upload_resume(request):
    """Handle resume upload from dashboard — extracts and caches text immediately."""
    if request.method == 'POST' and request.FILES.get('resume'):
        resume_file = request.FILES['resume']

        # Validate file type
        name = resume_file.name.lower()
        if not (name.endswith('.pdf') or name.endswith('.docx') or name.endswith('.txt')):
            messages.error(request, 'Please upload a PDF, DOCX, or TXT file.')
            return redirect('dashboard')

        # Validate file size (max 5MB)
        if resume_file.size > 5 * 1024 * 1024:
            messages.error(request, 'File too large. Please upload a resume under 5MB.')
            return redirect('dashboard')

        user = request.user

        # Delete old resume if exists
        if user.resume:
            try:
                user.resume.delete(save=False)
            except Exception:
                pass

        # Save new file
        user.resume = resume_file
        user.save()

        # Extract text and cache it
        try:
            text = extract_resume_text(user.resume)
            user.resume_text = text
            user.save(update_fields=['resume_text'])

            if text and not text.startswith('['):
                messages.success(request, '✅ Resume uploaded! AI will now tailor questions to your experience.')
            else:
                messages.warning(request, '⚠️ Resume uploaded but text could not be extracted. Install pypdf: pip install pypdf')
        except Exception as e:
            messages.warning(request, f'Resume saved but could not parse text: {e}')

    else:
        messages.error(request, 'No file selected.')

    return redirect('dashboard')


@login_required
def delete_resume(request):
    """Remove uploaded resume."""
    if request.method == 'POST':
        user = request.user
        if user.resume:
            try:
                user.resume.delete(save=False)
            except Exception:
                pass
            user.resume = None
            user.resume_text = ''
            user.save(update_fields=['resume', 'resume_text'])
            messages.success(request, 'Resume removed.')
        return redirect('dashboard')
    return redirect('dashboard')