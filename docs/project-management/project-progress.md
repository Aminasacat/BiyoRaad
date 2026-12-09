# BiyoRaad — Project Progress Tracker

## Project Information
- **Project:** BiyoRaad — Smart Water Management System
- **Project Manager:** Asma Mohamed Artan
- **Team size:** 5 members
- **Last updated:** 7 December 2026
- **Overall status:** All 5 parts merged into one running project; 63 automated tests pass; manual tests in progress

## 1. Progress Summary
Use this section during team check-ins. Do not mark a task complete until the responsible member confirms it.

- **Completed this period:** All five parts were merged into one Django project on 7 December 2026. Billing (Xamda) now uses the shared water sources and user roles (Safa); complaints are handled by community reports; a Meters & Bills page was added to the frontend (Huda's pages, Amina's billing screens).
- **Currently in progress:** Manual browser tests M01–M10; final documentation; presentation preparation.
- **Next priorities:** Confirm requirements, update the task board, and agree on the next deadlines.
- **Main blockers:** None known. The final submission deadline has not been confirmed with the supervisor.
- **Decisions needed:** (1) Confirm the real water price (`WATER_PRICE_PER_UNIT`, now 1.50 as a placeholder). (2) Confirm the final deadline.

## 2. Task Tracker
| Task | Responsible member | Status | Due date | Notes |
|---|---|---|---|---|
| Confirm project goals and scope | Asma + team | Done | 28 Nov 2026 | Goal: community water information for the Maroodi Jeex region and its 19 districts. |
| Finalize system requirements | Asma + team | Done (v2) | 7 December 2026 | Updated in requirements.md. |
| Prepare UI/UX design | Amina | Done | 27 Nov 2026 | 13 pages + design system; its billing screens became billing.html in the frontend. |
| Implement frontend | Huda | Done | 7 December 2026 | 16 pages with EN/SO language switch, incl. new Meters & Bills page. |
| Implement backend | Safa | Done | 7 December 2026 | Accounts, locations, water sources, reports, dashboard and billing APIs. |
| Design database | Xamda | Done | 7 Dec 2026 | Version 2: one shared database (ERD, schema, data dictionary). |
| Integrate system components | Relevant developers | Done | 7 December 2026 | One project; billing app uses shared models. |
| Test main workflows | Xamda + team | In progress | 7 December 2026 | 63 automated tests pass; manual cases M01–M10 still to run. |
| Complete documentation | Asma + team | In progress | 7 December 2026 | Plan, requirements, roles, progress and integration notes updated. |
| Prepare final presentation | Asma + team | Not Started | To be confirmed | Integration is done; can start now. |

**Suggested status values:** Not Started, In Progress, Blocked, Under Review, Done.

## 3. Weekly Meeting Notes
Copy this template for each meeting.

### Meeting date: 7 December 2026 (package consolidation review)
**Attendees:** Project Manager (Asma); all five parts received

**Progress reported**
- Huda: frontend delivered (26 Nov 2026).
- Amina: UI/UX package delivered (27 Nov 2026).
- Asma: project documents delivered and updated (7 December 2026).
- Safa: Django backend delivered (29 Nov 2026).
- Xamda: database & testing package delivered (6 Dec 2026).

**Blockers or risks**
- [Describe issue, owner, and next action.]

**Decisions**
- [Record agreed decisions.]

**Action items**
| Action | Owner | Due date |
|---|---|---|
| [Add action] | [Name] | [Date] |

## 4. Issue and Bug Log
| ID | Issue/bug | Priority | Assigned to | Status | Resolution |
|---|---|---|---|---|---|
| BUG-01 | Database package (billing models) and backend (water-source models) described different data | High | Safa + Xamda | Closed (7 December 2026) | Models merged; complaints use Reports; see docs/database/01_ERD.md |
| BUG-02 | UI/UX billing pages (payment, usage) had no frontend page | Medium | Amina + Huda | Closed (7 December 2026) | Added billing.html |
| BUG-03 | A payment could be larger than the bill balance, and bills had no overdue status | Medium | Xamda | Closed (7 December 2026) | Added validation (TC23) and overdue handling (TC26) |
| BUG-04 | Run instructions pointed to a Windows venv path that is not in the package | Low | Safa | Closed (7 December 2026) | README rewritten |

## 5. GitHub Update Checklist
Before reporting a task as complete:
- [ ] The change has been committed to the correct branch.
- [ ] The change has been pushed to GitHub.
- [ ] The relevant feature has been tested.
- [ ] Any known issues have been documented.
- [ ] The task status has been updated in Trello and this file.

## 6. Next Review
**Next review date:** To be agreed by the team after integration  
**Prepared by:** Asma Mohamed Artan, Project Manager · **Date:** 7 December 2026

---
**Note:** Statuses reflect what was delivered in each member's files as of 7 December 2026. Manual tests are listed in `docs/database/03_test_cases.md`.
