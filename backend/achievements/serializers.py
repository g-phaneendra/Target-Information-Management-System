from rest_framework import serializers

from accounts.serializers import UserSerializer
from entities.models import Entity
from entities.serializers import EntitySerializer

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
    STATUS_CHOICES,
)

# --- section caps, from the real PMD template ---
SECTION_LIMITS = {
    "deliverables": 15,
    "rd_activities": 10,
    "infrastructure": 5,
    "financials": 10,   # template leaves this uncapped; 10 is a sane working limit
    "procurement": 5,
    "other_remarks": 5,
}


# --- write-side, one plain Serializer per section (no `achievement` FK yet) ---

class DeliverableInputSerializer(serializers.Serializer):
    serial_no = serializers.IntegerField()
    deliverable = serializers.CharField()
    monthly_target = serializers.CharField(allow_blank=True, required=False)
    status = serializers.ChoiceField(choices=STATUS_CHOICES)
    remarks = serializers.CharField(allow_blank=True, required=False)


class RDInputSerializer(serializers.Serializer):
    serial_no = serializers.IntegerField()
    rd_activity = serializers.CharField()
    monthly_target = serializers.CharField(allow_blank=True, required=False)
    status = serializers.ChoiceField(choices=STATUS_CHOICES)
    remarks = serializers.CharField(allow_blank=True, required=False)


class InfrastructureInputSerializer(serializers.Serializer):
    serial_no = serializers.IntegerField()
    infrastructure_activity = serializers.CharField()
    monthly_target = serializers.CharField(allow_blank=True, required=False)
    status = serializers.ChoiceField(choices=STATUS_CHOICES)
    remarks = serializers.CharField(allow_blank=True, required=False)


class FinancialInputSerializer(serializers.Serializer):
    serial_no = serializers.IntegerField()
    budget_head = serializers.CharField()
    expenditure_target_lakhs = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    achieved_lakhs = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    remarks = serializers.CharField(allow_blank=True, required=False)


class ProcurementInputSerializer(serializers.Serializer):
    serial_no = serializers.IntegerField()
    procurement_case = serializers.CharField()
    monthly_target = serializers.CharField(allow_blank=True, required=False)
    status = serializers.ChoiceField(choices=STATUS_CHOICES)
    remarks = serializers.CharField(allow_blank=True, required=False)


class OtherRemarkInputSerializer(serializers.Serializer):
    serial_no = serializers.IntegerField()
    remark = serializers.CharField()


class AchievementCreateSerializer(serializers.Serializer):
    """Validates the `payload` JSON string sent alongside multipart evidence
    files. See achievements/views.py for how the two are combined."""

    entity = serializers.PrimaryKeyRelatedField(queryset=Entity.objects.all())
    month = serializers.IntegerField(min_value=1, max_value=12)
    year = serializers.IntegerField(min_value=2020, max_value=2100)

    deliverables = DeliverableInputSerializer(many=True, required=False, default=list)
    rd_activities = RDInputSerializer(many=True, required=False, default=list)
    infrastructure = InfrastructureInputSerializer(many=True, required=False, default=list)
    financials = FinancialInputSerializer(many=True, required=False, default=list)
    procurement = ProcurementInputSerializer(many=True, required=False, default=list)
    other_remarks = OtherRemarkInputSerializer(many=True, required=False, default=list)

    def validate(self, attrs):
        for field, limit in SECTION_LIMITS.items():
            count = len(attrs.get(field) or [])
            if count > limit:
                raise serializers.ValidationError(
                    {field: f"Maximum {limit} rows allowed, got {count}."}
                )
        return attrs


# --- read side, straightforward ModelSerializers for display ---

class DeliverableSerializer(serializers.ModelSerializer):
    class Meta:
        model = AchievementDeliverable
        fields = ["serial_no", "deliverable", "monthly_target", "status", "remarks"]


class RDSerializer(serializers.ModelSerializer):
    class Meta:
        model = AchievementRD
        fields = ["serial_no", "rd_activity", "monthly_target", "status", "remarks"]


class InfrastructureSerializer(serializers.ModelSerializer):
    class Meta:
        model = AchievementInfrastructure
        fields = ["serial_no", "infrastructure_activity", "monthly_target", "status", "remarks"]


class FinancialSerializer(serializers.ModelSerializer):
    class Meta:
        model = AchievementFinancial
        fields = ["serial_no", "budget_head", "expenditure_target_lakhs", "achieved_lakhs", "remarks"]


class ProcurementSerializer(serializers.ModelSerializer):
    class Meta:
        model = AchievementProcurement
        fields = ["serial_no", "procurement_case", "monthly_target", "status", "remarks"]


class OtherRemarkSerializer(serializers.ModelSerializer):
    class Meta:
        model = AchievementOtherRemark
        fields = ["serial_no", "remark"]


class AchievementFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = AchievementFile
        fields = ["id", "file", "original_name", "content_type", "size", "uploaded_at"]


class AchievementDetailSerializer(serializers.ModelSerializer):
    entity = EntitySerializer(read_only=True)
    submitted_by = UserSerializer(read_only=True)
    verified_by = UserSerializer(read_only=True)
    deliverables = DeliverableSerializer(many=True, read_only=True)
    rd_activities = RDSerializer(many=True, read_only=True)
    infrastructure = InfrastructureSerializer(many=True, read_only=True)
    financials = FinancialSerializer(many=True, read_only=True)
    procurement = ProcurementSerializer(many=True, read_only=True)
    other_remarks = OtherRemarkSerializer(many=True, read_only=True)
    files = AchievementFileSerializer(many=True, read_only=True)

    class Meta:
        model = Achievement
        fields = [
            "id", "entity", "month", "year", "status",
            "submitted_by", "verified_by", "verified_at", "verification_remarks",
            "ack_number", "ack_pdf", "submitted_at",
            "deliverables", "rd_activities", "infrastructure",
            "financials", "procurement", "other_remarks", "files",
        ]


class AchievementListSerializer(serializers.ModelSerializer):
    entity = EntitySerializer(read_only=True)
    submitted_by = UserSerializer(read_only=True)

    class Meta:
        model = Achievement
        fields = ["id", "entity", "month", "year", "status", "ack_number", "ack_pdf", "submitted_at", "submitted_by"]


class DuplicateAlertSerializer(serializers.ModelSerializer):
    entity = EntitySerializer(read_only=True)
    user = UserSerializer(read_only=True)

    class Meta:
        model = DuplicateAlert
        fields = ["id", "entity", "month", "year", "user", "matched_achievement", "attempted_at"]
