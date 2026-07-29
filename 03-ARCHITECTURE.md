# 03 — Architecture

---

## 1. System overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                          CLIENT (React SPA)                          │
│                                                                      │
│  ReceiverCheck        AnalystNetwork          EvidenceStudio         │
│  score + reasons      graph + metrics         bundle + verify        │
└────────────────────────────┬─────────────────────────────────────────┘
                             │ REST / JSON
┌────────────────────────────▼─────────────────────────────────────────┐
│                        API LAYER (FastAPI)                           │
│   /v1/assess/*        /v1/network/*        /v1/evidence/*            │
│   request validation · rate limit · error envelope · OpenAPI docs    │
└────────────────────────────┬─────────────────────────────────────────┘
                             │
     ┌───────────────────────┼───────────────────────┐
     │                       │                       │
┌────▼──────────┐  ┌─────────▼─────────┐  ┌─────────▼──────────┐
│ SCORING       │  │ GRAPH SERVICE     │  │ EVIDENCE SERVICE   │
│               │  │                   │  │                    │
│ rules (T0)    │  │ ego-network       │  │ canonicalise       │
│ model  (T1)   │◄─┤ local features    │  │ hash chain         │
│ bands  (T2)   │  │ cached globals    │  │ Ed25519 sign       │
│ SHAP reasons  │  │ subgraph for viz  │  │ HTML → PDF         │
└────┬──────────┘  └─────────┬─────────┘  └─────────┬──────────┘
     │                       │                      │
     └───────────────────────┼──────────────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────────────┐
│                     PERSISTENCE (SQLite → Postgres)                  │
│  accounts · transactions · counterparty_claims                       │
│  assessments · evidence_bundles · feature_cache                      │
└────────────────────────────┬─────────────────────────────────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────────────┐
│                  OFFLINE PIPELINE (CLI, run before demo)             │
│  datagen → feature extraction → train → evaluate → cache globals     │
└──────────────────────────────────────────────────────────────────────┘
```

Two processes total: `uvicorn` for the API and `vite` for the frontend. Nothing else runs.

---

## 2. Component responsibilities

### 2.1 Offline pipeline (`prahari.datagen`, `prahari.features`, `prahari.scoring.model`)
Run once before the demo, via CLI. Never runs during a request.

```bash
python -m prahari.datagen.generate --accounts 10000 --mule-fraction 0.04 --seed 42
python -m prahari.features.build --as-of 2026-12-01T00:00:00
python -m prahari.scoring.train --model-out artifacts/lgbm-v1.txt
python -m prahari.scoring.evaluate --report artifacts/eval.json
```

Outputs: populated database, `feature_cache` table, trained model file, evaluation report
(which the UI reads to render the metrics panel).

### 2.2 Graph service (`prahari.features.graph`)
Loads the transaction graph into a NetworkX `DiGraph` **once at API startup** and keeps it in
memory. Serves:
- `ego_network(account_id, hops)` — bounded subgraph
- `local_features(account_id, as_of)` — fan-in/out, drain timing, cycle participation
- `cached_globals(account_id)` — betweenness, community ID, community mule density

**Rule:** never compute a global graph metric inside a request handler. Betweenness on 10k
nodes takes minutes. It is precomputed and read from `feature_cache`.

### 2.3 Scoring service (`prahari.scoring`)
```
compute_features → rules.evaluate() → model.predict() → combine() → reasons.explain()
```
The model is loaded once at startup into a module-level singleton. SHAP `TreeExplainer` is
constructed once against that model. Both are read-only after init, so no locking is needed.

Graceful degradation: if the model file is missing or fails to load, `combine()` falls back to
rules-only with `model_version = "rules-only"`. The demo must never crash because of a missing
artifact.

### 2.4 Evidence service (`prahari.evidence`)
Pure functions plus a renderer. No graph or model dependency — this subsystem is independently
testable and independently demoable, which matters if something else breaks.

### 2.5 Frontend
Three routes, no auth, no router complexity beyond `react-router`.

- **`/check`** — the receiver flow. Form → score card → reason list → "save to evidence".
  This is the screen judges see first. It gets the most design attention.
- **`/analyst`** — account input → score → Cytoscape subgraph → metrics panel with the
  threshold slider.
- **`/evidence`** — list of order references → generate bundle → download PDF → verify.

---

## 3. Request flow — receiver check

```
1. User submits: sender_handle, claimed_name, expected_amount, order_ref
2. API validates payload (pydantic)
3. Persist counterparty_claim
4. Graph service: resolve sender_handle → account_id
                  compute RECEIVER_FEATURES with as_of = now
5. Rules tier: evaluate hard rules → rule_score, rule_codes
6. Model tier: receiver model predict_proba → model_score
7. Combine → final_score, band
8. SHAP → top 5 contributions → map through feature registry → reason texts
9. Persist assessment (score, band, codes, numeric feature_snapshot)
10. Return response
```

Steps 3 and 9 are what make step "evidence" possible later. The evidence trail is a
**side-effect of normal use**, not a separate thing the user has to remember to do. Say this
explicitly in the demo — it is a design insight, not just a feature.

---

## 4. Request flow — evidence bundle

```
1. User supplies order_ref
2. Gather: counterparty_claim, all assessments for that order_ref,
           matched transaction, user-uploaded proof files (metadata only)
3. Canonicalise each record → SHA-256 → record_hashes[]
4. chain_hash = SHA256(concat(record_hashes in created_at order))
5. signature = Ed25519_sign(chain_hash, private_key)
6. Render HTML template with all records + hashes + public key
7. WeasyPrint → PDF → store path
8. Return bundle_id + download URL
```

Verification recomputes 3–5 from stored records and compares. Any mutation anywhere in the
record set changes `chain_hash` and fails verification.

---

## 5. Data flow boundaries (label leakage prevention)

```
   accounts.is_mule ──┐
                      ├──► training set ──► model artifact ──► predictions
transactions.         │                                            │
  is_fraud_proceeds ──┘                                            ▼
                                                            API response
                          ╳ NEVER crosses back
```

Enforcement, all three required:
1. API response models (pydantic) do not declare these fields, so they cannot be serialised.
2. A DB view `accounts_serving` excludes label columns; all request-time queries use it.
3. `test_no_label_leakage.py` walks every route and asserts the substrings are absent.

---

## 6. External integration points (interfaces only, mocked in this build)

Define these as Python protocols with a mock implementation. Judges will ask "how does this
deploy for real" — the answer is that the seams already exist.

```python
class SuspectRegistryClient(Protocol):
    def lookup(self, identifier: str, kind: Literal["handle","account","phone"]) -> RegistryHit | None: ...

class PaymentRailClient(Protocol):
    def resolve_payee_name(self, handle: str) -> str | None: ...

class ComplaintSink(Protocol):
    def submit(self, bundle: EvidenceBundle) -> SubmissionReceipt: ...
```

Ship `MockSuspectRegistry`, `MockPaymentRail`, `MockComplaintSink` reading from local fixtures.

**Do not implement a real client for any of these.** Say on the slide: *"These are the three
integration seams. Each is one adapter class. We built the mocks so the system is complete and
testable without pretending we have access we do not have."* That sentence is worth more than a
fragile scraper.

---

## 7. Deployment

Hackathon:
```bash
# terminal 1
cd backend && uvicorn prahari.api.main:app --reload --port 8000
# terminal 2
cd frontend && npm run dev
```

Have a single `make demo` target that regenerates data, trains, and starts both. Judges
sometimes ask you to restart. You want that to take 90 seconds, not 15 minutes.

Production path (slide only, do not build):
- API behind a load balancer, stateless, horizontally scalable
- Graph moved to Neo4j or a graph-native store once the edge count exceeds memory
- Feature cache to Redis
- Model served from a registry with versioned rollout
- The whole thing deployable as an internal service a bank or PSP calls, or as a
  citizen-facing web app — the API is the same

---

## 8. Scale path (one slide, three lines)

| Dimension | Hackathon | Production |
|-----------|-----------|------------|
| Graph | NetworkX in memory, 10k accounts | Neo4j / TigerGraph, 100M+ accounts, incremental updates |
| Features | Batch precompute, single node | Streaming feature pipeline, windowed aggregates |
| Model | One LightGBM file | Versioned registry, shadow deployment, drift monitoring |
| Data | Synthetic | Consortium data via privacy-preserving exchange; no raw PII crosses institutions |

The last cell is the interesting one. Say it out loud: the receiver-side signal is most valuable
when shared across institutions, and that is exactly what a suspect-registry-style federation
already does. Prahari is designed to *feed* that, not to sit outside it.
