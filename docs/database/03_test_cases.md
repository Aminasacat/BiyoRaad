# Test Cases - BiyoRaad

**Date:** 7 December 2026

Run everything: `python manage.py test` (63 tests: 27 from Safa's backend + 36 database/billing tests by Xamda).
Run only Xamda's: `python manage.py test biyoraad.billing -v 2`

**Result on 7 December 2026: all 63 automated tests passed.**

## Automated tests (biyoraad/billing/tests.py)

| ID | Area | What is tested | Expected result |
|---|---|---|---|
| TC01 | Profile | Default role | `community_member` |
| TC02 | Profile | Two profiles for one user | Error (unique) |
| TC03 | WaterSource | Delete a town that has sources | Blocked (PROTECT) |
| TC04 | WaterSource | Default availability | `available` |
| TC05 | Meter | Same meter number twice | Error (unique) |
| TC06 | Meter | Delete the water source | Meter stays, source = NULL |
| TC07 | Meter | Delete the customer | Their meters are deleted |
| TC08 | Usage | 25 - 10 | consumption = 15 |
| TC09 | Usage | current < previous | ValidationError |
| TC10 | Usage | Negative reading | ValidationError |
| TC11 | Usage | Two readings on the same date | Error |
| TC12 | Bill | 15 units x 1.50 | 22.50 |
| TC13 | Bill | New bill | `unpaid` |
| TC14 | Bill | Two bills for one reading | Error (unique) |
| TC15 | Payment | Part payment | Bill = `partial`, balance 12.50 |
| TC16 | Payment | Full payment | Bill = `paid` |
| TC17 | Payment | Two payments | Bill = `paid` |
| TC18 | Payment | Amount = 0 | ValidationError |
| TC19 | Report | New report | `pending` |
| TC20 | Report | Officer sets `under_review` | 200, status changed |
| TC21 | Auth | Correct login | Success |
| TC22 | Auth | Wrong password | Failure |
| TC23 | Payment | Payment above the balance | ValidationError, nothing saved |
| TC24 | Payment | EVC/eDahab/bank without reference | ValidationError |
| TC25 | Bill | Bill customer is not the meter owner | ValidationError |
| TC26 | Bill | Past-due unpaid bill | `overdue` |
| TC27 | API | Anonymous reads billing endpoints | 401/403 |
| TC28 | API | Officer adds a reading | 201, bill created, previous reading filled from last reading |
| TC29 | API | Reading lower than previous | 400, no bill |
| TC30 | API | Member adds a reading or a meter | 403 |
| TC31 | API | Member lists bills and meters | Only their own |
| TC32 | API | Member pays own bill | 201, bill status updates |
| TC33 | API | Member pays another person's bill | 403 |
| TC34 | API | Payment above balance | 400 |
| TC35 | API | Delete a meter | Officer 403, administrator 204 |
| TC36 | API | Dashboard billing totals | Correct amounts |

## Manual tests (browser)
Use `python manage.py seed_demo` first. Accounts: `admin`, `officer`, `member` (password `Demo12345!`). Fill in the last two columns while testing.

| ID | Page | Steps | Expected | Result | Pass/Fail |
|---|---|---|---|---|---|
| M01 | login.html | Log in with a correct username and password | Dashboard opens | | |
| M02 | login.html | Log in with a wrong password | Error message | | |
| M03 | register.html | Register with a username that exists | "username exists" error | | |
| M04 | billing.html (officer) | Record a reading lower than the previous one | Form shows an error | | |
| M05 | billing.html (member) | Open the page | Only the member's own bills and meters | | |
| M06 | billing.html (member) | Pay the full balance of a bill | Status becomes Paid | | |
| M07 | report.html | Submit a report | It appears in my-reports.html | | |
| M08 | admin.html | Open it as a member | Redirected, access denied | | |
| M09 | All pages | Open on a phone-size window | Layout is responsive | | |
| M10 | /api/ endpoints | Open `/api/water-sources/` and `/api/bills/` while logged in | 200 and valid JSON | | |
