from django.test import TestCase

from accounts.models import User
from students.models import Student
from colleges.models import College, Course
from admissions.models import AdmissionApplication
from admissions.views import get_allowed_applications


class AdmissionAccessTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username='admission_admin',
            password='TestPass123!',
            role='ADMIN'
        )

        self.counsellor_one = User.objects.create_user(
            username='admission_counsellor_one',
            password='TestPass123!',
            role='COUNSELLOR'
        )

        self.counsellor_two = User.objects.create_user(
            username='admission_counsellor_two',
            password='TestPass123!',
            role='COUNSELLOR'
        )

        self.student_user_one = User.objects.create_user(
            username='admission_student_one',
            password='TestPass123!',
            role='STUDENT'
        )

        self.student_user_two = User.objects.create_user(
            username='admission_student_two',
            password='TestPass123!',
            role='STUDENT'
        )

        self.student_one = Student.objects.create(
            user=self.student_user_one,
            assigned_counsellor=self.counsellor_one,
            full_name='Student One',
            phone='9876543210'
        )

        self.student_two = Student.objects.create(
            user=self.student_user_two,
            assigned_counsellor=self.counsellor_two,
            full_name='Student Two',
            phone='9876543211'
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

        self.application_one = AdmissionApplication.objects.create(
            student=self.student_one,
            course=self.course,
            academic_year='2026-2027',
            status='SUBMITTED',
            created_by=self.admin
        )

        self.application_two = AdmissionApplication.objects.create(
            student=self.student_two,
            course=self.course,
            academic_year='2026-2027',
            status='SUBMITTED',
            created_by=self.admin
        )

    def test_admin_can_access_all_applications(self):
        applications = get_allowed_applications(self.admin)

        self.assertEqual(applications.count(), 2)

    def test_counsellor_can_access_only_assigned_students_applications(self):
        applications = get_allowed_applications(self.counsellor_one)

        self.assertEqual(applications.count(), 1)
        self.assertEqual(
            applications.first().pk,
            self.application_one.pk
        )

    def test_student_can_access_only_own_applications(self):
        applications = get_allowed_applications(self.student_user_one)

        self.assertEqual(applications.count(), 1)
        self.assertEqual(
            applications.first().pk,
            self.application_one.pk
        )

    def test_counsellor_cannot_access_another_counsellors_application(self):
        applications = get_allowed_applications(self.counsellor_one)

        self.assertFalse(
            applications.filter(
                pk=self.application_two.pk
            ).exists()
        )

    def test_student_cannot_access_another_students_application(self):
        applications = get_allowed_applications(self.student_user_one)

        self.assertFalse(
            applications.filter(
                pk=self.application_two.pk
            ).exists()
        )

    def test_application_id_is_generated_automatically(self):
        self.assertTrue(
            self.application_one.application_id.startswith('APP-')
        )

        self.assertEqual(
            len(self.application_one.application_id),
            12
        )