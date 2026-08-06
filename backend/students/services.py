"""
students.services — Story 3.3 / 3.4 / 3.5.

StageTransitionService is the *only* code path in this codebase allowed to
change Student.stage or create a StageEvent. Every write path (the
`advance` and `drop` API actions, and nothing else) must go through this
service — never set `student.stage = ...` directly anywhere else. A
repo-wide grep for `StageEvent.objects.create` should return exactly one
hit, inside this file.
"""

from django.core.exceptions import ValidationError
from django.db import transaction

from students.models import Stage, StageEvent

# The only legal forward transitions. Dropped is handled separately below
# since it's reachable from multiple stages, not a single linear "next".
_NEXT_STAGE = {
    Stage.HACKATHON: Stage.COURSE_ENROLLED,
    Stage.COURSE_ENROLLED: Stage.INTERNSHIP,
    Stage.INTERNSHIP: Stage.PLACED,
}

# Stages from which "drop" is a legal transition. Deliberately does NOT
# include PLACED — see docs/06_Sprint_1_Backlog.md, Story 3.4 for the full
# reasoning (commission integrity + funnel-analytics accuracy). DROPPED
# itself is excluded too: dropped is terminal, no "undrop" in Sprint 1.
_DROPPABLE_FROM = {Stage.HACKATHON, Stage.COURSE_ENROLLED, Stage.INTERNSHIP}


class StageTransitionService:
    @staticmethod
    @transaction.atomic
    def create_student_with_initial_event(student, user):
        """Called once, at Student creation (students/api.py). Writes the
        first StageEvent (from_stage=None) in the same transaction as the
        Student row, so a Student can never exist without history."""
        student.save()
        StageEvent.objects.create(
            student=student,
            from_stage=None,
            to_stage=student.stage,
            performed_by=user,
        )
        return student

    @staticmethod
    @transaction.atomic
    def advance(student, user):
        """Moves a student to its one legal next stage. Raises
        ValidationError (not a bare exception) so the API layer can turn
        this into a clean 400 naming both stages."""
        current = student.stage
        next_stage = _NEXT_STAGE.get(current)
        if next_stage is None:
            raise ValidationError(
                f"Cannot advance from '{current}' — it has no next stage "
                f"(either already terminal, or advance a dropped student "
                f"is not a supported transition)."
            )
        return StageTransitionService._transition(student, next_stage, user)

    @staticmethod
    @transaction.atomic
    def drop(student, user):
        """Marks a student Dropped, if the current stage allows it."""
        current = student.stage
        if current not in _DROPPABLE_FROM:
            raise ValidationError(
                f"Cannot mark Dropped from '{current}' — Dropped is only "
                f"reachable from hackathon, course_enrolled, or internship."
            )
        return StageTransitionService._transition(student, Stage.DROPPED, user)

    @staticmethod
    def _transition(student, target_stage, user):
        from_stage = student.stage
        student.stage = target_stage
        student.save(update_fields=["stage"])
        StageEvent.objects.create(
            student=student,
            from_stage=from_stage,
            to_stage=target_stage,
            performed_by=user,
        )
        return student
