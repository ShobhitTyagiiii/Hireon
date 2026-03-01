from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, EDUCATION_CHOICES


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'placeholder': 'First Name', 'class': 'form-input'}))
    last_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'placeholder': 'Last Name', 'class': 'form-input'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'Email Address', 'class': 'form-input'}))
    education_level = forms.ChoiceField(choices=[('', 'Select Education Level')] + list(EDUCATION_CHOICES), required=False, widget=forms.Select(attrs={'class': 'form-input'}))
    years_of_experience = forms.FloatField(min_value=0, max_value=50, required=False, initial=0, widget=forms.NumberInput(attrs={'placeholder': '0', 'class': 'form-input', 'step': '0.5'}))
    skills = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Python, JavaScript, SQL...', 'class': 'form-input'}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password', 'class': 'form-input'}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password', 'class': 'form-input'}))

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'education_level', 'years_of_experience', 'skills', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Email Address', 'class': 'form-input', 'autofocus': True}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password', 'class': 'form-input'}))


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'education_level', 'years_of_experience', 'skills', 'bio', 'profile_picture']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input'}),
            'education_level': forms.Select(attrs={'class': 'form-input'}),
            'years_of_experience': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.5'}),
            'skills': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Python, JavaScript, SQL...'}),
            'bio': forms.Textarea(attrs={'class': 'form-input', 'rows': 4}),
        }
