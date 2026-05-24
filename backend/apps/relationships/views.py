from datetime import timedelta

from django.contrib.auth import logout
from django.db.models import Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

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
from .serializers import (
    CheckInSerializer,
    EmotionalNeedSerializer,
    FollowUpSerializer,
    NotificationPreferenceSerializer,
    PartnerProfileSerializer,
    PresenceSessionSerializer,
    PushSubscriptionSerializer,
    RepairMomentSerializer,
    SilentBurdenSerializer,
    WeeklyReviewSerializer,
)


class UserOwnedViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        return self.queryset.filter(user=self.request.user).order_by("-updated_at")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PartnerProfileViewSet(UserOwnedViewSet):
    queryset = PartnerProfile.objects.all()
    serializer_class = PartnerProfileSerializer


class EmotionalNeedViewSet(UserOwnedViewSet):
    queryset = EmotionalNeed.objects.select_related("partner")
    serializer_class = EmotionalNeedSerializer


class SilentBurdenViewSet(UserOwnedViewSet):
    queryset = SilentBurden.objects.select_related("partner")
    serializer_class = SilentBurdenSerializer


class FollowUpViewSet(UserOwnedViewSet):
    queryset = FollowUp.objects.select_related("partner")
    serializer_class = FollowUpSerializer

    def get_queryset(self):
        return super().get_queryset().filter(completed_at__isnull=True)


class CheckInViewSet(UserOwnedViewSet):
    queryset = CheckIn.objects.select_related("partner", "follow_up")
    serializer_class = CheckInSerializer


class PresenceSessionViewSet(UserOwnedViewSet):
    queryset = PresenceSession.objects.select_related("partner")
    serializer_class = PresenceSessionSerializer


class RepairMomentViewSet(UserOwnedViewSet):
    queryset = RepairMoment.objects.select_related("partner")
    serializer_class = RepairMomentSerializer


class WeeklyReviewViewSet(UserOwnedViewSet):
    queryset = WeeklyReview.objects.select_related("partner")
    serializer_class = WeeklyReviewSerializer


class PushSubscriptionViewSet(UserOwnedViewSet):
    queryset = PushSubscription.objects.all()
    serializer_class = PushSubscriptionSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        PushSubscription.objects.filter(endpoint=serializer.validated_data["endpoint"]).exclude(user=request.user).delete()
        subscription, _ = PushSubscription.objects.update_or_create(
            endpoint=serializer.validated_data["endpoint"],
            user=request.user,
            defaults={
                "p256dh": serializer.validated_data["p256dh"],
                "auth": serializer.validated_data["auth"],
                "user_agent": serializer.validated_data.get("user_agent", ""),
                "is_active": True,
            },
        )
        return Response(self.get_serializer(subscription).data, status=status.HTTP_201_CREATED)


