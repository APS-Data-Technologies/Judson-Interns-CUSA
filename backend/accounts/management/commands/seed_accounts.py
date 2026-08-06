"""
accounts.management.commands.seed_accounts — Story 1.2, subtask 1.2-T4.

Creates exactly 1 admin + 2 operator accounts, matching the scope doc's
"two Chennai operators" pilot team. Passwords are randomly generated and
printed once — never hardcoded into source, since this file is committed
to the repo and readable by anyone with access to it.

Safe to re-run: existing accounts are left untouched (idempotent), so this
can't be used to silently reset a real operator's password.

Usage:
    python manage.py seed_accounts
"""

import secrets

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

SEED_ACCOUNTS = [
    ("admin", "admin"),
    ("operator1", "operator"),
    ("operator2", "operator"),
]


class Command(BaseCommand):
    help = "Creates the initial 1 admin + 2 operator accounts for local/staging use."

    def handle(self, *args, **options):
        created_any = False

        for username, role in SEED_ACCOUNTS:
            if User.objects.filter(username=username).exists():
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipped '{username}' — already exists. "
                        "This command never overwrites an existing account."
                    )
                )
                continue

            password = secrets.token_urlsafe(12)
            user = User.objects.create_user(username=username, password=password)
            # The post_save signal already created a Profile with the
            # default role (operator) — update it if this account is admin.
            if role == "admin":
                user.profile.role = "admin"
                user.profile.save()

            created_any = True
            self.stdout.write(self.style.SUCCESS(f"Created '{username}' (role={role})"))
            self.stdout.write(f"  password: {password}")
            self.stdout.write(
                self.style.WARNING(
                    "  ^ shown once — store it now, it is not saved anywhere."
                )
            )

        if not created_any:
            self.stdout.write(
                self.style.WARNING("No accounts created — all three already exist.")
            )
