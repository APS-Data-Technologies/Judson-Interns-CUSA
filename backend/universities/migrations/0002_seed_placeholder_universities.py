"""
Seeds 15 placeholder universities (Story 2.1, subtask 2.1-T2).

Placeholders until the real MoU list is provided — see docs/06_Sprint_1_Backlog.md,
Story 2.1's open item. Swapping in real names later is a one-line data
migration, not a schema change.

Idempotent: get_or_create means re-running this migration (or a fresh
`migrate` on a DB that already has these rows) never duplicates them.
"""

from django.db import migrations

PLACEHOLDER_UNIVERSITIES = [f"University Placeholder {i:02d}" for i in range(1, 16)]


def seed_universities(apps, schema_editor):
    University = apps.get_model("universities", "University")
    for name in PLACEHOLDER_UNIVERSITIES:
        University.objects.get_or_create(name=name, defaults={"is_active": True})


def remove_seeded_universities(apps, schema_editor):
    University = apps.get_model("universities", "University")
    University.objects.filter(name__in=PLACEHOLDER_UNIVERSITIES).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("universities", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_universities, remove_seeded_universities),
    ]
