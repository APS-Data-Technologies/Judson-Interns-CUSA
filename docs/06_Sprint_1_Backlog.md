# Sprint 1 — Pipeline Foundation

**Status:** Sprint Planning complete — ready for implementation
**Scope:** Epic 0 (Foundations) → Epic 1 (Auth & Roles) → Epic 2 (University/MoU & Cohort) → Epic 3 (Student Pipeline core)
**Feeds Deliverables:** D3 (Data Model & API), D4 (Pipeline UI & Funnel) — see `05_Scope_Deliverables_Tracker.md`
**Dates:** Jun 25 – Jul 8 (confirmed — original template anchor, per our rule of anchoring to the fixed Day-1 template rather than the literal calendar date this doc was produced)

---

## 1. Sprint Goal

> **Operators can log in, create a fully University/MoU + Cohort–attributed student, and advance that student through every pipeline stage (including Dropped), with every transition durably and immutably logged — nothing else is required to demo this milestone.**

Everything in this sprint exists to make that sentence true and provably tested. Epic 4–6 (Course, Placement/Commission, Dashboard) explicitly do **not** start until this sprint's `StageTransitionService` and `StageEvent` model are done and tested — they're the critical path for the whole project.

---

## 2. Sprint Backlog

| # | Story | Priority | Pts |
|---|---|---|---|
| 0.1 | Project skeleton scaffolded, runs locally | Must | 3 |
| 0.2 | CI pipeline (lint + tests on every PR) | Must | 3 |
| 0.3 | Railway staging provisioned, deploys from `develop` | Must | 3 |
| 1.1 | Operator login, session persists | Must | 3 |
| 1.2 | Admin role distinct from operator | Must | 3 |
| 1.3 | Actions logged with identity + timestamp | Must | 3 |
| 1.4 | Admin activity log across operators | Must | 3 |
| 2.1 | Admin seeds/manages 15 Universities/MoUs | Must | 2 |
| 2.2 | Operator creates Cohort tied to a University | Must | 2 |
| 2.3 | Student creation requires existing University + Cohort | Must | 2 |
| 3.1 | Create student with required attribution | Must | 3 |
| 3.2 | Pipeline board grouped by stage | Must | 5 |
| 3.3 | Advance student to next valid stage | Must | 5 |
| 3.4 | Mark student Dropped from any stage | Must | 3 |
| 3.5 | Append-only `StageEvent` (no update/delete path) | Must | 5 |
| 3.6 | View student's full stage history | Must | 3 |
| 3.7 | Filter/search pipeline board | Should | 3 |
| **Total** | | | **54** |


---

## 3. User Stories, Acceptance Criteria & Task Breakdown

### Epic 0 — Foundations

**0.1 — Project skeleton scaffolded and runs locally**
*As a dev, I want the backend and frontend scaffolded so the team has a common, runnable starting point.*

Acceptance Criteria:
- [ ] Backend: Django + DRF project runs via `manage.py runserver`; DB config (name/user/password/host/port) comes from environment variables, never hardcoded
- [ ] Frontend: React app (Vite) with `react-router-dom` + `axios` installed, runs via `npm run dev`, renders a placeholder route
- [ ] `.env.example` exists at both backend and frontend root documenting every required variable
- [ ] A fresh `git clone` + documented setup steps → both apps running locally, verified by someone who didn't write the code

Tasks:
- [ ] `django-admin startproject`, add DRF, `django-environ` for env-based settings
- [ ] Configure CORS (`django-cors-headers`) for local frontend origin
- [ ] Scaffold frontend via Vite (chosen over Create React App, which is deprecated) with folder structure: `src/api/`, `src/components/`, `src/pages/`, `src/hooks/`, `src/context/`
- [ ] Write `.env.example` (both apps) and local dev setup steps in README
- [ ] Verify: clean clone → both apps boot

**0.2 — CI pipeline runs lint + tests on every PR**
*As a dev, I want CI to catch style and test failures before merge.*

Acceptance Criteria:
- [ ] GitHub Actions workflow triggers on PRs into `develop` and `main`
- [ ] Backend job: install deps → `black --check` + `flake8` → `pytest`
- [ ] Frontend job: install deps → `oxlint` → `npm run build` *(amended during implementation — see note below)*
- [ ] Either job failing blocks merge (branch protection requires the check)

