# Change record — Task 004: Training script skeleton

**Date:** 2026-07-29 · **Commit:** (pending) · **Fix loops used:** 0/3

## What changed

`python -m prahari.scoring.train --input <csv>` now loads a CSV via `pandas.read_csv`, prints
its shape, and exits 0. A missing or unreadable file prints one clean stderr line and exits 1 —
no raw traceback. `--out` is accepted and stored as an unused placeholder.

## What was deliberately NOT changed

- No `rules.py`, `model.py`, `reasons.py`, `combine.py` — Tier-0 rules, LightGBM, SHAP, score
  blending are H12-H22 milestones.
- No actual training, hyperparameters, or additional `config.py` model settings.
- No reading from `features/registry.py` (empty at this stage anyway).
- No `lightgbm`/`shap` import anywhere.
- No CSV schema validation — real feature/label columns don't exist until H2-H6/H6-H12 land;
  this script only proves the load-and-exit-cleanly contract.

## Why

Exception handling catches `(FileNotFoundError, pd.errors.ParserError)` specifically rather than
a bare `except:`, per CLAUDE.md's non-negotiable rule. error-checker noted this doesn't cover
every possible pandas read failure (e.g. `PermissionError`, `UnicodeDecodeError`) — acceptable
for a skeleton milestone whose only contract is "missing or unreadable file fails cleanly,"
flagged as a follow-up rather than expanded now.

## Files touched

- `backend/prahari/scoring/__init__.py` — empty package marker
- `backend/prahari/scoring/train.py` — CLI: load CSV, print shape, clean error handling

## Verification

- error-checker: **PASS** — manual CLI checks 2/2 (valid CSV exit 0 + shape; missing CSV exit 1
  + clean stderr, no traceback); `ruff check` clean. 3/3 acceptance criteria + both expected
  files verified. One INFO: except clause doesn't cover every possible pandas read failure mode,
  acceptable at this scope.
- security-auditor: **PASS** — 2 files scanned, no new dependencies (pandas already present from
  task 002). No eval/exec/shell=True, no unsafe CSV parsing options, no secrets.
- drift-check: no drift-check script installed (same gap as tasks 001-003). Manual check:
  `find backend/prahari/scoring -type f` (excluding `__pycache__`) shows exactly the 2 Expected
  files. DRIFT: none found (manual substitute).

## Follow-ups

- Broaden the except clause to cover `PermissionError`/`UnicodeDecodeError`/`EmptyDataError`
  when this file is revisited at H16-H22 (real training logic lands then anyway).
- Same specialist-agent routing note as prior tasks: `caveman:cavecrew-builder` used for the doer
  (good fit, 2-file surgical edit) but has no Bash tool, so the orchestrator ran all acceptance
  checks directly before handing off to review gates.
