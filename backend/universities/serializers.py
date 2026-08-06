from rest_framework import serializers

from universities.models import HackathonCohort, University


class UniversitySerializer(serializers.ModelSerializer):
    class Meta:
        model = University
        fields = ["id", "name", "region", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]


class HackathonCohortSerializer(serializers.ModelSerializer):
    university_name = serializers.CharField(source="university.name", read_only=True)

    class Meta:
        model = HackathonCohort
        fields = [
            "id",
            "name",
            "university",
            "university_name",
            "start_date",
            "end_date",
            "created_by",
            "created_at",
        ]
        read_only_fields = ["id", "created_by", "created_at"]

    def validate_university(self, university):
        if not university.is_active:
            raise serializers.ValidationError(
                f"'{university.name}' is not active — cannot create a cohort "
                f"under an inactive university."
            )
        return university
