from django.utils import timezone
from rest_framework import serializers

from .models import (
    CheckIn,
    EmotionalNeed,
    FollowUp,
    NotificationPreference,
    PartnerProfile,
    PresenceSession,
    PushSubscription,
    RepairMoment,
    SilentBurden,
    WeeklyReview,
)


class UserOwnedSerializer(serializers.ModelSerializer):
    def validate_partner(self, partner):
        request = self.context["request"]
        if partner.user_id != request.user.id:
            raise serializers.ValidationError("This partner profile is not available.")
        return partner


class PartnerProfileSerializer(UserOwnedSerializer):
    class Meta:
        model = PartnerProfile
        fields = ["id", "name", "relationship_context", "attention_preferences", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class EmotionalNeedSerializer(UserOwnedSerializer):
    class Meta:
        model = EmotionalNeed
        fields = ["id", "partner", "need", "preferred_response", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class SilentBurdenSerializer(UserOwnedSerializer):
    class Meta:
        model = SilentBurden
        fields = [
            "id",
            "partner",
            "burden",
            "visible_signal",
            "what_to_do",
            "what_not_to_do",
            "follow_up_date",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class FollowUpSerializer(UserOwnedSerializer):
    class Meta:
        model = FollowUp
        fields = [
            "id",
            "partner",
            "context",
            "due_at",
            "completed_at",
            "snoozed_until",
            "last_notified_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "last_notified_at", "created_at", "updated_at"]

    def validate(self, attrs):
        if attrs.get("completed_at") and attrs.get("snoozed_until"):
            raise serializers.ValidationError("A completed follow-up cannot also be snoozed.")
        return attrs

    def update(self, instance, validated_data):
        if validated_data.get("completed_at"):
            validated_data["snoozed_until"] = None
        if "snoozed_until" in validated_data and validated_data["snoozed_until"]:
            validated_data["last_notified_at"] = None
        return super().update(instance, validated_data)


class CheckInSerializer(UserOwnedSerializer):
    create_follow_up_due_at = serializers.DateTimeField(write_only=True, required=False)
    create_follow_up_context = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = CheckIn
        fields = [
            "id",
            "partner",
            "question",
            "private_note",
            "follow_up",
            "create_follow_up_due_at",
            "create_follow_up_context",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "follow_up", "created_at", "updated_at"]

    def create(self, validated_data):
        due_at = validated_data.pop("create_follow_up_due_at", None)
        follow_up_context = validated_data.pop("create_follow_up_context", "")
        check_in = super().create(validated_data)
        if due_at:
            follow_up = FollowUp.objects.create(
                user=check_in.user,
                partner=check_in.partner,
                context=follow_up_context or f"Follow up on: {check_in.question[:80]}",
                due_at=due_at,
            )
            check_in.follow_up = follow_up
            check_in.save(update_fields=["follow_up", "updated_at"])
        return check_in


class PresenceSessionSerializer(UserOwnedSerializer):
    class Meta:
        model = PresenceSession
        fields = [
            "id",
            "partner",
            "duration_minutes",
            "started_at",
            "ended_at",
            "reflection_note",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_duration_minutes(self, value):
        if value not in (10, 15):
            raise serializers.ValidationError("Presence sessions should be 10 or 15 minutes for the MVP.")
        return value


class RepairMomentSerializer(UserOwnedSerializer):
    class Meta:
        model = RepairMoment
        fields = [
            "id",
            "partner",
            "what_happened",
            "what_was_missed",
            "repair_script",
            "completed_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class WeeklyReviewSerializer(UserOwnedSerializer):
    class Meta:
        model = WeeklyReview
        fields = ["id", "partner", "week_start", "noticed", "missed", "next_actions", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_week_start(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Weekly reviews should reflect a week that has started.")
        return value


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = ["id", "push_enabled", "reminder_time", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class PushSubscriptionSerializer(UserOwnedSerializer):
    class Meta:
        model = PushSubscription
        fields = ["id", "endpoint", "p256dh", "auth", "user_agent", "is_active", "created_at", "updated_at"]
        read_only_fields = ["id", "is_active", "created_at", "updated_at"]
