# Task 007 — Datagen constants into config.py + population subgroups

Status: TODO
Depends on: 002
Risk: low
Estimated size: S

## Objective

Unblock the rest of the data layer: move every datagen magic number out of `population.py`
into `config.py` (CLAUDE.md rule 7, and the standing PROJECT_STATE known issue about the
0.4/0.4/0.2 mule sub-role split), and add the `subgroup` population column that the §4.6
confusable generators (task 010) and `04-DATA-SPEC.md` §7's `false_positive_subgroups` metric
both require.

## In scope

- `backend/prahari/config.py` — add a datagen constants block. At minimum:
  - `DATAGEN_REFERENCE_DATE` — the fixed timeline anchor currently hardcoded as
    `_REFERENCE_DATE = datetime(2026, 1, 1, tzinfo=UTC)` in `population.py`
  - `MULE_ROLE_SPLIT` — collector / layer / cashout fractions of `mule_fraction`, currently the
    hardcoded 0.4 / 0.4 / 0.2 (PROJECT_STATE known issue, flagged by both task-002 gates)
  - `MULE_OLD_ACCOUNT_FRACTION` (0.30), the account-age window (1–8 years), the mule recent
    window (120 days), the baseline and mule KYC distributions, the PSP dominance weights —
    every distribution literal currently inline in `population.py`
  - `SUBGROUP_FRACTIONS` — the §4.6 confusable carve-outs: `salary_disbursal` (carved out of
    `merchant_fraction`) and `p2p_trader` (carved out of INDIVIDUAL normal)
- `backend/prahari/datagen/population.py` — read those constants instead of the literals, and
  add a `subgroup` column whose value set is exactly:
  `normal`, `victim`, `merchant_high_volume`, `salary_disbursal`, `p2p_trader`,
  `mule_collector`, `mule_layer`, `mule_cashout`.
  `salary_disbursal` accounts get `account_type = "BUSINESS"`. Still fully vectorised, still
  byte-identical for a given `n`/`seed`.
- `backend/prahari/db/models.py` — add `subgroup: Mapped[str | None]` to `Account`. It is a
  training/evaluation-only column in exactly the same class as `mule_role` — note that in the
  docstring.
- `backend/tests/test_population.py` — extend: the subgroup value set is exactly the 8 above,
  the carve-out fractions are within tolerance, `subgroup` is consistent with `mule_role` and
  `account_type` on every row, and the existing determinism test still passes.

## NOT in scope

- `topologies.py` and `legitimate.py` — tasks 008, 009, 010
- Any transaction generation whatsoever
- Label noise / partial-mule injection — task 011
- The `accounts_serving` view — task 011 (it is created alongside the DB, not with the model)
- Populating `accounts.handle` — stays NULL, see Notes
- Changing the six §3 population fractions, the CLI flags, or the CSV output path
- `prahari/features/`, `prahari/scoring/`, `prahari/api/` — do not touch

## Acceptance criteria

- [ ] `population.py` contains no probability, fraction, date, or window literal — every one
      resolves from `prahari.config`; the only numbers left are structural (array shapes,
      zero-pad widths, `1.0`/`0.0` identity guards)
- [ ] `generate_accounts(2000, seed=42)` returns a `subgroup` column whose distinct values are
      exactly the 8 listed above, and for every row `subgroup` agrees with `mule_role` and
      `account_type` (asserted in `test_population.py`)
- [ ] Two calls to `generate_accounts(2000, seed=42)` still return identical DataFrames
- [ ] `pytest backend/tests/test_population.py` passes and `ruff check backend/` is clean

## Expected files

- backend/prahari/config.py
- backend/prahari/datagen/population.py
- backend/prahari/db/models.py
- backend/tests/test_population.py

## Notes

- Assumption: `subgroup` is a new nullable column on `accounts`, not a sidecar file.
  `04-DATA-SPEC.md` §7 requires `false_positive_subgroups` keyed on
  `legit_high_volume_merchant` / `legit_p2p_trader` / `salary_disbursal`, so the subgroup has to
  survive into the database for Phase 5 to compute it. One nullable column beats a second
  artifact that can drift out of sync. Treat it exactly like `mule_role`: training/eval only,
  never served.
- Assumption: `salary_disbursal` accounts use `account_type = "BUSINESS"` — `02-TRD.md` §3
  documents that value and nothing currently emits it.
- `accounts.handle` deliberately stays NULL. It is nullable, nothing in this phase reads it, and
  the receiver features that need it are Phase 3. Flagged as a follow-up, not silently dropped.
- Adding `subgroup` changes the schema and there is no migration tooling (no Alembic, per task
  001). Any pre-existing `artifacts/dataset.db` must be deleted and regenerated.
- Conventions reminder: Python 3.11 via `backend/.venv`, type hints on every public function,
  ruff line-length 100, no bare `except:`, and never `datetime.now()` anywhere in `datagen/`.
