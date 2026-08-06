from unittest.mock import patch

import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

from accounts.models import Profile
from students.models import Stage, Student, StageEvent
from universities.models import HackathonCohort, University


@pytest.fixture
def user(db):
    return User.objects.create_user(username="student_api_user", password="pw")


@pytest.fixture
def admin_user(db):
    u = User.objects.create_user(username="student_api_admin", password="pw")
    u.profile.role = Profile.Role.ADMIN
    u.profile.save()
    return u


@pytest.fixture
def cohort(db, user):
    uni = University.objects.create(name="Student API Test Uni")
    return HackathonCohort.objects.create(
        name="Student API Test Cohort", university=uni, created_by=user
    )


@pytest.fixture
def client(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c


@pytest.fixture
def admin_client(admin_user):
    c = APIClient()
    c.force_authenticate(user=admin_user)
    return c


# ---- Creation ----


@pytest.mark.django_db
def test_create_student_succeeds_with_valid_cohort(client, cohort):
    response = client.post(
        "/api/students/",
        {"name": "Jane Doe", "email": "jane@test.com", "cohort": cohort.id},
        format="json",
    )
    assert response.status_code == 201
    assert response.data["stage"] == "hackathon"
    assert response.data["university"] == cohort.university.name


@pytest.mark.django_db
def test_create_student_writes_exactly_one_initial_stage_event(client, cohort):
    response = client.post(
        "/api/students/",
        {"name": "Jane Doe", "email": "jane2@test.com", "cohort": cohort.id},
        format="json",
    )
    student = Student.objects.get(id=response.data["id"])
    events = StageEvent.objects.filter(student=student)
    assert events.count() == 1
    assert events.first().to_stage == "hackathon"
    assert events.first().from_stage is None


@pytest.mark.django_db
def test_create_student_without_cohort_returns_400(client):
    response = client.post(
        "/api/students/", {"name": "No Cohort", "email": "nc@test.com"}, format="json"
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_create_student_with_nonexistent_cohort_returns_400(client):
    response = client.post(
        "/api/students/",
        {"name": "Bad Cohort", "email": "bc@test.com", "cohort": 999999},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_create_student_atomicity_student_rolled_back_if_stage_event_fails(
    client, cohort
):
    """The load-bearing test for this story's AC: if the StageEvent write
    fails, the Student row must not exist either — not a partially-created
    student with no history."""
    count_before = Student.objects.count()
    with patch(
        "students.services.StageEvent.objects.create",
        side_effect=Exception("simulated DB failure"),
    ):
        with pytest.raises(Exception):
            client.post(
                "/api/students/",
                {
                    "name": "Rollback Test",
                    "email": "rollback@test.com",
                    "cohort": cohort.id,
                },
                format="json",
            )
    assert Student.objects.count() == count_before
    assert not Student.objects.filter(email="rollback@test.com").exists()


# ---- List / board ----


@pytest.mark.django_db
def test_list_students_includes_university_and_cohort_name(client, cohort):
    client.post(
        "/api/students/",
        {"name": "Board Student", "email": "board@test.com", "cohort": cohort.id},
        format="json",
    )
    response = client.get("/api/students/")
    assert response.status_code == 200
    result = response.data["results"][0]
    assert result["university"] == cohort.university.name
    assert result["cohort_name"] == cohort.name


@pytest.mark.django_db
def test_list_students_query_count_is_bounded(
    client, cohort, django_assert_max_num_queries
):
    for i in range(10):
        client.post(
            "/api/students/",
            {"name": f"Student {i}", "email": f"s{i}@test.com", "cohort": cohort.id},
            format="json",
        )
    # select_related on cohort/university means listing 10 students should
    # not scale linearly with query count (Story 3.2's AC).
    with django_assert_max_num_queries(10):
        response = client.get("/api/students/")
        assert response.status_code == 200
        assert len(response.data["results"]) == 10


# ---- Advance ----


@pytest.mark.django_db
def test_advance_succeeds_and_updates_stage(client, cohort):
    create_response = client.post(
        "/api/students/",
        {"name": "Advance Me", "email": "advance@test.com", "cohort": cohort.id},
        format="json",
    )
    student_id = create_response.data["id"]
    response = client.patch(f"/api/students/{student_id}/advance/")
    assert response.status_code == 200
    assert response.data["stage"] == "course_enrolled"


@pytest.mark.django_db
def test_advance_from_placed_returns_400(client, cohort, user):
    student = Student.objects.create(
        name="Placed Student",
        email="placed@test.com",
        cohort=cohort,
        stage=Stage.PLACED,
        created_by=user,
    )
    response = client.patch(f"/api/students/{student.id}/advance/")
    assert response.status_code == 400


# ---- Drop ----


@pytest.mark.django_db
def test_drop_succeeds_from_hackathon(client, cohort):
    create_response = client.post(
        "/api/students/",
        {"name": "Drop Me", "email": "drop@test.com", "cohort": cohort.id},
        format="json",
    )
    student_id = create_response.data["id"]
    response = client.patch(f"/api/students/{student_id}/drop/")
    assert response.status_code == 200
    assert response.data["stage"] == "dropped"


@pytest.mark.django_db
def test_drop_from_placed_returns_400(client, cohort, user):
    student = Student.objects.create(
        name="Placed Student 2",
        email="placed2@test.com",
        cohort=cohort,
        stage=Stage.PLACED,
        created_by=user,
    )
    response = client.patch(f"/api/students/{student.id}/drop/")
    assert response.status_code == 400


# ---- History ----


@pytest.mark.django_db
def test_history_returns_chronological_events(client, cohort):
    create_response = client.post(
        "/api/students/",
        {"name": "History Student", "email": "history@test.com", "cohort": cohort.id},
        format="json",
    )
    student_id = create_response.data["id"]
    client.patch(f"/api/students/{student_id}/advance/")
    client.patch(f"/api/students/{student_id}/advance/")

    response = client.get(f"/api/students/{student_id}/history/")
    assert response.status_code == 200
    assert len(response.data) == 3  # initial + 2 advances
    stages = [e["to_stage"] for e in response.data]
    assert stages == ["hackathon", "course_enrolled", "internship"]


# ---- Filters (Story 3.7) ----


@pytest.mark.django_db
def test_filter_students_by_search(client, cohort):
    client.post(
        "/api/students/",
        {"name": "Findable Name", "email": "findable@test.com", "cohort": cohort.id},
        format="json",
    )
    client.post(
        "/api/students/",
        {"name": "Someone Else", "email": "other@test.com", "cohort": cohort.id},
        format="json",
    )
    response = client.get("/api/students/?search=Findable")
    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"][0]["name"] == "Findable Name"


@pytest.mark.django_db
def test_filter_students_by_university_with_no_matches_returns_empty(client, cohort):
    response = client.get("/api/students/?university=999999")
    assert response.status_code == 200
    assert response.data["count"] == 0


# ---- Activity log (Story 1.4, completed here) ----


@pytest.mark.django_db
def test_activity_log_operator_gets_403(client):
    response = client.get("/api/activity-log/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_activity_log_admin_sees_events(admin_client, client, cohort):
    client.post(
        "/api/students/",
        {"name": "Logged Student", "email": "logged@test.com", "cohort": cohort.id},
        format="json",
    )
    response = admin_client.get("/api/activity-log/")
    assert response.status_code == 200
    assert response.data["count"] >= 1
