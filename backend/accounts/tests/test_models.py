import pytest
from django.contrib.auth.models import User

from accounts.models import Profile


@pytest.mark.django_db
def test_profile_auto_created_on_user_creation():
    user = User.objects.create_user(username="newuser", password="pw12345")
    assert Profile.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_profile_defaults_to_operator_role():
    user = User.objects.create_user(username="newuser2", password="pw12345")
    assert user.profile.role == Profile.Role.OPERATOR


@pytest.mark.django_db
def test_profile_role_can_be_changed_to_admin():
    user = User.objects.create_user(username="newuser3", password="pw12345")
    user.profile.role = Profile.Role.ADMIN
    user.profile.save()
    user.refresh_from_db()
    assert user.profile.role == "admin"


@pytest.mark.django_db
def test_saving_user_again_does_not_create_a_second_profile():
    """The signal only fires create=True on initial creation — resaving an
    existing user must never spawn a duplicate Profile (would violate the
    OneToOneField and crash)."""
    user = User.objects.create_user(username="newuser4", password="pw12345")
    user.first_name = "Changed"
    user.save()
    assert Profile.objects.filter(user=user).count() == 1
