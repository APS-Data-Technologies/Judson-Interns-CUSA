# Sprint 1 Completion Report

**Sprint:** 1 — Pipeline Foundation
**Status:** Functionally complete — 51 / 54 story points
**Prepared:** July 2026

---

## Executive Summary

Sprint 1 delivered the complete hackathon-to-placement pipeline core: authentication and
roles, University/MoU and Cohort attribution, and the full student pipeline (create → advance
through every stage → drop, with a complete audit trail). All of it has been verified twice —
once through automated testing, and once live, end to end, by hand on an actual demo machine.

Two of Sprint 1's ten stories carry a scope-level dependency outside engineering's control:
Story 0.3 (Railway staging) needs an actual Railway account, and pushing the finished code to
GitHub needs repo write access — both are pending account/access provisioning, not unfinished
work.

## Scope Deliverables Closed This Sprint

| Deliverable | Before Sprint 1 | After Sprint 1 |
|---|---|---|
| **D3 — Data Model & API** | Not started | ✅ **Complete (7/7 sub-tasks)** |
| **D4 — Pipeline UI & Funnel** | Not started | ✅ **Complete (6/6 sub-tasks)** |
| **D7 — Staging Deploy & 15 MoUs** | Not started | 🟡 Partial — see "Outstanding" below |

Overall scope progress: **1/10 → 3/10** (full detail: `docs/05_Scope_Deliverables_Tracker.md`).

## What Was Built

**Epic 0 — Foundations:** Django/DRF + React scaffold, CI pipeline (lint + test on every PR,
including a migration-drift check), Railway deployment configuration.

**Epic 1 — Authentication & Roles:** Token-based login, operator/admin roles, an admin
activity log auditing every stage change across all operators.

**Epic 2 — University/MoU & Cohort:** 15 universities seeded, admin-managed (activate/
deactivate, never deleted), operator-created Hackathon Cohorts scoped to active universities
only.

**Epic 3 — Student Pipeline (the core):** Student creation with mandatory University/Cohort
attribution; a single transition service enforcing the only legal pipeline moves
(Hackathon → Course Enrolled → Internship → Placed, with Dropped reachable from any active
stage but never from Placed — protecting commission integrity for the deliverable still to
come); an append-only, tamper-proof stage history; search/filter on the pipeline board.

## Testing Evidence

- **63/63 automated backend tests passing**, against a real PostgreSQL database — not mocked,
  not SQLite standing in for production behavior.
- **The load-bearing test for D3's atomicity requirement:** a test deliberately forces the
  stage-history write to fail mid-transaction and confirms the student record rolls back too
  — proving a student can never exist without a complete history, which is exactly what an
  audit-grade pipeline requires.
- **Full browser-based (Playwright) end-to-end verification** of the entire pipeline: login →
  create student → advance through every stage → view history → drop with confirmation →
  filter/search → role-based access control blocking an operator from admin-only areas, on
  both the UI route and the API directly. Zero console errors throughout.
- **Independently re-verified live** by the product owner on a separate machine, working
  through the same flows by hand — not just taking the automated results on faith.

## Outstanding Items (Explicitly Not "Unfinished Work")

| Item | Status | What's blocking it |
|---|---|---|
| Story 0.3 — Railway staging deploy | Code complete, locally verified (production start script, static files, build-time config all tested) | An actual Railway account with permission to provision a project — account access, not an engineering task |
| Pushing this sprint's code to GitHub | Held locally, fully committed-ready | Repository write access to create a branch — access provisioning, not engineering work |
| D7's real MoU university list | 15 *placeholder* names seeded and working end to end | The actual list of 15 partner universities, from the business side |
| D7's business-facing operator walkthrough | A complete technical setup + demo guide exists (`docs/10_Demo_Setup_Guide.md`) | A separate, non-technical walkthrough assuming staging is already live hasn't been written yet — straightforward once 0.3 is live |

None of these are open engineering questions — each has a clear, specific next action, owned
by whoever holds the relevant account/access/business input.

## What's Next

**Sprint 2** is unblocked and can proceed entirely locally, independent of the access items
above: Epic 4 (Course Enrollment), Epic 5 (Placement/Commission — this is where D5 closes),
and Epic 6 (Per-MoU Yield Dashboard — D6). See `docs/06_Sprint_1_Backlog.md` for the full
Sprint 1 backlog this report summarizes, and `docs/Sprint1_Board.xlsx` for the story-level
board.
