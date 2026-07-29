# Task 011 — End-to-end dataset generation into SQLite + H6 gate

Status: TODO
Depends on: 010
Risk: medium
Estimated size: M

## Objective

Wire `generate.py` end to end: population + all topologies + background traffic assembled into
one dataset, label noise and partial mules injected, written to `artifacts/dataset.db` through
the task-001 SQLAlchemy models. Closing this task closes the H6 gate.

## In scope

- `backend/prahari/datagen/generate.py` — replace the accounts-only CSV placeholder with the
  full pipeline:
  1. accounts from `population.generate_accounts`
  2. assign topology instances to accounts by `mule_role` / `subgroup`, run every generator from
     `topologies.py` and `legitimate.py`, concatenate into one transactions frame
  3. **partial mules** — 20 % of mule accounts additionally get `background_traffic`
     (`04-DATA-SPEC.md` §2)
  4. sort by `ts`, assign deterministic zero-padded `TXN_` ids
  5. **label noise** — flip `--label-noise` (default 0.02) of `is_mule`, applied **last**, so
     topology structure is generated from the true roles, not the noisy ones
  6. write to `--out` (a SQLite path) via `init_db()` + a single bulk insert per table
  7. write `artifacts/dataset_meta.json` — `{accounts, transactions, mule_fraction, seed,
     synthetic: true}`, matching the `dataset` block of `04-DATA-SPEC.md` §7
  8. print a one-line summary
- `backend/prahari/db/session.py` — let `init_db()` accept an optional engine so the generator
  can target `--out` instead of `config.DATABASE_URL`; and create the `accounts_serving` view
  (CLAUDE.md rule 3, `03-ARCHITECTURE.md` §6) excluding `is_mule`, `mule_role`, **and**
  `subgroup`.
- `backend/prahari/config.py` — `LABEL_NOISE_FRACTION`, `PARTIAL_MULE_FRACTION` (0.20), and the
  per-topology instance counts. No inline literals in `generate.py`.
- `backend/tests/test_dataset_generation.py` (new) — small-`n` end-to-end: determinism, label
  noise applied at the requested rate and only after topology generation, no orphan foreign keys,
  `accounts_serving` excludes the three label columns.
- `backend/.gitignore` — check first; only add `artifacts/*.db` if it is not already ignored.

## NOT in scope

- Changing any generator in `topologies.py` / `legitimate.py` / `population.py` — if a generator
  is wrong, stop and report it rather than patching it here
- `counterparty_claims` rows and `accounts.handle` — receiver-side data, Phase 3 (see Notes)
- The `feature_cache` table, feature extraction, or anything in `prahari/features/`
- Model training, ROC-AUC, `eval.json` — Phase 5
- `prahari/api/` routes and the `Makefile` (task 006 owns the `data` target)
- Committing the generated `.db` file — only its metadata JSON is committed

## Acceptance criteria

- [ ] The full `04-DATA-SPEC.md` §3 CLI — `python -m prahari.datagen.generate --accounts 10000
      --mule-fraction 0.04 --victim-fraction 0.08 --merchant-fraction 0.06 --days 90
      --label-noise 0.02 --seed 42 --out artifacts/dataset.db` — exits 0 in **under 60 seconds**
      (timed, recorded in the change record)
- [ ] Two runs with `--seed 42` produce identical content: equal SHA-256 over a canonical dump of
      `accounts` and `transactions` (sorted by primary key, amounts as string decimals). Compare
      dumps, not the `.db` files
- [ ] On the generated 10k dataset, neither the fan-in proxy nor the drain-speed proxy from task
      010 separates `account_type='MERCHANT'` from `mule_role='COLLECTOR'` at ≥ 0.85 balanced
      accuracy — the H6 gate, re-run on real data rather than on generator output
- [ ] `sqlite3 artifacts/dataset.db '.schema accounts_serving'` shows the view and it names none
      of `is_mule`, `mule_role`, `subgroup`; and every `transactions.from_account` /
      `to_account` resolves to an existing `accounts.account_id`
- [ ] `pytest backend/tests/` passes (including `test_population.py`, `test_topologies.py`,
      `test_dataset_generation.py`) and `ruff check backend/` is clean

## Notes

- Label noise flips `is_mule` only; `mule_role` keeps the true value. That means `mule_role` is a
  clean leak of ground truth — any downstream training code must use the noisy `is_mule`, never
  `mule_role`. Write that in the `generate.py` docstring; it is a trap Phase 5 will otherwise
  walk into.
- Assumption: the timeline is `[DATAGEN_REFERENCE_DATE - days, DATAGEN_REFERENCE_DATE]`, passed
  down to every generator as an explicit `as_of`. No `datetime.now()` anywhere.
- Assumption: bulk insert via `DataFrame.to_sql(..., if_exists='append')` or a single
  `Session.execute(insert(Model), rows)` — not per-row ORM object construction. ~400 k ORM
  objects will not fit in the 60 s gate.
- If the 60 s gate is missed, the first thing to profile is `background_traffic` (~78 % of
  accounts), not the mule topologies.
- **Known gap, not this phase:** nothing yet generates `counterparty_claims` rows or
  `accounts.handle`. The receiver features in `04-DATA-SPEC.md` §5.4 (`name_match_score`,
  `distinct_senders_for_order`, `amount_delta_ratio`, `psp_mismatch`) have no data source without
  them. Phase 3 planning must give this a task.
- Conventions reminder: Python 3.11 via `backend/.venv`, type hints on every public function,
  ruff line-length 100, no bare `except:`.
