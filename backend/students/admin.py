from django.contrib import admin

from students.models import Student, StageEvent


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "stage", "cohort", "created_at"]
    list_filter = ["stage", "cohort__university"]
    search_fields = ["name", "email"]
    # Deliberately no editable "stage" in the admin list/form beyond default
    # read display — changing stage must go through StageTransitionService,
    # not a raw admin field edit that would skip StageEvent creation.
    readonly_fields = ["stage"]


@admin.register(StageEvent)
class StageEventAdmin(admin.ModelAdmin):
    list_display = ["student", "from_stage", "to_stage", "performed_by", "performed_at"]
    list_filter = ["to_stage"]
    # Fully read-only admin view — StageEvent is append-only everywhere,
    # including here. No add/change/delete permission granted.

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
