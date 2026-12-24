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

class StudentRegistrationValidationTests(TestCase):
    def _data(self, **overrides):
        data = {
            'full_name': 'Validation Student',
            'username': 'validation_student',
            'email': 'student@example.com',
            'phone': '9876543210',
            'password1': 'StrongPassword!9284',
            'password2': 'StrongPassword!9284',
        }
        data.update(overrides)
        return data

    def test_rejects_invalid_mobile_number(self):
        from accounts.forms import StudentRegistrationForm
        for phone in ('1234567890', '987654321', '98765432101', 'abcdefghij'):
            with self.subTest(phone=phone):
                form = StudentRegistrationForm(data=self._data(phone=phone))
                self.assertFalse(form.is_valid())
                self.assertIn('phone', form.errors)

    def test_normalizes_valid_formatted_mobile_number(self):
        from accounts.forms import StudentRegistrationForm
        for phone in ('+919876543210', '919876543210', '98765-43210', '98765 43210'):
            with self.subTest(phone=phone):
                form = StudentRegistrationForm(data=self._data(phone=phone))
                self.assertTrue(form.is_valid(), form.errors)
                self.assertEqual(form.cleaned_data['phone'], '9876543210')

    def test_rejects_invalid_email(self):
        from accounts.forms import StudentRegistrationForm
        form = StudentRegistrationForm(data=self._data(email='test.com'))
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
