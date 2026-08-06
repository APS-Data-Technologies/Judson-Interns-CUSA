from rest_framework import serializers

from students.models import Student, StageEvent


class StudentSerializer(serializers.ModelSerializer):
    """Used for both list (pipeline board) and create. university/cohort_name
    are read-only conveniences derived through the cohort FK — Student never
    stores university directly (Story 2.3's decision)."""

    university = serializers.CharField(source="cohort.university.name", read_only=True)
    cohort_name = serializers.CharField(source="cohort.name", read_only=True)
    days_in_stage = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            "id",
            "name",
            "email",
            "cohort",
            "cohort_name",
            "university",
            "stage",
            "days_in_stage",
            "created_by",
            "created_at",
        ]
        read_only_fields = ["id", "stage", "created_by", "created_at"]
        # stage is read-only here on purpose — it's only ever changed via
        # StageTransitionService (advance/drop actions), never a direct PATCH.

    def get_days_in_stage(self, student):
        latest_event = getattr(student, "latest_event_at", None)
        if latest_event is None:
            return None
        from django.utils import timezone

        return (timezone.now() - latest_event).days


class StageEventSerializer(serializers.ModelSerializer):
    performed_by_username = serializers.CharField(
        source="performed_by.username", read_only=True
    )

    class Meta:
        model = StageEvent
        fields = [
            "id",
            "student",
            "from_stage",
            "to_stage",
            "performed_by",
            "performed_by_username",
            "performed_at",
        ]
        read_only_fields = fields  # fully read-only — append-only, no write serializer
