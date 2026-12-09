from rest_framework.permissions import SAFE_METHODS, BasePermission

from biyoraad.accounts.models import Profile


class LocationPermission(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        user = request.user
        if not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        try:
            return user.profile.role == 'administrator'
        except Profile.DoesNotExist:
            return False
