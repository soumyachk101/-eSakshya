# 06 — 36-Hour Build Plan

Six people, 36 hours, SIH Software Edition. Each milestone is written so it can be handed to a
single Claude Code session as one task.

---

## 1. Role split

| Role | Person | Owns |
|---|---|---|
| **D1 — Data** | 1 | Synthetic generator, topologies, dataset quality |
| **D2 — Features** | 1 | Feature registry, graph + temporal + receiver features |
| **M — Model** | 1 | Training, evaluation, SHAP, reason mapping |
| **B — Backend** | 1 | FastAPI, routes, graph service wiring, evidence service |
| **F — Frontend** | 1 | All three screens, Cytoscape, metrics panel |
| **P — Pitch** | 1 | Slides, demo script, rehearsal, judge Q&A prep, **and** writes tests |

The Pitch role is not a spare person. In SIH the presentation carries as much weight as the
build, and this person also owns the test suite so the engineers never have to choose between
shipping and testing.

---

## 2. Pre-hackathon (before the clock starts)

Legal and encouraged: environment setup, learning, and reading. Do **not** pre-write project
code — that disqualifies you.

- [ ] Everyone: Python 3.11, Node 20, editors, Claude Code installed and authenticated
- [ ] Repo created, `CLAUDE.md` at root, `docs/` committed
- [ ] Dependencies pre-installed in a virtualenv so hour 0 is not `pip install`
- [ ] D1 + D2 read `04-DATA-SPEC.md` end to end, twice
- [ ] M reads LightGBM + SHAP docs, runs one throwaway tutorial
- [ ] F scaffolds nothing but confirms Vite + Tailwind + Cytoscape install cleanly in a
      scratch folder, then deletes it
- [ ] P drafts the slide skeleton with placeholders for real numbers

---

## 3. Hour-by-hour

### H0 – H2 · Foundations (everyone)
- B: repo structure per `02-TRD.md` §2, `config.py`, SQLAlchemy models, `alembic`-free schema
  bootstrap, `/v1/health` returning 200
- D1: `datagen` package skeleton, account population generator only
- D2: `features/registry.py` with the dataclass and an empty `FEATURES` list
- M: training script skeleton that loads a CSV and exits cleanly
- F: Vite + Tailwind + router, three empty routes, `lib/api.ts` with a typed fetch wrapper
- P: `make demo` target, README, test harness running with one trivial passing test

**Gate at H2:** `make demo` starts both processes and `/v1/health` responds. If not, stop and
fix. Nothing downstream works without this.

---

### H2 – H6 · Data layer (D1 lead, D2 support)
- D1: all six topologies from `04-DATA-SPEC.md` §4, including the three legitimate confusables
- D1: label noise and partial-mule injection
- P: `test_topologies.py` — each generator produces its claimed structural property
- Generate the 10k-account dataset, commit `artifacts/dataset.db` metadata (not the file)

**Gate at H6:** dataset generates in under 60 seconds, deterministic under a fixed seed, and a
quick pandas sanity check shows collector mules actually have high fan-in and merchants do too.
If merchants and mules are trivially separable on a single feature, go back.

---

### H6 – H12 · Features (D2 lead)
- D2: structural, temporal, network, receiver feature groups
- D2: batch precompute job writing `feature_cache`
- D2: `RECEIVER_FEATURES` declared as an explicit subset
- P: `test_features_deterministic.py`, `test_receiver_feature_isolation.py`
- B (parallel): graph service loading NetworkX at startup, `ego_network()`, `/v1/network/{id}`
  returning real data

**Gate at H12:** feature extraction for 10k accounts completes in under 3 minutes; the network
endpoint returns a real subgraph the frontend can render.

---

### H12 – H16 · Rules + baseline (M lead, B support)
- M: Tier-0 rule engine exactly as specified in `02-TRD.md` §5
- M: baseline metrics using **rules only** — record these, you will show the lift later
- B: `/v1/assess/receiver` and `/v1/assess/account` wired to rules-only scoring
- F (parallel): ReceiverCheck screen working end-to-end against the rules-only API
- P: `test_rules.py`

**Gate at H16 — the most important gate in the plan.** You now have a complete, demoable
product with no machine learning in it. If everything after this fails, you can still present.
Do not proceed until this is true.

---

### H16 – H22 · Model + explanations (M lead)
- M: train/val/test split **by account**, plus the held-out cluster
- M: LightGBM training, early stopping, hyperparameters in `config.py`
- M: separate receiver model on `RECEIVER_FEATURES` only
- M: evaluation → `artifacts/eval.json` including `false_positive_subgroups`
- M: SHAP TreeExplainer, top-5 contribution extraction
- M: reason-code mapping through the feature registry
- B: swap scoring to the blended tier, keep the rules-only fallback path alive
- P: `test_reason_codes.py`, `test_no_label_leakage.py`

