"""
accounts.permissions — Story 1.2 / 1.4.

IsAdmin is the one permission class every admin-only endpoint uses,
including the activity log (Story 1.4, wired up once StageEvent exists in
Epic 3) and the University management endpoint (Story 2.1).
"""

from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdmin(BasePermission):
    """Grants access only to authenticated users whose Profile.role is
    'admin'. Deliberately checks request.user.profile.role rather than a
    Django group or is_staff/is_superuser — role is a project-specific
    concept, and mixing it with Django's built-in staff/superuser flags
    would blur two different things (Django admin-site access vs. this
    app's operator/admin distinction)."""

    message = "This action is restricted to admin accounts."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and hasattr(user, "profile")
            and user.profile.role == "admin"
        )


class IsAdminOrReadOnly(BasePermission):
    """Any authenticated user can read (needed for dropdowns — Story 2.1);
    only admin can write. Used by University's endpoint."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return IsAdmin().has_permission(request, view)
