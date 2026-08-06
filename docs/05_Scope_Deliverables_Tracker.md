# CampusUSA Pipeline Tracker — Scope Deliverables Tracker

**This is the top-level source of truth for scope-level progress.** `02_Product_Backlog.md` tracks story-level work inside sprints; every story there is tagged with the Deliverable ID it feeds, so sprint progress rolls up into this file automatically as work is checked off.

**Overall scope progress: 3 / 10 complete** *(D1, D3, D4 done; D2 drafted and polished, awaiting human signatures)*


---

## D1 — Project Plan Finalized
**Description:** Architecture diagram, data model, layout sketches, backlog, sprint plan
**Due:** 2026-06-25 | **Status:** ✅ Complete (5/5) | **Blocker:** None — ready for sign-off

| Sub-task | Status | Source |
|---|---|---|
| Architecture diagram | ✅ Done | `architecture_diagram.mermaid` / embedded in `D1_Project_Plan.docx` |
| Layout sketches | ✅ Done | `pipeline_board_mockup.svg`, `dashboard_mockup.svg` |
| Product backlog | ✅ Done | `02_Product_Backlog.md` |
| Sprint plan | ✅ Done | `03_Sprint_Plan_Onboarding.md` |
| Data model (ER diagram) | ✅ Done | `er_diagram.svg` — conceptual entity/relationship diagram, University → Cohort → Student → {StageEvent, CourseEnrollment, Placement} |

**Polished submission copy:** `D1_Project_Plan.docx` (consolidates all five sub-artifacts into one signable document).

## D2 — PII/Visa Boundary Signed
**Description:** Written out-of-scope data boundary confirmed
**Due:** 2026-06-25 | **Status:** 🟡 Drafted & polished — awaiting human sign-off | **Blocker:** Signatures (not an engineering task)

| Sub-task | Status | Source |
|---|---|---|
| Boundary note drafted | ✅ Done | `04_PII_Visa_Boundary_Note.md` |
| Polished signable copy | ✅ Done | `D2_PII_Visa_Boundary_Note.docx` |
| Signed — PM | ⬜ Outstanding | |
| Signed — Mentor | ⬜ Outstanding | |
| Signed — Backend Dev | ⬜ Outstanding | |
| Signed — Frontend Dev | ⬜ Outstanding | |

## D3 — Data Model & API
**Description:** Models, DRF endpoints, append-only StageEvent log, required MoU attribution
**Due:** 2026-07-09 | **Status:** ✅ Complete (7/7) | **Blocker:** None

| Sub-task | Backlog ID | Status |
|---|---|---|
| Project skeleton scaffolded | 0.1 | ✅ Done |
| University/MoU model + seed data | 2.1 | ✅ Done |
| Hackathon Cohort model | 2.2 | ✅ Done |
| Attribution required at student creation | 2.3 | ✅ Done |
| Student model + create endpoint | 3.1 | ✅ Done |
| StageEvent append-only log (no update/delete path) | 3.5 | ✅ Done |
| Stage history endpoint | 3.6 | ✅ Done |

**Evidence:** 63/63 backend tests passing (real Postgres, not mocked), including a test that
deliberately forces the append-only StageEvent write to fail and confirms the Student row
rolls back too — the atomicity this deliverable specifically requires. See
`docs/09_API_Documentation_Epic2_3.md` for the full endpoint reference.

## D4 — Pipeline UI & Funnel
**Description:** Operators advance students Hackathon/Course/Internship/Placed with auth
**Due:** 2026-07-09 | **Status:** ✅ Complete (6/6) | **Blocker:** None

| Sub-task | Backlog ID | Status |
|---|---|---|
| Operator login | 1.1 | ✅ Done |
| Admin role | 1.2 | ✅ Done |
| Pipeline board UI | 3.2 | ✅ Done |
| Advance-stage interaction | 3.3 | ✅ Done |
| Mark Dropped (from any stage) | 3.4 | ✅ Done |
| Filter/search board | 3.7 | ✅ Done |

**Evidence:** Full Playwright browser test of the actual pipeline (login → create student →
advance through every stage → drop with confirmation → filter/search → role-based access
control on both the UI route guard and the API), plus manually re-verified end-to-end by you
on your own machine. Zero console errors throughout.

## D5 — Commission Calculator
**Description:** Placement record + auto-computed commission, rate stored per placement
**Due:** 2026-07-23 | **Status:** ⬜ Not Started | **Blocker:** None — D3 complete, ready to start (queued for Sprint 2)

| Sub-task | Backlog ID | Status |
|---|---|---|
| Course enrollment record | 4.1 | ⬜ |
| Enrollment status update | 4.2 | ⬜ |
| Placement record | 5.1 | ⬜ |
| Commission auto-computed + stored per placement | 5.2 | ⬜ |
| Configurable rate, immutable history | 5.3 | ⬜ |

