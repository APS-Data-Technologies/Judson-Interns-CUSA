import pytest
from django.contrib.auth.models import AnonymousUser, User
from rest_framework.test import APIRequestFactory

from accounts.models import Profile
from accounts.permissions import IsAdmin


@pytest.mark.django_db
def test_isadmin_grants_access_to_admin_role():
    user = User.objects.create_user(username="admin_perm_test", password="pw")
    user.profile.role = Profile.Role.ADMIN
    user.profile.save()

    request = APIRequestFactory().get("/anything/")
    request.user = user

    assert IsAdmin().has_permission(request, view=None) is True


@pytest.mark.django_db
def test_isadmin_denies_operator_role():
    user = User.objects.create_user(username="operator_perm_test", password="pw")
    # Profile defaults to operator via the signal — no change needed.

    request = APIRequestFactory().get("/anything/")
    request.user = user

    assert IsAdmin().has_permission(request, view=None) is False


def test_isadmin_denies_anonymous_user():
    request = APIRequestFactory().get("/anything/")
    request.user = AnonymousUser()

    assert IsAdmin().has_permission(request, view=None) is False
