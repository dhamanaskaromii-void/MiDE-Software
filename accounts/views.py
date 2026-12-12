from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.contrib.auth.views import LoginView
from accounts.decorators import role_required
from students.models import Student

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
    
@role_required('ADMIN')
def admin_dashboard(request):
    return render(request, 'accounts/admin_dashboard.html')

@role_required('STUDENT')
def student_dashboard(request):
    student = get_object_or_404(
        Student,
        user=request.user
    )

    return render(
        request,
        'accounts/student_dashboard.html',
        {'student': student}
    )


@role_required('COUNSELLOR')
def counsellor_dashboard(request):
    return render(request, 'accounts/counsellor_dashboard.html')

@login_required
def student_profile(request):
    student = Student.objects.get(user=request.user)

    return render(request, 'student_profile.html', {
        'student': student
    })