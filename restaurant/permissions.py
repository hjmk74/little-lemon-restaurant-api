from rest_framework.permissions import SAFE_METHODS, BasePermission, IsAdminUser


class PublicReadOnlyOrAdmin(BasePermission):
    """Allow public reads; reserve menu changes for staff users."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return IsAdminUser().has_permission(request, view)


class PublicBookingCreateOrAdmin(BasePermission):
    """Allow visitors to create bookings; keep booking records staff-only."""

    def has_permission(self, request, view):
        if request.method == "OPTIONS":
            return True
        if getattr(view, "action", None) == "create":
            return True
        return IsAdminUser().has_permission(request, view)
