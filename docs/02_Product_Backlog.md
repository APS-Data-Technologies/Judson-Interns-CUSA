# CampusUSA Pipeline Tracker — Product Backlog

**Status:** Draft, Onboarding Week — to be refined into Sprint 1 backlog once approved
**Prioritization:** MoSCoW, mapped to the two milestones in the Project Scope
**Story points:** Fibonacci-ish (1, 2, 3, 5, 8) — rough sizing only, to be re-estimated at Sprint Planning with the team

> This is an epic-level backlog. Each story gets full Requirements → AC → Design treatment when it's pulled into a sprint — this list is for prioritization and sequencing, not implementation-ready detail yet.
>
> Each epic is tagged with the Scope Deliverable(s) it feeds (see `05_Scope_Deliverables_Tracker.md` for the master D1–D10 progress view).

---

## Epic 0 — Foundations (no user-facing value alone, but blocking) → **D3, D7**
| # | Story | Priority | Milestone | Pts |
|---|---|---|---|---|
| 0.1 | As a dev, project skeleton (Django + DRF + Postgres, React + Router + Axios) is scaffolded and runs locally | Must | Onboarding | 3 |
| 0.2 | As a dev, CI pipeline runs lint + tests on every PR | Must | Onboarding | 3 |
| 0.3 | As a dev, Railway staging environment is provisioned and deploys from `develop` | Must | Onboarding | 3 |

## Epic 1 — Authentication & Roles → **D4**
| # | Story | Priority | Milestone | Pts |
|---|---|---|---|---|
| 1.1 | As an operator, I can log in and stay authenticated across sessions | Must | M1 | 3 |
| 1.2 | As an admin, I have a role distinct from operator with elevated read access (e.g. cross-operator visibility) | Must | M1 | 3 |
| 1.3 | As an operator, actions I take are logged with my identity and timestamp | Must | M1 | 3 |
| 1.4 | As an admin, I can view a simple activity log of stage changes across both operators | Must | M1 | 3 |

## Epic 2 — University/MoU & Hackathon Cohort Management → **D3**
| # | Story | Priority | Milestone | Pts |
|---|---|---|---|---|
| 2.1 | As an admin, I can seed/manage the fifteen Universities/MoUs (name, region, active status) | Must | M1 | 2 |
| 2.2 | As an operator, I can create a Hackathon Cohort tied to a University/MoU | Must | M1 | 2 |
| 2.3 | As an operator, I cannot create a student without selecting an existing University/MoU and Cohort | Must | M1 | 2 |

## Epic 3 — Student Pipeline (core) → **D3, D4**
| # | Story | Priority | Milestone | Pts |
|---|---|---|---|---|
| 3.1 | As an operator, I can create a student with required University/MoU + Cohort attribution | Must | M1 | 3 |
| 3.2 | As an operator, I can see all students on a pipeline board grouped by stage | Must | M1 | 5 |
| 3.3 | As an operator, I can advance a student to the next valid stage in a few clicks | Must | M1 | 5 |
| 3.4 | As an operator, I can mark a student Dropped from any stage | Must | M1 | 3 |
| 3.5 | As the system, every stage change writes an append-only StageEvent (no update/delete path) | Must | M1 | 5 |
| 3.6 | As an operator, I can view a student's full stage history on their detail page | Must | M1 | 3 |
| 3.7 | As an operator, I can filter/search the pipeline board by University/MoU, Cohort, or name | Should | M1 | 3 |

## Epic 4 — Course Enrollment Tracking → **D5**
| # | Story | Priority | Milestone | Pts |
|---|---|---|---|---|
| 4.1 | As an operator, I can record a course enrollment (course name, status, completion date) for a student | Must | M2 | 3 |
| 4.2 | As an operator, I can update enrollment status as the student progresses through the course | Should | M2 | 2 |

## Epic 5 — Placement & Commission → **D5**
| # | Story | Priority | Milestone | Pts |
|---|---|---|---|---|
| 5.1 | As an operator, I can record a placement (employer, role, salary, placement date) for a student | Must | M2 | 3 |
| 5.2 | As the system, commission is auto-computed from salary × the configured rate at placement time and stored on the placement | Must | M2 | 5 |
| 5.3 | As an admin, I can configure the commission rate, and past placements are unaffected by future rate changes | Must | M2 | 3 |

## Epic 6 — Per-MoU Yield Dashboard → **D6**
| # | Story | Priority | Milestone | Pts |
|---|---|---|---|---|
| 6.1 | As an operator, I can see stage-by-stage conversion per University/MoU | Must | M2 | 5 |
| 6.2 | As an operator, I can see total placements and commission earned, segmented by University/MoU and Cohort | Must | M2 | 5 |
| 6.3 | As an admin, I can filter the dashboard by date range | Should | M2 | 3 |
| 6.4 | As an operator, dashboard numbers match a manually-tallied seeded test case (validation, not a new feature) | Must | M2 | 2 |

## Epic 7 — Deployment & Documentation → **D7, D9, D10**
| # | Story | Priority | Milestone | Pts |
|---|---|---|---|---|
| 7.1 | As the team, staging is deployed with fifteen universities pre-loaded before the pilot | Must | M2 | 2 |
| 7.2 | As the team, a written operator walkthrough exists for the Chennai pilot | Must | Pilot | 3 |
| 7.3 | As the team, API documentation covers every endpoint (URL, method, body, validation, responses, auth) | Must | Ongoing | — |
| 7.4 | As the team, a handoff document and final report exist at wrap-up | Must | Wrap-up | — |

---

## Explicitly Out of Scope (Phase 1) — tracked here so it isn't silently re-proposed later
- Any F-1/visa/immigration status data
- PII beyond name, email, university (no passport/government ID, no financial account details)
- Payments, invoicing, or actual money movement — commission is a reporting figure only
- Public-facing student portal or self-service signup

## Backlog Health Notes
- Epic 3 (Student Pipeline) is the critical path for Milestone 1 — nothing in Epic 4–6 can start until `StageTransitionService` and `StageEvent` exist.
- Epic 5.2/5.3 (commission integrity) should be built with tests *first* given it's named explicitly as a Success Criterion.
- Story points here are placeholders; real estimation happens as a team activity at each Sprint Planning session.
