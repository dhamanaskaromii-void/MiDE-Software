from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404
from notifications.services import notify_student
from accounts.decorators import role_required
from students.models import Student
from django.urls import reverse
from .models import AdmissionApplication
from .forms import AdmissionApplicationForm


def get_allowed_applications(user):
    applications = AdmissionApplication.objects.select_related(
        'student',
        'course',
        'course__college',
        'created_by'
    )

    if user.role == 'ADMIN':
        return applications

    if user.role == 'COUNSELLOR':
        return applications.filter(
            student__assigned_counsellor=user
        )

    if user.role == 'STUDENT':
        return applications.filter(
            student__user=user
        )

    raise PermissionDenied


@login_required
@role_required('ADMIN', 'COUNSELLOR', 'STUDENT')
def application_list(request):

    applications = get_allowed_applications(request.user)

    context = {
        'applications': applications,
        'total_applications': applications.count(),
        'submitted_applications': applications.filter(
            status='SUBMITTED'
        ).count(),
        'under_review_applications': applications.filter(
            status='UNDER_REVIEW'
        ).count(),
        'admitted_applications': applications.filter(
            status='ADMITTED'
        ).count(),
    }

    return render(
        request,
        'admissions/application_list.html',
        context
    )


@login_required
@role_required('ADMIN', 'COUNSELLOR', 'STUDENT')
def application_create(request):

    form = AdmissionApplicationForm(
        request.POST or None,
        user=request.user
    )

    if request.method == 'POST' and form.is_valid():

        application = form.save(commit=False)

        if request.user.role == 'STUDENT':

            student = Student.objects.filter(
                user=request.user
            ).first()

            if not student:
                raise PermissionDenied

            application.student = student

        application.created_by = request.user

        application.save()

        messages.success(
            request,
            'Admission application created successfully.'
        )

        return redirect(
            'application_detail',
            pk=application.pk
        )

    return render(
        request,
        'admissions/application_form.html',
        {
            'form': form,
            'page_title': 'Create Admission Application'
        }
    )


@login_required
@role_required('ADMIN', 'COUNSELLOR', 'STUDENT')
def application_detail(request, pk):

    application = get_object_or_404(
        get_allowed_applications(request.user),
        pk=pk
    )

    return render(
        request,
        'admissions/application_detail.html',
        {'application': application}
    )


@login_required
@role_required('ADMIN', 'COUNSELLOR')
def application_update(request, pk):

    application = get_object_or_404(
        get_allowed_applications(request.user),
        pk=pk
    )

    form = AdmissionApplicationForm(
        request.POST or None,
        instance=application,
        user=request.user
    )

    if request.method == 'POST' and form.is_valid():

        # Store the previous status
        old_status = application.status

        updated_application = form.save(commit=False)

        updated_application.student = application.student
        updated_application.save()

        # Notify student only when status changes
        if old_status != updated_application.status:

            notify_student(
                updated_application.student,
                'Admission Application Status Updated',
                (
                    f'Your admission application '
                    f'{updated_application.application_id} '
                    f'for {updated_application.course.name} '
                    f'is now '
                    f'{updated_application.get_status_display()}.'
                ),
                'ADMISSION',
                reverse(
                    'application_detail',
                    args=[updated_application.pk]
                )
            )

        messages.success(
            request,
            'Admission application updated successfully.'
        )

        return redirect(
            'application_detail',
            pk=application.pk
        )

    return render(
        request,
        'admissions/application_form.html',
        {
            'form': form,
            'page_title': 'Update Admission Application'
        }
    )