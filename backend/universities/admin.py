from django.contrib import admin

from universities.models import HackathonCohort, University


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ["name", "region", "is_active", "created_at"]
    list_filter = ["is_active", "region"]
    search_fields = ["name"]


@admin.register(HackathonCohort)
class HackathonCohortAdmin(admin.ModelAdmin):
    list_display = ["name", "university", "start_date", "end_date", "created_by"]
    list_filter = ["university"]
    search_fields = ["name"]
