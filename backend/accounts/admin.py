"""
accounts.admin — Story 1.2.

Profile is registered as an inline on Django's own User admin page, not as
a separate top-level admin section. An admin managing "this person's role"
should do it from the same page where they manage that person's account —
not hunt for a second, disconnected Profile list.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from accounts.models import Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = "Profile"


class CustomUserAdmin(UserAdmin):
    inlines = (ProfileInline,)


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
