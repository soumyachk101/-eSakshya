# Task 009 — Topologies 4.4–4.5 + legitimate background traffic

Status: TODO
Depends on: 008
Risk: medium
Estimated size: M

## Objective

Add the two remaining mule topologies and the ordinary background traffic they hide in. These
belong in one task because §4.5 dormant burst is *defined relative to* an account's historical
median daily volume — it cannot be generated or tested without background traffic existing first.

## In scope

- `backend/prahari/datagen/topologies.py` (extend, same frame contract as task 008):
  - `round_trip_cycle(...)` — §4.4: directed cycle of length 3–6 returning to the origin
    account, near-identical amounts at each hop, whole cycle completing within 6 h.
  - `dormant_burst(...)` — §4.5: takes the account's own background-traffic frame as input;
    4–14 months of near-zero activity, then 20–200× its historical median daily volume inside a
    48 h window, then dormant again.
- `backend/prahari/datagen/legitimate.py` (new) — `background_traffic(...)`: the
  `04-DATA-SPEC.md` §3 baseline for INDIVIDUAL normal, victim, and (later) partial-mule
  accounts. 5–40 transactions/month per account, one recurring monthly salary credit on a stable
  day-of-month, bills/P2P debits out, stable pattern. Same frame contract, same explicit
  `as_of`, same `rng`.
- Every range and fraction above goes into `backend/prahari/config.py` — do not inline.
- `backend/tests/test_topologies.py` (extend) — one structural-property test per new generator.

## NOT in scope

- The three §4.6 legitimate confusables (high-volume merchant, salary disbursal, P2P trader) —
  task 010
- The victim's *fraud* transaction into a collector — task 008's `fan_in_collector` already
  emits it; `background_traffic` only produces the victim's pre-fraud normal behaviour
- `generate.py` wiring, SQLite persistence, `txn_id` assignment, label noise, partial-mule
  injection — task 011
- Re-touching topologies 4.1–4.3 (task 008 owns them) or `population.py` (task 007 owns it)
- `prahari/features/`, `prahari/scoring/`, `prahari/api/` — do not touch

## Acceptance criteria

- [ ] `round_trip_cycle`: the emitted edge list forms a single directed cycle of length 3–6 that
      returns to the origin account; every hop amount is within a configured tolerance of the
      first hop; `max(ts) - min(ts) <= 6 h`
- [ ] `dormant_burst`: given a background frame for the account, the 48 h burst volume is 20–200×
      the median daily volume computed *from that frame*, and the gap between the last pre-burst
      transaction and the burst start is 120–420 days — the test computes the ratio from the two
      frames rather than trusting a returned value
- [ ] `background_traffic`: per-account transactions-per-month ∈ [5, 40]; each account has a
      recurring monthly credit on a stable day-of-month; no transaction has `ts > as_of`
- [ ] All new generators deterministic under a fixed `numpy.random.default_rng(seed)`; no loop
      over individual transactions (looping over accounts/instances is fine)
- [ ] `pytest backend/tests/test_topologies.py` passes and `ruff check backend/` is clean

## Notes

- `background_traffic` must be callable on an arbitrary subset of accounts — task 011 reuses it
  for partial-mule injection (20 % of mules also carry real personal traffic,
  `04-DATA-SPEC.md` §2). Keep the signature account-set-driven, not role-driven.
- `is_fraud_proceeds` is `False` for everything `background_traffic` emits and `True` for
  `round_trip_cycle` / `dormant_burst`. Ground truth: training/eval only (CLAUDE.md rule 3).
- Assumption: "near-zero activity" in §4.5 means literally zero transactions in the dormancy
  window rather than a low nonzero rate — simpler to generate and to assert, and the feature that
  consumes it (`dormancy_days`) reads the gap, not the rate.
- Background traffic is the single biggest contributor to the 60 s H6 gate (it covers ~78 % of
  accounts × 90 days). Generate it as one vectorised construction across all accounts at once,
  not account-by-account.
- Conventions reminder: Python 3.11 via `backend/.venv`, type hints on every public function,
  ruff line-length 100, no bare `except:`, never `datetime.now()` in `datagen/`.
