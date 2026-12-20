from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from notifications.models import UserNotification


class NotificationTests(TestCase):

    def setUp(self):
        self.student = User.objects.create_user(
            username='notification_student',
            password='TestPass123!',
            role='STUDENT'
        )

        self.other_student = User.objects.create_user(
            username='other_notification_student',
            password='TestPass123!',
            role='STUDENT'
        )

        self.notification = UserNotification.objects.create(
            recipient=self.student,
            title='Test Notification',
            message='This is a test notification.',
            notification_type='GENERAL'
        )

        self.other_notification = UserNotification.objects.create(
            recipient=self.other_student,
            title='Private Notification',
            message='This belongs to another student.'
        )

    def test_student_can_view_own_notifications(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse('notifications:notification_list')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Notification')
        self.assertNotContains(response, 'Private Notification')

    def test_student_can_mark_own_notification_as_read(self):
        self.client.force_login(self.student)

        response = self.client.post(
            reverse(
                'notifications:mark_notification_read',
                args=[self.notification.pk]
            )
        )

        self.notification.refresh_from_db()

        self.assertTrue(self.notification.is_read)
        self.assertEqual(response.status_code, 302)

    def test_student_cannot_mark_other_students_notification_as_read(self):
        self.client.force_login(self.student)

        response = self.client.post(
            reverse(
                'notifications:mark_notification_read',
                args=[self.other_notification.pk]
            )
        )

        self.other_notification.refresh_from_db()

        self.assertEqual(response.status_code, 404)
        self.assertFalse(self.other_notification.is_read)

    def test_mark_all_notifications_as_read(self):
        self.client.force_login(self.student)

        response = self.client.post(
            reverse('notifications:mark_all_notifications_read')
        )

        self.notification.refresh_from_db()
        self.other_notification.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertTrue(self.notification.is_read)

        # Another student's notification must remain unchanged.
        self.assertFalse(self.other_notification.is_read)

    def test_mark_notification_read_requires_post(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse(
                'notifications:mark_notification_read',
                args=[self.notification.pk]
            )
        )

        self.assertEqual(response.status_code, 405)

    def test_notification_list_requires_login(self):
        response = self.client.get(
            reverse('notifications:notification_list')
        )

        self.assertEqual(response.status_code, 302)