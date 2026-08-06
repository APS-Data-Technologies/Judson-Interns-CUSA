"""
students.models — Story 3.1 / 3.5.

Student and StageEvent live together because a Student's `stage` field and
its StageEvent history must never drift apart — they're written together,
atomically, only by StageTransitionService (services.py in this app).
"""

from django.conf import settings
from django.db import models

from universities.models import HackathonCohort


class Stage(models.TextChoices):
    HACKATHON = "hackathon", "Hackathon"
    COURSE_ENROLLED = "course_enrolled", "Course Enrolled"
    INTERNSHIP = "internship", "Internship"
    PLACED = "placed", "Placed"
    DROPPED = "dropped", "Dropped"


class Student(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    # PROTECT, not CASCADE — a cohort with students attached can't be
    # silently deleted; this mirrors HackathonCohort -> University.
    cohort = models.ForeignKey(
        HackathonCohort, on_delete=models.PROTECT, related_name="students"
    )
    stage = models.CharField(
        max_length=20, choices=Stage.choices, default=Stage.HACKATHON
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.stage})"


class StageEvent(models.Model):
    """Append-only. The ONLY code path allowed to create a row here is
    StageTransitionService (services.py) — see docs/08_Epic1_Auth_Notes.md
    for the performed_by convention this enforces. No admin registration,
    no serializer update()/destroy() anywhere in this app: see
    students/api.py's ReadOnlyModelViewSet and the test asserting 405 on
    write methods."""

    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="stage_events"
    )
    from_stage = models.CharField(
        max_length=20, choices=Stage.choices, null=True, blank=True
    )
    to_stage = models.CharField(max_length=20, choices=Stage.choices)
    # PROTECT: an audit log must never lose who performed an action —
    # deactivate a departed operator's account, never delete it.
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    performed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["performed_at"]

    def __str__(self):
        return f"{self.student.name}: {self.from_stage} -> {self.to_stage}"
