# Task 003 — Features registry skeleton

Status: TODO
Depends on: none
Risk: low
Estimated size: S

## Objective

Create `features/registry.py` as the single source of truth described in `02-TRD.md` §4.1:
the `Feature` dataclass and an empty `FEATURES` catalogue. No feature implementations yet —
those land in the H6-H12 milestone.

## In scope

- `backend/prahari/features/__init__.py`
- `backend/prahari/features/registry.py`:
  - `@dataclass Feature` with fields: `name: str`, `group: str`, `dtype: str`,
    `compute_fn: Callable[..., Any] | None`, `reason_code: str`, `direction: str`,
    `plain_english: str`, `receiver_observable: bool`
  - `FEATURES: list[Feature] = []`
  - `RECEIVER_FEATURES = [f for f in FEATURES if f.receiver_observable]` — a live filter over
    `FEATURES`, not an independently maintained list. This is the mechanism that keeps
    `RECEIVER_FEATURES` a strict subset by construction, per CLAUDE.md rule 4 ("this is the
    most likely silent bug in the project").

## NOT in scope

- `graph.py`, `temporal.py`, `receiver.py` (actual feature implementations — H6-H12 milestone)
- Any `compute_fn` bodies
- `test_receiver_feature_isolation.py` — meaningful only once real features exist; both lists
  are empty right now so that test would be vacuous. Deferred to H6-H12.

## Acceptance criteria

- [ ] `from prahari.features.registry import Feature, FEATURES, RECEIVER_FEATURES` imports
      without error
- [ ] `FEATURES == []` and `RECEIVER_FEATURES == []`
- [ ] `Feature` has exactly the 8 fields listed above, each with a type hint
- [ ] `RECEIVER_FEATURES` is computed as a filter expression over `FEATURES` in the source
      (not a second hardcoded list)

## Expected files

- backend/prahari/features/__init__.py
- backend/prahari/features/registry.py

## Notes

- Assumption: `compute_fn` is typed loosely (`Callable[..., Any] | None`) since no concrete
  feature signature exists yet. When `graph.py`/`temporal.py`/`receiver.py` land, tighten to
  `Callable[..., float]` and require every `compute_fn` to accept an explicit `as_of: datetime`
  parameter per `02-TRD.md` §4.3 — flagging this as a follow-up, not doing it now.
