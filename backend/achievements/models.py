import uuid

from django.db import models

from accounts.models import User
from entities.models import Entity

STATUS_CHOICES = [("Completed", "Completed"), ("Not Completed", "Not Completed")]

MONTH_CHOICES = [(i, i) for i in range(1, 13)]


class Achievement(models.Model):
    """One monthly achievement report submitted for one entity.
    unique_together is the exact-duplicate guard (layer 3 of 3, see achievements/views.py).
    """

    ACHIEVEMENT_STATUS = [
        ("SUBMITTED", "Submitted"),
        ("VERIFIED", "Verified"),
        ("REJECTED", "Rejected"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    submitted_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="achievements_submitted")
    entity = models.ForeignKey(Entity, on_delete=models.PROTECT, related_name="achievements")
    month = models.IntegerField(choices=MONTH_CHOICES)
    year = models.IntegerField()

    status = models.CharField(max_length=10, choices=ACHIEVEMENT_STATUS, default="SUBMITTED")
    verified_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="achievements_verified"
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_remarks = models.TextField(blank=True)

    ack_number = models.CharField(max_length=50, unique=True, blank=True)
    ack_pdf = models.FileField(upload_to="acknowledgements/", null=True, blank=True)

    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("entity", "month", "year")
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.entity.name} {self.month}/{self.year}"


def evidence_upload_path(instance, filename):
    return f"achievements/{instance.achievement_id}/{filename}"


class AchievementFile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="files")
    file = models.FileField(upload_to=evidence_upload_path)
    original_name = models.CharField(max_length=500)
    content_type = models.CharField(max_length=100, blank=True)
    size = models.PositiveIntegerField(default=0)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="uploaded_files")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.original_name


class AchievementDeliverable(models.Model):
    """Section 1 of the template. Max 15 rows, enforced in the serializer."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="deliverables")
    serial_no = models.PositiveIntegerField()
    deliverable = models.TextField()
    monthly_target = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["serial_no"]


class AchievementRD(models.Model):
    """Section 2, Major R&D activities. Max 10 rows."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="rd_activities")
    serial_no = models.PositiveIntegerField()
    rd_activity = models.TextField()
    monthly_target = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["serial_no"]


class AchievementInfrastructure(models.Model):
    """Section 3, Major Technical Infrastructure. Max 5 rows."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="infrastructure")
    serial_no = models.PositiveIntegerField()
    infrastructure_activity = models.TextField()
    monthly_target = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["serial_no"]
        verbose_name_plural = "achievement infrastructure"


class AchievementFinancial(models.Model):
    """Section 4, Financial Targets. No fixed cap in the template."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="financials")
    serial_no = models.PositiveIntegerField()
    budget_head = models.CharField(max_length=300)
    expenditure_target_lakhs = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    achieved_lakhs = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["serial_no"]


class AchievementProcurement(models.Model):
    """Section 5, Major Procurement (DoS approval cases). Max 5 rows."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="procurement")
    serial_no = models.PositiveIntegerField()
    procurement_case = models.TextField()
    monthly_target = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["serial_no"]


class AchievementOtherRemark(models.Model):
    """Section 6, Any other remarks. Max 5 points, no status column in the template."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="other_remarks")
    serial_no = models.PositiveIntegerField()
    remark = models.TextField()

    class Meta:
        ordering = ["serial_no"]


class DuplicateAlert(models.Model):
    """Layer 2 of the duplicate guard: logged whenever a submission collides
    with Achievement's unique_together, before the 409 reaches the client."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="duplicate_attempts")
    entity = models.ForeignKey(Entity, on_delete=models.SET_NULL, null=True)
    month = models.IntegerField()
    year = models.IntegerField()
    matched_achievement = models.ForeignKey(
        Achievement, on_delete=models.SET_NULL, null=True, related_name="duplicate_attempts"
    )
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-attempted_at"]

    def __str__(self):
        return f"duplicate attempt: {self.entity} {self.month}/{self.year}"
