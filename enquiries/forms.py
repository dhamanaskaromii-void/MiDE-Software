from django import forms
from django.contrib.auth import get_user_model

from colleges.models import Course
from .models import Enquiry

User = get_user_model()


class EnquiryForm(forms.ModelForm):

    class Meta:
        model = Enquiry

        exclude = [
            'converted_student',
            'created_at',
            'updated_at',
        ]

        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter student name'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address'
            }),

            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter mobile number'
            }),

            'city': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'qualification': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'stream': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'passing_year': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 2026'
            }),

            'percentage': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '100',
                'step': '0.01'
            }),

            'preferred_course': forms.Select(attrs={
                'class': 'form-control'
            }),

            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),

            'status': forms.Select(attrs={
                'class': 'form-control'
            }),

            'assigned_to': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['preferred_course'].queryset = (
            Course.objects.filter(
                is_active=True,
                college__is_active=True
            ).select_related('college')
        )

        self.fields['assigned_to'].queryset = User.objects.filter(
            role='COUNSELLOR',
            is_active=True
        )

        self.fields['preferred_course'].required = False
        self.fields['assigned_to'].required = False