import pytest
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from students.models import Stage, Student, StageEvent
from students.services import StageTransitionService
from universities.models import HackathonCohort, University


@pytest.fixture
def user(db):
    return User.objects.create_user(username="svc_test_user", password="pw")


@pytest.fixture
def student(db, user):
    uni = University.objects.create(name="Svc Test Uni")
    cohort = HackathonCohort.objects.create(
        name="Svc Test Cohort", university=uni, created_by=user
    )
    s = Student(
        name="Test Student", email="svc@test.com", cohort=cohort, created_by=user
    )
    StageTransitionService.create_student_with_initial_event(s, user)
    return s


@pytest.mark.django_db
def test_create_student_writes_initial_stage_event(student):
    events = StageEvent.objects.filter(student=student)
    assert events.count() == 1
    assert events.first().from_stage is None
    assert events.first().to_stage == Stage.HACKATHON


@pytest.mark.django_db
class TestLegalAdvanceTransitions:
    def test_hackathon_to_course_enrolled(self, student, user):
        StageTransitionService.advance(student, user)
        student.refresh_from_db()
        assert student.stage == Stage.COURSE_ENROLLED

    def test_course_enrolled_to_internship(self, student, user):
        student.stage = Stage.COURSE_ENROLLED
        student.save()
        StageTransitionService.advance(student, user)
        student.refresh_from_db()
        assert student.stage == Stage.INTERNSHIP

    def test_internship_to_placed(self, student, user):
        student.stage = Stage.INTERNSHIP
        student.save()
        StageTransitionService.advance(student, user)
        student.refresh_from_db()
        assert student.stage == Stage.PLACED

    def test_advance_writes_a_stage_event(self, student, user):
        StageTransitionService.advance(student, user)
        events = StageEvent.objects.filter(student=student).order_by("performed_at")
        assert events.count() == 2  # initial + this advance
        latest = events.last()
        assert latest.from_stage == Stage.HACKATHON
        assert latest.to_stage == Stage.COURSE_ENROLLED
        assert latest.performed_by == user


@pytest.mark.django_db
class TestIllegalAdvanceTransitions:
    # Note: there's no test here for "advance from hackathon directly to
    # placed" (skipping stages) as a distinct scenario — advance() takes no
    # target_stage argument at all, so "skip to an arbitrary stage" isn't a
    # call that can even be made. The only way skipping could happen is via
    # advancing from a stage with no legal next stage, which is exactly
    # what test_cannot_advance_from_placed below covers.

    def test_cannot_advance_from_placed(self, student, user):
        student.stage = Stage.PLACED
        student.save()
        with pytest.raises(ValidationError):
            StageTransitionService.advance(student, user)

    def test_cannot_advance_from_dropped(self, student, user):
        student.stage = Stage.DROPPED
        student.save()
        with pytest.raises(ValidationError):
            StageTransitionService.advance(student, user)


@pytest.mark.django_db
class TestDropTransitions:
    @pytest.mark.parametrize(
        "starting_stage",
        [Stage.HACKATHON, Stage.COURSE_ENROLLED, Stage.INTERNSHIP],
    )
    def test_drop_is_legal_from_active_stages(self, student, user, starting_stage):
        student.stage = starting_stage
        student.save()
        StageTransitionService.drop(student, user)
        student.refresh_from_db()
        assert student.stage == Stage.DROPPED

    def test_cannot_drop_from_placed(self, student, user):
        """The locked decision (Story 3.4): placed and dropped are both
        terminal, no edge between them — commission integrity."""
        student.stage = Stage.PLACED
        student.save()
        with pytest.raises(ValidationError):
            StageTransitionService.drop(student, user)

    def test_cannot_drop_from_dropped(self, student, user):
        student.stage = Stage.DROPPED
        student.save()
        with pytest.raises(ValidationError):
            StageTransitionService.drop(student, user)

    def test_drop_writes_a_stage_event(self, student, user):
        StageTransitionService.drop(student, user)
        latest = (
            StageEvent.objects.filter(student=student).order_by("performed_at").last()
        )
        assert latest.to_stage == Stage.DROPPED
        assert latest.from_stage == Stage.HACKATHON


@pytest.mark.django_db
def test_illegal_transition_does_not_write_a_stage_event(student, user):
    """A rejected transition must not leave a partial/incorrect event
    behind — the event count should be unchanged after a failed attempt."""
    student.stage = Stage.PLACED
    student.save()
    count_before = StageEvent.objects.filter(student=student).count()
    with pytest.raises(ValidationError):
        StageTransitionService.drop(student, user)
    assert StageEvent.objects.filter(student=student).count() == count_before
