from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q, Count

from accounts.decorators import role_required
from students.models import Student

from .models import Enquiry
from .forms import EnquiryForm



@login_required
@role_required('ADMIN', 'COUNSELLOR')
def enquiry_list(request):

    # Get enquiries visible to the logged-in user
    base_enquiries = Enquiry.objects.select_related(
        'assigned_to',
        'preferred_course',
        'converted_student'
    )

    # Counsellors can only see their assigned enquiries
    if request.user.role == 'COUNSELLOR':
        base_enquiries = base_enquiries.filter(
            assigned_to=request.user
        )

    # Calculate summary statistics before applying search/filter
    enquiry_stats = base_enquiries.aggregate(
        total=Count('id'),
        new=Count('id', filter=Q(status='NEW')),
        converted=Count('id', filter=Q(status='CONVERTED'))
    )

    # Apply search and status filters to the directory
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
        enquiries = enquiries.filter(status=status)

    context = {
        'enquiries': enquiries,
        'search': search,
        'selected_status': status,
        'status_choices': Enquiry.STATUS_CHOICES,

        # Summary cards
        'total_enquiries': enquiry_stats['total'],
        'new_enquiries': enquiry_stats['new'],
        'converted_enquiries': enquiry_stats['converted'],
    }

    return render(
        request,
        'enquiries/enquiry_list.html',
        context
    )


@login_required
@role_required('ADMIN', 'COUNSELLOR')
def add_enquiry(request):

    if request.method == 'POST':
        form = EnquiryForm(request.POST)

        if form.is_valid():
            enquiry = form.save(commit=False)

            if request.user.role == 'COUNSELLOR':
                enquiry.assigned_to = request.user

            enquiry.save()

            messages.success(
                request,
                'Enquiry registered successfully.'
            )

            return redirect('enquiry_list')

    else:
        form = EnquiryForm()

    return render(
        request,
        'enquiries/enquiry_form.html',
        {
            'form': form,
            'page_title': 'Add New Enquiry'
        }
    )


@login_required
@role_required('ADMIN', 'COUNSELLOR')
def edit_enquiry(request, pk):

    enquiry = get_object_or_404(Enquiry, pk=pk)

    if (
        request.user.role == 'COUNSELLOR'
        and enquiry.assigned_to_id != request.user.id
    ):
        messages.error(request, 'You cannot edit this enquiry.')
        return redirect('enquiry_list')

    if enquiry.status == 'CONVERTED':
        messages.warning(
            request,
            'Converted enquiries cannot be edited.'
        )
        return redirect('enquiry_list')

    if request.method == 'POST':
        form = EnquiryForm(request.POST, instance=enquiry)

        if form.is_valid():
            updated_enquiry = form.save(commit=False)

            if request.user.role == 'COUNSELLOR':
                updated_enquiry.assigned_to = request.user

            updated_enquiry.save()

            messages.success(
                request,
                'Enquiry updated successfully.'
            )

            return redirect('enquiry_list')

    else:
        form = EnquiryForm(instance=enquiry)

    return render(
        request,
        'enquiries/enquiry_form.html',
        {
            'form': form,
            'page_title': 'Edit Enquiry'
        }
    )


@login_required
@role_required('ADMIN', 'COUNSELLOR')
def delete_enquiry(request, pk):

    enquiry = get_object_or_404(Enquiry, pk=pk)

    if request.method == 'POST':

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
def convert_enquiry(request, pk):

    if request.method != 'POST':
        return redirect('enquiry_list')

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

        if enquiry.status == 'NOT_INTERESTED':
            messages.error(
                request,
                'A not-interested enquiry cannot be converted.'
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
        enquiry.save()

    messages.success(
        request,
        f'{enquiry.full_name} converted into a student successfully. '
        f'Student ID: {student.student_id}'
    )

    return redirect('enquiry_list')