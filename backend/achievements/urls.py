from django.urls import path

from .views import (
    AchievementCreateView,
    AchievementDetailView,
    AchievementListView,
    AchievementVerifyView,
    DuplicateAlertListView,
)

urlpatterns = [
    path("", AchievementListView.as_view(), name="achievement-list"),
    path("create/", AchievementCreateView.as_view(), name="achievement-create"),
    path("<uuid:pk>/", AchievementDetailView.as_view(), name="achievement-detail"),
    path("<uuid:pk>/verify/", AchievementVerifyView.as_view(), name="achievement-verify"),
    path("duplicate-alerts/", DuplicateAlertListView.as_view(), name="duplicate-alert-list"),
]
