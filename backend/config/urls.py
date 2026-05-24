from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts.views import CurrentUserView, LoginView, RegisterView
from apps.relationships.views import (
    CheckInViewSet,
    EmotionalNeedViewSet,
    FollowUpViewSet,
    NotificationPreferenceView,
    PartnerProfileViewSet,
    PresenceSessionViewSet,
    PrivacyExportView,
    PrivacyDeleteView,
    PushSubscriptionViewSet,
    RepairMomentViewSet,
    SilentBurdenViewSet,
    TodayView,
    WeeklyReviewViewSet,
)

router = DefaultRouter()
router.register("partner-profiles", PartnerProfileViewSet, basename="partner-profile")
router.register("emotional-needs", EmotionalNeedViewSet, basename="emotional-need")
router.register("silent-burdens", SilentBurdenViewSet, basename="silent-burden")
router.register("check-ins", CheckInViewSet, basename="check-in")
router.register("follow-ups", FollowUpViewSet, basename="follow-up")
router.register("push-subscriptions", PushSubscriptionViewSet, basename="push-subscription")
router.register("presence-sessions", PresenceSessionViewSet, basename="presence-session")
router.register("repair-moments", RepairMomentViewSet, basename="repair-moment")
router.register("weekly-reviews", WeeklyReviewViewSet, basename="weekly-review")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/register/", RegisterView.as_view(), name="register"),
    path("api/auth/login/", LoginView.as_view(), name="login"),
    path("api/auth/me/", CurrentUserView.as_view(), name="current-user"),
    path("api/today/", TodayView.as_view(), name="today"),
    path("api/notification-preferences/", NotificationPreferenceView.as_view(), name="notification-preferences"),
    path("api/privacy/export/", PrivacyExportView.as_view(), name="privacy-export"),
    path("api/privacy/delete/", PrivacyDeleteView.as_view(), name="privacy-delete"),
    path("api/", include(router.urls)),
]
