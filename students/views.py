
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db import transaction
from colleges.models import College
from django.db import models
from accounts.decorators import role_required
from .forms import StudentForm, StudentProfileForm, StudentCoursePreferenceForm
from .models import Student, StudentCoursePreference
from notifications.utils import create_notification
User = get_user_model()



@login_required
@role_required('ADMIN', 'COUNSELLOR')
def register_student(request):

    if request.method == 'POST':

        form = StudentForm(
            request.POST,
            request_user=request.user
        )

        if form.is_valid():

            with transaction.atomic():

                student = form.save(commit=False)

                # Automatic counsellor assignment.
                if request.user.role == 'COUNSELLOR':
                    student.assigned_counsellor = request.user

                # Optional student login creation.
                if form.cleaned_data['create_login']:

                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        password=form.cleaned_data['password'],
                        role='STUDENT'
                    )

                    student.user = user

                else:
                    student.user = None

                student.save()

            # Notify the assigned counsellor.
            if (
                student.assigned_counsellor
                and student.assigned_counsellor != request.user
            ):
                create_notification(
                    recipient=student.assigned_counsellor,
                    title='New Student Assigned',
                    message=(
                        f'Student {student.full_name} '
                        f'has been assigned to you.'
                    ),
                    notification_type='STUDENT'
                )

            messages.success(
                request,
                f'Student {student.full_name} registered successfully.'
            )

            return redirect('register_student')

    else:

        form = StudentForm(
            request_user=request.user
        )

    return render(
        request,
        'students/register_student.html',
        {'form': form}
    )



@login_required
@role_required('STUDENT')
def student_profile(request):

    student = get_object_or_404(
        Student,
        user=request.user
    )


    # Calculate student profile completion

    profile_fields = [
        student.full_name,
        student.email,
        student.phone,
        student.date_of_birth,
        student.gender,
        student.address,
        student.city,
        student.state,
        student.pincode,
        student.guardian_name,
        student.guardian_phone,
        student.qualification,
        student.stream,
        student.passing_year,
        student.percentage,
        student.preferred_course,
    ]

    completed_fields = sum(
        1 for field in profile_fields
        if field is not None and str(field).strip() != ""
    )

    total_fields = len(profile_fields)

    profile_completion = round(
        (completed_fields / total_fields) * 100
    )


    # Identify missing profile information

    field_labels = {
        'full_name': 'Full Name',
        'email': 'Email Address',
        'phone': 'Contact Number',
        'date_of_birth': 'Date of Birth',
        'gender': 'Gender',
        'address': 'Address',
        'city': 'City',
        'state': 'State',
        'pincode': 'PIN Code',
        'guardian_name': 'Guardian Name',
        'guardian_phone': 'Guardian Phone',
        'qualification': 'Qualification',
        'stream': 'Academic Stream',
        'passing_year': 'Passing Year',
        'percentage': 'Academic Percentage',
        'preferred_course': 'Preferred Course',
    }

    missing_fields = []

    for field_name, label in field_labels.items():
        value = getattr(student, field_name)

        if value is None or str(value).strip() == '':
            missing_fields.append(label)



    if request.method == 'POST':
        form = StudentProfileForm(
            request.POST or None,
            instance=student
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your profile has been updated successfully.'
            )

            return redirect('student_profile')

    else:
        form = StudentProfileForm(instance=student)

    return render(
        request,
        'students/student_profile.html',
        {
            'student': student,
            'form': form,
            'profile_completion': profile_completion,
            'missing_fields': missing_fields,
            'active_page': 'profile'
        }
    )

@login_required
@role_required('STUDENT')
def student_course_preferences(request):

    student = get_object_or_404(
        Student,
        user=request.user
    )

    if request.method == 'POST':

        form = StudentCoursePreferenceForm(request.POST)

        if form.is_valid():

            course = form.cleaned_data['course']

            existing_preference = StudentCoursePreference.objects.filter(
                student=student,
                course=course
            ).exists()

            if existing_preference:

                messages.warning(
                    request,
                    "You have already selected this course."
                )

            else:

                preference = form.save(commit=False)

                preference.student = student

                preference.save()

                messages.success(
                    request,
                    "Course preference added successfully!"
                )

                return redirect('student_course_preferences')

    else:

        form = StudentCoursePreferenceForm()

    preferences = StudentCoursePreference.objects.filter(
        student=student
    ).select_related(
        'course',
        'course__college'
    )

    context = {
        'form': form,
        'preferences': preferences,
        'active_page': 'preferences',
    }

    return render(
        request,
        'students/course_preferences.html',
        context
    )

