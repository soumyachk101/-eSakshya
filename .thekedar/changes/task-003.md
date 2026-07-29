# Change record — Task 003: Features registry skeleton

**Date:** 2026-07-29 · **Commit:** (pending) · **Fix loops used:** 0/3

## What changed

`prahari/features/registry.py` now defines the `Feature` dataclass (8 fields per 02-TRD.md
§4.1) and an empty `FEATURES` catalogue. `RECEIVER_FEATURES` is a live list-comprehension filter
over `FEATURES` (`[f for f in FEATURES if f.receiver_observable]`), not an independently
maintained list — this is the mechanism that keeps it a strict subset by construction, per
CLAUDE.md rule 4.

## What was deliberately NOT changed

- No `graph.py`, `temporal.py`, `receiver.py` — actual feature implementations are H6-H12 scope.
- No `compute_fn` bodies — `FEATURES` stays empty.
- No `test_receiver_feature_isolation.py` — task file notes both lists are empty right now so
  the test would be vacuous; deferred to H6-H12 when real features exist.

## Why

`compute_fn: Callable[..., Any] | None` is typed loosely since no concrete feature signature
exists yet — task file flags tightening to `Callable[..., float]` with a mandatory `as_of:
datetime` parameter as a follow-up once real features land, not now.

## Files touched

- `backend/prahari/features/__init__.py` — empty package marker
- `backend/prahari/features/registry.py` — `Feature` dataclass, `FEATURES: list[Feature] = []`,
  `RECEIVER_FEATURES` as a live filter expression

## Verification

- error-checker: **PASS** — no test setup expected (deferred to H6-H12); import/assert smoke
  check confirms `FEATURES == []` and `RECEIVER_FEATURES == []`. 4/4 acceptance criteria
  verified directly. One WARNING: `ruff` UP035 — `Callable` imported from `typing` instead of
  `collections.abc` (style/modernization only, functionally identical in 3.11, auto-fixable).
- security-auditor: **PASS** — 2 files scanned, no new dependencies, no findings. Plain
  dataclass + list expressions, no I/O, no external input.
- drift-check: no drift-check script installed (same gap as tasks 001/002). Manual check:
  `find backend/prahari/features -type f` shows exactly the 2 Expected files plus
  `__pycache__/` (already gitignored). DRIFT: none found (manual substitute).

## Follow-ups

- `ruff` UP035 on `registry.py:2` (`Callable` from `typing` vs `collections.abc`) — cosmetic,
  fix opportunistically when this file is next touched (H6-H12), not worth a standalone loop.
- Tighten `compute_fn` to `Callable[..., float]` and require an `as_of: datetime` parameter on
  every real feature, once `graph.py`/`temporal.py`/`receiver.py` land (H6-H12) — per the task
  file's own noted follow-up.
- `test_receiver_feature_isolation.py` still owed — deferred to H6-H12 per the task file, not a
  gap introduced by this task.
- Same specialist-agent routing note as tasks 001/002, but this task used the registered
  `caveman:cavecrew-builder` agent (a good fit — genuinely a 2-file surgical edit) instead of
  falling back to `general-purpose`; that agent has no Bash tool so could not self-verify — the
  orchestrator ran the acceptance checks directly before handing off to the review gates.
