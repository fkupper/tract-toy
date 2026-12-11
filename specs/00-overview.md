# Problem and user

A finisher must be able to find and act on child labor from its suppliers.
A Finisher builds toys from parts made by Suppliers in their Factories.
When a Supplier is found using child labour the Finisher must halt orders and recall affected toys.
This service lets a Finisher flag a Supplier and see which of its own toys are exposed, traced toy -> part -> source -> supplier -> factory.

# Glossary

- Finisher: the customer (tenant); owns its toys, users and flags
- Toy: one Finisher product, unique by Finisher and toy code
- Part: a component listed on a toy's bill of materials with a quantity
- Part source: one supplier and factory making a part and the cost
- Supplier: a company that makes parts in its factories
- Factory: one Supplier's site in a country
- Flag: one Finisher's finding about a supplier. Can be active or resolved (flag resolving for lack o f time)
- Exposure: at least one source of some part in the toy is from a flagged supplier (decision 4)


# Decision log
1. Duplicate part_id with two suppliers: part + part_source
2. Same toy code under two Finishers: one toy each, shared bill of materials on both
3. Flags owned per Finisher. Rejected: global because one Finisher could affect other Finishers with false/wrong claims and could leak data from
4. One flagged source is enough to expose a toy, even if the part has another source. We don't know which source was used, and a false alarm is safer than a missed toy. Rejected: confirmed vs possible exposure, left out for time because it needs a second status in the rules and the screens

# Open questions
1. Which source does a toy with a dual sourced part really use? Assumption: unknown, so it could be either one (see decision 4)
2. Whose bill of materials is a shared toy code? Assumption: both Finishers
3. Authentication: answered, a user picker without password that returns a signed token (see [02-auth-isolation.md](02-auth-isolation.md))

# Security concerns 
1. The Finisher comes only from the signed token. No route accepts a finisher or user ID from any other source, except the user ID picked when signing in
2. Asking for another Finisher's record/data returns 404, never 403
3. Flags and exposure are never visible across Finishers