@login_required
@role_required('STUDENT')
def edit_course_preference(request, pk):
    student = get_object_or_404(Student, user=request.user)

    preference = get_object_or_404(
        StudentCoursePreference,
        pk=pk,
        student=student
    )

    if request.method == 'POST':
        form = StudentCoursePreferenceForm(
            request.POST,
            instance=preference
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Course preference updated successfully!"
            )
            return redirect('student_course_preferences')

    else:
        form = StudentCoursePreferenceForm(instance=preference)

    return render(
        request,
        'students/edit_course_preference.html',
        {
            'form': form,
            'preference': preference,
            'active_page': 'preferences'
        }
    )

@login_required
@role_required('STUDENT')
def delete_course_preference(request, pk):

    if request.method != 'POST':
        return redirect('student_course_preferences')

    student = get_object_or_404(
        Student,
        user=request.user
    )

    preference = get_object_or_404(
        StudentCoursePreference,
        pk=pk,
        student=student
    )

    preference.delete()

    messages.success(
        request,
        "Course preference deleted successfully!"
    )

    return redirect('student_course_preferences')

@login_required
@role_required('STUDENT')
def student_college_explorer(request):
    """
    Student-facing college explorer.
    Displays active colleges and their active courses.
    """

    from django.db.models import Q, Prefetch
    from colleges.models import College, Course

    # Get active colleges.
    colleges = College.objects.filter(
        is_active=True
    )

    # Search filters.
    search_query = request.GET.get('q', '').strip()
    course_level = request.GET.get('level', '').strip()
    college_type = request.GET.get('type', '').strip()

    if search_query:
        colleges = colleges.filter(
            Q(name__icontains=search_query) |
            Q(city__icontains=search_query) |
            Q(district__icontains=search_query) |
            Q(courses__name__icontains=search_query,
              courses__is_active=True)
        ).distinct()

    if course_level:
        colleges = colleges.filter(
            courses__is_active=True,
            courses__level=course_level
        ).distinct()

    if college_type:
        colleges = colleges.filter(
            college_type=college_type
        )

    # Prefetch active courses only ONCE.
    colleges = colleges.prefetch_related(
        Prefetch(
            'courses',
            queryset=Course.objects.filter(is_active=True)
        )
    )

    context = {
        'colleges': colleges,
        'search_query': search_query,
        'selected_level': course_level,
        'selected_type': college_type,
        'total_colleges': colleges.count(),
        'active_page': 'colleges',
    }

    return render(
        request,
        'students/college_explorer.html',
        context
    )

@login_required
@role_required('STUDENT')
def career_guidance(request):
    """
    Displays general career guidance and available courses.
    """

    from colleges.models import Course

    courses = Course.objects.filter(
        is_active=True,
        college__is_active=True
    ).select_related('college')

    career_paths = [
        {
            'title': 'Engineering & Technology',
            'description': 'Explore engineering, technology, design and development careers.',
            'careers': [
                'Software Developer',
                'Mechanical Engineer',
                'Civil Engineer',
                'Electrical Engineer',
                'Technology Consultant',
            ],
            'icon': '⚙',
        },
        {
            'title': 'Computer Science & IT',
            'description': 'Explore computing, software development and information technology.',
            'careers': [
                'Web Developer',
                'Software Engineer',
                'Database Administrator',
                'Cybersecurity Analyst',
                'IT Support Specialist',
            ],
            'icon': '💻',
        },
        {
            'title': 'Pharmacy & Healthcare',
            'description': 'Explore pharmaceutical education and healthcare opportunities.',
            'careers': [
                'Pharmacist',
                'Quality Control Analyst',
                'Drug Safety Associate',
                'Pharmaceutical Researcher',
                'Medical Representative',
            ],
            'icon': '⚕',
        },
        {
            'title': 'Management & Business',
            'description': 'Explore business operations, management and entrepreneurship.',
            'careers': [
                'Business Analyst',
                'Marketing Executive',
                'Operations Manager',
                'Entrepreneur',
                'Human Resources Executive',
            ],
            'icon': '▣',
        },
    ]

    context = {
        'career_paths': career_paths,
        'available_courses': courses,
        'total_courses': courses.count(),
        'active_page': 'career',
    }

    return render(
        request,
        'students/career_guidance.html',
        context
    )
