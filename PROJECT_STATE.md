# PROJECT_STATE

> Single source of truth for this project's Thekedar workflow.
> Contract: a fresh session must be able to resume correctly from this file alone.
> Updated by the orchestrator after every task. Keep it terse.

## Project overview

Prahari — receiver-side mule-account risk + evidence system, SIH 2026. Python/FastAPI backend,
React/Vite frontend. Currently: docs only, git initialized, no code.

## Current phase

Phase 1 — H0-H2 Foundations · tasks planned, ready to start

## Phases

- Phase 1 — H0-H2 Foundations · tasks planned (this pass)
- Phase 2 — H2-H6 Data layer · not yet planned
- Phase 3 — H6-H12 Features · not yet planned
- Phase 4 — H12-H16 Rules + baseline · not yet planned
- Phase 5 — H16-H22 Model + explanations · not yet planned
- Phase 6 — H22-H28 Frontend build-out · not yet planned
- Phase 7 — H28-H32 Evidence subsystem · not yet planned
- Phase 8 — H32-H36 Demo hardening + buffer · not yet planned

## Active task

005 — frontend-scaffold

## Done

<!-- newest last -->
- 001 — backend-scaffold — all 3 gates PASS, 0 fix loops. See `.thekedar/changes/task-001.md`.
- 002 — datagen-skeleton — all 3 gates PASS, 0 fix loops. See `.thekedar/changes/task-002.md`.
- 003 — features-registry-skeleton — 2 gates PASS, 0 fix loops. See `.thekedar/changes/task-003.md`.
- 004 — model-script-skeleton — 2 gates PASS, 0 fix loops. See `.thekedar/changes/task-004.md`.

## Up next

- 005 — frontend-scaffold — Vite + Tailwind + router + typed `lib/api.ts` (no deps)
- 006 — make-demo-test-harness — `make demo` target + one trivial passing test (depends on 001, 005)

Tasks 001-005 have no inter-dependencies and can run in parallel (mirrors the build plan's
"everyone works H0-H2 simultaneously"). Task 006 is the integration point and must run last —
it depends on both 001 and 005 to verify the actual gate.

## Decisions log (append-only)

<!-- Date — decision — one-line why. Never delete entries. -->
- 2026-07-29 — git init + commit docs baseline — no repo existed; needed for thekedar checkpoint commits
- 2026-07-29 — planned H0-H2 Foundations into 6 tasks (001-006) under .thekedar/tasks/ — decomposed by
  role/component per build-plan §3 H0-H2 so each can route to the matching specialist doer; only
  006 has real dependencies (needs 001 + 005 to verify the gate), the rest are independent
- 2026-07-29 — config.py uses plain module constants + os.getenv, not pydantic-settings — avoids a
  new dependency for a handful of scalar overrides (assumption, revisit if config grows)
- 2026-07-29 — frontend router is react-router-dom — boring standard choice, build plan says
  "router" without naming one (assumption)
- 2026-07-29 — datagen skeleton writes accounts to CSV, not SQLite — full DB persistence of the
  dataset is H2-H6 scope, out of bounds for this pass

## Known issues / follow-ups

- `frontend/src/lib/types.ts` (API-spec-mirrored types, named in CLAUDE.md) not created yet —
  deferred until a real endpoint is wired against a real type (task 005 note)
- No frontend Vitest suite yet — H0-H2 milestone requires exactly one trivial passing test
  total (backend `test_health.py`, task 006); a frontend test is a later-milestone follow-up
- Phases 2-8 above are placeholders only, not yet decomposed into tasks — out of scope for
  this planning pass per the orchestrator's instruction
- No drift-check script installed (`.claude/hooks/drift-check.sh` / `.thekedar/scripts/drift-check.sh`
  both absent) — using manual `find`-based substitute per task checkpoint until installed
- Specialist subagent types (python-dev, backend-dev, frontend-dev, error-checker,
  security-auditor, dependency-auditor, etc.) are not registered as invokable Agent types in
  this environment — only `thekedar:planner` is exposed. All doer/gate work is falling back to
  `general-purpose` with prompts mirroring the specialist agents' protocols read from the
  thekedar plugin's `.claude/agents/*.md` files. Revisit if the plugin's agent registration
  changes.
- fastapi/uvicorn/pytest/httpx/ruff/numpy/pandas in `backend/pyproject.toml` have no version
  floor (fully floating) — dependency-auditor WARNING across tasks 001+002, low priority
- Mule sub-role split fractions (0.4/0.4/0.2) hardcoded in `datagen/population.py` — migrate to
  config.py when H2-H6 wires in topologies.py (flagged by task-002 gates)
