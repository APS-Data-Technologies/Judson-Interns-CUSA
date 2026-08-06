import django_filters
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Max
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsAdmin
from students.models import Student, StageEvent
from students.serializers import StageEventSerializer, StudentSerializer
from students.services import StageTransitionService


class StudentFilter(django_filters.FilterSet):
    """Story 3.7 (Should/stretch) — filter the pipeline board."""

    university = django_filters.CharFilter(
        field_name="cohort__university__id", lookup_expr="exact"
    )
    cohort = django_filters.NumberFilter(field_name="cohort__id")
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = Student
        fields = ["university", "cohort", "search"]

    def filter_search(self, queryset, name, value):
        from django.db.models import Q

        return queryset.filter(Q(name__icontains=value) | Q(email__icontains=value))


class StudentViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    """No update/destroy mixins — stage changes go through advance/drop
    below (StageTransitionService only), never a direct PATCH on `stage`.
    name/email edits aren't in Sprint 1 scope."""

    serializer_class = StudentSerializer
    permission_classes = [IsAuthenticated]
    filterset_class = StudentFilter

    def get_queryset(self):
        # select_related avoids the N+1 that'd otherwise happen reading
        # cohort.university.name once per student (Story 3.2).
        # latest_event_at backs days_in_stage without a second query per row.
        # Explicit order_by: the Max() annotation's implicit GROUP BY can
        # undermine Student.Meta's default ordering, which pagination then
        # (correctly) warns about — deterministic order matters here since
        # operators expect the board to render consistently across loads.
        return (
            Student.objects.select_related("cohort", "cohort__university")
            .annotate(latest_event_at=Max("stage_events__performed_at"))
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        # Deliberately NOT calling serializer.save() here — that would
        # commit the Student row in its own transaction before the service
        # method's @transaction.atomic block even starts, defeating the
        # atomicity this story's AC requires. Build the unsaved instance
        # and let the service do the one atomic save of both rows.
        student = Student(created_by=self.request.user, **serializer.validated_data)
        StageTransitionService.create_student_with_initial_event(
            student, self.request.user
        )
        serializer.instance = student

    @action(detail=True, methods=["patch"])
    def advance(self, request, pk=None):
        student = self.get_object()
        try:
            StageTransitionService.advance(student, request.user)
        except DjangoValidationError as exc:
            raise DRFValidationError({"detail": exc.messages})
        return Response(self.get_serializer(student).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["patch"])
    def drop(self, request, pk=None):
        student = self.get_object()
        try:
            StageTransitionService.drop(student, request.user)
        except DjangoValidationError as exc:
            raise DRFValidationError({"detail": exc.messages})
        return Response(self.get_serializer(student).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        student = self.get_object()
        events = student.stage_events.select_related("performed_by").order_by(
            "performed_at"
        )
        return Response(StageEventSerializer(events, many=True).data)


class ActivityLogViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """Story 1.4, completed here now that StageEvent exists — see
    docs/08_Epic1_Auth_Notes.md for why this was deferred this far."""

    serializer_class = StageEventSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        queryset = StageEvent.objects.select_related(
            "performed_by", "student"
        ).order_by("-performed_at")
        performed_by = self.request.query_params.get("performed_by")
        after = self.request.query_params.get("after")
        before = self.request.query_params.get("before")
        if performed_by:
            queryset = queryset.filter(performed_by_id=performed_by)
        if after:
            queryset = queryset.filter(performed_at__date__gte=after)
        if before:
            queryset = queryset.filter(performed_at__date__lte=before)
        return queryset
