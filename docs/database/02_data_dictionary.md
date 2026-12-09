# Data Dictionary

**Date:** 7 December 2026 · tables created by `python manage.py migrate`

| Table | Field | Type | Description |
|---|---|---|---|
| accounts_profile | user | OneToOne(User) | Account owner |
| | role | administrator / water_officer / community_member | System role (superusers are always administrators) |
| | phone_number, region | text | Contact and home region |
| locations_region / district / town | name | varchar | Place names; district links to region, town links to district |
| water_sources_watersource | name, source_type | varchar; well / borehole / spring | Name and type |
| | region, district, town | FK (PROTECT) | Where the source is |
| | latitude, longitude | decimal(9,6) | Map position |
| | availability_status | available / low / empty / under_maintenance | Current condition |
| | description, date_added | text, datetime | Notes and creation time |
| reports_report | title, description | varchar, text | The community report |
| | report_type | water_shortage / broken_water_point / other | Kind of problem |
| | location | FK(Town) | Where it happened |
| | water_source | FK(WaterSource), null | Related source |
| | submitted_by | FK(User) | Reporter |
| | status | pending / under_review / resolved / rejected | Review state, changed by staff |
| billing_meter | customer | FK(User), CASCADE | Meter owner |
| | water_source | FK(WaterSource), null, SET NULL | Supplying source |
| | meter_number | varchar(30), unique | Meter number |
| | installed_date | date | Installation date |
| | status | active / faulty / disconnected | Meter condition |
| billing_waterusage | meter | FK(Meter) | Meter read |
| | reading_date | date | Date of reading (unique per meter) |
| | previous_reading, current_reading | decimal(10,2) >= 0 | Readings in m3 |
| | recorded_by | FK(User), null | Staff member who entered it |
| | consumption (property) | calculated | current - previous |
| billing_bill | customer | FK(User) | Must own the meter |
| | usage | OneToOne(WaterUsage) | Reading the bill was made from |
| | amount | decimal(10,2) | consumption x `WATER_PRICE_PER_UNIT` |
| | issued_date, due_date | date | Issue date; due date = issue + `BILL_DUE_DAYS` |
| | status | unpaid / partial / paid / overdue | Updated after each payment |
| | total_paid, balance (properties) | calculated | Sum of payments; amount - total_paid |
| billing_payment | bill | FK(Bill) | Bill being paid |
| | amount | decimal > 0 | Cannot exceed the balance |
| | method | cash / evc / edahab / bank | Payment method |
| | reference | varchar(60) | Required for non-cash methods |
| | received_by | FK(User), null | Who recorded the payment |
| | paid_at | datetime | Time of payment |

## Settings
| Setting | Default | Meaning |
|---|---|---|
| `WATER_PRICE_PER_UNIT` (env `BIYORAAD_PRICE_PER_UNIT`) | 1.50 | Price of one cubic metre. The team must confirm the real price. |
| `BILL_DUE_DAYS` (env `BIYORAAD_BILL_DUE_DAYS`) | 30 | Days until a new bill is due |
