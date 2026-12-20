from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class DashboardAccessTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username='test_admin_batch2',
            password='TestPass123!',
            role='ADMIN'
        )

        self.counsellor = User.objects.create_user(
            username='test_counsellor_batch2',
            password='TestPass123!',
            role='COUNSELLOR'
        )

        self.student = User.objects.create_user(
            username='test_student_batch2',
            password='TestPass123!',
            role='STUDENT'
        )

    def test_admin_can_access_admin_dashboard(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('admin_dashboard'))

        self.assertEqual(response.status_code, 200)

    def test_counsellor_can_access_counsellor_dashboard(self):
        self.client.force_login(self.counsellor)

        response = self.client.get(reverse('counsellor_dashboard'))

        self.assertEqual(response.status_code, 200)

    def test_student_cannot_access_admin_dashboard(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse('admin_dashboard'))

        self.assertEqual(response.status_code, 403)

    def test_admin_cannot_access_student_dashboard(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('student_dashboard'))

        self.assertEqual(response.status_code, 403)

    def test_student_cannot_access_counsellor_dashboard(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse('counsellor_dashboard'))

        self.assertEqual(response.status_code, 403)