# Task 006 — `make demo` target + test harness

Status: TODO
Depends on: 001, 005
Risk: low
Estimated size: S

## Objective

Wire the `make demo` target so both processes start, add the one trivial passing test the
H0-H2 milestone requires, and satisfy the milestone gate: `make demo` starts both processes
and `/v1/health` responds with 200.

## In scope

- Root `Makefile` with targets: `demo`, `data`, `train`, `test`, `lint` (matching the
  `Commands` section of `CLAUDE.md`).
  - `demo`: starts `uvicorn prahari.api.main:app --reload --port 8000` (backend, from
    task 001) and `npm run dev` (frontend, from task 005) concurrently, backgrounded with a
    trap that kills both on exit/Ctrl-C (e.g. `trap 'kill 0' EXIT`) — no new process-supervisor
    dependency.
  - `data`: shells out to `python -m prahari.datagen.generate` (task 002) — fine that its
    downstream logic is still a skeleton, it only needs to run without crashing at this stage.
  - `train`: shells out to `python -m prahari.scoring.train` (task 004) — same caveat.
  - `test`: runs `pytest` in `backend/` (and would run `vitest` in `frontend/` once a
    frontend test exists — none does yet, see NOT in scope).
  - `lint`: `ruff check backend/` + `tsc --noEmit` in `frontend/`.
- `backend/tests/test_health.py` — FastAPI `TestClient` hits `GET /v1/health`, asserts HTTP 200
  and the expected JSON shape. This is the milestone's required "one trivial passing test".
- `README.md` — only touch if it doesn't already document how to run the project; check first,
  don't duplicate what `CLAUDE.md`'s `Commands` section already says.

## NOT in scope

- A frontend Vitest suite (deferred — the milestone requires exactly one trivial passing test
  total, not one per side; note as a follow-up for a later milestone)
- CI/CD configuration
- Tuning ruff/ESLint rules beyond making the tool runnable
- Any test beyond `test_health.py` — `test_topologies.py`, `test_rules.py`,
  `test_no_label_leakage.py`, etc. all belong to their named later milestones per
  `02-TRD.md` §8 and are explicitly out of scope here

## Acceptance criteria

- [ ] `make demo` starts both the backend and frontend dev servers, and
      `curl -s -o /dev/null -w '%{http_code}' localhost:8000/v1/health` prints `200` within a
      few seconds of running it
- [ ] `make test` runs pytest and it passes, including `test_health.py`
- [ ] Stopping `make demo` (Ctrl-C) cleanly terminates both child processes — no orphaned
      listener left on port 8000 or 5173
- [ ] Existing documentation (`README.md` or `CLAUDE.md`) accurately describes the `make demo`
      command; no new doc file is created

## Expected files

- Makefile
- backend/tests/test_health.py
- README.md

## Notes

- Assumption: fixed ports 8000 (backend) and 5173 (frontend, Vite default) — no port-conflict
  handling; flag as a known limitation, revisit only if it actually collides on a dev machine.
- Assumption: `make demo` uses plain shell backgrounding + `trap`, not `concurrently`/`honcho`
  or similar — avoids a new dependency for two processes.
