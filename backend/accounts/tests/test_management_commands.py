import pytest
from django.contrib.auth.models import User
from django.core.management import call_command

from accounts.models import Profile


@pytest.mark.django_db
def test_seed_accounts_creates_exactly_three_users():
    call_command("seed_accounts")
    assert (
        User.objects.filter(username__in=["admin", "operator1", "operator2"]).count()
        == 3
    )


@pytest.mark.django_db
def test_seed_accounts_assigns_correct_roles():
    call_command("seed_accounts")
    assert User.objects.get(username="admin").profile.role == Profile.Role.ADMIN
    assert User.objects.get(username="operator1").profile.role == Profile.Role.OPERATOR
    assert User.objects.get(username="operator2").profile.role == Profile.Role.OPERATOR


@pytest.mark.django_db
def test_seed_accounts_is_idempotent_and_never_overwrites():
    """Running it twice must not reset an existing account's password —
    this command must be safe to re-run on a staging DB that already has
    real operators using it."""
    call_command("seed_accounts")
    original_password_hash = User.objects.get(username="operator1").password

    call_command("seed_accounts")
    assert (
        User.objects.filter(username__in=["admin", "operator1", "operator2"]).count()
        == 3
    )
    assert User.objects.get(username="operator1").password == original_password_hash
