from django.conf import settings
from django.db import models


class OwnedModel(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class PartnerProfile(OwnedModel):
    name = models.CharField(max_length=120)
    relationship_context = models.TextField(blank=True)
    attention_preferences = models.TextField(blank=True)

    def __str__(self):
        return self.name


class EmotionalNeed(OwnedModel):
    partner = models.ForeignKey(PartnerProfile, on_delete=models.CASCADE, related_name="emotional_needs")
    need = models.CharField(max_length=220)
    preferred_response = models.TextField(blank=True)


class SilentBurden(OwnedModel):
    partner = models.ForeignKey(PartnerProfile, on_delete=models.CASCADE, related_name="silent_burdens")
    burden = models.TextField()
    visible_signal = models.TextField(blank=True)
    what_to_do = models.TextField(blank=True)
    what_not_to_do = models.TextField(blank=True)
    follow_up_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)


class FollowUp(OwnedModel):
    partner = models.ForeignKey(PartnerProfile, on_delete=models.CASCADE, related_name="follow_ups")
    context = models.TextField()
    due_at = models.DateTimeField()
    completed_at = models.DateTimeField(null=True, blank=True)
    snoozed_until = models.DateTimeField(null=True, blank=True)
    last_notified_at = models.DateTimeField(null=True, blank=True)


class CheckIn(OwnedModel):
    partner = models.ForeignKey(PartnerProfile, on_delete=models.CASCADE, related_name="check_ins")
    question = models.TextField()
    private_note = models.TextField(blank=True)
    follow_up = models.ForeignKey(FollowUp, on_delete=models.SET_NULL, null=True, blank=True)


class PresenceSession(OwnedModel):
    partner = models.ForeignKey(PartnerProfile, on_delete=models.CASCADE, related_name="presence_sessions")
    duration_minutes = models.PositiveSmallIntegerField(default=15)
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField(null=True, blank=True)
    reflection_note = models.TextField(blank=True)


class RepairMoment(OwnedModel):
    partner = models.ForeignKey(PartnerProfile, on_delete=models.CASCADE, related_name="repair_moments")
    what_happened = models.TextField()
    what_was_missed = models.TextField(blank=True)
    repair_script = models.TextField()
    completed_at = models.DateTimeField(null=True, blank=True)


class WeeklyReview(OwnedModel):
    partner = models.ForeignKey(PartnerProfile, on_delete=models.CASCADE, related_name="weekly_reviews")
    week_start = models.DateField()
    noticed = models.TextField(blank=True)
    missed = models.TextField(blank=True)
    next_actions = models.TextField(blank=True)


class NotificationPreference(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notification_preference")
    push_enabled = models.BooleanField(default=False)
    reminder_time = models.TimeField(default="09:00")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class PushSubscription(OwnedModel):
    endpoint = models.TextField(unique=True)
    p256dh = models.TextField()
    auth = models.TextField()
    user_agent = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Push subscription for {self.user_id}"
