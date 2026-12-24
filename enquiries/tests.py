from urllib import response

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from enquiries.models import Enquiry
from students.models import Student

User = get_user_model()


class EnquiryManagementTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username='enquiry_admin',
            password='testpass123',
            role='ADMIN'
        )

        self.counsellor_one = User.objects.create_user(
            username='enquiry_counsellor_one',
            password='testpass123',
            role='COUNSELLOR'
        )

        self.counsellor_two = User.objects.create_user(
            username='enquiry_counsellor_two',
            password='testpass123',
            role='COUNSELLOR'
        )

        self.student_user = User.objects.create_user(
            username='enquiry_student',
            password='testpass123',
            role='STUDENT'
        )

        self.enquiry_one = Enquiry.objects.create(
            full_name='Assigned Student One',
            phone='9876543210',
            city='Chiplun',
            status='NEW',
            assigned_to=self.counsellor_one
        )

        self.enquiry_two = Enquiry.objects.create(
            full_name='Assigned Student Two',
            phone='9876543211',
            city='Ratnagiri',
            status='NEW',
            assigned_to=self.counsellor_two
        )

    def test_admin_can_view_all_enquiries(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('enquiry_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Assigned Student One')
        self.assertContains(response, 'Assigned Student Two')

    def test_counsellor_can_view_only_assigned_enquiries(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.get(reverse('enquiry_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Assigned Student One')
        self.assertNotContains(response, 'Assigned Student Two')

    def test_student_cannot_access_enquiry_list(self):
        self.client.force_login(self.student_user)

        response = self.client.get(reverse('enquiry_list'))

        self.assertEqual(response.status_code, 403)

    def test_counsellor_cannot_edit_another_counsellors_enquiry(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.get(
            reverse('edit_enquiry', args=[self.enquiry_two.pk])
        )

        self.assertRedirects(
            response,
            reverse('enquiry_list'),
            fetch_redirect_response=False
        )

        # Confirm the enquiry remains unchanged.
        self.enquiry_two.refresh_from_db()
        self.assertEqual(self.enquiry_two.status, 'NEW')
        self.assertEqual(
            self.enquiry_two.assigned_to,
            self.counsellor_two
        )

    def test_admin_can_access_add_enquiry_page(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('add_enquiry'))

        self.assertEqual(response.status_code, 200)

    def test_counsellor_can_convert_assigned_enquiry(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.post(
            reverse('convert_enquiry', args=[self.enquiry_one.pk])
        )

        self.assertRedirects(
            response,
            reverse('enquiry_list'),
            fetch_redirect_response=False
        )

        self.enquiry_one.refresh_from_db()

        self.assertEqual(self.enquiry_one.status, 'CONVERTED')
        self.assertIsNotNone(self.enquiry_one.converted_student_id)

        converted_student = self.enquiry_one.converted_student

        self.assertIsNone(converted_student.user)
        self.assertEqual(
            converted_student.assigned_counsellor,
            self.counsellor_one
        )

    def test_counsellor_cannot_convert_another_counsellors_enquiry(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.post(
            reverse('convert_enquiry', args=[self.enquiry_two.pk])
        )

        self.assertRedirects(
            response,
            reverse('enquiry_list'),
            fetch_redirect_response=False
        )

        self.enquiry_two.refresh_from_db()

        self.assertEqual(self.enquiry_two.status, 'NEW')
        self.assertIsNone(self.enquiry_two.converted_student_id)

    def test_not_interested_enquiry_cannot_be_converted(self):
        enquiry = Enquiry.objects.create(
            full_name='Not Interested Student',
            phone='9876543212',
            status='NOT_INTERESTED',
            assigned_to=self.counsellor_one
        )

        self.client.force_login(self.counsellor_one)

        response = self.client.post(
            reverse('convert_enquiry', args=[enquiry.pk])
        )

        self.assertRedirects(
            response,
            reverse('enquiry_list'),
            fetch_redirect_response=False
        )

        enquiry.refresh_from_db()

        self.assertEqual(enquiry.status, 'NOT_INTERESTED')
        self.assertIsNone(enquiry.converted_student_id)


    def test_get_request_cannot_convert_enquiry(self):
        self.client.force_login(self.admin)

        response = self.client.get(
        reverse('convert_enquiry', args=[self.enquiry_one.pk])
        )

    # GET requests must be rejected.
        self.assertEqual(response.status_code, 405)

    # Verify that the enquiry was not converted.
        self.enquiry_one.refresh_from_db()

        self.assertEqual(self.enquiry_one.status, 'NEW')
        self.assertIsNone(self.enquiry_one.converted_student_id)

    def test_converted_enquiry_cannot_be_converted_twice(self):
        existing_student = Student.objects.create(
            full_name='Already Converted Student',
            phone='9876543213',
            assigned_counsellor=self.counsellor_one
        )

        enquiry = Enquiry.objects.create(
            full_name='Already Converted Student',
            phone='9876543213',
            status='CONVERTED',
            assigned_to=self.counsellor_one,
            converted_student=existing_student
        )

        initial_student_count = Student.objects.count()

        self.client.force_login(self.counsellor_one)

        response = self.client.post(
            reverse('convert_enquiry', args=[enquiry.pk])
        )

        self.assertRedirects(
            response,
            reverse('enquiry_list'),
            fetch_redirect_response=False
        )

        enquiry.refresh_from_db()

        self.assertEqual(enquiry.status, 'CONVERTED')
        self.assertEqual(Student.objects.count(), initial_student_count)
        self.assertEqual(enquiry.converted_student, existing_student)

class EnquiryFormValidationTests(TestCase):
    def _data(self, **overrides):
        data = {'full_name': 'Enquiry Form Test', 'phone': '9876543210', 'email': '', 'status': 'NEW'}
        data.update(overrides)
        return data

    def test_enquiry_form_rejects_invalid_mobile_number(self):
        from enquiries.forms import EnquiryForm
        form = EnquiryForm(data=self._data(phone='1234567890'))
        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)

    def test_enquiry_form_rejects_invalid_email_when_provided(self):
        from enquiries.forms import EnquiryForm
        form = EnquiryForm(data=self._data(email='abc@'))
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_enquiry_form_allows_blank_optional_email(self):
        from enquiries.forms import EnquiryForm
        form = EnquiryForm(data=self._data(email=''))
        self.assertTrue(form.is_valid(), form.errors)

    def test_enquiry_form_normalizes_mobile_and_email(self):
        from enquiries.forms import EnquiryForm
        form = EnquiryForm(data=self._data(phone='98765-43210', email='  TEST@EXAMPLE.COM  '))
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data['phone'], '9876543210')
        self.assertEqual(form.cleaned_data['email'], 'test@example.com')
