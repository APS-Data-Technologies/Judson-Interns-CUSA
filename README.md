# CampusUSA Hackathon-to-Placement Pipeline Tracker

Internal tool for CampusUSA's two Chennai operators to track students through the funnel — **Hackathon → Course Enrolled → Internship → Placed** (with a **Dropped** state reachable from any stage) — attributed to the originating University/MoU and Hackathon Cohort, with an automatic commission calculator and a per-MoU yield dashboard.

## Status

**Sprint 1 (Pipeline Foundation) functionally complete — 51/54 points.** Epics 0-3 done. Only
Story 0.3's Railway account setup remains, pending your action — everything code-side for it
is built and locally verified, see `docs/07_Railway_Deployment_Runbook.md`. The full pipeline
(login → create student → advance/drop → history) works end to end, verified via real browser
testing. See `docs/05_Scope_Deliverables_Tracker.md` for scope progress and
`docs/Sprint1_Board.xlsx` for the sprint board.

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | React (hooks), React Router, Axios, `recharts` |
| Backend | Django + Django REST Framework, Token Authentication |
| Database | PostgreSQL |
| Hosting | Railway |

## Repo Structure

```
.
├── backend/          # Django + DRF API — accounts/ app built (Epic 1); universities/,
│                      # students/, etc. added app-by-app as their epic lands
├── frontend/         # React SPA — auth flow built (Epic 1); pipeline board replaces
│                      # the placeholder Home page in Story 3.2
├── docs/             # Architecture, backlog, sprint plans, scope tracker, diagrams,
│   │                  # sprint board, deployment runbook
│   └── diagrams/     # Architecture diagram, ER diagram, UI mockups (source + rendered)
└── .github/workflows # CI — lint + test on every PR (Epic 0.2)
```

## Documentation

Start here:
- **`docs/05_Scope_Deliverables_Tracker.md`** — master scope-progress tracker (10 deliverables), links every sprint task back to a deliverable
- **`docs/01_Architecture_Overview.md`** — system architecture, folder structure, git/CI/CD plan, Definition of Done, locked auth decision
- **`docs/02_Product_Backlog.md`** — full epic/story backlog
- **`docs/03_Sprint_Plan_Onboarding.md`** — sprint cadence and project timeline
- **`docs/06_Sprint_1_Backlog.md`** / **`docs/Sprint1_Board.xlsx`** — Sprint 1's story-level backlog and board
- **`docs/07_Railway_Deployment_Runbook.md`** — exact steps for the Railway staging setup
- **`docs/08_Epic1_Auth_Notes.md`** — the `performed_by` audit convention and Story 1.4's completion
- **`docs/09_API_Documentation_Epic2_3.md`** — full endpoint reference for universities, cohorts, students, and the activity log
- **`docs/10_Demo_Setup_Guide.md`** — start here for a live demo: Git, database, backend, frontend, and a suggested walkthrough script
- **`docs/11_Sprint_1_Completion_Report.md`** / **`docs/Sprint1_Completion_Report.docx`** — Sprint 1's status report: what closed, test evidence, and what's genuinely outstanding vs. blocked on access
- **`docs/D1_Project_Plan.docx`** / **`docs/D2_PII_Visa_Boundary_Note.docx`** — polished, signable versions of the above for mentor/PM sign-off

## Local Setup

Prerequisites: Python 3.12+, Node 20+, PostgreSQL running locally.

### 1. Backend

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt   # includes runtime deps + pytest/black/flake8

createdb campususa_dev

cp .env.example .env
# Edit .env: set SECRET_KEY (generate one — see the comment in .env.example)
# and confirm DATABASE_URL matches your local Postgres user/password.

.venv/bin/python manage.py migrate   # also seeds 15 placeholder universities — see docs/09
.venv/bin/python manage.py seed_accounts   # creates 1 admin + 2 operators — SAVE the printed passwords
.venv/bin/python manage.py runserver
```

Running just the app (no test/lint tooling)? `pip install -r requirements.txt` is enough —
this is also what Railway installs in staging/production. `seed_accounts` is safe to re-run
— it skips any account that already exists rather than resetting passwords.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Frontend runs at `http://localhost:5173`. Opening it redirects to `/login` — the pipeline
board route is authenticated. Log in with one of the accounts `seed_accounts` created above.

## CI Pipeline

Every PR into `develop` or `main` runs `.github/workflows/ci.yml`:

| Job | Steps |
|---|---|
| **backend** | `black --check` → `flake8` → `pytest` (against a real Postgres 16 service container) |
| **frontend** | `oxlint` → `vite build` |

Enabling required status checks (one-time GitHub setting): **Settings → Branches** → add a
rule for `main` (repeat for `develop`) → **Require status checks to pass before merging** →
select `Backend (lint + test)` and `Frontend (lint + build)` (these names only appear after
the workflow has run once on a PR).

## Deployment (Railway Staging)

Code and config are complete and locally verified (production start script, static files,
build-time env injection). The Railway account setup itself — in the exact order needed to
avoid a URL chicken-and-egg problem between the two services — is in
`docs/07_Railway_Deployment_Runbook.md`.

## Data Boundary (read before touching student data)

This system stores **name, email, university/cohort attribution, pipeline stage, course, and placement/commission data only.** It never stores visa/immigration status, government IDs, or payment details, and commission is a reporting figure only — no money movement occurs in this system. Full boundary: `docs/04_PII_Visa_Boundary_Note.md`. **No real student data should be entered anywhere (including staging) until the sign-off in that document is complete.**

## Branching Strategy

- `main` — always deployable, protected, merges only via reviewed PR
- `develop` — active sprint integration branch
- `feature/<short-desc>` — one branch per user story, branched from and merged back into `develop`

Full detail in `docs/01_Architecture_Overview.md`, §6.