## D6 — Per-MoU Yield Dashboard
**Description:** Stage conversions, placements, commission by university and cohort
**Due:** 2026-07-23 | **Status:** ⬜ Not Started | **Blocker:** Depends on D5 (D3's dependency is now satisfied)

| Sub-task | Backlog ID | Status |
|---|---|---|
| Stage-by-stage conversion per MoU | 6.1 | ⬜ |
| Placements/commission segmented by MoU + Cohort | 6.2 | ⬜ |
| Date-range filter | 6.3 | ⬜ |
| Validate against seeded test case | 6.4 | ⬜ |

## D7 — Staging Deploy & 15 MoUs Loaded
**Description:** Operator walkthrough written; dry run with mentor
**Due:** 2026-07-23 | **Status:** 🟡 In Progress (partial) | **Blocker:** Railway account access (not an engineering task)

| Sub-task | Backlog ID | Status |
|---|---|---|
| Railway staging provisioned | 0.3 | 🟡 Code complete, locally verified — actual Railway account setup pending. Full runbook: `docs/07_Railway_Deployment_Runbook.md` |
| Fifteen universities pre-loaded | 7.1 | ✅ Seed migration loads 15 (currently placeholder names — swapping in the real MoU list is a one-line data migration whenever it's provided, not a schema change) |
| Operator walkthrough written | 7.2 | 🟡 Partial — `docs/10_Demo_Setup_Guide.md` is a complete technical setup + demo-flow walkthrough, but written for a developer setting the app up from scratch. A pure business-facing operator guide (assuming staging is already live, no dev environment needed) hasn't been separately written yet |
| Dry run with mentor completed | — | ⬜ Not started — real-world activity, depends on staging actually being live |

## D8 — Operator Pilot Complete
**Description:** Two Chennai operators run a real cohort; friction log
**Due:** 2026-07-30 | **Status:** ⬜ Not Started | **Blocker:** Depends on D3–D7 all complete

| Sub-task | Status |
|---|---|
| Both operators onboarded to the live tool | ⬜ |
| Real cohort run in parallel with spreadsheet | ⬜ |
| Friction points logged | ⬜ |

## D9 — Operator Feedback Writeup
**Description:** Adoption findings vs. spreadsheet
**Due:** 2026-08-06 | **Status:** ⬜ Not Started | **Blocker:** Depends on D8

| Sub-task | Status |
|---|---|
| Adoption findings documented | ⬜ |
| Comparison vs. spreadsheet tallies | ⬜ |
| Attachment noted: *"Test Document"* (link provided in tracker) | 👀 Seen, not yet reviewed — flag when this deliverable is active and I'll pull its contents in |

## D10 — Final Handoff & Demo
**Description:** API docs, design docs, backlog, demo
**Due:** 2026-08-06 | **Status:** ⬜ Not Started | **Blocker:** Depends on D9

| Sub-task | Status |
|---|---|
| API documentation finalized | ⬜ |
| Architecture/design docs finalized | ⬜ |
| Backlog finalized (all items resolved or explicitly carried over) | ⬜ |
| Demo (live or recorded) | ⬜ |
| Handoff document | ⬜ |

---

## Docx vs. Markdown — The Plan

**Two tracks, not a choice between them:**

| Track | Format | Lives | Updated |
|---|---|---|---|
| **Working / engineering** | Markdown | Repo (`01`–`05_*.md`) | Continuously, every sprint — this is what I edit when scope, backlog, or plans change |
| **Submission / signable** | `.docx` | Attached to each tracker card | Generated fresh from the Markdown source at (or just before) that deliverable's due date |

**Why not maintain both in lockstep permanently:** keeping a docx perfectly in sync with an md file that changes every sprint means double-editing everything, twice as often, with the two silently drifting apart being the likely outcome. Instead, markdown stays the single source of truth throughout engineering, and a docx is generated as a **snapshot** at the moment a deliverable is actually due/complete — at which point that content is frozen (it's a record of what was true at sign-off), so there's no ongoing sync burden.

**Per-deliverable plan (10 items):**

| # | Deliverable | Nature | Docx? | When |
|---|---|---|---|---|
| D1 | Project plan finalized | Document bundle | ✅ `D1_Project_Plan.docx` | Done now |
| D2 | PII/visa boundary signed | Document | ✅ `D2_PII_Visa_Boundary_Note.docx` | Done now |
| D3 | Data model & API | Code (models, endpoints) | Optional short completion summary if the mentor wants an attachment; the real evidence is the merged code + passing tests | At Sprint 1 close |
| D4 | Pipeline UI & funnel | Code (feature) | Same as D3 | At Sprint 1 close |
| D5 | Commission calculator | Code (feature) | Same as D3 | At Sprint 2 close |
| D6 | Per-MoU yield dashboard | Code (feature) | Same as D3 | At Sprint 2 close |
| D7 | Staging deploy & 15 MoUs loaded | Deploy + document | ✅ Operator Walkthrough docx (this one is genuinely operator-facing prose, worth polishing) | At Sprint 2 close |
| D8 | Operator pilot complete | Real-world activity | Friction log kept as md during the pilot (fast to edit live), optionally polished to docx at pilot close if you want it attached | End of pilot week |
| D9 | Operator feedback writeup | Document | ✅ docx | After D8 |
| D10 | Final handoff & demo | Document bundle | ✅ docx (Handoff Document, consolidating architecture, API docs, backlog snapshot) | Wrap-up |

For D3/D4/D5/D6, I can't produce a meaningful "polished" document before the code exists — a docx today would just be restating the backlog. When we close each of those sprints, tell me if the mentor/tracker specifically wants an attached completion summary and I'll generate a short one; otherwise the working code + passing tests + updated tracker row is the evidence.

## How This Stays Current

Going forward, every Sprint Backlog I generate will tag each task/sub-task with its Deliverable ID (`D1`–`D10`) inline. When a task is marked done during a sprint, I'll flip the matching row here and recompute the **X / 10** count at the top — so this file is always the single place to check overall scope status, without you having to cross-reference sprint boards by hand.
