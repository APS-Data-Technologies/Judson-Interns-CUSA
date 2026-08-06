import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

from accounts.models import Profile
from universities.models import HackathonCohort, University


@pytest.fixture
def operator_client(db):
    user = User.objects.create_user(username="op_uni_test", password="pw")
    client = APIClient()
    client.force_authenticate(user=user)
    return client, user


@pytest.fixture
def admin_client(db):
    user = User.objects.create_user(username="admin_uni_test", password="pw")
    user.profile.role = Profile.Role.ADMIN
    user.profile.save()
    client = APIClient()
    client.force_authenticate(user=user)
    return client, user


@pytest.mark.django_db
def test_operator_can_list_universities(operator_client):
    client, _ = operator_client
    University.objects.create(name="Uni A")
    response = client.get("/api/universities/")
    assert response.status_code == 200
    assert response.data["count"] >= 1


@pytest.mark.django_db
def test_operator_cannot_create_university(operator_client):
    client, _ = operator_client
    response = client.post("/api/universities/", {"name": "New Uni"}, format="json")
    assert response.status_code == 403


@pytest.mark.django_db
def test_admin_can_create_university(admin_client):
    client, _ = admin_client
    response = client.post("/api/universities/", {"name": "New Uni"}, format="json")
    assert response.status_code == 201
    assert University.objects.filter(name="New Uni").exists()


@pytest.mark.django_db
def test_admin_can_deactivate_university(admin_client):
    client, _ = admin_client
    uni = University.objects.create(name="To Deactivate")
    response = client.patch(
        f"/api/universities/{uni.id}/", {"is_active": False}, format="json"
    )
    assert response.status_code == 200
    uni.refresh_from_db()
    assert uni.is_active is False


@pytest.mark.django_db
def test_no_delete_route_exists_for_university(admin_client):
    """Universities are deactivated, never deleted — no destroy mixin."""
    client, _ = admin_client
    uni = University.objects.create(name="Cannot Delete Me")
    response = client.delete(f"/api/universities/{uni.id}/")
    assert response.status_code == 405


@pytest.mark.django_db
def test_operator_can_create_cohort_for_active_university(operator_client):
    client, user = operator_client
    uni = University.objects.create(name="Active Uni", is_active=True)
    response = client.post(
        "/api/cohorts/",
        {"name": "Cohort 2026", "university": uni.id},
        format="json",
    )
    assert response.status_code == 201
    cohort = HackathonCohort.objects.get(name="Cohort 2026")
    assert cohort.created_by == user
    assert cohort.university == uni


@pytest.mark.django_db
def test_cannot_create_cohort_for_inactive_university(operator_client):
    client, _ = operator_client
    uni = University.objects.create(name="Inactive Uni", is_active=False)
    response = client.post(
        "/api/cohorts/",
        {"name": "Cohort 2026", "university": uni.id},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_cannot_create_cohort_without_university(operator_client):
    client, _ = operator_client
    response = client.post("/api/cohorts/", {"name": "No Uni Cohort"}, format="json")
    assert response.status_code == 400


@pytest.mark.django_db
def test_seed_migration_created_fifteen_universities():
    """Confirms the data migration (0002) actually ran and produced the
    expected count — this runs against the real migrated test DB."""
    assert (
        University.objects.filter(name__startswith="University Placeholder").count()
        == 15
    )
