
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db import transaction

from accounts.decorators import role_required
from .forms import StudentForm
from .models import Student

User = get_user_model()


@login_required
@role_required('ADMIN', 'COUNSELLOR')
def register_student(request):

    if request.method == 'POST':
        form = StudentForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    password=form.cleaned_data['password'],
                    role='STUDENT'
                )

                student = form.save(commit=False)
                student.user = user
                student.save()

            messages.success(
                request,
                f'Student {student.full_name} registered successfully.'
            )

            return redirect('register_student')

    else:
        form = StudentForm()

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

    return render(
        request,
        'students/student_profile.html',
        {'student': student}
    )