class NotificationPreferenceView(APIView):
    def get_object(self, request):
        preference, _ = NotificationPreference.objects.get_or_create(user=request.user)
        return preference

    def get(self, request):
        return Response(NotificationPreferenceSerializer(self.get_object(request)).data)

    def patch(self, request):
        serializer = NotificationPreferenceSerializer(self.get_object(request), data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class TodayView(APIView):
    check_in_questions = [
        "What have you been carrying quietly this week?",
        "Did anything make you feel alone today?",
        "Do you need comfort, help, advice, or quiet presence?",
    ]

    def get(self, request):
        now = timezone.now()
        today = timezone.localdate()
        partner = PartnerProfile.objects.filter(user=request.user).order_by("-updated_at").first()
        if partner is None:
            return Response(
                {
                    "kind": "create_partner",
                    "verb": "notice",
                    "title": "Begin with one private profile",
                    "prompt": "Add the basic context that helps you remember how to show up with care.",
                }
            )

        active_followups = FollowUp.objects.filter(user=request.user, completed_at__isnull=True).filter(
            Q(snoozed_until__isnull=True) | Q(snoozed_until__lte=now)
        )
        overdue = active_followups.filter(due_at__lt=now).order_by("due_at").first()
        if overdue:
            return Response(self._follow_up_payload("overdue_follow_up", "remember", "Return to what was shared", overdue))

        due = active_followups.filter(due_at__date=today).order_by("due_at").first()
        if due:
            return Response(self._follow_up_payload("due_follow_up", "remember", "A follow-up is ready", due))

        if not CheckIn.objects.filter(user=request.user, partner=partner, created_at__date=today).exists():
            return Response(
                {
                    "kind": "daily_check_in",
                    "verb": "ask",
                    "title": "Ask one better question",
                    "prompt": self.check_in_questions[today.toordinal() % len(self.check_in_questions)],
                    "partner": PartnerProfileSerializer(partner).data,
                }
            )

        if not PresenceSession.objects.filter(user=request.user, partner=partner, started_at__date=today).exists():
            return Response(
                {
                    "kind": "presence_mode",
                    "verb": "listen",
                    "title": "Make a protected listening space",
                    "prompt": "For the next 15 minutes, your only job is to help them feel safe, heard, and not alone.",
                    "partner": PartnerProfileSerializer(partner).data,
                }
            )

        last_repair = RepairMoment.objects.filter(user=request.user, partner=partner).order_by("-updated_at").first()
        if last_repair is None or last_repair.updated_at < now - timedelta(days=7):
            return Response(
                {
                    "kind": "repair_reflection",
                    "verb": "repair",
                    "title": "Check whether anything needs repair",
                    "prompt": "If you missed a moment recently, write the repair before defensiveness has a chance to lead.",
                    "partner": PartnerProfileSerializer(partner).data,
                }
            )

        week_start = today - timedelta(days=today.weekday())
        if not WeeklyReview.objects.filter(user=request.user, partner=partner, week_start=week_start).exists():
            return Response(
                {
                    "kind": "weekly_review",
                    "verb": "notice",
                    "title": "Reflect on the week",
                    "prompt": "Notice what helped, what was missed, and one action for the week ahead.",
                    "partner": PartnerProfileSerializer(partner).data,
                    "week_start": week_start.isoformat(),
                }
            )

        return Response(
            {
                "kind": "steady_presence",
                "verb": "listen",
                "title": "Keep the space open",
                "prompt": "There is no urgent item. Choose one small way to be present without making care feel like a task.",
                "partner": PartnerProfileSerializer(partner).data,
            }
        )

    def _follow_up_payload(self, kind, verb, title, follow_up):
        return {
            "kind": kind,
            "verb": verb,
            "title": title,
            "prompt": "Follow up with care and listen first.",
            "follow_up": FollowUpSerializer(follow_up).data,
            "partner": PartnerProfileSerializer(follow_up.partner).data,
        }


class PrivacyExportView(APIView):
    def get(self, request):
        user = request.user
        data = {
            "exported_at": timezone.now().isoformat(),
            "user": {"id": user.id, "email": user.email, "username": user.username},
            "partner_profiles": PartnerProfileSerializer(PartnerProfile.objects.filter(user=user), many=True).data,
            "emotional_needs": EmotionalNeedSerializer(EmotionalNeed.objects.filter(user=user), many=True).data,
            "silent_burdens": SilentBurdenSerializer(SilentBurden.objects.filter(user=user), many=True).data,
            "check_ins": CheckInSerializer(CheckIn.objects.filter(user=user), many=True).data,
            "follow_ups": FollowUpSerializer(FollowUp.objects.filter(user=user), many=True).data,
            "presence_sessions": PresenceSessionSerializer(PresenceSession.objects.filter(user=user), many=True).data,
            "repair_moments": RepairMomentSerializer(RepairMoment.objects.filter(user=user), many=True).data,
            "weekly_reviews": WeeklyReviewSerializer(WeeklyReview.objects.filter(user=user), many=True).data,
            "notification_preference": NotificationPreferenceSerializer(
                NotificationPreference.objects.get_or_create(user=user)[0]
            ).data,
            "push_subscriptions": PushSubscriptionSerializer(PushSubscription.objects.filter(user=user), many=True).data,
        }
        return Response(data)


class PrivacyDeleteView(APIView):
    def delete(self, request):
        user = request.user
        user.delete()
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)
