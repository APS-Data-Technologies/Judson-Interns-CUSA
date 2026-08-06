# Epic 1 Addendum — Auth Conventions & Deferred Work


## 1. The `performed_by` convention (Story 1.3)

**Rule:** any field recording who performed an action is set from `request.user` on the
server side. It is never accepted as a value from the request body.

**Why this matters:** if a client could pass `{"performed_by": 7}` in a request body, any
operator could attribute an action to anyone else — including an admin — making the activity
log (Story 1.4) meaningless as an audit trail.

**Where this is enforced:** `StageEvent.performed_by` (Story 3.5, Epic 3) is the first concrete
place this applies — the `StageTransitionService` (Story 3.3) is the only code path allowed
to write a `StageEvent`, and it must read the user from `request.user`, never from parsed
request data. Code review for Epic 3 should check this explicitly.

**Established precedent in this codebase:** the `accounts` app's `seed_accounts` command
creates users directly (not via a request), so this rule doesn't apply there — it applies
specifically to *request-driven* writes.

## 2. Story 1.4 — completed in Epic 3

**Update: this endpoint is now built and tested** (see `docs/09_API_Documentation_Epic2_3.md`
for the full contract). It was deferred from Epic 1 because it queries `StageEvent`, which
didn't exist until Story 3.5 — implemented together with that story as planned below.

`GET /api/activity-log/` — admin only, `403` for operators. What was already done back in
Epic 1: the `IsAdmin` permission class (`accounts/permissions.py`), tested against
admin/operator/anonymous roles — reused here unchanged.

## 3. What Epic 1 actually shipped vs. what's deferred

| Story | Status |
|---|---|
| 1.1 Operator login, session persists | **Done** — automated tests in `backend/accounts/tests/test_api.py` (login success/failure, token reuse, no-user-enumeration); testing summary in `docs/11_Sprint_1_Completion_Report.md` |
| 1.2 Admin role distinct from operator | **Done** |
| 1.3 Actions logged with identity + timestamp | **Done as scoped** — this story was always "establish the convention," documented above; concrete enforcement lands with 3.5 |
| 1.4 Admin activity log across operators | **Done** — completed alongside Story 3.5, see `docs/09_API_Documentation_Epic2_3.md` |
