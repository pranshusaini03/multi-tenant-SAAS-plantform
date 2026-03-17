from django.db import transaction
from ..models import Role, Permission
from ..rbac_config import permissions_list, roles_config


def seed_permissions():
    """
    Create global permissions once.
    Safe to run multiple times.
    """
    permissions_map = {}

    for perm_code in permissions_list:
        perm, _ = Permission.objects.get_or_create(
            code=perm_code,
            defaults={
                "description": perm_code.replace("_", " ").title()
            }
        )
        permissions_map[perm_code] = perm

    return permissions_map


def seed_superadmin_role():
    """
    Create global SuperAdmin role (company=None).
    """
    permissions = seed_permissions()

    role, _ = Role.objects.get_or_create(
        name="SuperAdmin",
        company=None
    )

    role.permissions.set(
        [permissions[p] for p in roles_config["SuperAdmin"]]
    )

    return role


def seed_company_roles(company):
    """
    Create default roles for a specific company.
    Should be called when a when a api get hit.
    """

    if not company:
        raise ValueError("Company instance is required")

    permissions = seed_permissions()

    with transaction.atomic():

        for role_name, perms in roles_config.items():

            # Skip SuperAdmin for companies
            if role_name == "SuperAdmin":
                continue

            role, _ = Role.objects.get_or_create(
                name=role_name,
                company=company
            )

            role.permissions.set(
                [permissions[p] for p in perms]
            )

    return True