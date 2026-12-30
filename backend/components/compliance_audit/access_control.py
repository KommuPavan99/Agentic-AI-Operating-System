class AccessControl:

    ROLE_PERMISSIONS = {

        "admin": [
            "read",
            "execute",
            "manage",
            "approve",
            "view_audit"
        ],

        "operator": [
            "read",
            "execute"
        ],

        "viewer": [
            "read"
        ]
    }

    def check_permission(self, role, permission):

        role = role.lower()

        permissions = self.ROLE_PERMISSIONS.get(role, [])

        return permission in permissions

    def get_permissions(self, role):

        return self.ROLE_PERMISSIONS.get(
            role.lower(),
            []
        )

    def authorize(self, role, permission):

        if not self.check_permission(role, permission):

            raise PermissionError(
                f"Role '{role}' is not authorized "
                f"to perform '{permission}'."
            )

        return True