from django.core.management.base import BaseCommand

from accounts.models import User
from entities.models import Entity

# Exact UUIDs and names as given, so anything referencing these IDs elsewhere
# stays valid.
ENTITIES = [
    ("632f25e6-960b-43e8-bd1c-83c370eebed2", "ADMIN"),
    ("62ae6119-9c79-4d7a-bb70-ed5c3fb64ddd", "ASDWA"),
    ("8e22874e-891b-4c4b-8c6e-5b38f6faa87b", "BGWSA"),
    ("9882e67d-de64-45f2-a6db-cad08ef245a2", "DPA"),
    ("d0e90924-8dbf-4838-8256-7dede3a7ea75", "ECSA"),
    ("15649617-eab1-480b-bc0f-989764a2674a", "MSA"),
    ("dcdf829a-205f-47cf-bbf6-04f9e6ac8c14", "RSA"),
    ("d9b00d3e-34e2-429b-9119-8cc34d886800", "RRSC"),
    ("cf6b9fac-e3e0-4a43-a424-b8f9147a937b", "SDRISA"),
    ("7c3f8aeb-08cb-4529-b269-9ba6ca36815f", "SRQA"),
]

USERS = [
    ("d29cca6c-abb2-4f61-a921-759880004a38", "Admin One", "phaneendra41522@gmail.com", "admin123", "ADMIN", "632f25e6-960b-43e8-bd1c-83c370eebed2"),
    ("76407dfc-bc0d-435a-a0b6-78f54cc28e85", "User One", "pmdnrsc@gmail.com", "user123", "USER", "62ae6119-9c79-4d7a-bb70-ed5c3fb64ddd"),
]


class Command(BaseCommand):
    help = "Seeds the 10 real NRSC entities and the 2 real starter users, with the given UUIDs."

    def handle(self, *args, **options):
        for entity_id, name in ENTITIES:
            entity, created = Entity.objects.update_or_create(
                id=entity_id, defaults={"name": name}
            )
            self.stdout.write(f"{'created' if created else 'exists '}  entity  {name}")

        for user_id, name, email, password, role, home_entity_id in USERS:
            user, created = User.objects.get_or_create(
                id=user_id,
                defaults={
                    "name": name,
                    "email": email,
                    "role": role,
                    "home_entity_id": home_entity_id,
                    "is_staff": role == "ADMIN",
                    "is_superuser": role == "ADMIN",
                },
            )
            if created:
                user.set_password(password)
                user.save(update_fields=["password"])
            self.stdout.write(f"{'created' if created else 'exists '}  user    {email} / {password}")

        self.stdout.write(self.style.SUCCESS("Seed complete."))
