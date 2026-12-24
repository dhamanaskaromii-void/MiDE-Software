
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import Q, Count

from accounts.decorators import role_required
from students.models import Student
from notifications.utils import create_notification

from .models import Enquiry
from .forms import EnquiryForm


@login_required
@role_required('ADMIN', 'COUNSELLOR')
def enquiry_list(request):

    base_enquiries = Enquiry.objects.select_related(
        'assigned_to',
        'preferred_course',
        'converted_student'
    )

    # Counsellors can only view their assigned enquiries.
    if request.user.role == 'COUNSELLOR':
        base_enquiries = base_enquiries.filter(
            assigned_to=request.user
        )

    enquiry_stats = base_enquiries.aggregate(
        total=Count('id'),
        new=Count('id', filter=Q(status='NEW')),
        converted=Count('id', filter=Q(status='CONVERTED'))
    )

    enquiries = base_enquiries

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '')

    if search:
        enquiries = enquiries.filter(
            Q(full_name__icontains=search) |
            Q(phone__icontains=search) |
            Q(email__icontains=search)
        )

    if status:
        valid_statuses = dict(Enquiry.STATUS_CHOICES)

        if status in valid_statuses:
            enquiries = enquiries.filter(status=status)

    context = {
        'enquiries': enquiries,
        'search': search,
        'selected_status': status,
        'status_choices': Enquiry.STATUS_CHOICES,
        'total_enquiries': enquiry_stats['total'],
        'new_enquiries': enquiry_stats['new'],
        'converted_enquiries': enquiry_stats['converted'],
    }

    template_name = (
        'enquiries/enquiry_list_counsellor.html'
        if request.user.role == 'COUNSELLOR'
        else 'enquiries/enquiry_list.html'
    )

    return render(request, template_name, context)


@login_required
@role_required('ADMIN', 'COUNSELLOR')
def add_enquiry(request):

    if request.method == 'POST':
        form = EnquiryForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            enquiry = form.save(commit=False)

            if request.user.role == 'COUNSELLOR':
                enquiry.assigned_to = request.user

            enquiry.save()

            if (
                enquiry.assigned_to
                and enquiry.assigned_to != request.user
            ):
                create_notification(
                    recipient=enquiry.assigned_to,
                    title='New Enquiry Assigned',
                    message=(
                        f'A new enquiry from {enquiry.full_name} '
                        f'has been assigned to you.'
                    ),
                    notification_type='ENQUIRY',
                    link=reverse('enquiry_list')
                )

            messages.success(
                request,
                'Enquiry registered successfully.'
            )

            return redirect('enquiry_list')

    else:
        form = EnquiryForm(user=request.user)

    template_name = (
        'enquiries/enquiry_form_counsellor.html'
        if request.user.role == 'COUNSELLOR'
        else 'enquiries/enquiry_form.html'
    )

    return render(
        request,
        template_name,
        {
            'form': form,
            'page_title': 'Add New Enquiry'
        }
    )


@login_required
@role_required('ADMIN', 'COUNSELLOR')
def edit_enquiry(request, pk):

    enquiry = get_object_or_404(
        Enquiry,
        pk=pk
    )

    # Verify counsellor ownership.
    if (
        request.user.role == 'COUNSELLOR'
        and enquiry.assigned_to_id != request.user.id
    ):
        messages.error(
            request,
            'You cannot edit this enquiry.'
        )
        return redirect('enquiry_list')

    if enquiry.status == 'CONVERTED':
        messages.warning(
            request,
            'Converted enquiries cannot be edited.'
        )
        return redirect('enquiry_list')

    if request.method == 'POST':

        old_assigned_to_id = enquiry.assigned_to_id

        form = EnquiryForm(
            request.POST,
            instance=enquiry,
            user=request.user
        )

        if form.is_valid():

            updated_enquiry = form.save(commit=False)

            # Counsellors cannot change assignment.
            if request.user.role == 'COUNSELLOR':
                updated_enquiry.assigned_to = request.user

            updated_enquiry.save()

            # Notify newly assigned counsellor.
            if (
                updated_enquiry.assigned_to
                and updated_enquiry.assigned_to_id != old_assigned_to_id
                and updated_enquiry.assigned_to != request.user
            ):
                create_notification(
                    recipient=updated_enquiry.assigned_to,
                    title='Enquiry Assigned to You',
                    message=(
                        f'The enquiry from {updated_enquiry.full_name} '
                        f'has been assigned to you.'
                    ),
                    notification_type='ENQUIRY',
                    link=reverse('enquiry_list')
                )

            messages.success(
                request,
                'Enquiry updated successfully.'
            )

            return redirect('enquiry_list')

    else:
        form = EnquiryForm(
            instance=enquiry,
            user=request.user
        )

    template_name = (
        'enquiries/enquiry_form_counsellor.html'
        if request.user.role == 'COUNSELLOR'
        else 'enquiries/enquiry_form.html'
    )

    return render(
        request,
        template_name,
        {
            'form': form,
            'page_title': 'Edit Enquiry'
        }
    )


@login_required
@role_required('ADMIN', 'COUNSELLOR')
@require_POST
def delete_enquiry(request, pk):

    enquiry = get_object_or_404(
        Enquiry,
        pk=pk
    )

    if (
        request.user.role == 'COUNSELLOR'
        and enquiry.assigned_to_id != request.user.id
    ):
        messages.error(
            request,
            'You cannot delete this enquiry.'
        )
        return redirect('enquiry_list')

    if enquiry.status == 'CONVERTED':
        messages.error(
            request,
            'Converted enquiries cannot be deleted.'
        )
        return redirect('enquiry_list')

    enquiry.delete()

    messages.success(
        request,
        'Enquiry deleted successfully.'
    )

    return redirect('enquiry_list')


@login_required
@role_required('ADMIN', 'COUNSELLOR')
@require_POST
def convert_enquiry(request, pk):

    with transaction.atomic():

        enquiry = get_object_or_404(
            Enquiry.objects.select_for_update(),
            pk=pk
        )

        if (
            request.user.role == 'COUNSELLOR'
            and enquiry.assigned_to_id != request.user.id
        ):
            messages.error(
                request,
                'You cannot convert this enquiry.'
            )
            return redirect('enquiry_list')

        if enquiry.converted_student_id:
            messages.warning(
                request,
                'This enquiry has already been converted.'
            )
            return redirect('enquiry_list')

        if enquiry.status in ['NOT_INTERESTED', 'CONVERTED']:
            messages.error(
                request,
                'This enquiry cannot be converted.'
            )
            return redirect('enquiry_list')

        student = Student.objects.create(
            full_name=enquiry.full_name,
            email=enquiry.email,
            phone=enquiry.phone,
            city=enquiry.city,
            qualification=enquiry.qualification,
            stream=enquiry.stream,
            passing_year=enquiry.passing_year,
            percentage=enquiry.percentage,
            preferred_course=(
                enquiry.preferred_course.name
                if enquiry.preferred_course
                else ''
            ),
            assigned_counsellor=enquiry.assigned_to,
            status='NEW'
        )

        enquiry.converted_student = student
        enquiry.status = 'CONVERTED'
        enquiry.save(
            update_fields=[
                'converted_student',
                'status',
                'updated_at'
            ]
        )

    messages.success(
        request,
        f'{enquiry.full_name} converted into a student successfully. '
        f'Student ID: {student.student_id}'
    )

    return redirect('enquiry_list')
