# Task 002 — Datagen package skeleton: account population only

Status: DONE
Depends on: none
Risk: low
Estimated size: S

## Objective

Create the `datagen` package skeleton with only the account population generator working,
per `04-DATA-SPEC.md` §3. No topologies, no transactions, no injections yet — those are
H2-H6 scope.

## In scope

- `backend/prahari/datagen/__init__.py`
- `backend/prahari/datagen/population.py` —
  `generate_accounts(n: int, seed: int, mule_fraction: float = 0.04, victim_fraction: float = 0.08, merchant_fraction: float = 0.06) -> pandas.DataFrame`
  implementing only the "Account population" table in `04-DATA-SPEC.md` §3: the 6 type/role
  categories with their fractions, `opened_at` distribution rule (normal accounts uniform
  1-8 years back; mules skewed to last 120 days but 30% of mules old), `kyc_level` distribution
  (`FULL` 85% / `MIN` 12% / `NONE` 3%, mules over-represented in `MIN`/`NONE` but not
  exclusively), `display_name` drawn from one shared name pool regardless of type, `psp` from
  12 synthetic PSP codes. Vectorised with numpy/pandas — no per-row Python loop. Seeded via
  `numpy.random.default_rng(seed)`.
- `backend/prahari/datagen/generate.py` — CLI skeleton (argparse) wired for `--accounts`,
  `--seed`, `--out` only: generates accounts via `population.generate_accounts` and writes them
  to a CSV at `--out`. Accepts the other flags from the §3 CLI spec (`--mule-fraction`,
  `--victim-fraction`, `--merchant-fraction`, `--days`, `--label-noise`) for forward
  compatibility but does nothing with `--days`/`--label-noise` yet beyond storing them —
  no transaction/topology generation is attempted, and the script must not crash if those
  flags are passed.
- `backend/tests/test_population.py` — determinism + fraction-sanity test for
  `generate_accounts`.

## NOT in scope

- `topologies.py` (all 6 mule topology generators — H2-H6 milestone)
- `legitimate.py` (background traffic)
- Any transaction generation
- Label noise / partial-mule injection
- Writing to SQLite / `artifacts/dataset.db` (accounts-as-CSV is a placeholder for this task;
  full dataset persistence is H2-H6 scope)
- Wiring into `backend/prahari/db/models.py` from task 001

## Acceptance criteria

- [ ] `generate_accounts(1000, seed=42)` returns a DataFrame whose 6 account-type/role
      categories fall within a reasonable tolerance of their specified fractions
- [ ] Two calls with the same `n` and `seed` produce identical output (byte-for-byte equal
      DataFrame), asserted in `test_population.py`
- [ ] No per-row Python loop in `population.py` (numpy/pandas vectorised operations only)
- [ ] `python -m prahari.datagen.generate --accounts 100 --seed 42 --out /tmp/accounts.csv`
      exits 0 and writes a 100-row CSV
- [ ] `display_name` values are drawn from a single shared pool regardless of account type —
      no mule-specific naming convention (`04-DATA-SPEC.md` §3 requirement)

## Expected files

- backend/prahari/datagen/__init__.py
- backend/prahari/datagen/population.py
- backend/prahari/datagen/generate.py
- backend/tests/test_population.py

## Notes

- Assumption: output is a `pandas.DataFrame` in-memory / CSV on disk for now, not a DB write —
  full dataset generation (transactions + DB persistence) belongs to the H2-H6 data-layer
  milestone, out of scope here per the orchestrator's instruction.
- Assumption: the 12 synthetic PSP codes are arbitrary placeholder strings (e.g. `PSP_01`..
  `PSP_12`) since `04-DATA-SPEC.md` doesn't enumerate literal codes.
