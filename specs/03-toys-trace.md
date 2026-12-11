# 03 Toys and trace

How a Finisher sees its toys, what they are made of, and which suppliers and factories are behind each part.
Terms are defined in [00-overview.md](00-overview.md). Flags and exposure are added in 04.

# Endpoints

All of them need a token (R16) and only show the signed-in user's toys (R17, R18).

| Endpoint | Result |
| --- | --- |
| `GET /toys` | The Finisher's toys |
| `GET /toys/{id}` | One toy, with its parts and their sources |
| `GET /suppliers` | All suppliers, with how many of the Finisher's toys use each one |

`{id}` is the toy's database ID, because two Finishers can have the same toy code.

# Requirements

- **R21 Toy list**: Given a signed-in user, when they get the toys, then each one has its code, name, price and yearly units, sorted by code.
- **R22 Toy detail**: Given a toy, when it is opened, then it has everything in R21, plus every part with its quantity and every source of that part: supplier (with how many of the Finisher's toys use it), factory and unit cost.
- **R23 Two sources, none chosen**: Given a part has two sources, when its toy is opened, then both are listed equally, because the data doesn't say which one the toy really uses.
  - Example: in TOY-0092, PRT-0028 comes from SUP-011 (FAC-0051) or SUP-040 (FAC-0185).
- **R24 Supplier list**: Given a signed-in user, when they get the suppliers, then all of them are listed with their name, country and how many of the Finisher's toys use them, highest first. A toy counts once per supplier, and both sources of a part count.
  - Example: for FIN-001, SUP-012 is used in 28 toys and SUP-038 in none. SUP-038 is still listed.
- **R25 Missing data stays visible**: Given a value is empty in the database, when it is returned, then it is `null` and the record is still listed. The ID is always returned too, because names can be missing or repeated.
  - Example: FAC-0032 has no city or address.

# Required tests

- The three endpoints return 401 without a token.
- With two Finishers that share a toy code, each one only gets its own toy and its own supplier numbers.
- A part with two sources shows both, and its toy counts for both suppliers.
- A toy with two parts from the same supplier is counted once.

# Decision log

1. A part with two sources links its toy to both suppliers, so flagging either one exposes the toy. Rejected: picking one, such as the cheapest, because a wrong guess would hide a link to a supplier. The trade-off is false alarms, which the Finisher can check because both sources are shown.

# Left out for time

| Left out | Why it would help | Why it can wait |
| --- | --- | --- |
| Supplier page: its factories, and the toys that use it | Shows which toys are at risk before flagging | The supplier list already shows how many |
| Number of parts and suppliers in the toy list | Compares toys at a glance | The toy detail shows them all |
| Confirmed vs possible exposure | Tells toys that certainly use a flagged supplier from those that might | Every possibly exposed toy is already shown, with the part's other source |
| Pages, search and filters | Needed for larger customers | A Finisher has at most 42 toys, and there are 50 suppliers |
