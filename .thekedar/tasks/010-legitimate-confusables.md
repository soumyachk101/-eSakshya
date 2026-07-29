# Task 010 — §4.6 legitimate confusables + the non-separability check

Status: TODO
Depends on: 009
Risk: medium
Estimated size: M

## Objective

Build the three legitimate confusables from `04-DATA-SPEC.md` §4.6 and prove they are not
trivially separable from collector mules on any single feature. This is the phase's real risk:
`04-DATA-SPEC.md` §2 and the CLAUDE.md "ROC-AUC ≥ 0.98" row both say a naive generator collapses
here, and the H6 gate is written specifically to catch it.

## In scope

- `backend/prahari/datagen/topologies.py` (extend, same frame contract as tasks 008/009):
  - `high_volume_merchant(...)` — 50–300 unique senders/day, settlement sweeps to a **fixed**
    destination account, stable day over day. A configurable fraction of merchants settle on a
    short interval (minutes to a couple of hours) instead of once daily — see Notes, this is the
    knob that makes drain-speed overlap.
  - `salary_disbursal(...)` — high monthly fan-out to the **same beneficiary set** each month.
  - `p2p_trader(...)` — moderate fan-in from unrelated senders, consistent counterparty naming,
    and explicitly **no** rapid onward drain to a single node.
- All ranges, fractions, sweep intervals, and the instant-settlement fraction go into
  `backend/prahari/config.py` — do not inline. Name the settlement knob something obvious
  (e.g. `MERCHANT_INSTANT_SETTLEMENT_FRACTION`, `MERCHANT_SWEEP_INTERVAL_S_RANGE`).
- `backend/tests/test_topologies.py` (extend):
  - one structural-property test per confusable generator
  - the **non-separability test**: for each of two proxy features — (a) fan-in = distinct senders
    in the account's busiest 24 h window, (b) drain speed = median seconds from a credit to the
    next outbound debit — sweep every candidate threshold over the sorted unique values, compute
    balanced accuracy `0.5 * (TPR + TNR)` for both threshold directions, take the max, and assert
    it is below 0.85 for `high_volume_merchant` accounts vs `fan_in_collector` collectors.

## NOT in scope

- Re-touching topologies 4.1–4.5 or `legitimate.py` (tasks 008/009 own them) except to *call*
  them from the test
- `population.py` — task 007 already assigns the `merchant_high_volume`, `salary_disbursal`, and
  `p2p_trader` subgroups; consume them, do not re-cut the population
- `generate.py` wiring, SQLite persistence, label noise, partial mules — task 011
- Importing anything from `prahari.features` — that package is Phase 3 and does not exist yet in
  usable form. The two proxy features live locally in the test file, computed with pandas.
- Tuning the model, computing ROC-AUC, or anything in `prahari/scoring/`
- `prahari/api/` — do not touch

## Acceptance criteria

- [ ] `high_volume_merchant`: 50–300 distinct senders per day; every sweep goes to the same
      destination account for a given merchant; sweep timing is regular (low variance in the
      inter-sweep interval) — asserted in `test_topologies.py`
- [ ] `salary_disbursal`: fan-out is monthly and the beneficiary set is ≥90 % identical between
      consecutive months; `p2p_trader`: fan-in from ≥N unrelated senders with no single
      destination receiving more than a configured share of outflow within 30 min of a credit
- [ ] **Non-separability, fan-in**: best single-threshold balanced accuracy separating
      `high_volume_merchant` from `fan_in_collector` collectors on the fan-in proxy is < 0.85
- [ ] **Non-separability, drain speed**: same measurement on the drain-speed proxy is < 0.85
- [ ] `pytest backend/tests/test_topologies.py` passes and `ruff check backend/` is clean

## Notes

- The drain-speed overlap will not happen by accident. A once-daily settlement sweep gives a
  merchant a median time-to-drain of hours, while a collector drains in 90 s–30 min — trivially
  separable. `04-DATA-SPEC.md` §2 says merchants must look like collectors "on fan-in and
  drain-speed alone", so a configurable share of merchants must settle on a short interval
  (instant/near-real-time settlement is a real product). Put the fraction and the interval range
  in `config.py` so tuning the H6 gate is a constant change, not a code change.
- What the model is *supposed* to learn to separate them on is the combination: regularity of
  timing plus a fixed sweep destination plus a stable sender base. Do not weaken those
  distinguishers to force the balanced-accuracy number down — weaken fan-in/drain-speed
  separability only.
- The 0.85 balanced-accuracy bound is a test constant, not a production magic number, so it does
  not belong in `config.py`. Define it once at the top of the test file.
- These three subgroups are what `04-DATA-SPEC.md` §7's `false_positive_subgroups` block reports
  on (`legit_high_volume_merchant`, `legit_p2p_trader`, `salary_disbursal`). The `p2p_trader` is
  the product's own user — if the eventual model flags them, the product is unusable.
- `is_fraud_proceeds` is `False` for every transaction all three generators emit.
- Conventions reminder: Python 3.11 via `backend/.venv`, type hints on every public function,
  ruff line-length 100, no bare `except:`, never `datetime.now()` in `datagen/`.
