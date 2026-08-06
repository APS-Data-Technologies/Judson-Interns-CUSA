"""
accounts.models — Story 1.2.

Profile carries the one piece of authorization data this app needs: role.
Deliberately a separate OneToOneField model rather than a custom User model
— swapping Django's AUTH_USER_MODEL mid-project is expensive and risky;
this gets the same result (role-per-user) without that cost.

Every User gets a Profile automatically via the post_save signal in
accounts/signals.py — never rely on a Profile existing without checking;
rely on it always existing, and if it doesn't, that's a signal bug to fix,
not a null-check to add everywhere.
"""

from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    class Role(models.TextChoices):
        OPERATOR = "operator", "Operator"
        ADMIN = "admin", "Admin"

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.OPERATOR,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"
