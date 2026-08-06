# API Documentation — Epic 2 & 3

Covers `universities`, `cohorts`, `students`, and the completed `activity-log` endpoint.
All endpoints require `Authorization: Token <token>` (Story 1.1) except where noted.

## Universities

| | |
|---|---|
| **List** | `GET /api/universities/` — any authenticated user, paginated |
| **Create** | `POST /api/universities/` — **admin only**. Body: `{"name": str, "region": str}` |
| **Update** | `PATCH /api/universities/{id}/` — **admin only**. e.g. `{"is_active": false}` |
| **Delete** | Not exposed — deactivate via `is_active`, never delete (405 if attempted) |

## Hackathon Cohorts

| | |
|---|---|
| **List** | `GET /api/cohorts/` — any authenticated user |
| **Create** | `POST /api/cohorts/` — any authenticated user. Body: `{"name": str, "university": int}` |
| **Validation** | `university` must exist and be `is_active=true`, or `400` |

## Students

| | |
|---|---|
| **List** | `GET /api/students/?university=&cohort=&search=` — all filters optional and combinable (AND) |
| **Create** | `POST /api/students/`. Body: `{"name": str, "email": str, "cohort": int}`. Atomic — writes the initial `StageEvent` in the same transaction |
| **Advance** | `PATCH /api/students/{id}/advance/` — moves to the one legal next stage. `400` if none exists (already `placed` or `dropped`) |
| **Drop** | `PATCH /api/students/{id}/drop/` — only legal from `hackathon`/`course_enrolled`/`internship`. `400` from `placed` (locked decision) or already `dropped` |
| **History** | `GET /api/students/{id}/history/` — chronological `StageEvent` list |

**Response shape** (list/create): `id`, `name`, `email`, `cohort`, `cohort_name`, `university`, `stage`, `days_in_stage`, `created_by`, `created_at`. `stage` is read-only — only changed via `advance`/`drop`.

## Activity Log (Story 1.4 — completed in Epic 3)

| | |
|---|---|
| **List** | `GET /api/activity-log/?performed_by=&after=&before=` — **admin only**, `403` for operators |

Returns `StageEvent` rows across all students/operators: `student`, `from_stage`, `to_stage`, `performed_by`, `performed_by_username`, `performed_at`.

## Error Response Shape

400s from `advance`/`drop` return `{"detail": ["<message naming both stages>"]}`. Validation
errors from serializers (e.g. missing `cohort`) return DRF's standard per-field shape:
`{"cohort": ["This field is required."]}`.
