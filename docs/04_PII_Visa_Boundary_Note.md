# PII / Visa Data Boundary — Sign-Off Note

**Project:** CampusUSA Hackathon-to-Placement Pipeline Tracker
**Prepared:** Onboarding Week
**Required by:** Project Scope, Section 4 (Out of Scope) and Section 7 (Development Approach) — *"A written sign-off on the PII/visa boundary before any student data is entered."*

---

## 1. Purpose

This note exists so every person entering or reviewing student data — both Chennai operators, the PM, and the mentor — has agreed in writing on exactly what data the system will and will not hold, **before the first real student record is created.**

## 2. Data the System WILL Store

| Field | Where |
|---|---|
| Student full name | Student record |
| Student email | Student record |
| University/MoU affiliation | Student record (required at creation) |
| Hackathon Cohort | Student record (required at creation) |
| Pipeline stage + full stage history | Student record + StageEvent log |
| Course name, enrollment status, completion date | CourseEnrollment record |
| Employer name, role title, salary, placement date | Placement record |
| Commission amount (computed, reporting only) | Placement record |
| Operator identity on each action | Activity log |

## 3. Data the System WILL NOT Store (Phase 1 — hard boundary)

- **Any visa, F-1, OPT/CPT, or immigration status data** — this system is not an immigration-tracking tool.
- **Government-issued identifiers** — no passport numbers, SSNs, Aadhaar, or equivalent.
- **Financial account details** — no bank accounts, payment card data, or routing numbers. Commission is a *computed reporting figure*, not a payout mechanism — **no money movement, invoicing, or payment processing occurs in this system.**
- **Public/self-service data entry** — there is no student-facing portal; only operators and the admin enter data.

## 4. Enforcement

- These fields simply **do not exist** in the data model — this is a design constraint, not just a policy. No `Student` or `Placement` field will ever be added for visa/immigration status or payment details without this note being revisited and re-signed.
- Salary is stored as a single numeric field for commission calculation; no further financial detail (bank info, tax details) is collected alongside it.
- Any future request to add fields in the restricted categories above should be treated as a **scope change**, not a routine feature addition, and flagged back to the PM/mentor rather than implemented directly.

## 5. Sign-Off

| Role | Name | Signature / Confirmation | Date |
|---|---|---|---|
| Project Manager | | | |
| Mentor | | | |
| Backend Developer | | | |
| Frontend Developer | | | |

*No student data should be entered into any environment (including staging) until this section is completed.*
