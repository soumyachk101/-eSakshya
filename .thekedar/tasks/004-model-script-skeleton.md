# Task 004 — Training script skeleton

Status: DONE
Depends on: none
Risk: low
Estimated size: S

## Objective

A training script skeleton that loads a CSV and exits cleanly. No model logic yet — LightGBM,
hyperparameters, and evaluation are the H16-H22 milestone.

## In scope

- `backend/prahari/scoring/__init__.py`
- `backend/prahari/scoring/train.py` — CLI (argparse): `--input <csv path>` (required),
  `--out <path>` (optional, unused placeholder for now). Loads the CSV with
  `pandas.read_csv`, prints the row/column count to stdout, exits 0. If the file is missing or
  unreadable, prints one clean error line to stderr and exits 1 — no unhandled traceback.

## NOT in scope

- `rules.py`, `model.py`, `reasons.py`, `combine.py` (Tier-0 rules, LightGBM, SHAP, score
  blending — later milestones per `06-BUILD-PLAN.md` H12-H22)
- Any actual training, hyperparameters, or `config.py` model settings beyond what task 001
  already added
- Reading from `features/registry.py` (empty at this stage anyway)
- Any LightGBM or SHAP import

## Acceptance criteria

- [ ] `python -m prahari.scoring.train --input <valid.csv>` exits 0 and prints the loaded
      CSV's shape
- [ ] `python -m prahari.scoring.train --input <missing-file>.csv` exits 1 with a single clean
      error message, no raw Python traceback
- [ ] No `lightgbm` or `shap` import anywhere in `train.py`

## Expected files

- backend/prahari/scoring/__init__.py
- backend/prahari/scoring/train.py

## Notes

- Assumption: no CSV schema validation yet — the real feature/label columns don't exist until
  the data layer (H2-H6) and features (H6-H12) milestones land. This script only proves the
  load-and-exit-cleanly contract required by the build plan.
