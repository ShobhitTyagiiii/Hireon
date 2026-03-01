from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import SignUpForm, ProfileUpdateForm

User = get_user_model()


def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    companies = ['Amazon', 'Google', 'Microsoft', 'Meta', 'Apple', 'Netflix', 'Infosys', 'TCS', 'Wipro', 'IBM', 'Uber', 'Accenture']
    return render(request, 'users/landing.html', {'companies': companies})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Log the user in immediately after signup
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'🎉 Welcome to Hireon, {user.first_name}! Your account has been created successfully.')
            return redirect('dashboard')
        else:
            # Show specific form errors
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
            # Authenticate using email directly
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', '')
                return redirect(next_url if next_url else 'dashboard')
            else:
                # Check if email exists to give helpful error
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