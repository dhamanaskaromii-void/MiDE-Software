from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.core.exceptions import PermissionDenied
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from notifications.utils import create_notification
from accounts.decorators import role_required
from accounts.models import User
from students.models import Student
from notifications.services import notify_student

from .models import CounsellingSession
from .forms import CounsellingSessionForm


def send_counselling_notification(student, title, message):
    notify_student(
        student=student,
        title=title,
        message=message,
        notification_type='COUNSELLING',
        link=reverse('notifications:notification_list')
    )

def send_counsellor_notification(counsellor, title, message):

    if not counsellor:
        return

    create_notification(
        recipient=counsellor,
        title=title,
        message=message,
        notification_type='COUNSELLING',
        link=reverse('counselling_list')
    )


@role_required('ADMIN', 'COUNSELLOR')
def counselling_list(request):

    sessions = CounsellingSession.objects.select_related(
        'student', 'counsellor', 'created_by'
    )

    if request.user.role == 'COUNSELLOR':
        sessions = sessions.filter(counsellor=request.user)

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '').strip()

    if search:
        sessions = sessions.filter(
            Q(student__full_name__icontains=search) |
            Q(student__student_id__icontains=search) |
            Q(student__phone__icontains=search) |
            Q(counsellor__username__icontains=search)
        )

    if status:
        sessions = sessions.filter(status=status)

    context = {
        'sessions': sessions,
        'search': search,
        'selected_status': status,
        'status_choices': CounsellingSession.STATUS_CHOICES,
    }

    if request.user.role == 'COUNSELLOR':
        template_name = 'counselling/counselling_list_counsellor.html'
    else:
        template_name = 'counselling/counselling_list.html'

    return render(request, template_name, context)


@role_required('ADMIN', 'COUNSELLOR')
def add_counselling_session(request):

    if request.user.role == 'COUNSELLOR':
        allowed_students = Student.objects.filter(
            assigned_counsellor=request.user
        ).order_by('full_name')
    else:
        allowed_students = Student.objects.all().order_by('full_name')

    student_id = request.GET.get('student') or request.POST.get('student')
    selected_student = None

    if student_id:
        selected_student = get_object_or_404(
            allowed_students,
            pk=student_id
        )

    initial = {}

    if selected_student:
        initial['student'] = selected_student

    if request.user.role == 'COUNSELLOR':
        initial['counsellor'] = request.user

    if request.method == 'POST':
        form = CounsellingSessionForm(
            request.POST,
            initial=initial
        )
    else:
        form = CounsellingSessionForm(initial=initial)

    form.fields['student'].queryset = allowed_students

    if request.user.role == 'COUNSELLOR':
        form.fields['counsellor'].queryset = User.objects.filter(
            pk=request.user.pk,
            role='COUNSELLOR',
            is_active=True
        )

    # PROCESS FORM ONLY AFTER POST
    if request.method == 'POST' and form.is_valid():

        session = form.save(commit=False)

        if request.user.role == 'COUNSELLOR':
            session.counsellor = request.user

        session.created_by = request.user
        session.save()

        # Notify assigned counsellor
        if (
            session.counsellor
            and session.counsellor != request.user
        ):
            send_counsellor_notification(
                session.counsellor,
                'New Counselling Session Assigned',
                (
                    f'A new counselling session with '
                    f'{session.student.full_name} '
                    f'has been scheduled for '
                    f'{session.scheduled_date:%d %b %Y} at '
                    f'{session.scheduled_time:%I:%M %p}.'
                )
            )

        # Notify student
        send_counselling_notification(
            session.student,
            'Counselling Session Scheduled',
            (
                f'Your counselling session is scheduled for '
                f'{session.scheduled_date:%d %b %Y} at '
                f'{session.scheduled_time:%I:%M %p}.'
            )
        )

        # Notify student about follow-up
        if session.follow_up_date:
            send_counselling_notification(
                session.student,
                'Counselling Follow-up Scheduled',
                (
                    f'Your next follow-up is scheduled for '
                    f'{session.follow_up_date:%d %b %Y}.'
                )
            )

        messages.success(
            request,
            'Counselling session scheduled successfully.'
        )

        return redirect('counselling_list')

    if request.user.role == 'COUNSELLOR':
        template_name = 'counselling/counselling_form_counsellor.html'
    else:
        template_name = 'counselling/counselling_form.html'

    return render(
        request,
        template_name,
        {
            'form': form,
            'page_title': 'Schedule Counselling Session'
        }
    )




