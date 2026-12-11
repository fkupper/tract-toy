# data relation model

```mermaid
erDiagram
    finishers ||--o{ users : "finisher_id"
    finishers ||--o{ toys : "finisher_id"
    finishers ||--o{ flags : "finisher_id"
    suppliers ||--o{ flags : "supplier_id"
    suppliers ||--o{ factories : "supplier_id"
    factories ||--o{ part_sources : "factory_id"
    parts ||--|{ part_sources : "part_id"
    parts ||--o{ bill_of_materials : "part_id"
    toys ||--o{ bill_of_materials : "toy_id"

    finishers {
        string id PK
        string name
        string hq_country
    }
    users {
        int id PK
        string finisher_id FK
        string name
    }
    toys {
        int id PK
        string finisher_id FK "unique with toy_code"
        string toy_code "toy_id in the CSV"
        string name
        int retail_price_cents
        int units_per_year
    }
    bill_of_materials {
        int toy_id PK, FK
        string part_id PK, FK
        int quantity
    }
    parts {
        string id PK
        string name
    }
    part_sources {
        string part_id PK, FK
        string factory_id PK, FK
        int unit_cost_cents
    }
    factories {
        string id PK
        string supplier_id FK
        string name
        string address_line
        string city
        string country
    }
    suppliers {
        string id PK
        string name
        string hq_country
    }
    flags {
        int id PK
        string finisher_id FK
        string supplier_id FK
        string status "active or resolved"
        datetime created_at
        datetime resolved_at "empty while active"
    }
```

- A finisher is the tenant and has many toys, users and flags.
- A toy belongs to one finisher. The same toy code under two finishers becomes two toys, each with its own copy of the bill of materials.
- A toy is made of many parts and a part can be used in many toys. `bill_of_materials` links them and records the quantity.
- A part has one or more sources. A `part_source` is the factory that makes the part and its cost; the supplier comes from the factory.
- A supplier has many factories.
- A flag is one finisher's finding about a supplier, with at most one active flag per finisher and supplier. `status` and `resolved_at` are not used yet: every flag stays active, because resolving is left out for time.
- Prices and costs are stored as integer cents.
- Only IDs and `toy_code` are required in the imported tables. Any other value can be empty, because the import keeps rows with missing or invalid values.
- Exposure is not a table. It is calculated from the toy's parts, their sources and the finisher's active flags.
