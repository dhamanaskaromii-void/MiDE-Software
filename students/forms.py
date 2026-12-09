
from django import forms
from django.contrib.auth import get_user_model
from .models import Student

User = get_user_model()


class StudentForm(forms.ModelForm):

    username = forms.CharField(
        max_length=150,
        label="Student Username"
    )

    password = forms.CharField(
        min_length=8,
        label="Initial Password",
        widget=forms.PasswordInput()
    )

    class Meta:
        model = Student

        exclude = [
            'student_id',
            'user',
            'created_at',
            'updated_at',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'address': forms.Textarea(
                attrs={'rows': 3}
            ),
            'percentage': forms.NumberInput(
                attrs={
                    'min': '0',
                    'max': '100',
                    'step': '0.01'
                }
            ),
        }

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "This username is already taken."
            )

        return username
