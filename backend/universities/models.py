"""
universities.models — Story 2.1 / 2.2.

University and HackathonCohort live in one app because they're one cohesive
concept for this project: "where a student's attribution comes from." A
Cohort without a University makes no sense, so splitting them into two apps
would just mean constant cross-app imports for no real separation of
concerns benefit.
"""

from django.conf import settings
from django.db import models


class University(models.Model):
    name = models.CharField(max_length=255, unique=True)
    region = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class HackathonCohort(models.Model):
    name = models.CharField(max_length=255)
    # PROTECT: a University with cohorts attached can't be silently deleted
    # out from under them — deactivate it instead (is_active=False).
    university = models.ForeignKey(
        University, on_delete=models.PROTECT, related_name="cohorts"
    )
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.university.name})"
