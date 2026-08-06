"""
First real backend test, added in Story 0.2 specifically so the CI pipeline
has something meaningful to run — a pipeline with zero tests would pass
trivially and prove nothing.

Lives at the project level (backend/tests/), not inside a Django app,
because no domain app exists yet as of Story 0.2. Once Epic 1-3's apps
exist, their tests live alongside them (app/tests.py or app/tests/), and
this file stays focused on project-wide concerns like the health check.
"""

import pytest
from django.test import Client


@pytest.mark.django_db
def test_health_check_returns_ok():
    client = Client()
    response = client.get("/api/health/")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "campususa-pipeline-tracker-api"


def test_health_check_does_not_require_database():
    """The health check is deliberately DB-free (see the comment in
    config/urls.py) — Railway polls it on every deploy and it needs to stay
    cheap. This test has no django_db fixture on purpose: pytest-django
    blocks database access by default, so if the view ever starts querying
    the DB, this test starts failing loudly rather than silently."""
    client = Client()
    response = client.get("/api/health/")
    assert response.status_code == 200
