from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Entity isolation is intentionally not enforced anywhere in this build:
    any authenticated user can view or submit for any of the 10 entities.
    This class only gates admin-only actions such as verification."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)
