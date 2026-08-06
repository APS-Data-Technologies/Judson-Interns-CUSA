from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdminOrReadOnly
from universities.models import HackathonCohort, University
from universities.serializers import HackathonCohortSerializer, UniversitySerializer


class UniversityViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """No destroy — universities are foundational data, deactivated
    (is_active=False) via PATCH, never deleted (Story 2.1)."""

    queryset = University.objects.all()
    serializer_class = UniversitySerializer
    permission_classes = [IsAdminOrReadOnly]


class HackathonCohortViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    """Any authenticated user (operator or admin) can create/list — the
    scope doc explicitly says "operator creates cohort" (Story 2.2)."""

    queryset = HackathonCohort.objects.select_related("university").all()
    serializer_class = HackathonCohortSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
