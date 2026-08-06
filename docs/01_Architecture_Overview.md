# CampusUSA Pipeline Tracker — Architecture & Onboarding Overview

**Status:** Auth decision locked (Token Auth, §2a); folder structure resolved during Sprint 1 implementation (§4-5, revised from original draft)
**Prepared during:** Onboarding Week
**Companion files:** `architecture_diagram.mermaid`, `layout_sketches.svg`

---

## 1. Purpose of This Document

This is the Onboarding Week architecture deliverable required by the Project Scope. It captures the decisions the team needs to agree on **before** any feature work starts: system architecture, folder structure, git workflow, CI/CD plan, and Definition of Done. Nothing here is feature logic — that begins in Sprint 1, following the mandated workflow (Requirements → Stories → AC → Design → DB → API → Backend → Frontend → Testing → Docs).

---

## 2. Tech Stack Confirmation

| Layer | Choice | Why |
|---|---|---|
| Frontend | React (functional components + hooks), React Router, Axios | Matches scope; desktop-first, no SSR needed for internal tool |
| Charts | `recharts` | Good fit for funnel/bar/line charts needed by the per-MoU dashboard, lightweight, React-native API |
| Backend | Django + Django REST Framework | Batteries-included admin (useful for 2 operators + fifteen MoUs seed data), mature auth/permissions |
| Auth | DRF **Token Authentication** — **LOCKED** | Two operator accounts + one admin. See §2a for full rationale and the future scaling path. |
| Database | PostgreSQL | Matches scope; relational integrity matters for append-only history and commission accuracy |
| Hosting | Railway | Matches scope; one project with a Postgres plugin + backend service + frontend static service |

### 2a. Auth Decision — LOCKED: DRF Token Authentication

**Decision:** Use `rest_framework.authtoken` for Phase 1. This is final, not a placeholder.

**Why this is the best fit for this project specifically:**
- **User base is fixed and tiny** — 2 operators + 1 admin. Token Auth's one-DB-lookup-per-request cost, which matters at scale, is irrelevant here.
- **Instant revocation matters more than request latency.** If an operator leaves or a token leaks, deleting one row in the admin panel kills access immediately. JWT's signed tokens stay valid until expiry regardless of "logout" unless a blacklist table is added — which just reintroduces Token Auth's DB lookup with more moving parts.
- **No other services need to verify this API's tokens.** JWT's main structural advantage — stateless verification shared across independent services — solves a problem this system doesn't have: everything lives behind one Django backend.
- **Least implementation surface for a capstone timeline.** No refresh-token flow, no blacklist app, no client-side refresh-token storage question to get wrong. That effort is better spent on the append-only event log and commission integrity, which are the graded Success Criteria.
- **Zero lock-in cost.** Roles/permissions live on the Django `User`/`Profile` model, not on the token itself, so nothing about how permissions work needs to change if auth is swapped later.

**Trade-off accepted:** No built-in token expiry. Mitigated by an admin-facing "revoke token" action (regenerate token = old one instantly invalid) rather than time-based expiry, which fits an internal tool better than a public-facing one anyway.

**Future scaling plan (not built now — documented so it isn't re-litigated later):**

| Trigger | What would change |
|---|---|
| A mobile app is added for operators | Consider JWT (or Token Auth + refresh cookie) — mobile clients benefit from offline-tolerant, self-verifying tokens |
| A second independent service needs to verify identity (e.g., a separate reporting service, a partner-facing API) | Move to JWT so that service can verify tokens without querying the main DB |
| User base grows beyond a small internal team (e.g., MoU staff get direct logins) | Re-evaluate — DB-lookup-per-request cost becomes real at that volume |
| None of the above happens | Stay on Token Auth indefinitely — it's a supported, production-grade DRF feature, not a shortcut |

Because roles live on the user model and not the token, this migration — if it's ever needed — is an auth-layer swap, not a data model or permissions rewrite.

---

## 3. High-Level System Architecture

See `architecture_diagram.mermaid` for the rendered diagram. Summary of the layers:

- **Client Layer** — React SPA. Talks to the API exclusively over HTTPS/JSON via Axios. No direct DB access, no business logic duplicated here beyond form validation UX.
- **API Layer** — DRF ViewSets/Serializers handle HTTP concerns (parsing, validation, pagination, filtering, permissions). They delegate business rules to a **service layer**, not to model `save()` overrides or view logic, so rules stay unit-testable and reusable.
- **Service Layer** (Clean Architecture boundary):
  - `StageTransitionService` — the *only* code path allowed to write a `StageEvent` or mutate a student's current stage. Enforces valid transitions (e.g., you can't go from `Hackathon` to `Placed` directly) and the "Dropped is reachable from any stage" rule in one place.
  - `CommissionService` — computes commission from salary × the rate **captured on the placement itself**, never a live lookup of "current" rate, so history can't be retroactively changed.
  - `YieldAggregationService` — backs the per-MoU dashboard queries (conversion by stage, commission totals), kept separate from serializers so it can be tested independently of HTTP.
