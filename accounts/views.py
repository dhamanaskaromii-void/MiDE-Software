from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST
from notifications.models import UserNotification
from accounts.decorators import role_required
from accounts.forms import (
    CounsellorForm,
    CounsellorCreateForm,
    CounsellorPasswordForm,
    StudentRegistrationForm,
)
from students.models import Student
from enquiries.models import Enquiry
from counselling.models import CounsellingSession
from django.utils import timezone

User = get_user_model()


def register_account(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = StudentRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        from django.contrib.auth import login
        login(request, user)
        return redirect('student_dashboard')
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    return render(request, 'accounts/dashboard.html')


class RoleBasedLoginView(LoginView):

    def get_success_url(self):
        user = self.request.user

        if user.role == 'ADMIN':
            return reverse('admin_dashboard')

        elif user.role == 'STUDENT':
            return reverse('student_dashboard')

        elif user.role == 'COUNSELLOR':
            return reverse('counsellor_dashboard')

        return reverse('login')


# ---------------- ADMIN DASHBOARD ----------------

@role_required('ADMIN')
def admin_dashboard(request):

    enquiries = Enquiry.objects.all()

    context = {
        'total_enquiries': enquiries.count(),
        'new_enquiries': enquiries.filter(status='NEW').count(),
        'contacted_enquiries': enquiries.filter(status='CONTACTED').count(),
        'interested_enquiries': enquiries.filter(status='INTERESTED').count(),
        'converted_enquiries': enquiries.filter(status='CONVERTED').count(),
        'total_students': Student.objects.count(),
    }

    return render(
        request,
        'accounts/admin_dashboard.html',
        context
    )


# ---------------- STUDENT DASHBOARD ----------------
@role_required('STUDENT')
def student_dashboard(request):
    student = get_object_or_404(
        Student,
        user=request.user
    )

    notifications = UserNotification.objects.filter(
        recipient=request.user
    )

    context = {
        'student': student,
        'unread_notification_count': notifications.filter(
            is_read=False
        ).count(),
        'recent_notifications': notifications[:5],
    }

    return render(
        request,
        'accounts/student_dashboard.html',
        context
    )

# ---------------- COUNSELLOR DASHBOARD ----------------
@role_required('COUNSELLOR')
def counsellor_dashboard(request):

    today = timezone.localdate()

    enquiries = Enquiry.objects.filter(
        assigned_to=request.user
    )

    sessions = CounsellingSession.objects.filter(
        counsellor=request.user
    ).select_related('student')

    upcoming_sessions = sessions.filter(
        scheduled_date__gte=today,
        status='SCHEDULED'
    ).order_by('scheduled_date', 'scheduled_time')[:5]

    pending_follow_ups = sessions.filter(
        follow_up_date__isnull=False,
        follow_up_completed=False
    )

    context = {
        'total_enquiries': enquiries.count(),
        'new_enquiries': enquiries.filter(status='NEW').count(),
        'contacted_enquiries': enquiries.filter(status='CONTACTED').count(),
        'interested_enquiries': enquiries.filter(status='INTERESTED').count(),
        'converted_enquiries': enquiries.filter(status='CONVERTED').count(),

        'total_counselling_sessions': sessions.count(),

        'upcoming_sessions': upcoming_sessions,

        'pending_follow_up_count': pending_follow_ups.count(),

        'overdue_follow_up_count': pending_follow_ups.filter(
            follow_up_date__lt=today
        ).count(),

        'upcoming_follow_ups': pending_follow_ups.filter(
            follow_up_date__gte=today
        ).order_by('follow_up_date')[:5],
    }

    return render(
        request,
        'accounts/counsellor_dashboard.html',
        context
    )

# ==================================================
# COUNSELLOR MANAGEMENT
# ==================================================

@role_required('ADMIN')
def counsellor_list(request):

    counsellors = User.objects.filter(
        role='COUNSELLOR'
    ).order_by('-date_joined')

    search = request.GET.get('search', '').strip()

    if search:
        counsellors = counsellors.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )

    return render(
        request,
        'accounts/counsellor_list.html',
        {
            'counsellors': counsellors,
            'search': search,
        }
    )


@role_required('ADMIN')
def add_counsellor(request):

    if request.method == 'POST':
        form = CounsellorCreateForm(request.POST)

        if form.is_valid():
            counsellor = form.save(commit=False)

            counsellor.role = 'COUNSELLOR'
            counsellor.set_password(form.cleaned_data['password'])
            counsellor.save()

            messages.success(
                request,
                'Counsellor account created successfully.'
            )

            return redirect('counsellor_list')

    else:
        form = CounsellorCreateForm(initial={'is_active': True})

    return render(
        request,
        'accounts/counsellor_form.html',
        {
            'form': form,
            'page_title': 'Add Counsellor',
        }
    )


@role_required('ADMIN')
def edit_counsellor(request, pk):

    counsellor = get_object_or_404(
        User,
        pk=pk,
        role='COUNSELLOR'
    )

    if request.method == 'POST':
        form = CounsellorForm(
            request.POST,
            instance=counsellor
        )

        if form.is_valid():
            updated_counsellor = form.save(commit=False)
            updated_counsellor.role = 'COUNSELLOR'
            updated_counsellor.save()

            messages.success(
                request,
                'Counsellor details updated successfully.'
            )

            return redirect('counsellor_list')

    else:
        form = CounsellorForm(instance=counsellor)

    return render(
        request,
        'accounts/counsellor_form.html',
        {
            'form': form,
            'page_title': 'Edit Counsellor',
            'counsellor': counsellor,
        }
    )


@role_required('ADMIN')
@require_POST
def toggle_counsellor_status(request, pk):

    counsellor = get_object_or_404(
        User,
        pk=pk,
        role='COUNSELLOR'
    )

    counsellor.is_active = not counsellor.is_active
    counsellor.save(update_fields=['is_active'])

    if counsellor.is_active:
        messages.success(request, 'Counsellor account activated.')
    else:
        messages.success(request, 'Counsellor account deactivated.')

    return redirect('counsellor_list')


@role_required('ADMIN')
def reset_counsellor_password(request, pk):

    counsellor = get_object_or_404(
        User,
        pk=pk,
        role='COUNSELLOR'
    )

    if request.method == 'POST':
        form = CounsellorPasswordForm(request.POST)

        if form.is_valid():
            counsellor.set_password(
                form.cleaned_data['password']
            )
            counsellor.save(update_fields=['password'])

            messages.success(
                request,
                'Counsellor password has been reset successfully.'
            )

            return redirect('counsellor_list')

    else:
        form = CounsellorPasswordForm()

    return render(
        request,
        'accounts/counsellor_password.html',
        {
            'form': form,
            'counsellor': counsellor,
        }
    )
