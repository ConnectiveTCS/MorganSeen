from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import FollowUp, NotificationPreference, PartnerProfile, PushSubscription
from .tasks import GENERIC_PUSH_PAYLOAD, send_due_followup_push_notifications


class RelationshipApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="one@example.com", email="one@example.com", password="password123")
        self.other = User.objects.create_user(username="two@example.com", email="two@example.com", password="password123")
        self.partner = PartnerProfile.objects.create(user=self.user, name="Morgan")
        self.other_partner = PartnerProfile.objects.create(user=self.other, name="Riley")
        self.client = APIClient()
        token, _ = Token.objects.get_or_create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def test_partner_profiles_are_scoped_to_authenticated_user(self):
        response = self.client.get("/api/partner-profiles/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Morgan")

    def test_cross_user_partner_cannot_be_attached_to_sensitive_record(self):
        response = self.client.post(
            "/api/silent-burdens/",
            {
                "partner": self.other_partner.id,
                "burden": "A private burden",
                "visible_signal": "Quiet",
                "what_to_do": "Ask gently",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("partner", response.data)

    def test_check_in_can_create_private_follow_up(self):
        due_at = (timezone.now() + timedelta(days=1)).isoformat()

        response = self.client.post(
            "/api/check-ins/",
            {
                "partner": self.partner.id,
                "question": "What have you been carrying quietly this week?",
                "private_note": "Listen first.",
                "create_follow_up_due_at": due_at,
                "create_follow_up_context": "Ask if the evening felt lighter.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(FollowUp.objects.filter(user=self.user).count(), 1)
        self.assertIsNotNone(response.data["follow_up"])

    def test_privacy_export_contains_only_current_user_data(self):
        response = self.client.get(reverse("privacy-export"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["partner_profiles"]), 1)
        self.assertEqual(response.data["partner_profiles"][0]["name"], "Morgan")

    def test_delete_privacy_control_removes_user_owned_data(self):
        response = self.client.delete(reverse("privacy-delete"))

        self.assertEqual(response.status_code, 204)
        self.assertFalse(User.objects.filter(id=self.user.id).exists())
        self.assertFalse(PartnerProfile.objects.filter(name="Morgan").exists())

    def test_today_prioritizes_overdue_follow_up_before_check_in(self):
        follow_up = FollowUp.objects.create(
            user=self.user,
            partner=self.partner,
            context="Sensitive follow-up context",
            due_at=timezone.now() - timedelta(hours=1),
        )

        response = self.client.get("/api/today/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["kind"], "overdue_follow_up")
        self.assertEqual(response.data["follow_up"]["id"], follow_up.id)

    def test_today_excludes_snoozed_and_completed_follow_ups(self):
        FollowUp.objects.create(
            user=self.user,
            partner=self.partner,
            context="Completed context",
            due_at=timezone.now() - timedelta(hours=1),
            completed_at=timezone.now(),
        )
        FollowUp.objects.create(
            user=self.user,
            partner=self.partner,
            context="Snoozed context",
            due_at=timezone.now() - timedelta(hours=1),
            snoozed_until=timezone.now() + timedelta(days=1),
        )

        response = self.client.get("/api/today/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["kind"], "daily_check_in")

    def test_notification_preference_is_user_scoped(self):
        response = self.client.patch("/api/notification-preferences/", {"push_enabled": True}, format="json")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["push_enabled"])
        self.assertFalse(NotificationPreference.objects.filter(user=self.other, push_enabled=True).exists())

    def test_push_subscriptions_are_user_scoped(self):
        response = self.client.post(
            "/api/push-subscriptions/",
            {"endpoint": "https://push.example/one", "p256dh": "public-key", "auth": "auth-secret"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(PushSubscription.objects.filter(user=self.user).count(), 1)
        self.assertEqual(PushSubscription.objects.filter(user=self.other).count(), 0)

    @patch("apps.relationships.tasks.send_web_push")
    def test_push_task_uses_generic_payload_only(self, mock_send):
        mock_send.return_value = True
        NotificationPreference.objects.create(user=self.user, push_enabled=True)
        PushSubscription.objects.create(
            user=self.user,
            endpoint="https://push.example/one",
            p256dh="public-key",
            auth="auth-secret",
        )
        follow_up = FollowUp.objects.create(
            user=self.user,
            partner=self.partner,
            context="Ask Morgan about the private burden",
            due_at=timezone.now() - timedelta(minutes=5),
        )

        sent = send_due_followup_push_notifications()

        self.assertEqual(sent, 1)
        mock_send.assert_called_once()
        self.assertEqual(mock_send.call_args.args[1], GENERIC_PUSH_PAYLOAD)
        self.assertNotIn("Morgan", str(mock_send.call_args.args[1]))
        follow_up.refresh_from_db()
        self.assertIsNotNone(follow_up.last_notified_at)
