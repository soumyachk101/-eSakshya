# Change record — Task 002: Datagen package skeleton (account population only)

**Date:** 2026-07-29 · **Commit:** (pending) · **Fix loops used:** 0/3

## What changed

`generate_accounts(n, seed, mule_fraction, victim_fraction, merchant_fraction)` now produces a
deterministic, fully-vectorised (numpy/pandas, no per-row loop) DataFrame of synthetic accounts
matching 04-DATA-SPEC.md §3: 6 type/role categories at their specified fractions, opened_at
distribution rules, kyc_level distribution, PSP codes, and a single shared display_name pool
(no mule-specific naming). A CLI (`python -m prahari.datagen.generate`) wraps it and writes CSV,
accepting `--days`/`--label-noise` as forward-compatible no-ops. `test_population.py` covers
fraction sanity, determinism, and shared-name-pool.

## What was deliberately NOT changed

- No `topologies.py` (the 6 mule topology generators) — H2-H6 milestone.
- No `legitimate.py` (background traffic generator).
- No transaction generation of any kind.
- No label noise / partial-mule injection logic.
- No SQLite/`artifacts/dataset.db` persistence — CSV only, per task's explicit assumption.
- No wiring into `backend/prahari/db/models.py` from task 001.
- `--days`/`--label-noise` CLI flags are accepted and stored but do nothing yet, as specified.

## Why

numpy + pandas added to `backend/pyproject.toml` because the task itself mandates vectorised
generation with no per-row Python loop — the only two dependency additions, both explicitly
sanctioned by the task text. Mule sub-role split (collector/layer/cashout at 0.4/0.4/0.2 of
mule_fraction) is hardcoded in `population.py` rather than `config.py` — security-auditor flagged
this as acceptable for now (function-default-adjacent constants) with a follow-up to migrate once
H2-H6 wires topologies in. `_REFERENCE_DATE` is a fixed constant, not `datetime.now()`, so
`opened_at` math stays reproducible under a fixed seed regardless of what day the generator runs.

## Files touched

- `backend/prahari/datagen/__init__.py` — package marker
- `backend/prahari/datagen/population.py` — `generate_accounts()`, vectorised, seeded
- `backend/prahari/datagen/generate.py` — CLI skeleton (argparse)
- `backend/tests/test_population.py` — determinism + fraction-sanity + shared-name-pool tests
- `backend/pyproject.toml` — added `numpy`, `pandas` to runtime deps
- `backend/.gitignore` — added `.pytest_cache/` (found during this checkpoint)

## Verification

- error-checker: **PASS** — `pytest tests/test_population.py -v` → 3/3 passed; `ruff check`
  clean. 5/5 acceptance criteria verified directly. Two INFO notes: the doc's own fraction table
  sums to 96% not 100% (task file already resolves this via the `1 - mule - victim - merchant`
  formula, correctly followed); fixed-size module-level constant builders (PSP codes, name pool)
  are not per-account loops, don't violate the vectorisation rule.
- security-auditor: **PASS** — 5 files scanned, 2 deps added. No CRITICAL/WARNING. Synthetic
  `ACC_####_#######` IDs and `PSP_01..12` codes confirmed non-PII, no Aadhaar/PAN-shaped fields,
  no real bank names, no `shell=True`/`eval`/subprocess, no unseeded randomness. Two INFO notes:
  no version floor on numpy/pandas; mule sub-role fractions hardcoded in population.py (same
  point error-checker's INFO raised, flagged for later config.py migration).
- dependency-auditor: **PASS** — exactly numpy + pandas added, no typosquats, both BSD-licensed.
  2 WARNINGs: both unbounded on version (consistent with task 001's existing convention, not a
  new regression). pip-audit unavailable, no scan performed.
- drift-check: no drift-check script installed (same gap as task 001). Manual check: `find
  backend -type f` (excluding venv/cache/egg-info/artifacts) shows exactly the 4 Expected files
  plus `.pytest_cache/` (now gitignored). DRIFT: none found (manual substitute).

## Follow-ups

- Migrate mule sub-role split fractions (0.4/0.4/0.2) from `population.py` into `config.py` when
  H2-H6 wires in `topologies.py` — both error-checker and security-auditor independently flagged
  this as the same INFO point.
- Pin a version floor on numpy/pandas (and the still-unbounded task-001 deps) — low priority for
  hackathon timeline, same follow-up as task 001.
- Same specialist-agent routing gap as task 001: no `python-dev`/`backend-dev`/gate agents
  registered as invokable subagent types in this environment; used `general-purpose` throughout,
  mirroring the specialist protocols from the thekedar plugin's agent definitions.
