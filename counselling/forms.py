from django import forms
from django.contrib.auth import get_user_model

from students.models import Student
from .models import CounsellingSession

User = get_user_model()


class CounsellingSessionForm(forms.ModelForm):

    class Meta:
        model = CounsellingSession

        fields = [
            'student',
            'counsellor',
            'scheduled_date',
            'scheduled_time',
            'duration_minutes',
            'mode',
            'location',
            'status',
            'discussion_notes',
            'guidance_provided',
            'outcome',
            'follow_up_date',
        ]

        widgets = {
            'student': forms.Select(attrs={
                'class': 'form-select'
            }),

            'counsellor': forms.Select(attrs={
                'class': 'form-select'
            }),

            'scheduled_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),

            'scheduled_time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-control'
            }),

            'duration_minutes': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),

            'mode': forms.Select(attrs={
                'class': 'form-select'
            }),

            'location': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'status': forms.Select(attrs={
                'class': 'form-select'
            }),

            'discussion_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4
            }),

            'guidance_provided': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4
            }),

            'outcome': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),

            'follow_up_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['student'].queryset = Student.objects.all().order_by('full_name')

        self.fields['counsellor'].queryset = User.objects.filter(
            role='COUNSELLOR',
            is_active=True
        ).order_by('first_name', 'username')