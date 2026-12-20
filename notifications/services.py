from .models import UserNotification


def notify_student(student, title, message, notification_type='GENERAL', link=''):
    """Create an in-app notification only when the student has a login account."""
    if not student or not student.user_id:
        return None
    return UserNotification.objects.create(
        recipient=student.user,
        title=title,
        message=message,
        notification_type=notification_type,
        link=link,
    )