Tasks:
- [ ] `.github/workflows/ci.yml` with `backend` and `frontend` jobs
- [ ] `pyproject.toml`/`setup.cfg` for black/flake8 config
- [ ] ~~ESLint config for frontend~~ — **amended:** the current Vite React template ships `oxlint` by default (already installed and passing as of Story 0.1). Adding ESLint on top would mean maintaining two linters for the same purpose, so oxlint is the project's linter — no separate config task needed, `.oxlintrc.json` from the Vite scaffold covers it.
- [ ] Enable "require status checks to pass" in GitHub branch protection (manual step — I'll give you the exact settings screen)

**0.3 — Railway staging provisioned, deploys from `develop`**
*As the team, I want a live staging environment so the operator pilot has somewhere real to happen.*

Acceptance Criteria:
- [ ] Railway project has a PostgreSQL plugin provisioned
- [ ] Backend deploys from `develop`, reachable at a staging URL, `DEBUG=False`, `SECRET_KEY`/`ALLOWED_HOSTS`/`DATABASE_URL` all from Railway env vars — none committed to the repo
- [ ] Frontend is deployed and pointed at the staging API (build-time `VITE_API_BASE_URL` env var, not hardcoded)
- [ ] A health-check route (e.g. `/api/health/`) returns 200 on staging

Tasks:
- [ ] Create Railway project + Postgres plugin
- [ ] `settings.py` reads `DATABASE_URL` via `dj-database-url`, `SECRET_KEY`/`DEBUG`/`ALLOWED_HOSTS` via env
- [ ] Add `railway.json`/`Procfile`, gunicorn as the WSGI server
- [ ] Connect Railway to GitHub for auto-deploy on push to `develop`
- [ ] Add `/api/health/` view; verify staging responds

---

### Epic 1 — Authentication & Roles

**1.1 — Operator login, session persists**
*As an operator, I can log in and stay authenticated across page refreshes.*

Acceptance Criteria:
- [ ] `POST /api/auth/login/` with valid credentials returns a DRF auth token + the user's role
- [ ] Invalid credentials → `400` with a generic message (no "email exists" vs "wrong password" distinction — avoids user enumeration)
- [ ] Frontend stores the token, attaches it via an Axios interceptor as `Authorization: Token <token>` on every request
- [ ] Refreshing the page keeps the operator logged in (token re-read on app load)
- [ ] Any protected route redirects to `/login` when no valid token is present

Tasks:
- [ ] Enable `TokenAuthentication` in DRF settings (locked decision — see Architecture Overview §2)
- [ ] Custom login view (subclass `ObtainAuthToken` to also return role)
- [ ] Frontend: `AuthContext`, `useAuth()` hook, Axios instance with interceptor, `<PrivateRoute>` wrapper, `Login` page

**1.2 — Admin role distinct from operator**
*As an admin, I have elevated read access operators don't have.*

Acceptance Criteria:
- [ ] User has a `role` field: `operator` or `admin`
- [ ] Admin-only endpoints (starting with the 1.4 activity log) return `403` for operator-role tokens
- [ ] Roles are manageable via Django admin

Tasks:
- [ ] `Profile` model (`OneToOneField` to `User`) with `role` field — chosen over a custom `User` model to avoid the migration complexity of swapping Django's auth user mid-project
- [ ] `IsAdmin` DRF permission class
- [ ] Register `Profile` in Django admin
- [ ] Management command / data migration to seed 1 admin + 2 operator accounts

**1.3 — Actions logged with identity + timestamp**
*As the system, I capture who did what and when on every mutating action.*

Acceptance Criteria:
- [ ] Every `StageEvent` (Epic 3) records `performed_by` and `performed_at`
- [ ] `performed_by` is always taken from `request.user` server-side — never accepted as client input (prevents spoofing)

Tasks:
- [ ] This story establishes the pattern; concretely implemented as part of 3.5's `StageEvent` model and the service layer that writes it

**1.4 — Admin activity log across operators**
*As an admin, I can see a simple log of stage changes across both operators.*

Acceptance Criteria:
- [ ] `GET /api/activity-log/` (admin-only) lists `StageEvent` rows across all operators, paginated, filterable by operator and date range
- [ ] Operator-role token → `403`

Tasks:
- [ ] Read-only DRF `ViewSet` over `StageEvent` with `IsAdmin` + pagination + `django-filter`
- [ ] Simple admin-only frontend page (table view)

---

### Epic 2 — University/MoU & Hackathon Cohort Management

**2.1 — Admin seeds/manages the 15 Universities/MoUs**
*As an admin, I can manage the fixed list of partner universities.*

Acceptance Criteria:
- [ ] `University` model: `name` (unique), `region`, `is_active`, `created_at`
- [ ] Admin-only write via API + Django admin; all authenticated users can read (needed for dropdowns)
- [ ] A data migration seeds the 15 known MoUs

Tasks:
- [ ] Model + migration
- [ ] Seed migration — **needs the real list of 15 university names from you**; placeholders will be used until then (see Open Item #3)
- [ ] Serializer + `ViewSet` (`IsAdminOrReadOnly`)
- [ ] Simple admin-only "Manage Universities" frontend page

**2.2 — Operator creates a Hackathon Cohort tied to a University**
*As an operator, I can create a cohort under the correct university.*

Acceptance Criteria:
- [ ] `HackathonCohort` model: `name`, `university` (FK, required), `start_date`, `end_date` (optional), `created_by`, `created_at`
- [ ] Cannot create a cohort without a valid, active `university`

Tasks:
- [ ] Model + migration + serializer + `ViewSet`
- [ ] Frontend: Cohort creation form (dropdown of active universities)

**2.3 — Student creation requires existing University + Cohort**
*As an operator, I cannot create a student without valid attribution.*

Acceptance Criteria:
- [ ] `Student.cohort` is a required FK to `HackathonCohort`; university is **derived through the cohort**, not stored redundantly on `Student` (avoids two FKs that could drift out of sync)
- [ ] Missing or invalid `cohort` on create → `400`

Tasks:
- [ ] Enforced at the `Student` serializer/model level — implemented together with 3.1

---

### Epic 3 — Student Pipeline (core) — **the critical path**

**3.1 — Create student with required attribution**
Acceptance Criteria:
- [ ] `Student` model: `name`, `email` (unique), `cohort` (FK, required), `stage` (default `hackathon`), `created_by`, `created_at`
- [ ] On create, an initial `StageEvent(from_stage=None, to_stage='hackathon')` is written in the **same DB transaction** — a student never exists without a stage-1 event

Tasks:
- [ ] Model + migration (stage as a `TextChoices`: `hackathon`, `course_enrolled`, `internship`, `placed`, `dropped`)
- [ ] Serializer + `ViewSet.create()` wrapped in `transaction.atomic()`
- [ ] Frontend "Add Student" form

**3.2 — Pipeline board grouped by stage**
Acceptance Criteria:
- [ ] `GET /api/students/` returns all students with `stage`, `cohort`, `university` (nested), and `days_in_stage` (computed from the latest `StageEvent`)
- [ ] Frontend renders a 5-column Kanban board (per `pipeline_board_mockup.svg`) grouped by stage

Tasks:
- [ ] Backend: `select_related`/`prefetch_related` for cohort→university; annotate `days_in_stage`
- [ ] Frontend: `PipelineBoard`, `StudentCard` components

**3.3 — Advance student to next valid stage**
Acceptance Criteria:
- [ ] A defined transition map allows only: `hackathon → course_enrolled → internship → placed`
- [ ] Invalid transitions (e.g. skipping a stage, or advancing a dropped/placed student) → `400` with a clear message
- [ ] A valid transition updates `Student.stage` **and** writes a new `StageEvent` atomically — both or neither

Tasks:
- [ ] `StageTransitionService.advance(student, target_stage, user)` — single source of truth for transition rules, used by every write path (no other code path mutates `Student.stage`)
- [ ] Custom DRF action `PATCH /api/students/{id}/advance/`
- [ ] Frontend: stage-advance control on `StudentCard`, calls API, refetches board

**3.4 — Mark student Dropped from any active stage**
Acceptance Criteria:
- [ ] `dropped` is reachable from `hackathon`, `course_enrolled`, or `internship` **only**
- [ ] **Decision (confirmed): a `placed` student cannot be transitioned to `dropped`.** `placed` and `dropped` are both terminal states, and the transition map has no edge between them. Reasoning:
  - **Commission integrity is already a locked project principle.** The scope doc requires commission to be stored per-placement and never retroactively recalculated. A `Placement` record (Epic 5, Sprint 2) will be created at the moment a student is marked `placed`. Allowing a later "drop" would force us to decide what happens to that immutable commission record — either we mutate history (violates the principle directly) or we leave a commission on the books for someone no longer in the pipeline (creates a silent data-integrity gap). Keeping `placed` terminal avoids the question entirely rather than papering over it.
  - **Funnel analytics would be misleading otherwise.** The per-MoU yield dashboard (Epic 6, Sprint 2) reports `dropped` as a funnel-outcome alongside `hackathon`/`course_enrolled`/`internship`. If a placement can later become a `dropped`, a University's placement count would fluctuate after the fact, and "students dropped at the internship stage" would get contaminated with "placements that fell through" — two very different signals for CampusUSA's business.
  - **Real-world post-placement attrition is a genuinely different event, not a pipeline drop.** An offer being rescinded or a student leaving a job after being placed is closer to "placement status changed" than "this student never made it through the funnel." Modeling it correctly would mean a new field (e.g. a `Placement.status` of `active`/`rescinded`) rather than overloading `Student.stage` — that's a reasonable future enhancement, but it's a new decision to make deliberately in a later sprint, not something to fold into Sprint 1's state machine by default.
  - **Smaller state machine, smaller test surface.** Fewer legal transitions means fewer edge cases to get right in `StageTransitionService` — worth protecting given how load-bearing that service is for every later epic.
  - If post-placement attrition tracking turns out to matter operationally during the pilot, it's cheap to add as a real, named feature later. It's expensive to walk back an over-permissive state machine once Epic 5/6 are built on top of it.

Tasks:
- [ ] Extend `StageTransitionService` transition rules
- [ ] Frontend: "Mark Dropped" action with a confirmation dialog

**3.5 — Append-only `StageEvent`, no update/delete path**
Acceptance Criteria:
- [ ] `StageEvent` model: `student` (FK), `from_stage`, `to_stage`, `performed_by` (FK), `performed_at` (`auto_now_add`)
- [ ] `StageEvent` is exposed only as a **read-only** `ViewSet` — no `PATCH`/`PUT`/`DELETE` route exists at all, not just serializer-blocked
- [ ] `StageTransitionService` is the *only* code path that ever creates a `StageEvent`

Tasks:
- [ ] Model + migration
- [ ] `ReadOnlyModelViewSet` for `StageEvent`
- [ ] Test that explicitly asserts `PATCH`/`DELETE` on the endpoint return `405`

**3.6 — View student's full stage history**
Acceptance Criteria:
- [ ] `GET /api/students/{id}/history/` returns all `StageEvent`s for that student, chronological, each with `from_stage`, `to_stage`, `performed_by`, `performed_at`

Tasks:
- [ ] Detail action on `Student` `ViewSet` (or nested route)
- [ ] Frontend: student detail page with a simple timeline view

**3.7 — Filter/search pipeline board** *(Should — stretch, see capacity note)*
Acceptance Criteria:
- [ ] `GET /api/students/` accepts `?university=`, `?cohort=`, `?search=` (name/email, case-insensitive contains)

Tasks:
- [ ] `django-filter` integration
- [ ] Frontend filter bar (per mockup), wired to query params

---

## 4. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Sprint is overloaded (54 pts / 2 devs) | Some Must stories slip past sprint end | See capacity flag above; 3.7 and 1.4 are the designated first cuts |
| `StageTransitionService` is architecturally load-bearing — every later epic (4–6) depends on it | A design flaw here compounds | Build and unit-test the service **before** wiring up the UI on top of it; don't let 3.2's board UI get ahead of 3.3/3.5's correctness |
| Epic 0 blocks everything else | Any delay (Railway account issues, CI flakiness) cascades into every other story's start date | Start Epic 0 on day 1, treat it as the sprint's first checkpoint, not something to interleave with feature work |
| Real 15-university list not yet provided | 2.1 seed data is placeholder, needs a follow-up migration once real data lands | Flagged as Open Item #3 below — doesn't block other stories |
| Post-placement attrition (rescinded offers, etc.) isn't tracked in Sprint 1 | If it comes up during the pilot, operators have no way to record it yet | Resolved as a deliberate scope decision (see Story 3.4) — noted here as a candidate for a future `Placement.status` field, not a Sprint 1 gap to fix silently |
| Token in `localStorage` has XSS exposure vs. an httpOnly cookie | Standard, accepted tradeoff already made when Token Auth was locked in | No new mitigation beyond what's already documented in the Architecture Overview — mentioned here only so it isn't silently forgotten |

---

## 5. Definition of Done

*(as established in `01_Architecture_Overview.md` §8 — restated here so it's visible right next to this sprint's stories)*

A story is not "done" until:
- [ ] Acceptance criteria met and verified against the story
- [ ] Migrations included and apply cleanly on a fresh DB
- [ ] Endpoint documented (URL, method, body, validation, responses, auth requirement)
- [ ] Unit tests + at least one API/integration test passing
- [ ] No `StageEvent`/history mutation path exists outside the service layer
- [ ] Role-based access verified (operator vs. admin) where relevant
- [ ] Code reviewed against the Security/Performance/Maintainability checklist
- [ ] Backlog updated (moved to Done, remaining work split out if partial)

---

## 6. Open Items Requiring Your Input

~~1. Sprint dates~~ — **Resolved:** Jun 25 – Jul 8 confirmed (original template anchor). This also means the dates already on file in `05_Scope_Deliverables_Tracker.md` (D3/D4 due 2026-07-09) need no changes.

~~2. Can a `Placed` student be marked `Dropped`?~~ — **Resolved: No.** See the reasoning under Story 3.4 above — `placed` and `dropped` are both terminal, no edge between them, primarily to protect commission integrity and funnel-analytics accuracy once Epic 5/6 land in Sprint 2.

3. **The real list of 15 Universities/MoUs** — still outstanding. I'll seed 2.1 with 15 clearly-labeled placeholder entries (e.g. `University Placeholder 01`–`15`) so the migration and every dependent story (Cohort creation, Student creation, pipeline board attribution) can be built and tested now. Swapping in the real names later is a one-line data migration, not a schema change — so this doesn't block anything else in the sprint. Send the real list whenever it's ready.
