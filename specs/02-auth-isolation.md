# 02 Auth and isolation

How the API keeps each Finisher's data private, and the simple sign-in it relies on.
Terms are defined in [00-overview.md](00-overview.md).

# Who sees what

| Data | Visible to |
| --- | --- |
| Toys, their bill of materials, flags, exposure, summary numbers | Only the Finisher that owns them |
| Suppliers, factories, parts and part sources | Every signed-in user |
| User picker (user and Finisher names) | Anyone, because there is no password |

# Endpoints

| Endpoint | Token | Result |
| --- | --- | --- |
| `GET /users` | No | Users to pick from, with their Finisher's name |
| `POST /sessions` with `user_id` | No | A signed token, with the user's and Finisher's names (201). 404 if the user does not exist |

# Requirements

## Signing in

- **R14 Seeded users**: The assignment asks for one or more users per Finisher, seeded from `finishers.csv`. Given the import runs, when it ends, then every imported Finisher has at least one user, and each user belongs to exactly one Finisher.
  - The seeder creates one user per Finisher, so the current file gives 8 users.
  - The user is named `<Finisher name> user`, or by Finisher ID if the name is empty.
- **R15 User picker**: Given nobody is signed in, when the app opens, then it lists every user with their Finisher. Picking one signs them in, without a password.
- **R16 Token required**: Given a request has no token, or one that is altered or invalid, when it reaches any route other than `GET /users`, `POST /sessions`, `GET /health` or the API docs, then the API returns 401.

## Isolation

- **R17 Lists and numbers**: Given a user of FIN-001, when they get any list, count or total, then it includes only FIN-001's data.
  - Example: FIN-001 gets 36 toys out of 305.
- **R18 One record**: Given a toy or flag belongs to FIN-004, when a user of FIN-001 reads or changes it, then the API returns 404, the same as for an ID that does not exist, and nothing changes.
  - Example: TOY-0092 exists for both. FIN-001 gets its own toy, never FIN-004's price or units.
- **R19 Flags stay private**: Given FIN-001 flags SUP-001, when a user of FIN-004 looks at that supplier or their own toys, then nothing is different. Every user of FIN-001 sees the flag.
- **R20 Nothing left after switching**: Given a user signs out, when another user signs in, then the app shows nothing from the previous Finisher.

# How it is enforced

1. One dependency checks the token, finds the user, and gives the route that user's Finisher. Routes never take the Finisher from anywhere else.
2. Queries for private data always filter by that Finisher. A record is searched by ID **and** Finisher, so another Finisher's record is simply not found (404).
3. The React app keeps the token in `localStorage` and deletes it on sign-out. The API never relies on the app for isolation.

# Required tests

- With two Finishers that share a toy code, every route that returns private data is tested from both sides. Specs 03 and 04 add their routes to it.
- A protected route returns 401 without a token and with an altered one.

# Decision log

1. Signed token holding the user ID. Rejected: sessions stored in the database, because they need a table and a sign-out endpoint. The trade-off is that a token can't be cancelled early.
2. The signing key comes from the `SECRET_KEY` environment variable, with a default so it runs locally without setup. The default is public in the repository, so it is for local use only.
3. Suppliers, factories and parts are shared. Rejected: showing only those a Finisher uses, because in this data all Finishers use the same 49 of 50 suppliers. With real customers, sharing would reveal who supplies the others.
4. 404 instead of 403. A 403 would confirm that the record exists.
5. What happens to signed-in users when the import runs again is ignored. It is a one-time seed.

# Out of scope

- Passwords, sign up, roles and identity providers (per the assignment). Anyone who can reach the app can sign in as anyone, so this is not safe to deploy as it is.
- Token expiry, and several users signed in at once in the same browser
