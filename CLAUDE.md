# CLAUDE.md

> Copy this file to the **repository root**. Claude Code reads it automatically at session start.

---

## What this project is

**Prahari** — a receiver-side mule-account risk and evidence system for India's real-time
payment rails. Built for Smart India Hackathon 2026, Software Edition, 36-hour build.

Two things it does that nothing else does:
1. Scores an incoming payment from the **receiver's** side, using only signals a receiver can
   legitimately observe.
2. Produces a tamper-evident **evidence bundle** for the case where the receiver's account is
   later frozen.

Full context is in `docs/`. Read `docs/README.md` first in any new session.

---

## Non-negotiable rules

1. **No real bank, NPCI, UPI, or government data. Ever.** All data comes from the synthetic
   generator in `backend/prahari/datagen/`. If a task seems to require real data, stop and say so.
2. **Never scrape or call `cybercrime.gov.in` or any government portal.** External systems are
   represented by Protocol interfaces with mock implementations only. See
   `docs/03-ARCHITECTURE.md` §6.
3. **Ground-truth labels never reach an API response.** `accounts.is_mule` and
   `transactions.is_fraud_proceeds` are for training and evaluation only. Request-time queries go
   through the `accounts_serving` view. Do not add these fields to any pydantic response model.
4. **Receiver features stay isolated.** `RECEIVER_FEATURES` must be a strict subset of features
   computable without reading any other account's history. The receiver model trains only on that
   subset. This is the most likely silent bug in the project.
5. **No blockchain.** Integrity uses SHA-256 hash chaining plus Ed25519 signatures. If a task
   mentions blockchain, implement the hash chain and note the substitution.
6. **No PII in the schema.** No Aadhaar, PAN, full account numbers, or government IDs — not even
   synthetic ones. Handles and display names only. Names are stored as match scores and salted
   hashes, never raw, in `assessments`.
7. **Magic numbers live in `config.py`.** Thresholds, weights, caps, model hyperparameters.
   Nowhere else.

---

## Conventions

### Python
- Python 3.11, type hints on every public function
- `ruff` for lint and format, line length 100
- Pydantic v2 for all API models
- SQLAlchemy 2.0 declarative style
- No bare `except:`. Catch specific exceptions.
- Every temporal function takes an explicit `as_of: datetime` parameter. Never call
  `datetime.now()` inside a feature or scoring function — it makes results irreproducible.

### TypeScript / React
- Function components, hooks only
- Types generated from the API spec live in `frontend/src/lib/types.ts` and mirror
  `docs/05-API-SPEC.md` exactly
- Tailwind utility classes; no separate CSS files
- No state management library. `useState` and prop drilling are sufficient for three screens.

### Naming
- Features: `snake_case`, unit suffix where relevant (`median_time_to_drain_s`)
- Reason codes: `SCREAMING_SNAKE_CASE`
- IDs: prefixed ULIDs — `asm_` assessments, `evb_` evidence bundles, `ACC_` accounts

### Commits
Conventional commits. `feat:`, `fix:`, `test:`, `docs:`, `refactor:`.
Small commits. Every green state gets committed.

---

## Commands

```bash
make demo            # regenerate data, train, start API + frontend
make data            # generate synthetic dataset only
make train           # train + evaluate, writes artifacts/eval.json
make test            # pytest + vitest
make lint            # ruff check + tsc --noEmit

cd backend  && uvicorn prahari.api.main:app --reload --port 8000
cd frontend && npm run dev
```

---

## How to work with me on this

**Give me one milestone at a time.** Do not ask for the whole system in one prompt. Each
milestone in `docs/06-BUILD-PLAN.md` §5 is sized to be a single task with a clear boundary.

**Tell me which doc section to read.** Example:
```
Read docs/04-DATA-SPEC.md sections 3 and 4. Implement only topologies.py.
Do not touch the API layer.
```

**Expect me to push back** if a request conflicts with the rules above, or if a task is too
large to do well in one pass. I will say so rather than produce a plausible skeleton that does
not run.

**Ask me to write the test with the implementation**, not after. The test suite is a visible
quality signal in judging — target 35–50 fast tests.

---

## Required tests

These must exist and pass. Do not let a milestone close without its test.

| Test | Asserts |
|---|---|
| `test_no_label_leakage.py` | No API response contains `is_mule` / `is_fraud_proceeds` |
| `test_receiver_feature_isolation.py` | Receiver model's features ⊆ receiver-observable set |
| `test_topologies.py` | Each generator produces its claimed structural property |
| `test_features_deterministic.py` | Same input + same `as_of` → identical features |
| `test_rules.py` | Each Tier-0 rule fires exactly when specified |
| `test_reason_codes.py` | ≥1 reason always; no raw feature names in receiver responses |
| `test_evidence_chain.py` | Mutating any record breaks verification |
| `test_api_contract.py` | Response shapes match `docs/05-API-SPEC.md` |
| `test_latency.py` | p95 assessment < 500 ms on the demo dataset |

---

## Current state

Update this section as you go. It is the fastest way to orient a new session.

```
Milestone:      H0-H2 foundations
Done:           —
In progress:    repo scaffold
Blocked:        —
Model version:  not trained
Dataset:        not generated
```

---

## Things that will go wrong (and what to do)

| Symptom | Likely cause | Fix |
|---|---|---|
| ROC-AUC ≥ 0.98 | Generator too easy, or label leaked into a feature | Check `community_mule_density` uses reported-suspicious, not ground truth. Then raise confusable density. |
| Assessment latency > 2s | Computing a global graph metric in a request | Move it to the batch precompute job and read from `feature_cache` |
| Receiver model outperforms account model | Receiver features are not actually isolated | Run `test_receiver_feature_isolation.py`; it is failing or missing |
| Graph render freezes the browser | Too many nodes | Enforce `MAX_SUBGRAPH_NODES` server-side, not client-side |
| Evidence verify always passes after tampering | Canonicalisation is non-deterministic | Sorted keys, UTF-8, no whitespace, no float formatting drift — use string decimals |
| Model file missing at startup | Artifacts not generated | System must fall back to rules-only with a visible UI banner, not crash |
