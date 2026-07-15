from django.contrib import admin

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


class DeliverableInline(admin.TabularInline):
    model = AchievementDeliverable
    extra = 0


class RDInline(admin.TabularInline):
    model = AchievementRD
    extra = 0


class InfrastructureInline(admin.TabularInline):
    model = AchievementInfrastructure
    extra = 0


class FinancialInline(admin.TabularInline):
    model = AchievementFinancial
    extra = 0


class ProcurementInline(admin.TabularInline):
    model = AchievementProcurement
    extra = 0


class OtherRemarkInline(admin.TabularInline):
    model = AchievementOtherRemark
    extra = 0


class FileInline(admin.TabularInline):
    model = AchievementFile
    extra = 0


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ("entity", "month", "year", "status", "submitted_by", "submitted_at")
    list_filter = ("status", "entity", "year", "month")
    inlines = [
        DeliverableInline, RDInline, InfrastructureInline,
        FinancialInline, ProcurementInline, OtherRemarkInline, FileInline,
    ]


@admin.register(DuplicateAlert)
class DuplicateAlertAdmin(admin.ModelAdmin):
    list_display = ("entity", "month", "year", "user", "matched_achievement", "attempted_at")
    list_filter = ("entity",)
