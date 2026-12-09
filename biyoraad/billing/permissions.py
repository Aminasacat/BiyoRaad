from rest_framework.permissions import BasePermission

from biyoraad.reports.permissions import get_role

STAFF_ROLES = {'administrator', 'water_officer'}


def is_staff_role(user):
    return user.is_authenticated and get_role(user) in STAFF_ROLES


class BillingPermission(BasePermission):
    """Any signed-in user can read their own records; staff manage all.

    Members may only create payments (for their own bills). Deleting is
    limited to administrators.
    """

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        role = get_role(request.user)
        if view.action in {'list', 'retrieve', 'metadata'}:
            return True
        if view.action == 'create':
            if getattr(view, 'member_can_create', False):
                return True
            return role in STAFF_ROLES
        if view.action in {'partial_update', 'update'}:
            return role in STAFF_ROLES
        if view.action == 'destroy':
            return role == 'administrator'
        return False