- **Data Layer** — PostgreSQL. `StageEvent` is insert-only at the DB level (no update/delete path exposed via the API).

This separation is what makes the SOLID/DRY requirement concrete: view code stays thin, business rules live in one testable place, and the Dropped/commission/attribution invariants can't be bypassed by adding a new endpoint later.

---

## 4. Backend Folder Structure (Django)

**Revised during Sprint 1 implementation** (Epic 0/1) from the original draft below — the
original proposed a `config/settings/{base,local,production}.py` split and domain apps
nested under `apps/`. Built and tested instead:

```
backend/
├── config/                  # project settings — single file, not split by environment
│   ├── settings.py           # env-driven throughout (DATABASE_URL, SECRET_KEY, DEBUG, etc.)
│   │                          # — the same file runs unmodified in local/CI/Railway staging
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/                 # operator/admin users, roles, permissions (Epic 1) — flat,
│                              # not nested under apps/
├── tests/                    # project-level tests (health check, cross-cutting concerns)
├── bin/                      # production start script (collectstatic, migrate, gunicorn)
├── manage.py
├── requirements.txt           # runtime deps only (what Railway actually installs)
└── requirements-dev.txt       # + pytest, pytest-django, black, flake8
```

**Why this changed from the original draft:** a settings/base+local+production split and a
requirements/base+local+production split both solve a problem this project doesn't have —
meaningfully different configuration *code* per environment. Here, every environment
(local, CI, Railway staging) runs the identical settings module; the only differences are
env var *values*, not logic. A single env-driven file achieves the same isolation with less
to maintain for a two-person team. The `apps/` nesting was dropped for the same reason —
domain apps (`accounts/`, and `universities/`/`students/`/etc. as they're built) sit flatly
at `backend/`, which is exactly what Django's own tooling (`django-admin startapp`) expects
without extra path configuration.

**Future apps follow the same flat pattern:** `universities/`, `students/`, `enrollments/`,
`placements/`, `dashboard/` will each be their own top-level Django app under `backend/`,
added story-by-story as their epic is implemented — not created speculatively ahead of need.

Each app owns its models, serializers, views, urls, permissions, and tests — one
responsibility per app (SRP), shared code goes in a `common/` app if/when duplication across
apps actually appears (not created preemptively), nothing is duplicated across apps (DRY).

## 5. Frontend Folder Structure (React)

**Revised alongside §4**, same underlying principle: structure is added when a story actually
needs it, not created speculatively ahead of content. Built and tested so far (Epic 0/1):

```
frontend/
├── src/
│   ├── api/                   # axiosClient.js (the one shared Axios instance + its auth
│   │                           # interceptor), authStorage.js (shared localStorage helper)
│   ├── context/                # AuthContext.jsx — named context/ rather than the draft's
│   │                           # auth/, matching the React convention of naming the folder
│   │                           # after what it holds (Context Providers), not the domain
│   ├── components/             # PrivateRoute.jsx so far. The draft's common/pipeline/
│   │                           # dashboard/ subdivision will appear once Epic 3/later
│   │                           # epics actually add components that need categorizing —
│   │                           # a single flat components/ with one file doesn't yet
│   ├── pages/                  # Home.jsx (placeholder, becomes the pipeline board in
│   │                           # Story 3.2), Login.jsx
│   ├── hooks/                  # useAuth.js
│   └── (routes/ and utils/ not yet created — no route config complex enough to extract
│        out of App.jsx yet, no formatters/constants needed until Epic 2/3)
└── package.json
```

Route-level pages compose reusable `components/`; no fetching logic duplicated inside components — it lives in `hooks/` and `api/`.

---

## 6. Git Repository & Branching Strategy

- **`main`** — always deployable; protected, merges only via reviewed PR from `develop` at sprint boundaries.
- **`develop`** — integration branch for the active sprint.
- **`feature/<short-desc>`** — one branch per user story (e.g. `feature/stage-transition-service`), branched from `develop`, PR back into `develop`.
- Tag each sprint-end merge to `main` (e.g. `v0.1-sprint1`) so the pilot and demo can point at a known commit.
- Commit convention: `<type>(scope): message` (`feat`, `fix`, `test`, `docs`, `chore`) — keeps history readable for the handoff document later.

## 7. CI/CD & Environment Plan (Railway)

| Environment | Purpose | Notes |
|---|---|---|
| Local | Dev machines | `docker-compose` with Postgres, or local Postgres install; `.env.local` (never committed) |
| Staging | Railway project, `develop`-tracking | Seeded with the fifteen MoUs + sample cohort for mentor dry runs and later the operator pilot |
| Production | Railway project, `main`-tracking | Real operator data begins **only after** the PII/visa boundary note is signed |

**Environment variables (no hardcoded infra, per scope):**
`SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `DEBUG`, `DEFAULT_COMMISSION_RATE` (fallback only — actual rate is always stored per-placement).

**CI (recommend GitHub Actions, runs on every PR into `develop`/`main`):**
1. Backend: `flake8`/`black` check → `pytest` (unit + API tests) → migration check (`makemigrations --check`)
2. Frontend: lint → build
3. Block merge on failure

---

## 8. Sprint Cadence & Definition of Done (baseline — see Sprint Plan doc for calendar)

**Cadence:** Two-week sprints, Sprint Review + Retrospective on the last day of each sprint.

**Definition of Done (a story is not "done" until all of these are true):**
- [ ] Acceptance criteria met and verified against the story
- [ ] Migrations included and applied cleanly on a fresh DB
- [ ] Endpoint documented (URL, method, body, validation, responses, auth requirement)
- [ ] Unit tests + at least one API/integration test passing
- [ ] No `StageEvent`/history mutation path exists outside the service layer (for pipeline-related stories)
- [ ] Role-based access verified (operator vs admin) where relevant
- [ ] Code reviewed against Security/Performance/Maintainability checklist
- [ ] Backlog updated (moved to Done, remaining work split out if partial)

---

## 9. UI Layout Sketches

Higher-fidelity mockups for the two primary screens (replacing the earlier low-fi wireframe):
1. **`pipeline_board_mockup.svg`** — Kanban-style board: colored stage columns (Hackathon → Course Enrolled → Internship → Placed, plus Dropped), operator/role badge, University/MoU + Cohort + Operator filters, student cards showing MoU attribution pill, cohort, days-in-stage, and (for Placed) employer + commission.
2. **`dashboard_mockup.svg`** — Per-MoU dashboard: summary tiles, stage-conversion funnel, commission-by-cohort chart, and a segmentable per-MoU yield table with inline yield bars.

Color coding is deliberate and carries meaning, not just decoration: each pipeline stage has a fixed color (amber=Hackathon, blue=Course Enrolled, violet=Internship, green=Placed, slate=Dropped) used consistently across both screens, so the dashboard's funnel colors map directly back to the board's column colors. University/MoU attribution always renders as a neutral indigo pill, visually distinct from stage color, so attribution and stage are never confused at a glance.

These are still sketches, not final component code — real component design and styling tokens get finalized at Frontend Implementation time for each feature — but they're detailed enough to review layout, information density, and interaction points (filters, add-student, card click-through) before Sprint 1 begins.

---

## 10. Items Requiring Explicit Sign-Off Before Sprint 1

- [x] Token Auth vs JWT decision (Section 2a) — **Locked: Token Auth**
- [x] Folder structures (Sections 4–5) — **Resolved during Sprint 1 implementation, revised from the original draft — see the note at the top of each section**
- [ ] Branching strategy (Section 6)
- [ ] Environment/CI plan (Section 7)
- [ ] Definition of Done (Section 8)
- [ ] PII/visa boundary note — see `04_PII_Visa_Boundary_Note.md` (separate sign-off, required by scope before any student data is entered)
