"""
accounts.signals — guarantees no User is ever created without a Profile.

Connected via AppConfig.ready() in accounts/apps.py, not imported directly
elsewhere — this is the standard Django pattern for signal registration and
avoids import-order surprises.
"""

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from accounts.models import Profile


@receiver(post_save, sender=User)
def create_profile_for_new_user(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
