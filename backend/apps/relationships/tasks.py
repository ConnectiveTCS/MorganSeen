import json
import logging

from django.conf import settings
from django.db.models import Q
from django.utils import timezone

from .models import FollowUp, NotificationPreference, PushSubscription

try:
    from celery import shared_task
except ModuleNotFoundError:
    def shared_task(func):
        return func

logger = logging.getLogger(__name__)

GENERIC_PUSH_PAYLOAD = {
    "title": "Seen",
    "body": "A follow-up is ready when you have a moment.",
    "url": "/",
}


def send_web_push(subscription, payload):
    try:
        from pywebpush import WebPushException, webpush
    except ModuleNotFoundError:
        logger.warning("pywebpush is not installed; skipping push notification delivery")
        return False

    private_key = getattr(settings, "WEB_PUSH_VAPID_PRIVATE_KEY", "")
    admin_email = getattr(settings, "WEB_PUSH_ADMIN_EMAIL", "")
    if not private_key or not admin_email:
        logger.warning("Web Push VAPID settings are missing; skipping push notification delivery")
        return False

    try:
        webpush(
            subscription_info={
                "endpoint": subscription.endpoint,
                "keys": {"p256dh": subscription.p256dh, "auth": subscription.auth},
            },
            data=json.dumps(payload),
            vapid_private_key=private_key,
            vapid_claims={"sub": f"mailto:{admin_email}"},
        )
        return True
    except WebPushException as exc:
        logger.warning("Web Push delivery failed for subscription %s: %s", subscription.id, exc)
        return False


@shared_task
def send_due_followup_push_notifications():
    now = timezone.now()
    due_followups = (
        FollowUp.objects.filter(completed_at__isnull=True)
        .filter(Q(snoozed_until__isnull=True) | Q(snoozed_until__lte=now))
        .filter(due_at__lte=now, last_notified_at__isnull=True)
        .select_related("user")
    )
    sent_count = 0
    for follow_up in due_followups:
        preference, _ = NotificationPreference.objects.get_or_create(user=follow_up.user)
        if not preference.push_enabled:
            continue
        subscriptions = PushSubscription.objects.filter(user=follow_up.user, is_active=True)
        delivered = False
        for subscription in subscriptions:
            delivered = send_web_push(subscription, GENERIC_PUSH_PAYLOAD) or delivered
        if delivered:
            follow_up.last_notified_at = now
            follow_up.save(update_fields=["last_notified_at", "updated_at"])
            sent_count += 1
    return sent_count
