# Task 001 — Backend scaffold, config, models, health endpoint

Status: DONE
Depends on: none
Risk: low
Estimated size: M

## Objective

Stand up the backend Python package per `02-TRD.md` §2, with `config.py`, SQLAlchemy models
matching the §3 schema, an `alembic`-free schema bootstrap, and a `GET /v1/health` endpoint
returning 200. This is half of the H0-H2 gate.

## In scope

- `backend/pyproject.toml` — deps: `fastapi`, `uvicorn`, `sqlalchemy>=2.0`, `pydantic>=2`;
  dev deps: `pytest`, `httpx` (needed for FastAPI `TestClient`), `ruff`
- `backend/prahari/__init__.py`
- `backend/prahari/config.py` — every constant listed in `02-TRD.md` §10
  (`SCORE_WEIGHT_MODEL`, `SCORE_WEIGHT_RULES`, `BAND_CAUTION_THRESHOLD`, `BAND_BLOCK_THRESHOLD`,
  `NAME_MATCH_SEVERE`, `NAME_MATCH_WARN`, `MAX_SUBGRAPH_NODES`, `EGO_NETWORK_HOPS`,
  `MODEL_VERSION`), plus `DATABASE_URL` (default `sqlite:///artifacts/dataset.db`). Each
  overridable via an environment variable of the same name (`os.getenv(name, default)`), typed
  on read.
- `backend/prahari/db/__init__.py`
- `backend/prahari/db/models.py` — SQLAlchemy 2.0 declarative models for `accounts`,
  `transactions`, `counterparty_claims`, `assessments`, `evidence_bundles`, matching
  `02-TRD.md` §3 column-for-column (names, nullability, types, the two indexes on
  `transactions`). `accounts.is_mule` and `transactions.is_fraud_proceeds` DO belong in this
  DB model (they are ground truth, stored for training/eval) — the constraint is that they
  must never reach a pydantic *response* model, not that they're absent from the DB.
- `backend/prahari/db/session.py` — engine from `config.DATABASE_URL`, `sessionmaker`, an
  `init_db()` that calls `Base.metadata.create_all(engine)` and creates the `artifacts/`
  directory if missing, and a `if __name__ == "__main__": init_db()` so it's runnable directly.
- `backend/prahari/api/__init__.py`
- `backend/prahari/api/main.py` — `FastAPI()` app, `GET /v1/health` returning
  `{"status": "ok"}` with 200, plus permissive dev-only CORS middleware allowing the Vite dev
  origin (`http://localhost:5173`) so the frontend can call the backend in `make demo`.

## NOT in scope

- `routes_assess.py`, `routes_network.py`, `routes_evidence.py` — later milestones (H12+)
- `datagen/`, `features/`, `scoring/`, `evidence/` packages — separate tasks/milestones
- Alembic or any migration tool
- Actually generating or seeding data
- Any pydantic *response* models for accounts/transactions (only the DB layer is in scope now)
- Auth — none in this build (per `05-API-SPEC.md` §1)

## Acceptance criteria

- [ ] `cd backend && pip install -e ".[dev]"` (or equivalent) installs cleanly
- [ ] `uvicorn prahari.api.main:app --port 8000` starts without error and `GET /v1/health`
      returns HTTP 200 with a JSON body
- [ ] `python -m prahari.db.session` creates a SQLite file at `artifacts/dataset.db` containing
      all 5 tables with columns matching `02-TRD.md` §3
- [ ] `config.py` contains every constant from `02-TRD.md` §10, each overridable by environment
      variable — no other module in this task hardcodes one of these values
- [ ] No pydantic model in `api/main.py` exposes `is_mule` or `is_fraud_proceeds`

## Expected files

- backend/pyproject.toml
- backend/prahari/__init__.py
- backend/prahari/config.py
- backend/prahari/db/__init__.py
- backend/prahari/db/models.py
- backend/prahari/db/session.py
- backend/prahari/api/__init__.py
- backend/prahari/api/main.py

## Notes

- Assumption: plain module-level constants + `os.getenv` for config, not `pydantic-settings`
  (avoids a new dependency for a handful of scalars; revisit if config grows env-file needs).
- Assumption: `pyproject.toml` (PEP 621, pip-installable), not Poetry — TRD only says
  "pyproject.toml", doesn't mandate a tool.
- Assumption: SQLite path defaults to `artifacts/dataset.db`; `artifacts/` is gitignored later,
  not this task's concern.
- CORS middleware here is dev-only and permissive by design (hackathon build, no production
  path) — do not treat as a security control.
