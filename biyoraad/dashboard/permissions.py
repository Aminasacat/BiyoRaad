from rest_framework.permissions import BasePermission

from biyoraad.reports.permissions import get_role


class DashboardPermission(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and get_role(request.user) in {
                'community_member',
                'water_officer',
                'administrator',
            }
        )
