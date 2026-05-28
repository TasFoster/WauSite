from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Object-level: only the owner may write. Read is open.

    Looks for a `user`, `owner`, or `author` attribute on the object.
    """

    owner_fields = ("user", "owner", "author", "sender")

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        for field in self.owner_fields:
            if hasattr(obj, field):
                return getattr(obj, field) == request.user
        return False
