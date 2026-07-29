# Change record — Task 001: Backend scaffold, config, models, health endpoint

**Date:** 2026-07-29 · **Commit:** (pending) · **Fix loops used:** 0/3

## What changed

Backend Python package now exists and boots. `pip install -e ".[dev]"` installs cleanly,
`GET /v1/health` returns 200, and `python -m prahari.db.session` creates a SQLite DB with all
5 tables (accounts, transactions, counterparty_claims, assessments, evidence_bundles) matching
02-TRD.md §3, including both transaction indexes. Every §10 config constant lives in
`config.py`, overridable via env var. This is half of the H0-H2 gate (backend side); frontend
half is task 005.

## What was deliberately NOT changed

- No API routes beyond `/v1/health` — routes_assess.py, routes_network.py, routes_evidence.py
  are later milestones (H12+).
- No datagen/, features/, scoring/, evidence/ packages — separate tasks.
- No Alembic or migration tooling — schema bootstrap is `Base.metadata.create_all` only.
- No data generated or seeded.
- No auth — none exists in this build per 05-API-SPEC.md §1.
- No `.gitignore` for `backend/.venv/`, `backend/prahari.egg-info/`, `backend/.ruff_cache/`,
  `backend/artifacts/` yet — flagged by error-checker as INFO, deferred to before first commit
  (handled below in this checkpoint).

## Why

Plain `os.getenv`-based config chosen over `pydantic-settings` to avoid a new dependency for
nine scalars (revisit if config grows env-file needs). PEP 621 `pyproject.toml` + pip chosen
over Poetry — TRD only names the file, not a tool. `is_mule` / `is_fraud_proceeds` kept in the
SQLAlchemy models (ground truth, needed for training/eval later) but confirmed absent from
every pydantic response model — this is the CLAUDE.md rule 3 boundary, not "keep them out of
the schema entirely."

## Files touched

- `backend/pyproject.toml` — deps (fastapi, uvicorn, sqlalchemy>=2.0, pydantic>=2; dev: pytest, httpx, ruff)
- `backend/prahari/__init__.py` — package marker
- `backend/prahari/config.py` — all 9 §10 constants + DATABASE_URL, env-overridable
- `backend/prahari/db/__init__.py` — package marker
- `backend/prahari/db/models.py` — 5 SQLAlchemy declarative models matching §3 schema
- `backend/prahari/db/session.py` — engine, sessionmaker, `init_db()`, runnable via `-m`
- `backend/prahari/api/__init__.py` — package marker
- `backend/prahari/api/main.py` — FastAPI app, `/v1/health`, dev CORS for localhost:5173

## Verification

- error-checker: **PASS** — no test setup expected for this task; `ruff check` clean; 5/5
  acceptance criteria verified directly (install, health endpoint, DB bootstrap + schema
  introspection, config constants + env override, no label leakage in main.py). One INFO:
  missing `.gitignore` entries.
- security-auditor: **PASS** — 8 files scanned, 7 deps added, no CRITICAL/WARNING. CORS scoped
  to single explicit origin (not `*`). No PII-shaped columns, no secrets, no SQL/shell
  injection surface, no homemade crypto. `is_mule`/`is_fraud_proceeds` confirmed absent from
  `HealthResponse` and the live `/openapi.json`.
- dependency-auditor: **PASS** — all 7 deps are exactly the sanctioned set, no typosquats.
  5 WARNINGs: fastapi/uvicorn/pytest/httpx/ruff have no version floor at all (fully floating).
  pip-audit unavailable in the environment — vulnerability scan not run.
- drift-check: no drift-check script installed at either `.claude/hooks/drift-check.sh` or
  `.thekedar/scripts/drift-check.sh` (plugin/install.sh path not present in this project).
  Manual check performed instead: `find backend -type f` (excluding .venv/__pycache__/egg-info)
  shows exactly the 8 files in the task's Expected files list, no extras. DRIFT: none found
  (manual substitute for missing script).

## Follow-ups

- Add `backend/.gitignore` (`.venv/`, `*.egg-info/`, `__pycache__/`, `.ruff_cache/`,
  `artifacts/*.db`) before committing — doing this now as part of this checkpoint.
- Pin at least a floor version on fastapi/uvicorn/pytest/httpx/ruff (currently fully floating)
  — low priority for a hackathon build, but worth a follow-up task if the project outlives H36.
- No drift-check script present in this install — subsequent task checkpoints will hit the
  same gap; consider running `install.sh` from the thekedar plugin if available, or accept the
  manual `find`-based substitute going forward.
- Specialist agent routing gap: subagent_type "python-dev"/"backend-dev" (named by thekedar's
  routing rules) is not registered as an invokable Agent type in this environment — only
  `thekedar:planner` from the thekedar plugin is exposed. Fell back to `general-purpose` for
  both the doer and all three review gates, with prompts written to mirror the specialist
  agents' exact protocols (read from the plugin's `.claude/agents/*.md` definitions). This will
  recur for every task in this project until/unless the specialist agents become invokable.
