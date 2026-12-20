from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from colleges.models import College, Course

User = get_user_model()


class CollegeManagementTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username='college_test_admin',
            password='TestPass123!',
            role='ADMIN'
        )

        self.counsellor = User.objects.create_user(
            username='college_test_counsellor',
            password='TestPass123!',
            role='COUNSELLOR'
        )

        self.student = User.objects.create_user(
            username='college_test_student',
            password='TestPass123!',
            role='STUDENT'
        )

        self.college = College.objects.create(
            name='Test College',
            city='Chiplun',
            district='Ratnagiri',
            state='Maharashtra'
        )

        self.course = Course.objects.create(
            college=self.college,
            name='Bachelor of Information Technology',
            level='UG',
            duration_years=3
        )

    def test_admin_can_view_college_list(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('college_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.college.name)

    def test_counsellor_cannot_view_college_list(self):
        self.client.force_login(self.counsellor)

        response = self.client.get(reverse('college_list'))

        self.assertEqual(response.status_code, 403)

    def test_student_cannot_view_college_list(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse('college_list'))

        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_add_college_page(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('add_college'))

        self.assertEqual(response.status_code, 200)

    def test_admin_can_view_course_list(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.course.name)

    def test_counsellor_cannot_view_course_list(self):
        self.client.force_login(self.counsellor)

        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 403)

    def test_student_cannot_view_course_list(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 403)

    def test_course_is_linked_to_correct_college(self):
        self.assertEqual(self.course.college, self.college)