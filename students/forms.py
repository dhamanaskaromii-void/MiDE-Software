
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from core.validators import validate_indian_mobile, validate_optional_email

from colleges.models import Course
from .models import Student, StudentCoursePreference

User = get_user_model()


class StudentForm(forms.ModelForm):

    create_login = forms.BooleanField(
        required=False,
        initial=False,
        label="Create Student Login Account"
    )

    username = forms.CharField(
        max_length=150,
        required=False,
        label="Student Username"
    )

    password = forms.CharField(
        min_length=8,
        required=False,
        label="Initial Password",
        widget=forms.PasswordInput(),
        validators=[validate_password]
    )

    # Explicitly declare the field because it is excluded in Meta.
    assigned_counsellor = forms.ModelChoiceField(
        queryset=User.objects.none(),
        required=False,
        label="Assign Counsellor"
    )

    class Meta:
        model = Student

        exclude = [
            'student_id',
            'user',
            'assigned_counsellor',
            'status',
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

    def __init__(self, *args, **kwargs):

        self.request_user = kwargs.pop('request_user', None)

        super().__init__(*args, **kwargs)

        # Only active counsellors can be assigned.
        self.fields['assigned_counsellor'].queryset = (
            User.objects.filter(
                role='COUNSELLOR',
                is_active=True
            )
        )

        # Counsellors cannot assign students to other counsellors.
        if (
            self.request_user
            and self.request_user.role == 'COUNSELLOR'
        ):
            self.fields.pop('assigned_counsellor')

    def clean_email(self):
        return validate_optional_email(self.cleaned_data.get('email', ''))

    def clean_phone(self):
        return validate_indian_mobile(self.cleaned_data.get('phone', ''))

    def clean_username(self):

        username = self.cleaned_data.get('username')

        if self.cleaned_data.get('create_login'):

            if not username:
                raise forms.ValidationError(
                    "Username is required when creating a login."
                )

            if User.objects.filter(username=username).exists():
                raise forms.ValidationError(
                    "This username is already taken."
                )

        return username

    def clean(self):

        cleaned_data = super().clean()

        create_login = cleaned_data.get('create_login')
        password = cleaned_data.get('password')

        if create_login and not password:
            self.add_error(
                'password',
                "Password is required when creating a login."
            )

        return cleaned_data


class StudentProfileForm(forms.ModelForm):

    class Meta:
        model = Student

        exclude = [
            'student_id',
            'user',
            'assigned_counsellor',
            'status',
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

    def clean_email(self):
        return validate_optional_email(self.cleaned_data.get('email', ''))

    def clean_phone(self):
        return validate_indian_mobile(self.cleaned_data.get('phone', ''))



class StudentCoursePreferenceForm(forms.ModelForm):

    class Meta:
        model = StudentCoursePreference

        fields = [
            'course',
            'preference_order',
        ]

        labels = {
            'course': 'Select Course',
            'preference_order': 'Preference Priority',
        }

        widgets = {
            'course': forms.Select(
                attrs={'class': 'form-control'}
            ),
            'preference_order': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': 1,
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['course'].queryset = (
            Course.objects.filter(
                is_active=True,
                college__is_active=True
            ).select_related('college')
        )
