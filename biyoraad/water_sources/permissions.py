from rest_framework.permissions import SAFE_METHODS, BasePermission

from biyoraad.accounts.models import Profile


def get_role(user):
    if user.is_superuser:
        return 'administrator'
    try:
        return user.profile.role
    except Profile.DoesNotExist:
        return None


class WaterSourcePermission(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        role = get_role(request.user) if request.user.is_authenticated else None
        if request.method == 'DELETE':
            return role == 'administrator'
        return role in {'administrator', 'water_officer'}
