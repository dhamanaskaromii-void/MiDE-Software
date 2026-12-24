from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from students.models import Student, StudentCoursePreference
from colleges.models import College, Course

User = get_user_model()


class StudentAccessTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username='student_test_admin',
            password='TestPass123!',
            role='ADMIN'
        )

        self.counsellor = User.objects.create_user(
            username='student_test_counsellor',
            password='TestPass123!',
            role='COUNSELLOR'
        )

        self.student_user = User.objects.create_user(
            username='student_test_user',
            password='TestPass123!',
            role='STUDENT'
        )

        self.student = Student.objects.create(
            user=self.student_user,
            full_name='Test Student',
            email='student@example.com',
            phone='9876543210',
            assigned_counsellor=self.counsellor
        )

        # Walk-in student without a login account.
        self.walk_in_student = Student.objects.create(
            user=None,
            full_name='Walk In Student',
            phone='9876543211',
            assigned_counsellor=self.counsellor
        )

    def test_student_registration_page_accessible_to_admin(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('register_student'))

        self.assertEqual(response.status_code, 200)

    def test_student_registration_page_accessible_to_counsellor(self):
        self.client.force_login(self.counsellor)

        response = self.client.get(reverse('register_student'))

        self.assertEqual(response.status_code, 200)

    def test_student_cannot_access_student_registration_page(self):
        self.client.force_login(self.student_user)

        response = self.client.get(reverse('register_student'))

        self.assertEqual(response.status_code, 403)

    def test_student_can_access_own_profile(self):
        self.client.force_login(self.student_user)

        response = self.client.get(reverse('student_profile'))

        self.assertEqual(response.status_code, 200)

    def test_walk_in_student_can_exist_without_login(self):
        self.assertIsNone(self.walk_in_student.user)
        self.assertEqual(
            self.walk_in_student.assigned_counsellor,
            self.counsellor
        )

    def test_student_can_access_own_course_preferences(self):
        college = College.objects.create(
            name='Student Test College',
            city='Chiplun',
            district='Ratnagiri',
            state='Maharashtra'
        )

        course = Course.objects.create(
            college=college,
            name='Bachelor of Information Technology',
            level='UG',
            duration_years=3
        )

        StudentCoursePreference.objects.create(
            student=self.student,
            course=course
        )

        self.client.force_login(self.student_user)

        response = self.client.get(
            reverse('student_course_preferences')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, course.name)

    def test_student_cannot_edit_another_students_preference(self):
        college = College.objects.create(
            name='Preference Test College',
            city='Chiplun',
            district='Ratnagiri',
            state='Maharashtra'
        )

        course = Course.objects.create(
            college=college,
            name='Test Course',
            level='UG',
            duration_years=3
        )

        preference = StudentCoursePreference.objects.create(
            student=self.student,
            course=course
        )

        another_user = User.objects.create_user(
            username='another_student_batch2',
            password='TestPass123!',
            role='STUDENT'
        )

        Student.objects.create(
            user=another_user,
            full_name='Another Student',
            phone='9876543212'
        )

        self.client.force_login(another_user)

        response = self.client.get(
            reverse(
                'edit_course_preference',
                kwargs={'pk': preference.pk}
            )
        )

        self.assertEqual(response.status_code, 404)

class StudentFormValidationTests(TestCase):

    def test_student_form_rejects_invalid_mobile_number(self):
        from students.forms import StudentForm

        form = StudentForm(data={
            'full_name': 'Form Test',
            'phone': '1234567890',
            'email': 'valid@example.com',
            'state': 'Maharashtra',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)

    def test_student_form_rejects_invalid_email(self):
        from students.forms import StudentForm

        form = StudentForm(data={
            'full_name': 'Form Test',
            'phone': '9876543210',
            'email': 'abc@',
            'state': 'Maharashtra',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_student_profile_form_uses_same_mobile_validation(self):
        from students.forms import StudentProfileForm

        form = StudentProfileForm(data={
            'full_name': 'Form Test',
            'phone': '987654321',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)

    def test_student_form_normalizes_formatted_mobile_number(self):
        from students.forms import StudentForm

        form = StudentForm(data={
            'full_name': 'Form Test',
            'phone': '+919876543210',
            'email': '  TEST@EXAMPLE.COM  ',
            'state': 'Maharashtra',
        })

        self.assertTrue(form.is_valid(), form.errors)

        self.assertEqual(
            form.cleaned_data['phone'],
            '9876543210'
        )

        self.assertEqual(
            form.cleaned_data['email'],
            'test@example.com'
        )