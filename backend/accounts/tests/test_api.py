import pytest
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from accounts.models import Profile


@pytest.fixture
def operator_user(db):
    user = User.objects.create_user(username="op_test", password="correct-password")
    return user


@pytest.fixture
def admin_user(db):
    user = User.objects.create_user(username="admin_test", password="correct-password")
    user.profile.role = Profile.Role.ADMIN
    user.profile.save()
    return user


@pytest.mark.django_db
def test_login_with_valid_operator_credentials_returns_token_and_role(operator_user):
    client = APIClient()
    response = client.post(
        "/api/auth/login/",
        {"username": "op_test", "password": "correct-password"},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["role"] == "operator"
    assert "token" in response.data
    # The returned token must actually be usable, not just present.
    assert Token.objects.filter(key=response.data["token"], user=operator_user).exists()


@pytest.mark.django_db
def test_login_with_valid_admin_credentials_returns_admin_role(admin_user):
    client = APIClient()
    response = client.post(
        "/api/auth/login/",
        {"username": "admin_test", "password": "correct-password"},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["role"] == "admin"


@pytest.mark.django_db
def test_login_with_wrong_password_returns_400(operator_user):
    client = APIClient()
    response = client.post(
        "/api/auth/login/",
        {"username": "op_test", "password": "wrong-password"},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_login_with_nonexistent_user_returns_400(db):
    client = APIClient()
    response = client.post(
        "/api/auth/login/",
        {"username": "no-such-user", "password": "whatever"},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_wrong_password_and_nonexistent_user_return_identical_error(operator_user):
    """The AC's actual requirement: no user-enumeration. Not just '400 in
    both cases' but the SAME error body, so a client (or attacker) can't
    distinguish 'user exists' from 'user doesn't exist' by response
    content."""
    client = APIClient()
    wrong_password_response = client.post(
        "/api/auth/login/",
        {"username": "op_test", "password": "wrong-password"},
        format="json",
    )
    nonexistent_user_response = client.post(
        "/api/auth/login/",
        {"username": "no-such-user-at-all", "password": "whatever"},
        format="json",
    )
    assert wrong_password_response.data == nonexistent_user_response.data


@pytest.mark.django_db
def test_login_calling_twice_returns_the_same_token(operator_user):
    """get_or_create should mean re-logging in reuses the existing token,
    not silently accumulating a new Token row per login."""
    client = APIClient()
    first = client.post(
        "/api/auth/login/",
        {"username": "op_test", "password": "correct-password"},
        format="json",
    )
    second = client.post(
        "/api/auth/login/",
        {"username": "op_test", "password": "correct-password"},
        format="json",
    )
    assert first.data["token"] == second.data["token"]
    assert Token.objects.filter(user=operator_user).count() == 1


@pytest.mark.django_db
def test_token_authentication_resolves_the_correct_user(admin_user):
    """Direct proof that TokenAuthentication actually authenticates a
    request to the right user — not just that login returns a token-shaped
    string. There's no protected business endpoint yet to test this against
    end-to-end (Epic 1's only DRF-protected route, 1.4's activity log, is
    deferred to Epic 3 — see docs/06_Sprint_1_Backlog.md), so this exercises
    the authentication class directly instead of faking an endpoint."""
    from rest_framework.authentication import TokenAuthentication
    from rest_framework.test import APIRequestFactory

    login_response = APIClient().post(
        "/api/auth/login/",
        {"username": "admin_test", "password": "correct-password"},
        format="json",
    )
    token = login_response.data["token"]

    request = APIRequestFactory().get("/anything/", HTTP_AUTHORIZATION=f"Token {token}")
    user, auth_token = TokenAuthentication().authenticate(request)

    assert user == admin_user
    assert auth_token.key == token


@pytest.mark.django_db
def test_token_authentication_rejects_a_bogus_token():
    from rest_framework.authentication import TokenAuthentication
    from rest_framework.exceptions import AuthenticationFailed
    from rest_framework.test import APIRequestFactory

    request = APIRequestFactory().get(
        "/anything/", HTTP_AUTHORIZATION="Token not-a-real-token-at-all"
    )
    with pytest.raises(AuthenticationFailed):
        TokenAuthentication().authenticate(request)