**Gate at H22:** ROC-AUC between 0.88 and 0.94. If above 0.95, your data is too easy — spend
30 minutes increasing confusable density rather than celebrating.

---

### H22 – H28 · Frontend build-out (F lead, B support)
- F: AnalystNetwork with Cytoscape, node colouring by band, the drain animation on edges
- F: metrics panel reading `/v1/metrics`
- F: threshold slider calling `/v1/metrics/threshold-sweep`, live precision/recall update
- F: reason cards with severity styling
- B: `/v1/metrics`, `/v1/metrics/threshold-sweep`
- P: `test_api_contract.py`

**Gate at H28:** a person who has never seen the project can open the app and understand what it
does within 60 seconds, without you explaining. Test this on someone from another team.

---

### H28 – H32 · Evidence subsystem (B lead, F support)
- B: bundle assembly, canonicalisation, SHA-256 chain, Ed25519 signing
- B: WeasyPrint HTML template — real typography, hashes visible on page 1, complaint-field
  ordering
- B: verify endpoint, dev-only tamper route behind `DEV_MODE`
- F: EvidenceStudio screen — generate, download, verify, and a visible tamper demo button
- P: `test_evidence_chain.py`

**Gate at H32:** generate a bundle, tamper it via the dev route, verify fails and the UI shows
exactly which record broke.

---

### H32 – H35 · Demo hardening (everyone)
- Freeze the code. **No new features after H32.** This is a rule, not a suggestion.
- Prepare three fixed demo scenarios with known account IDs (see `07-DEMO-SCRIPT.md` §2)
- Seed the database so those scenarios reproduce exactly, every time
- Run `make demo` from a clean clone on a second laptop. It will fail. Fix that.
- P: finalise slides with the real numbers from `eval.json`
- Full dry run ×3, timed. Then ×2 more with a teammate playing a hostile judge.

---

### H35 – H36 · Buffer
Do nothing. Something will break and this hour is why you survive it. If nothing breaks, sleep.

---

## 4. Cut-lines

If you are behind schedule, cut in exactly this order. Never improvise the order at 3 a.m.

| Cut # | Drop | Cost |
|---|---|---|
| 1 | Threshold slider | Lose one interactive moment; metrics panel still static |
| 2 | Drain animation on graph edges | Graph still renders, less visceral |
| 3 | Hindi toggle | Mention as roadmap |
| 4 | Held-out cluster evaluation | Lose your best sentence — cut reluctantly |
| 5 | ML model entirely, ship rules-only | Product still complete and honest; say "deterministic rule engine, model is next" |
| 6 | Analyst screen | Receiver flow + evidence alone is still a coherent product |

**Never cut:** the evidence subsystem. It is the differentiator. If you have to choose between
the ML model and the evidence bundle, keep the evidence bundle.

---

## 5. Claude Code task templates

Copy these. One per session. Do not combine.

```
Read docs/04-DATA-SPEC.md sections 3 and 4. Implement backend/prahari/datagen/topologies.py
with one function per topology (4.1 through 4.6). Each returns list[Transaction]. Use numpy
for amount distributions, no per-row Python loops. Write pytest tests asserting each
generator's claimed structural property. Do not touch any other module.
```

```
Read docs/04-DATA-SPEC.md section 5 and docs/02-TRD.md section 4. Implement
backend/prahari/features/registry.py as the single source of truth, then graph.py, temporal.py
and receiver.py. Every feature takes an explicit as_of parameter. RECEIVER_FEATURES must be a
strict subset. Add tests/test_receiver_feature_isolation.py.
```

```
Read docs/05-API-SPEC.md sections 2 and 3. Implement routes_assess.py with pydantic request
and response models matching the spec exactly, including the error envelope. The receiver
response must not contain a features array. Add tests/test_api_contract.py asserting the
response shapes.
```

```
Read docs/02-TRD.md section 6 and docs/05-API-SPEC.md sections 7 to 9. Implement the evidence
subsystem: canonicalisation, SHA-256 record hashes, ordered chain hash, Ed25519 signing, and
the verify path. Pure functions where possible. Add tests/test_evidence_chain.py proving that
mutating any record breaks verification.
```

---

## 6. Daily hygiene

- Commit every working state. Branch per milestone, merge on gate pass.
- One person is the merge owner. Not everyone pushes to main.
- If someone is blocked for more than 20 minutes, they say so out loud. Silent blockage is the
  main way hackathon teams lose four hours.
- Eat at H8, H16, H24, H32. Put it in the plan because otherwise nobody does it.
