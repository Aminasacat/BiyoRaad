# BiyoRaad — System Requirements

**Date:** 7 December 2026  
**Version:** 3.0

## 1. Purpose
This document records the requirements for the BiyoRaad Smart Water Management System. Version 3.0 (7 December 2026) reflects the merged system.

## 2. Project Goal
To support organized management and monitoring of water-related information through a user-friendly digital system.

## 3. Stakeholders
Potential stakeholders may include:
- System administrator or authorized staff.
- People who need to view or manage water-related records.
- The project team and supervisor.

The actual user groups should be confirmed with the project supervisor.

## 4. Functional Requirements — To Confirm
The following are candidate features, not a claim that they have already been implemented.

| ID | Proposed requirement | Priority | Status (7 December 2026) |
|---|---|---|---|
| FR-01 | The system should provide a clear interface for navigating its available features. | High | Implemented (frontend navbar/sidebar) |
| FR-02 | Authorized users should be able to sign in if authentication is included in the approved scope. | To confirm | Implemented (Django login, register, roles) |
| FR-03 | Authorized users should be able to create, view, update, and delete approved water-related records. | To confirm | Implemented for water sources and locations via API; delete limited to Administrator |
| FR-04 | The system should display stored information in an organized format. | High | Implemented (lists, map, dashboards) |
| FR-05 | The system may provide summaries or reports if required by the project scope. | To confirm | Implemented (reports and dashboard statistics) |
| FR-06 | The system should show helpful validation messages when entered information is missing or invalid. | High | Implemented in forms and API; manual test M03/M04 |
| FR-07 | The system should provide suitable feedback when an operation succeeds or fails. | High | Implemented (toast and alert messages); manual tests |

## 5. Non-Functional Requirements
- **Usability:** Pages and forms should be easy to understand and use.
- **Responsiveness:** The interface should work on common desktop and mobile screen sizes where practical.
- **Security:** If accounts are included, access to protected features should be restricted to authorized users.
- **Data integrity:** The system should validate input and avoid storing invalid records.
- **Maintainability:** Code should be organized so team members can understand and update it.
- **Reliability:** The team should test important workflows and fix identified defects.

## 6. Data Requirements
The exact database entities and fields must be agreed upon after the system scope is confirmed. The database team should document:
- Entity/table names.
- Fields and data types.
- Required and optional fields.
- Relationships between entities.
- Validation and uniqueness rules, where needed.

Do not add customer, billing, meter-reading, payment, or other specific modules unless they are part of the approved project scope.

## 7. User Interface Requirements
- Use consistent navigation and page styling.
- Use clear labels and instructions on forms.
- Display validation and error messages clearly.
- Keep layouts readable and accessible.
- Make the main actions easy to find.

## 8. Acceptance Criteria
The team can accept a feature when:
1. It matches the requirement approved by the team.
2. Its normal workflow works correctly.
3. Invalid input is handled appropriately.
4. The interface displays clear feedback.
5. The feature has been tested and any high-priority defects are resolved.

## 9. Answers from the delivered system (7 December 2026)
| Question | Answer found in the delivered work |
|---|---|
| Who are the intended users? | Community Members, Water Officers, Administrators |
| Which problem is solved? | Finding water sources and reporting water problems in the Maroodi Jeex region (19 districts; Hargeisa has 9 neighbourhoods) |
| Which data is managed? | Regions, districts, towns, water sources, reports, user profiles, meters, readings, bills, payments |
| Are login and roles required? | Yes, implemented |
| Are reports/alerts/billing/usage in scope? | Reports, billing, payment and water-usage tracking are all part of the merged system. Alerts/notifications are not implemented. |
| Technology? | Python, Django, Django REST Framework, SQLite, Bootstrap 5, Leaflet, Chart.js |
| Final deadline? | Still to be confirmed with the supervisor |

## 10. Open Questions
Still to confirm:
- What is the real price per cubic metre of water? (1.50 is a placeholder.)
- Are alerts or notifications required?
- What is the final submission deadline?

---
**Status:** Version 3.0 · 7 December 2026 — requires team and supervisor review.
