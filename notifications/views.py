from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import UserNotification



@login_required
def notification_list(request):
    notifications = UserNotification.objects.filter(
        recipient=request.user
    ).order_by("-created_at")

    unread_count = notifications.filter(is_read=False).count()

    role = getattr(request.user, "role", None)

    if role == "STUDENT":
        template_name = "notifications/student_notification_list.html"

    elif role == "COUNSELLOR":
        template_name = "notifications/notification_list_counsellor.html"

    else:
        template_name = "notifications/notification_list.html"

    return render(request, template_name, {
        "notifications": notifications,
        "unread_count": unread_count,
        "unread_notification_count": unread_count,
    })



@login_required
@require_POST
def mark_notification_read(request, pk):
    notification = get_object_or_404(
        UserNotification,
        pk=pk,
        recipient=request.user,
    )
    notification.is_read = True
    notification.save(update_fields=["is_read"])

    if notification.link:
        return redirect(notification.link)
    return redirect("notifications:notification_list")


@login_required
@require_POST
def mark_all_notifications_read(request):
    UserNotification.objects.filter(
        recipient=request.user,
        is_read=False,
    ).update(is_read=True)
    return redirect("notifications:notification_list")
