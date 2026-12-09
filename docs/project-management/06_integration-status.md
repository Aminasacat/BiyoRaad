# BiyoRaad — Integration Status

**Date:** 7 December 2026  
**Prepared by:** Asma Mohamed Artan, Project Manager

All five parts now live in **one project folder** and run with one command. This note records how each part was joined.

## 1. Where each part lives
| # | Member | Part | Location in the project |
|---|---|---|---|
| 1 | Huda Saed Osman | Frontend pages, CSS, JavaScript | `biyoraad/*.html`, `biyoraad/assets/` |
| 2 | Amina Sa'ad Daaud | UI/UX prototype and design system | `design/` (its billing screens became `biyoraad/billing.html`) |
| 3 | Asma Mohamed Artan | Project documents | `docs/project-management/` |
| 4 | Safa Abdi Lahi Sheikh Hassan | Django backend: accounts, locations, water sources, reports, dashboard | `biyoraad/accounts`, `locations`, `water_sources`, `reports`, `dashboard`, `config/` |
| 5 | Xamda Abdi Ali | Database design, billing models, tests | `biyoraad/billing/`, `docs/database/` |

## 2. How the models were aligned
| Problem found | Fix |
|---|---|
| Xamda's `Profile` roles (admin/customer/technician) differed from Safa's | Use Safa's `accounts.Profile` (administrator / community_member / water_officer) |
| Two different `WaterSource` tables | Meters now point to Safa's `water_sources.WaterSource` |
| Xamda's `Complaint` did the same job as Safa's `Report` | Complaints removed; reports are used |
| Billing had no API and no page | Added `/api/meters/`, `/api/usages/`, `/api/bills/`, `/api/payments/` and the Meters & Bills page |
| A payment could be bigger than the balance; bills never became overdue; non-cash payments had no reference | Added validation and overdue handling (tests TC23–TC26) |
| Water price was fixed in the code | Moved to settings (`WATER_PRICE_PER_UNIT`, `BILL_DUE_DAYS`) |
| README pointed to a Windows `venv` path that was not packaged | New README with run steps for every system |

## 3. Verification (7 December 2026)
- `python manage.py test`: 63 tests, all passed.
- `python manage.py makemigrations --check`: no missing migrations.
- Every page returns the right result for visitor, community member, officer and administrator (login redirects and role checks work).
- Manual browser tests M01–M10 (see `docs/database/03_test_cases.md`) are still to be run by the team.

## 4. Still open
1. Confirm the real price per cubic metre of water (1.50 is a placeholder).
2. Confirm the final submission deadline with the supervisor.
3. Run the manual tests and record the results.
