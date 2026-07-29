# Task 008 — Mule topologies 4.1–4.3 (fan-in collector, layering chain, smurfing star)

Status: TODO
Depends on: 007
Risk: medium
Estimated size: M

## Objective

Create `topologies.py` with the shared transaction-frame contract and the three core laundering
topologies from `04-DATA-SPEC.md` §4.1–4.3, each with the structural assertion that
`test_topologies.py` (a CLAUDE.md required test) demands.

## In scope

- `backend/prahari/datagen/topologies.py` (new). Module docstring states the contract every
  generator in this file and in `legitimate.py` obeys:
  - returns a `pandas.DataFrame` with columns
    `from_account, to_account, amount, ts, channel, purpose_code, is_fraud_proceeds`
  - **no `txn_id`** — IDs are assigned deterministically at assembly time (task 011)
  - takes an explicit `as_of: datetime` (or `window_start`/`window_end`) and an
    `rng: numpy.random.Generator`; never calls `datetime.now()`
- `fan_in_collector(...)` — §4.1: 15–60 victims paying one collector inside a 24–72 h window;
  amounts ₹5,000–₹4,00,000 log-normal; each credit drained to a layer account 90 s–30 min later;
  drain in 1–3 outbound transactions totalling 92–99 % of inflow.
- `layering_chain(...)` — §4.2: depth 2–5 hops, collector → layer(s) → cashout; each hop retains
  1–4 %; each hop holds 2–45 min; at least one hop crosses to a different PSP.
- `smurfing_star(...)` — §4.3: one source fanning out to 10–40 mules; amounts clustered in
  ₹49,000–₹49,900 and ₹99,000–₹99,900; all inside a 2 h window.
- Every range, band, and fraction above goes into `backend/prahari/config.py` — do not inline.
- `backend/tests/test_topologies.py` (new) — one structural-property test per generator, plus a
  determinism test.

## NOT in scope

- Topologies 4.4 (round-trip), 4.5 (dormant burst) — task 009
- The three §4.6 legitimate confusables — task 010
- `legitimate.py` background traffic — task 009
- `generate.py` wiring, SQLite persistence, `txn_id` assignment, label noise, partial mules —
  task 011
- Modifying `population.py` (task 007 owns it) or `db/models.py`
- `prahari/features/`, `prahari/scoring/`, `prahari/api/` — do not touch
- Cash-withdrawal transactions out of CASHOUT accounts (see Notes — CASHOUT is terminal)

## Acceptance criteria

- [ ] `fan_in_collector`: distinct senders per collector ∈ [15, 60]; every drain transaction's
      `ts` is 90–1800 s after the credit it drains; `sum(outflow) / sum(inflow)` ∈ [0.92, 0.99];
      at most 3 outbound transactions per collector — all asserted in `test_topologies.py`
- [ ] `layering_chain`: hop count ∈ [2, 5]; each hop's amount is 96–99 % of the previous hop;
      every inter-hop gap ∈ [120, 2700] s; at least one hop where sender and receiver PSPs differ
- [ ] `smurfing_star`: 10–40 distinct receivers; every amount falls inside one of the two shaped
      bands; `max(ts) - min(ts) <= 2 h`
- [ ] All three generators are deterministic for a fixed `numpy.random.default_rng(seed)`, and
      no generator loops over individual transactions — looping over topology *instances*
      (hundreds) is fine, looping over the transactions inside one instance is not
- [ ] `pytest backend/tests/test_topologies.py` passes and `ruff check backend/` is clean

## Notes

- Assumption (records a deviation from `06-BUILD-PLAN.md` §5, which says "returns
  `list[Transaction]`"): generators return a `pandas.DataFrame`, not ORM objects. The H6 gate is
  60 s for ~400 k transactions; constructing that many SQLAlchemy objects violates both the
  timing gate and the "no per-row Python loops" rule. ORM conversion happens once, in bulk, at
  persist time (task 011).
- Assumption: `txn_id` is assigned at assembly, not per generator, so IDs are a deterministic
  function of the final sorted frame. ULIDs are time-random and would break seed reproducibility,
  so the format is a zero-padded `TXN_` prefix (`04-DATA-SPEC.md` names no transaction ID scheme).
- Assumption: CASHOUT accounts are pure terminal nodes — the physical ATM withdrawal is *not*
  emitted as a transaction. `transactions.to_account` is `NOT NULL REFERENCES accounts`, so a
  withdrawal would need a synthetic sink account; routing it to a MERCHANT would pollute the
  merchant fan-in the H6 gate depends on. Cheap to add later if the demo needs it.
- `is_fraud_proceeds` is `True` for every transaction these three generators emit. It is ground
  truth: training/eval only, never in a response model (CLAUDE.md rule 3).
- Assumption: `channel` is picked from `UPI | IMPS | NEFT` by amount band, constants in
  `config.py`.
- Conventions reminder: Python 3.11 via `backend/.venv`, type hints on every public function,
  ruff line-length 100, no bare `except:`, never `datetime.now()` in `datagen/`.
