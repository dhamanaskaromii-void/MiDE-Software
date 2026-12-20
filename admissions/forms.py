from django import forms

from .models import AdmissionApplication
from students.models import Student
from colleges.models import Course


class AdmissionApplicationForm(forms.ModelForm):

    class Meta:
        model = AdmissionApplication
        fields = [
            'student',
            'course',
            'academic_year',
            'status',
            'remarks',
        ]

        widgets = {
            'academic_year': forms.TextInput(attrs={
                'placeholder': '2026-27'
            }),
            'remarks': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Additional admission remarks...'
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['course'].queryset = Course.objects.filter(
            is_active=True,
            college__is_active=True
        ).select_related('college')

        if user and user.role == 'STUDENT':
            student = Student.objects.filter(user=user).first()

            self.fields.pop('student')

            if student:
                self.student = student

            self.fields.pop('status')
        else:
            self.fields['student'].queryset = Student.objects.all()

            if user and user.role == 'COUNSELLOR':
                self.fields['student'].queryset = Student.objects.filter(
                    assigned_counsellor=user
                )