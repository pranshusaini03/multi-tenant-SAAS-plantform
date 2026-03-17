from django.core.management.base import BaseCommand
from accounts.services.rbac_service import (
    seed_permissions,
    seed_superadmin_role
)


class Command(BaseCommand):
    help = "Seeds global RBAC (permissions + superadmin)"

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding permissions...")
        seed_permissions()

        self.stdout.write("Seeding SuperAdmin role...")
        seed_superadmin_role()

        self.stdout.write(self.style.SUCCESS("RBAC seeding complete!"))