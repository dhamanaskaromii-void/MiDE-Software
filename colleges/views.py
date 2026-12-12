from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from accounts.decorators import role_required

from .models import College, Course
from .forms import CollegeForm, CourseForm


@login_required
@role_required('ADMIN')
def college_list(request):

    colleges = College.objects.all()

    return render(
        request,
        'colleges/college_list.html',
        {'colleges': colleges}
    )


@login_required
@role_required('ADMIN')
def add_college(request):

    if request.method == 'POST':
        form = CollegeForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'College added successfully.')
            return redirect('college_list')

    else:
        form = CollegeForm()

    return render(
        request,
        'colleges/college_form.html',
        {'form': form, 'title': 'Add College'}
    )


@login_required
@role_required('ADMIN')
def edit_college(request, pk):

    college = get_object_or_404(College, pk=pk)

    if request.method == 'POST':
        form = CollegeForm(request.POST, instance=college)

        if form.is_valid():
            form.save()
            messages.success(request, 'College updated successfully.')
            return redirect('college_list')

    else:
        form = CollegeForm(instance=college)

    return render(
        request,
        'colleges/college_form.html',
        {'form': form, 'title': 'Edit College'}
    )


@login_required
@role_required('ADMIN')
def delete_college(request, pk):

    college = get_object_or_404(College, pk=pk)

    if request.method == 'POST':
        college.delete()
        messages.success(request, 'College deleted successfully.')
        return redirect('college_list')

    return render(
        request,
        'colleges/college_confirm_delete.html',
        {'college': college}
    )
    
@login_required
@role_required('ADMIN')
def course_list(request):

    courses = Course.objects.select_related('college').all()

    total_courses = courses.count()
    active_courses = courses.filter(is_active=True).count()

    return render(
        request,
        'colleges/course_list.html',
        {
            'courses': courses,
            'total_courses': total_courses,
            'active_courses': active_courses,
        }
    )
    
@login_required
@role_required('ADMIN')
def add_course(request):

    if request.method == 'POST':
        form = CourseForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Course added successfully.'
            )

            return redirect('course_list')

    else:
        form = CourseForm()

    return render(
        request,
        'colleges/course_form.html',
        {
            'form': form,
            'title': 'Add Course'
        }
    )

@login_required
@role_required('ADMIN')
def edit_course(request, pk):

    course = get_object_or_404(Course, pk=pk)

    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Course updated successfully.'
            )

            return redirect('course_list')

    else:
        form = CourseForm(instance=course)

    return render(
        request,
        'colleges/course_form.html',
        {
            'form': form,
            'title': 'Edit Course'
        }
    )
    
@login_required
@role_required('ADMIN')
def delete_course(request, pk):

    course = get_object_or_404(Course, pk=pk)

    if request.method == 'POST':
        course.delete()

        messages.success(
            request,
            'Course deleted successfully.'
        )

        return redirect('course_list')

    return render(
        request,
        'colleges/course_confirm_delete.html',
        {'course': course}
    )