@role_required('ADMIN', 'COUNSELLOR')
def edit_counselling_session(request, pk):

    session = get_object_or_404(
        CounsellingSession.objects.select_related(
            'student',
            'counsellor'
        ),
        pk=pk
    )

    # Counsellor ownership verification
    if request.user.role == 'COUNSELLOR':

        if session.counsellor_id != request.user.id:
            raise PermissionDenied

        allowed_students = Student.objects.filter(
            assigned_counsellor=request.user
        ).order_by('full_name')

    else:
        allowed_students = Student.objects.all().order_by('full_name')

    if request.method == 'POST':
        form = CounsellingSessionForm(
            request.POST,
            instance=session
        )
    else:
        form = CounsellingSessionForm(instance=session)

    form.fields['student'].queryset = allowed_students

    if request.user.role == 'COUNSELLOR':
        form.fields['counsellor'].queryset = User.objects.filter(
            pk=request.user.pk,
            role='COUNSELLOR',
            is_active=True
        )

    # PROCESS ONLY VALID POST REQUESTS
    if request.method == 'POST' and form.is_valid():

        old_student = session.student
        old_date = session.scheduled_date
        old_time = session.scheduled_time
        old_counsellor_id = session.counsellor_id
        old_status = session.status
        old_follow_up = session.follow_up_date

        updated_session = form.save(commit=False)

        if request.user.role == 'COUNSELLOR':
            updated_session.counsellor = request.user

        if updated_session.follow_up_date != old_follow_up:
            updated_session.follow_up_completed = False

        updated_session.save()

        # Notify newly assigned counsellor
        if (
            updated_session.counsellor
            and updated_session.counsellor_id != old_counsellor_id
            and updated_session.counsellor != request.user
        ):
            send_counsellor_notification(
                updated_session.counsellor,
                'Counselling Session Assigned',
                (
                    f'A counselling session with '
                    f'{updated_session.student.full_name} '
                    f'has been assigned to you for '
                    f'{updated_session.scheduled_date:%d %b %Y} at '
                    f'{updated_session.scheduled_time:%I:%M %p}.'
                )
            )

        # Notify existing/new counsellor about changes
        if (
            updated_session.counsellor
            and updated_session.counsellor != request.user
        ):

            if (
                old_status != 'CANCELLED'
                and updated_session.status == 'CANCELLED'
            ):
                send_counsellor_notification(
                    updated_session.counsellor,
                    'Counselling Session Cancelled',
                    (
                        f'The counselling session with '
                        f'{updated_session.student.full_name} '
                        f'has been cancelled.'
                    )
                )

            elif (
                old_date != updated_session.scheduled_date
                or old_time != updated_session.scheduled_time
            ):
                send_counsellor_notification(
                    updated_session.counsellor,
                    'Counselling Session Rescheduled',
                    (
                        f'The counselling session with '
                        f'{updated_session.student.full_name} '
                        f'has been rescheduled to '
                        f'{updated_session.scheduled_date:%d %b %Y} at '
                        f'{updated_session.scheduled_time:%I:%M %p}.'
                    )
                )

        student = updated_session.student

        # Student cancellation notification
        if (
            old_status != 'CANCELLED'
            and updated_session.status == 'CANCELLED'
        ):
            send_counselling_notification(
                student,
                'Counselling Session Cancelled',
                (
                    'Your counselling session has been cancelled. '
                    'Please contact your counsellor for further information.'
                )
            )

        # Student rescheduling notification
        elif (
            old_date != updated_session.scheduled_date
            or old_time != updated_session.scheduled_time
        ):
            send_counselling_notification(
                student,
                'Counselling Session Rescheduled',
                (
                    f'Your counselling session has been rescheduled to '
                    f'{updated_session.scheduled_date:%d %b %Y} at '
                    f'{updated_session.scheduled_time:%I:%M %p}.'
                )
            )

        # Follow-up notifications
        if updated_session.follow_up_date != old_follow_up:

            if updated_session.follow_up_date:
                send_counselling_notification(
                    student,
                    'Follow-up Date Updated',
                    (
                        f'Your follow-up date is now '
                        f'{updated_session.follow_up_date:%d %b %Y}.'
                    )
                )

            elif old_follow_up:
                send_counselling_notification(
                    student,
                    'Follow-up Cancelled',
                    (
                        'Your previously scheduled counselling follow-up '
                        'has been removed.'
                    )
                )

        # Notify old student if session was reassigned
        if (
            old_student.pk != student.pk
            and old_student.user_id
        ):
            send_counselling_notification(
                old_student,
                'Counselling Session Updated',
                (
                    'A counselling session previously associated with '
                    'your record has been reassigned.'
                )
            )

        messages.success(
            request,
            'Counselling session updated successfully.'
        )

        return redirect('counselling_list')

    if request.user.role == 'COUNSELLOR':
        template_name = 'counselling/counselling_form_counsellor.html'
    else:
        template_name = 'counselling/counselling_form.html'

    return render(
        request,
        template_name,
        {
            'form': form,
            'page_title': 'Edit Counselling Session',
            'session': session,
        }
    )




@role_required('ADMIN', 'COUNSELLOR')
def counselling_detail(request, pk):

    session = get_object_or_404(
        CounsellingSession.objects.select_related(
            'student', 'counsellor', 'created_by'
        ),
        pk=pk
    )

    if (
        request.user.role == 'COUNSELLOR'
        and session.counsellor_id != request.user.id
    ):
        raise PermissionDenied

    if request.user.role == 'COUNSELLOR':
        template_name = 'counselling/counselling_detail_counsellor.html'
    else:
        template_name = 'counselling/counselling_detail.html'

    return render(
        request,
        template_name,
        {'session': session}
    )


@role_required('ADMIN', 'COUNSELLOR')
@require_POST
def complete_follow_up(request, pk):

    session = get_object_or_404(
        CounsellingSession.objects.select_related('student'),
        pk=pk
    )

    if (
        request.user.role == 'COUNSELLOR'
        and session.counsellor_id != request.user.id
    ):
        raise PermissionDenied

    if not session.follow_up_date:
        messages.error(request, 'This session has no scheduled follow-up.')

    elif session.follow_up_completed:
        messages.info(request, 'This follow-up is already completed.')

    else:
        session.follow_up_completed = True
        session.save(update_fields=[
            'follow_up_completed',
            'updated_at'
        ])

        send_counselling_notification(
            session.student,
            'Counselling Follow-up Completed',
            'Your counsellor has marked your scheduled follow-up as completed.'
        )

        messages.success(request, 'Follow-up marked as completed.')

    return redirect('counselling_detail', pk=session.pk)