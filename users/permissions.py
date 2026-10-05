from rest_framework.permissions import BasePermission, AllowAny


class HasModelPermission(BasePermission):
    def has_permission(self, request, view):
        required = getattr(view, 'required_permission', None)
        if required is None:
            return True
        return bool(request.user and request.user.has_perm(required))