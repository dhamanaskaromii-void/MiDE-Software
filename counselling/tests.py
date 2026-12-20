from datetime import date, time, timedelta

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from students.models import Student
from counselling.models import CounsellingSession
from notifications.models import UserNotification

User = get_user_model()


class CounsellingManagementTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username='counselling_admin',
            password='testpass123',
            role='ADMIN'
        )

        self.counsellor_one = User.objects.create_user(
            username='counselling_one',
            password='testpass123',
            role='COUNSELLOR'
        )

        self.counsellor_two = User.objects.create_user(
            username='counselling_two',
            password='testpass123',
            role='COUNSELLOR'
        )

        self.student_user = User.objects.create_user(
            username='counselling_student',
            password='testpass123',
            role='STUDENT'
        )

        self.student_one = Student.objects.create(
            full_name='Counselling Student One',
            phone='9876543210',
            user=self.student_user,
            assigned_counsellor=self.counsellor_one
        )

        self.student_two = Student.objects.create(
            full_name='Counselling Student Two',
            phone='9876543211',
            assigned_counsellor=self.counsellor_two
        )

        self.session_one = CounsellingSession.objects.create(
            student=self.student_one,
            counsellor=self.counsellor_one,
            scheduled_date=date.today() + timedelta(days=2),
            scheduled_time=time(10, 30),
            duration_minutes=30,
            mode='IN_PERSON',
            status='SCHEDULED',
            follow_up_date=date.today() + timedelta(days=5),
            created_by=self.counsellor_one
        )

        self.session_two = CounsellingSession.objects.create(
            student=self.student_two,
            counsellor=self.counsellor_two,
            scheduled_date=date.today() + timedelta(days=3),
            scheduled_time=time(11, 30),
            duration_minutes=45,
            mode='VIDEO',
            status='SCHEDULED',
            created_by=self.counsellor_two
        )

    def test_admin_can_view_all_counselling_sessions(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('counselling_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Counselling Student One')
        self.assertContains(response, 'Counselling Student Two')

    def test_counsellor_can_view_only_own_sessions(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.get(reverse('counselling_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Counselling Student One')
        self.assertNotContains(response, 'Counselling Student Two')

    def test_student_cannot_access_counselling_list(self):
        self.client.force_login(self.student_user)

        response = self.client.get(reverse('counselling_list'))

        self.assertEqual(response.status_code, 403)

    def test_counsellor_cannot_view_another_counsellors_session(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.get(
            reverse('counselling_detail', args=[self.session_two.pk])
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_view_counselling_detail(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse('counselling_detail', args=[self.session_one.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_counsellor_can_access_add_session_page(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.get(reverse('add_counselling_session'))

        self.assertEqual(response.status_code, 200)

    def test_counsellor_cannot_access_another_counsellors_session_edit_page(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.get(
            reverse('edit_counselling_session', args=[self.session_two.pk])
        )

        self.assertEqual(response.status_code, 403)

    def test_follow_up_can_be_marked_completed(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.post(
            reverse('complete_follow_up', args=[self.session_one.pk])
        )

        self.assertRedirects(
            response,
            reverse('counselling_detail', args=[self.session_one.pk]),
            fetch_redirect_response=False
        )

        self.session_one.refresh_from_db()

        self.assertTrue(self.session_one.follow_up_completed)

        self.assertTrue(
            UserNotification.objects.filter(
                recipient=self.student_user,
                notification_type='COUNSELLING',
                title='Counselling Follow-up Completed'
            ).exists()
        )

    def test_counsellor_cannot_complete_another_counsellors_follow_up(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.post(
            reverse('complete_follow_up', args=[self.session_two.pk])
        )

        self.assertEqual(response.status_code, 403)

        self.session_two.refresh_from_db()

        self.assertFalse(self.session_two.follow_up_completed)

    def test_follow_up_completion_requires_post(self):
        self.client.force_login(self.counsellor_one)

        response = self.client.get(
            reverse('complete_follow_up', args=[self.session_one.pk])
        )

        self.assertEqual(response.status_code, 405)

        self.session_one.refresh_from_db()

        self.assertFalse(self.session_one.follow_up_completed)

    def test_follow_up_status_is_pending(self):
        self.assertEqual(
            self.session_one.follow_up_status,
            'PENDING'
        )

    def test_session_without_follow_up_is_not_scheduled(self):
        self.assertEqual(
            self.session_two.follow_up_status,
            'NOT_SCHEDULED'
        )