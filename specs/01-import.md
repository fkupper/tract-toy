# 01 Import

Loads the six CSV files in `assignment_data/toy_data` into the data model described in [docs/data-model.md](../docs/data-model.md).
Terms are defined in [00-overview.md](00-overview.md). Rule numbers continue across the spec files, so each one is unique.

# File to table

| File | Table | Rows in file | Rows after import | Why they differ |
| --- | --- | --- | --- | --- |
| `finishers.csv` | finishers | 8 | 8 | |
| `suppliers.csv` | suppliers | 50 | 50 | |
| `factories.csv` | factories | 232 | 232 | |
| `parts.csv` | parts | 422 | 400 | 22 parts are listed twice (R3) |
| `parts.csv` | part_sources | 422 | 422 | |
| `toys.csv` | toys | 305 | 305 | |
| `bill_of_materials.csv` | bill_of_materials | 10,463 | 10,648 | 5 toy codes have two finishers (R5) |

Not imported from CSV: users (seeded, see 02) and flags (start empty, see 04).

# Requirements

## Running the import

- **R1 Keep what can be traced**: Given a row has a problem, when the import runs, then every other row is still imported, and the problem is listed in an import report (`import_output/report.csv`) with the file, line number, reason, and what was done (kept, fixed or discarded). A row is discarded only when it cannot be linked or identified (R6, R7, R8).
  - The import stops, leaving existing data unchanged, only when a file or an expected column is missing.
- **R2 Repeatable**: Given the import already ran, when it runs again, then all existing data is replaced, including flags, and the row counts match the table above.

## Parts and sources

- **R3 One part, many sources**: Given a `part_id` appears on two rows with different factories, when imported, then there is one part with two part sources, each keeping its own unit cost.
  - Example: PRT-0235 is made in FAC-0104 (SUP-022) at 4.40 and in FAC-0008 (SUP-002) at 4.18.
- **R4 Supplier comes from the factory**: Given a row in `parts.csv`, when its `supplier_id` is not the supplier that owns its `factory_id`, then the factory's supplier is used and the mismatch is reported as fixed. This includes a `supplier_id` that is empty or does not exist. The supplier is not stored on the part source.

## Toys and bill of materials

- **R5 One toy per finisher**: Given a `toy_id` appears under two finishers, when imported, then each finisher gets its own toy with its own price, yearly units and a full copy of the bill of materials.
  - Example: TOY-0092 becomes one toy for FIN-001 and one for FIN-004, each with 47 parts.

## Invalid rows

- **R6 Broken references**: Given a row points to an ID that was not imported, when imported, then the row is discarded and reported.
- **R7 Conflicting duplicates**: In these cases the first row is kept, and the later one is discarded and reported:
  - a finisher, supplier or factory ID appears twice
  - a `part_id` appears twice with the same factory
  - a `toy_id` appears twice under the same finisher
  - a part appears twice for the same toy in `bill_of_materials.csv`

  If a `part_id` appears with two different names, the first name is kept and the difference is reported. Both sources are still imported.
- **R8 Invalid values**:
  - Given a row has an empty ID, or missing or extra columns, when imported, then it is discarded and reported.
  - Given a price, cost, quantity or yearly units is not a valid number above zero, when imported, then the row is kept, the value is stored as empty, and it is reported. A bad number must not hide a link between a toy and a supplier.
  - Given any other value is empty, when imported, then the row is kept and the empty value is reported, except for addresses (R9).
- **R13 Discarded rows file**: Given rows from a CSV file were discarded, when the import ends, then a CSV file with those rows is generated for that source file, named `<source>_discarded.csv` (for example `parts_discarded.csv`).
  - Its columns are `line_number` and `reason`, followed by the original columns with their values unchanged. If a row had extra values, they stay at the end of the row.
  - The reason is specific, for example: `R6: factory_id FAC-9999 does not exist in factories.csv`.
  - A row discarded because of another one is included too: if a toy is discarded, its `bill_of_materials.csv` rows are also listed, unless another finisher has the same toy.
  - A source file with no discarded rows gets no file. Files from the previous import are removed, so the folder always shows the latest one.
  - The files are saved in `import_output/discarded/`. The source files are never changed.

## Values

- **R9 Missing address**: Given a factory has no address or city, when imported, then they are stored as empty (null), not guessed from the factory name.
  - Example: FAC-0032 is named "Shenzhen Plant" but its city stays empty.
- **R10 Nothing is merged by name**: Given two records share a name, when imported, then both are kept, because only the ID identifies a record.
  - Example: FAC-0012 and FAC-0014 are both "Everstar Group — Penang Plant", at different addresses.
- **R11 Unused records are kept**: Given a supplier or factory makes no parts, when imported, then it is still saved.
  - Example: SUP-038 has no factories, and 46 factories make no parts.
- **R12 Exact money**: Prices and costs are stored as whole cents (integers), never as floating point. A value with more than two decimals is invalid (R8), so nothing is rounded.

# Decision log

1. Import what we can and report the rest. Rejected: failing the whole import on one bad row, because customer data is expected to be messy. The risk is that a discarded row hides an exposed toy, so no row is discarded silently. The current files trigger none of R4, R6, R7 or R8, so their report is empty and no discarded rows file is generated.
2. Importing again replaces everything, flags included. Rejected: updating existing records, because the CSVs are a one-time seed.
3. Money is stored as integer cents. Rejected: exact decimals, which SQLite stores as floating point (see [tech.md](tech.md)).
4. Numbers must be plain digits: prices and costs with up to two decimals, quantities and yearly units without any. Rejected: accepting anything Python can read as a number, because that includes `NaN` and `1_000`.
5. Spaces around values are ignored and blank lines are skipped, without reporting them.
6. A wrong, empty or unknown `supplier_id` in `parts.csv` is fixed (R4). Rejected: discarding the row (R6, R8), because the value is not stored and losing the row would hide which supplier makes the part.

# Out of scope

- Uploading files through the app
- Updating or syncing data after the first import
