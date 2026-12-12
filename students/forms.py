from colleges.models import Course 
from django import forms
from django.contrib.auth import get_user_model
from .models import Student, StudentCoursePreference, StudentCoursePreference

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


class StudentProfileForm(forms.ModelForm):

    class Meta:
        model = Student

        exclude = [
            'student_id',
            'user',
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
        
        
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '')

        # Remove common formatting characters
        phone = (
            phone.strip()
            .replace(" ", "")
            .replace("-", "")
            .replace("(", "")
            .replace(")", "")
        )

        # Handle Indian country code
        if phone.startswith("+91"):
            phone = phone[3:]
        elif phone.startswith("91") and len(phone) == 12:
            phone = phone[2:]

        # Validate 10-digit mobile number
        if not phone.isdigit() or len(phone) != 10:
            raise forms.ValidationError(
                "Enter a valid 10-digit Indian mobile number."
            )

        if phone[0] not in "6789":
            raise forms.ValidationError(
                "Mobile number must start with 6, 7, 8 or 9."
            )

        if len(set(phone)) == 1:
            raise forms.ValidationError(
                "Please enter a valid mobile number."
            )

        return phone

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
                attrs={
                    'class': 'form-control'
                }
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

        self.fields['course'].queryset = Course.objects.filter(
            is_active=True,
            college__is_active=True
        ).select_related('college')