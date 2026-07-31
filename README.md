# CampusUSA Hackathon-to-Placement Pipeline Tracker

Internal tool for CampusUSA's two Chennai operators to track students through the funnel — **Hackathon → Course Enrolled → Internship → Placed** (with a **Dropped** state reachable from any stage) — attributed to the originating University/MoU and Hackathon Cohort, with an automatic commission calculator and a per-MoU yield dashboard.

## Status

**Onboarding Week complete.** Sprint 1 (Pipeline Foundation) starts next. See `docs/05_Scope_Deliverables_Tracker.md` for live scope progress against all 10 project deliverables.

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
├── backend/          # Django + DRF API (scaffolded in Sprint 1)
├── frontend/         # React SPA (scaffolded in Sprint 1)
├── docs/             # Architecture, backlog, sprint plans, scope tracker, diagrams
│   └── diagrams/     # Architecture diagram, ER diagram, UI mockups (source + rendered)
└── .github/workflows # CI (added in Sprint 1, Epic 0.2)
```

## Documentation

Start here:
- **`docs/05_Scope_Deliverables_Tracker.md`** — master scope-progress tracker (10 deliverables), links every sprint task back to a deliverable
- **`docs/01_Architecture_Overview.md`** — system architecture, folder structure, git/CI/CD plan, Definition of Done, locked auth decision
- **`docs/02_Product_Backlog.md`** — full epic/story backlog
- **`docs/03_Sprint_Plan_Onboarding.md`** — sprint cadence and project timeline
- **`docs/D1_Project_Plan.docx`** / **`docs/D2_PII_Visa_Boundary_Note.docx`** — polished, signable versions of the above for mentor/PM sign-off

## Data Boundary (read before touching student data)

This system stores **name, email, university/cohort attribution, pipeline stage, course, and placement/commission data only.** It never stores visa/immigration status, government IDs, or payment details, and commission is a reporting figure only — no money movement occurs in this system. Full boundary: `docs/04_PII_Visa_Boundary_Note.md`. **No real student data should be entered anywhere (including staging) until the sign-off in that document is complete.**

## Branching Strategy

- `main` — always deployable, protected, merges only via reviewed PR
- `develop` — active sprint integration branch
- `feature/<short-desc>` — one branch per user story, branched from and merged back into `develop`

Full detail in `docs/01_Architecture_Overview.md`, §6.
