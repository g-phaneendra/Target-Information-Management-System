import json

from django.db import IntegrityError, transaction
from django.utils import timezone
from django_q.tasks import async_task
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend

from core.permissions import IsAdmin

from .models import (
    Achievement,
    AchievementDeliverable,
    AchievementFile,
    AchievementFinancial,
    AchievementInfrastructure,
    AchievementOtherRemark,
    AchievementProcurement,
    AchievementRD,
    DuplicateAlert,
)
from .serializers import (
    AchievementCreateSerializer,
    AchievementDetailSerializer,
    AchievementListSerializer,
    DuplicateAlertSerializer,
)
from .utils import validate_evidence_file


class AchievementListView(ListAPIView):
    """Entity isolation is not enforced here: any authenticated user can see
    every entity's achievements, per the project's current design decision."""

    queryset = Achievement.objects.select_related("entity", "submitted_by").all()
    serializer_class = AchievementListSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["entity", "month", "year", "status"]


class AchievementDetailView(RetrieveAPIView):
    queryset = Achievement.objects.all()
    serializer_class = AchievementDetailSerializer


class AchievementCreateView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        try:
            payload = json.loads(request.data.get("payload", "{}"))
        except json.JSONDecodeError:
            raise ValidationError({"payload": "Must be a valid JSON string."})

        serializer = AchievementCreateSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        uploaded_files = request.FILES.getlist("files")
        for f in uploaded_files:
            validate_evidence_file(f)  # raises ValidationError before anything is written

        with transaction.atomic():
            try:
                with transaction.atomic():  # savepoint: only this insert can collide
                    achievement = Achievement.objects.create(
                        submitted_by=request.user,
                        entity=data["entity"],
                        month=data["month"],
                        year=data["year"],
                    )
            except IntegrityError:
                existing = Achievement.objects.filter(
                    entity=data["entity"], month=data["month"], year=data["year"]
                ).first()
                DuplicateAlert.objects.create(
                    user=request.user,
                    entity=data["entity"],
                    month=data["month"],
                    year=data["year"],
                    matched_achievement=existing,
                )
                async_task(
                    "achievements.tasks.send_duplicate_alert_email",
                    str(existing.id) if existing else None,
                    request.user.email,
                    data["entity"].name,
                    data["month"],
                    data["year"],
                )
                return Response(
                    {"detail": "Achievement already submitted for this entity, month, and year."},
                    status=409,
                )

            achievement.ack_number = (
                f"ACH-{data['year']}-{data['entity'].name}-{achievement.id.hex[:8].upper()}"
            )
            achievement.save(update_fields=["ack_number"])

            AchievementDeliverable.objects.bulk_create(
                [AchievementDeliverable(achievement=achievement, **row) for row in data["deliverables"]]
            )
            AchievementRD.objects.bulk_create(
                [AchievementRD(achievement=achievement, **row) for row in data["rd_activities"]]
            )
            AchievementInfrastructure.objects.bulk_create(
                [AchievementInfrastructure(achievement=achievement, **row) for row in data["infrastructure"]]
            )
            AchievementFinancial.objects.bulk_create(
                [AchievementFinancial(achievement=achievement, **row) for row in data["financials"]]
            )
            AchievementProcurement.objects.bulk_create(
                [AchievementProcurement(achievement=achievement, **row) for row in data["procurement"]]
            )
            AchievementOtherRemark.objects.bulk_create(
                [AchievementOtherRemark(achievement=achievement, **row) for row in data["other_remarks"]]
            )

            for f in uploaded_files:
                AchievementFile.objects.create(
                    achievement=achievement,
                    file=f,
                    original_name=f.name,
                    content_type=f.content_type or "",
                    size=f.size,
                    uploaded_by=request.user,
                )

            transaction.on_commit(
                lambda: async_task("achievements.tasks.send_achievement_ack_email", str(achievement.id))
            )

        achievement.refresh_from_db()
        return Response(AchievementDetailSerializer(achievement).data, status=201)


class AchievementVerifyView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            achievement = Achievement.objects.get(pk=pk)
        except Achievement.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)

        action = request.data.get("action")
        if action not in ("VERIFIED", "REJECTED"):
            raise ValidationError({"action": "Must be 'VERIFIED' or 'REJECTED'."})

        achievement.status = action
        achievement.verified_by = request.user
        achievement.verified_at = timezone.now()
        achievement.verification_remarks = request.data.get("remarks", "")
        achievement.save(update_fields=["status", "verified_by", "verified_at", "verification_remarks"])

        return Response(AchievementDetailSerializer(achievement).data)


class DuplicateAlertListView(ListAPIView):
    queryset = DuplicateAlert.objects.select_related("entity", "user", "matched_achievement").all()
    serializer_class = DuplicateAlertSerializer
