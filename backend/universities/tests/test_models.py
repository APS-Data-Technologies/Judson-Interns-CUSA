import pytest
from django.contrib.auth.models import User
from django.db.models import ProtectedError

from universities.models import HackathonCohort, University


@pytest.mark.django_db
def test_university_str():
    u = University.objects.create(name="Test University")
    assert str(u) == "Test University"


@pytest.mark.django_db
def test_university_name_must_be_unique():
    University.objects.create(name="Dup University")
    with pytest.raises(Exception):
        University.objects.create(name="Dup University")


@pytest.mark.django_db
def test_cohort_str_includes_university_name():
    user = User.objects.create_user(username="creator", password="pw")
    uni = University.objects.create(name="Test University")
    cohort = HackathonCohort.objects.create(
        name="Cohort A", university=uni, created_by=user
    )
    assert str(cohort) == "Cohort A (Test University)"


@pytest.mark.django_db
def test_university_with_cohort_cannot_be_deleted():
    """PROTECT — a university with cohorts attached can't be silently
    deleted (Story 2.2's model design decision)."""
    user = User.objects.create_user(username="creator2", password="pw")
    uni = University.objects.create(name="Protected University")
    HackathonCohort.objects.create(name="Cohort A", university=uni, created_by=user)

    with pytest.raises(ProtectedError):
        uni.delete()
