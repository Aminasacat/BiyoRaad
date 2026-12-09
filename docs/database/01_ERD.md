# BiyoRaad - ERD (Entity Relationship Diagram)

**Date:** 7 December 2026 · **Version 2** (one shared database for the whole system)

Database design by Xamda Abdi Ali. Version 2 merges Xamda's billing design with the backend tables of Safa, so there is one set of tables instead of two. View the diagram on GitHub, in VS Code (Mermaid extension) or at https://mermaid.live

```mermaid
erDiagram
    USER ||--|| PROFILE : has
    REGION ||--o{ DISTRICT : contains
    DISTRICT ||--o{ TOWN : contains
    REGION ||--o{ WATERSOURCE : "located in"
    DISTRICT ||--o{ WATERSOURCE : "located in"
    TOWN ||--o{ WATERSOURCE : "located in"
    TOWN ||--o{ REPORT : "happens in"
    USER ||--o{ REPORT : submits
    WATERSOURCE |o--o{ REPORT : "may relate to"
    USER ||--o{ METER : owns
    WATERSOURCE |o--o{ METER : supplies
    METER ||--o{ WATERUSAGE : records
    WATERUSAGE ||--o| BILL : generates
    USER ||--o{ BILL : receives
    BILL ||--o{ PAYMENT : "paid by"

    PROFILE { int id PK
        int user_id FK
        string role "administrator / water_officer / community_member"
        string phone_number
        string region }
    REGION { int id PK
        string name UK }
    DISTRICT { int id PK
        int region_id FK
        string name }
    TOWN { int id PK
        int district_id FK
        string name }
    WATERSOURCE { int id PK
        string name
        string source_type "well / borehole / spring"
        int region_id FK
        int district_id FK
        int town_id FK
        decimal latitude
        decimal longitude
        string availability_status
        datetime date_added }
    REPORT { int id PK
        string title
        string report_type
        int location_id FK
        int water_source_id FK
        int submitted_by_id FK
        string status
        datetime date_submitted }
    METER { int id PK
        int customer_id FK
        int water_source_id FK
        string meter_number UK
        date installed_date
        string status }
    WATERUSAGE { int id PK
        int meter_id FK
        date reading_date
        decimal previous_reading
        decimal current_reading
        int recorded_by_id FK }
    BILL { int id PK
        int customer_id FK
        int usage_id FK
        decimal amount
        date due_date
        string status }
    PAYMENT { int id PK
        int bill_id FK
        decimal amount
        string method
        string reference
        int received_by_id FK
        datetime paid_at }
```

## Relationships

| Relationship | Type | Meaning |
|---|---|---|
| User - Profile | 1 : 1 | Each user has one profile with a role |
| Region - District - Town | 1 : N | Location hierarchy used by sources and reports |
| Town / District / Region - WaterSource | 1 : N | A source belongs to exactly one place |
| User - Report | 1 : N | A community member can submit many reports |
| WaterSource - Report | 1 : N (optional) | A report may name the source it is about |
| User - Meter | 1 : N | A customer can have several meters |
| WaterSource - Meter | 1 : N (optional) | A source can supply several meters |
| Meter - WaterUsage | 1 : N | One reading per meter per date |
| WaterUsage - Bill | 1 : 1 | Each reading produces one bill |
| Bill - Payment | 1 : N | A bill can be paid in parts |

## What changed from version 1

| Version 1 (Xamda) | Version 2 (shared) | Reason |
|---|---|---|
| `water.Profile` (admin/customer/technician) | `accounts.Profile` (administrator/community_member/water_officer) | Backend already uses these roles for login and permissions |
| `water.WaterSource` (district as text) | `water_sources.WaterSource` (region/district/town, coordinates) | The map and source pages need coordinates and linked locations |
| `water.Complaint` | `reports.Report` | Same purpose: community problem reports, so only one table |
| `Meter.source` | `Meter.water_source` | Points to the shared source table |
| - | `Payment.received_by` | Records who took the payment |

## Normalization
The design is in **3NF**: consumption is calculated (`current - previous`), and a bill balance is calculated (`amount - payments`), so neither is stored twice.

## Constraints
- `meter_number` and `Region.name` are **unique**; one reading per meter per date.
- `current_reading` cannot be lower than `previous_reading`; readings cannot be negative.
- A bill must belong to the owner of the meter it was made from.
- A payment must be greater than 0, cannot be more than the remaining balance, and non-cash payments need a reference number.
- Deleting a customer deletes their meters and bills (CASCADE). Deleting a water source keeps its meters (SET NULL) and reports. A town, district or region that still has sources cannot be deleted (PROTECT).
