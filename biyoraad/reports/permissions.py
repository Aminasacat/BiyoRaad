from rest_framework.permissions import BasePermission

from biyoraad.accounts.models import Profile


def get_role(user):
    if user.is_superuser:
        return 'administrator'
    try:
        return user.profile.role
    except Profile.DoesNotExist:
        return 'community_member'


class ReportPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False

        role = get_role(request.user)
        if view.action in {'list', 'retrieve', 'metadata'}:
            return role in {
                'community_member',
                'water_officer',
                'administrator',
            }
        if view.action == 'create':
            return role == 'community_member'
        if view.action == 'partial_update':
            return role in {'water_officer', 'administrator'}
        return False

    def has_object_permission(self, request, view, report):
        role = get_role(request.user)
        if view.action == 'retrieve':
            return (
                role in {'water_officer', 'administrator'}
                or report.submitted_by_id == request.user.id
            )
        return (
            view.action == 'partial_update'
            and role in {'water_officer', 'administrator'}
        )
