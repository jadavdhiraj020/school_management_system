from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):
    """Allows access only to super admin users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "SUPER_ADMIN"
        )


class IsSchoolAdmin(BasePermission):
    """Allows access only to school admin users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN")
        )


class IsTeacher(BasePermission):
    """Allows access only to teacher users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN", "TEACHER")
        )


class IsStudent(BasePermission):
    """Allows access only to student users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "STUDENT"
        )


class IsParent(BasePermission):
    """Allows access only to parent users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "PARENT"
        )


class IsAccountant(BasePermission):
    """Allows access only to accountant users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN", "ACCOUNTANT")
        )


class IsLibrarian(BasePermission):
    """Allows access only to librarian users."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN", "LIBRARIAN")
        )


class IsOwnerOrAdmin(BasePermission):
    """Object-level permission: owner or admin can access."""
    def has_object_permission(self, request, view, obj):
        if request.user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN"):
            return True
        # Check if the object has a 'user' attribute
        if hasattr(obj, "user"):
            return obj.user == request.user
        return False


class IsParentOfStudent(BasePermission):
    """Object-level permission: parent can only access their own children's data."""
    def has_object_permission(self, request, view, obj):
        if request.user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN"):
            return True
        if request.user.role == "PARENT":
            if hasattr(obj, "parent") and hasattr(obj.parent, "user"):
                return obj.parent.user == request.user
            # If the object IS a student, check parent relationship
            if hasattr(obj, "student_parent"):
                return obj.student_parent.user == request.user
        return False
