# 04 Flags and exposure

How a Finisher flags a supplier for child labor, and sees which of its toys are affected.
Terms are defined in [00-overview.md](00-overview.md).

# Endpoints

One new endpoint. The others are from [03](03-toys-trace.md), with more data. All of them need a token (R16).

| Endpoint | What is added |
| --- | --- |
| `POST /suppliers/{id}/flag` | New: flags the supplier for the signed-in user's Finisher |
| `GET /suppliers` | Whether each supplier is flagged |
| `GET /toys` | Whether each toy is affected |
| `GET /toys/{id}` | Whether the toy is affected, and which sources belong to a flagged supplier |

# Requirements

- **R26 Flag a supplier**: Given a supplier, when a user flags it, then it is flagged for their Finisher only (R19). Flagging it again changes nothing. A supplier that does not exist returns 404.
- **R27 Affected toys**: Given part P has sources from S1 and S2, when only S1 is flagged, then every toy of that Finisher that uses P is affected. All its other toys without a source from S1 are not.
  - Example: when FIN-001 flags SUP-046, 5 of its 36 toys are affected.
- **R28 Trace**: Given an affected toy, when it is opened, then every part and factory that links it to a flagged supplier is marked.
  - Example: when FIN-001 flags SUP-040, TOY-0092 is affected: TOY-0092 -> PRT-0028 -> FAC-0185 -> SUP-040. The other source of PRT-0028 (SUP-011) is shown, but not marked.

# How it works

A flag is stored once per Finisher and supplier. Whether a toy is affected is not stored: it is calculated on each request, so it can't be out of date.

# Required tests

- R26, R27 and R28, with a part that has two sources.
- When one Finisher flags a supplier, nothing changes for another Finisher that has the same toy code.
- `POST /suppliers/{id}/flag` returns 401 without a token.

# Left out for time

| Left out | Why it would help | Why it can wait |
| --- | --- | --- |
| Removing or resolving a flag | Corrects a mistake, or closes a case after a recall | The assignment only asks to flag |
| Summary numbers | Shows the size of the problem at a glance | The toy list already shows which toys are affected |
