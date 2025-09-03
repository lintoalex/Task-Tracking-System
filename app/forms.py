from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from app.models import User, Submission, Batch, Task

User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=User.USER_ROLES)

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'password1', 'password2']


class BatchForm(forms.ModelForm):
    class Meta:
        model = Batch
        fields = ['name', 'faculty', 'students']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'faculty': forms.Select(attrs={'class': 'form-select'}),
            'students': forms.SelectMultiple(attrs={'class': 'form-select'}),
        }


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'batch', 'created_by', 'due_date']


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['github_link', 'screenshot']


