from django import forms
from .models import College, Course


class CollegeForm(forms.ModelForm):

    class Meta:
        model = College

        fields = [
            'name',
            'institute_code',
            'college_type',
            'city',
            'district',
            'state',
            'address',
            'website',
            'contact_email',
            'contact_phone',
            'description',
            'is_active',
        ]

        labels = {
            'name': 'College Name',
            'institute_code': 'Institute Code',
            'college_type': 'College Type',
            'city': 'City',
            'district': 'District',
            'state': 'State',
            'address': 'Full Address',
            'website': 'Official Website',
            'contact_email': 'Contact Email',
            'contact_phone': 'Contact Phone',
            'description': 'College Description',
            'is_active': 'Active Status',
        }

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter college name'
            }),

            'institute_code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter institute code'
            }),

            'college_type': forms.Select(attrs={
                'class': 'form-control'
            }),

            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter city'
            }),

            'district': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter district'
            }),

            'state': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter state'
            }),

            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter complete address'
            }),

            'website': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com'
            }),

            'contact_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address'
            }),

            'contact_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter contact number'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter college description'
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def clean_institute_code(self):
        code = self.cleaned_data['institute_code'].strip()

        existing = College.objects.filter(
            institute_code__iexact=code
        )

        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)

        if existing.exists():
            raise forms.ValidationError(
                'This institute code already exists.'
            )

        return code


class CourseForm(forms.ModelForm):

    class Meta:
        model = Course

        exclude = [
            'created_at',
            'updated_at',
        ]

    def clean(self):

        cleaned_data = super().clean()

        college = cleaned_data.get('college')
        course_code = cleaned_data.get('course_code')

        if college and course_code:

            existing_course = Course.objects.filter(
                college=college,
                course_code__iexact=course_code
            ).exclude(
                pk=self.instance.pk
            )

            if existing_course.exists():

                self.add_error(
                    'course_code',
                    'This course code already exists in this college.'
                )

        return cleaned_data