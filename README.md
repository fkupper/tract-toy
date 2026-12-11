# journal
 
## 1. Assignment understanding and provided data shape analysis

- At this step I am reading the assignment and analyzing the shape of the data in the csv files to help me prepare my own mental model of the domain.
- The assignment is clear enough to start with, but before I start modeling the overview, I want to look at the CSV files. 
- Becasue the data is quite extensive, I will use AI to help me find inconsistencies and to be aware of from the beggining. I am aiming potential traps like duplicate records or rows with more columns than the cvs defines.
- in fact I will draft in initial data relation model before handling it to the AI agent to look for inconsistencies, having this context will help the agent infer better resoning and get better results with inconsistent data. 
- claude reported some details that can change my initial moedel, I am taking note for reference and will continue: 
  - parts can have two suppliers
  - toys can belong to two finishers, 
  - Missing address and city,
  - repeated factory names
  - unused records
  - copy paste from claude: "The CSVs are structurally clean: there are no rows with extra columns and no exact duplicate rows. **The real trap is that `toy_id` and `part_id` aren't unique**, which breaks two relations in your draft model."

# data relation model

A first draft, with one table per CSV file and the relations I can read from the ID columns.

```mermaid
erDiagram
    finishers ||--o{ toys : "finisher_id"
    toys ||--o{ bill_of_materials : "toy_id"
    parts ||--o{ bill_of_materials : "part_id"
    suppliers ||--o{ parts : "supplier_id"
    factories ||--o{ parts : "factory_id"
    suppliers ||--o{ factories : "supplier_id"
```

- A finisher has many toys.
- A toy is made of many parts and a part can be used in many toys. `bill_of_materials` links them and recordds the quantity.
- A part comes from a supplier and is made in one of its factories.
- A supplier has many factories.
