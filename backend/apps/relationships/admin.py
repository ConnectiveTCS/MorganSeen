from django.contrib import admin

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

admin.site.register(PartnerProfile)
admin.site.register(EmotionalNeed)
admin.site.register(SilentBurden)
admin.site.register(CheckIn)
admin.site.register(FollowUp)
admin.site.register(PresenceSession)
admin.site.register(RepairMoment)
admin.site.register(WeeklyReview)
admin.site.register(NotificationPreference)
admin.site.register(PushSubscription)
