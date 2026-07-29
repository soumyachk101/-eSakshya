# 02 — Technical Requirements Document

Read `01-PRD.md` first. This document turns those requirements into technical decisions.
Every choice below is optimised for **36 hours with 6 people**, not for production.

---

## 1. Stack

| Layer | Choice | Why this and not the obvious alternative |
|-------|--------|------------------------------------------|
| Backend | **Python 3.11 + FastAPI** | Graph and ML libraries live in Python. FastAPI gives auto-generated OpenAPI docs, which is a free demo artifact. |
| Graph | **NetworkX** | Neo4j means running a second service, writing Cypher, and losing 3 hours to ops. NetworkX handles 50k nodes in memory fine. Neo4j is the documented scale path, not the build. |
| ML | **LightGBM** | Trains in seconds, handles tabular features natively, and gives per-prediction feature attribution — which is where reason codes come from. A neural net gives you a worse score and no explanation. |
| Explainability | **SHAP (TreeExplainer)** | Exact for tree models, fast enough for request-time. Feeds reason codes directly. |
| Storage | **SQLite** via SQLAlchemy | Zero setup. Schema is written Postgres-compatible so the migration is a connection-string change. |
| Frontend | **React 18 + Vite + TypeScript** | Fast dev server, no build config to debug at 3 a.m. |
| Styling | **Tailwind CSS** | No design system to invent under time pressure. |
| Graph viz | **Cytoscape.js** | Handles a few hundred nodes with layout algorithms out of the box. |
| Charts | **Recharts** | Metrics panel, ROC curve, threshold slider. |
| PDF | **WeasyPrint** | HTML + CSS to PDF. You already write HTML; do not learn a PDF layout API tonight. |
| Testing | **pytest** + **Vitest** | Tests are a scoring signal. See §8. |

### Explicitly rejected
- **Neo4j / graph databases** — ops cost exceeds benefit at hackathon scale.
- **Graph Neural Networks** — 10× the implementation risk, marginal accuracy gain on 5k-node
  graphs, and destroys explainability, which is a stated product goal.
- **Kafka / streaming** — there is no stream. Batch plus request-time scoring covers everything.
- **Docker Compose with 5 services** — one API process, one static frontend. Keep it bootable.

---

## 2. Repository layout

```
prahari/
├── CLAUDE.md
├── docs/                      # this package
├── backend/
│   ├── prahari/
│   │   ├── __init__.py
│   │   ├── config.py          # settings, thresholds, feature flags
│   │   ├── db/
│   │   │   ├── models.py      # SQLAlchemy models
│   │   │   └── session.py
│   │   ├── datagen/
│   │   │   ├── topologies.py  # mule pattern generators
│   │   │   ├── legitimate.py  # background traffic
│   │   │   └── generate.py    # CLI entrypoint
│   │   ├── features/
│   │   │   ├── graph.py       # structural features
│   │   │   ├── temporal.py    # time-based features
│   │   │   ├── receiver.py    # receiver-observable features
│   │   │   └── registry.py    # FEATURES catalogue, single source of truth
│   │   ├── scoring/
│   │   │   ├── rules.py       # deterministic tier
│   │   │   ├── model.py       # LightGBM train/load/predict
│   │   │   ├── reasons.py     # SHAP -> reason codes
│   │   │   └── combine.py     # final score + band
│   │   ├── evidence/
│   │   │   ├── bundle.py      # assemble + hash chain
│   │   │   ├── render.py      # HTML -> PDF
│   │   │   └── verify.py
│   │   └── api/
│   │       ├── main.py
│   │       ├── routes_assess.py
│   │       ├── routes_network.py
│   │       └── routes_evidence.py
│   ├── tests/
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── ReceiverCheck.tsx
│   │   │   ├── AnalystNetwork.tsx
│   │   │   └── EvidenceStudio.tsx
│   │   ├── components/
│   │   ├── lib/api.ts
│   │   └── App.tsx
│   └── package.json
└── artifacts/                 # generated datasets, trained models, sample PDFs
```

---

## 3. Data model

Written for SQLite, valid for Postgres. See `04-DATA-SPEC.md` for value distributions.

```sql
CREATE TABLE accounts (
    account_id        TEXT PRIMARY KEY,        -- synthetic, e.g. ACC_00001
    psp               TEXT NOT NULL,           -- bank/PSP identifier
    handle            TEXT UNIQUE,             -- UPI-style handle
    display_name      TEXT NOT NULL,           -- payer name as the rail returns it
    opened_at         TIMESTAMP NOT NULL,
    kyc_level         TEXT NOT NULL,           -- FULL | MIN | NONE
    account_type      TEXT NOT NULL,           -- INDIVIDUAL | MERCHANT | BUSINESS
    is_mule           BOOLEAN,                 -- GROUND TRUTH. Training only. Never served.
    mule_role         TEXT                     -- COLLECTOR | LAYER | CASHOUT | NULL
);

CREATE TABLE transactions (
    txn_id            TEXT PRIMARY KEY,
    from_account      TEXT NOT NULL REFERENCES accounts(account_id),
    to_account        TEXT NOT NULL REFERENCES accounts(account_id),
    amount            NUMERIC(14,2) NOT NULL,
    ts                TIMESTAMP NOT NULL,
    channel           TEXT NOT NULL,           -- UPI | IMPS | NEFT
    purpose_code      TEXT,
    is_fraud_proceeds BOOLEAN                  -- GROUND TRUTH. Training only.
);
CREATE INDEX idx_txn_to_ts   ON transactions(to_account, ts);
CREATE INDEX idx_txn_from_ts ON transactions(from_account, ts);

CREATE TABLE counterparty_claims (
    claim_id          TEXT PRIMARY KEY,
    order_ref         TEXT NOT NULL,           -- receiver's own order/trade reference
    claimed_name      TEXT NOT NULL,           -- who the receiver believes they are dealing with
    claimed_handle    TEXT,
    expected_amount   NUMERIC(14,2),
    declared_purpose  TEXT,
    created_at        TIMESTAMP NOT NULL
);

CREATE TABLE assessments (
    assessment_id     TEXT PRIMARY KEY,
    subject_type      TEXT NOT NULL,           -- ACCOUNT | RECEIVER_CHECK
    subject_ref       TEXT NOT NULL,
    order_ref         TEXT,
    score             INTEGER NOT NULL,        -- 0-100
    band              TEXT NOT NULL,           -- ACCEPT | CAUTION | BLOCK
    reason_codes      TEXT NOT NULL,           -- JSON array
    feature_snapshot  TEXT NOT NULL,           -- JSON, for reproducibility in evidence
    model_version     TEXT NOT NULL,
    created_at        TIMESTAMP NOT NULL
);

CREATE TABLE evidence_bundles (
    bundle_id         TEXT PRIMARY KEY,
    order_ref         TEXT NOT NULL,
    record_hashes     TEXT NOT NULL,           -- JSON array of per-record SHA-256
    chain_hash        TEXT NOT NULL,           -- SHA-256 over the ordered hash list
    signature         TEXT,                    -- Ed25519 over chain_hash
    generated_at      TIMESTAMP NOT NULL,
    pdf_path          TEXT
);
```

**Critical rule:** `accounts.is_mule` and `transactions.is_fraud_proceeds` are ground-truth
labels for training and evaluation only. They must never be readable through any API route.
Add a test that asserts this — `tests/test_no_label_leakage.py`.

---

## 4. Feature engineering

Full catalogue with formulas is in `04-DATA-SPEC.md` §5. Design rules here:

1. **One registry.** `features/registry.py` holds a `FEATURES` list of dataclasses:
   `name, group, dtype, compute_fn, reason_code, direction, plain_english`.
   Training, serving, and the reason-code layer all read this list. Never hardcode a feature
   name in two places.
2. **Two feature sets, one pipeline.**
   - `ACCOUNT_FEATURES` — everything, used for bank-side / analyst assessment.
   - `RECEIVER_FEATURES` — strict subset computable from what a receiver legitimately observes.
     No graph-wide structure, no other accounts' histories.
   The receiver model must be trained only on `RECEIVER_FEATURES`. Training the receiver model
   on graph features and then serving it a subset is the single most likely silent bug in this
   project. There is a test for it.
3. **Windowing.** All temporal features take an explicit `as_of` timestamp. Never use "now".
   This makes evaluation reproducible and prevents look-ahead leakage.
4. **Precompute where possible.** Betweenness centrality and community detection are computed
   in a batch job and cached in a feature store table. Request-time computes only local
   features (ego-network, 2 hops max).

---

## 5. Scoring design

Three tiers, combined:

### Tier 0 — Hard rules (deterministic, always run, cannot be overridden by the model)
```
IF name_match_score < 0.40                       -> +35, code THIRD_PARTY_SENDER_SEVERE
IF distinct_senders_for_order >= 3               -> +25, code SPLIT_PAYMENT
IF sender_account_age_days < 3 AND amount > 25000 -> +20, code NEW_ACCOUNT_HIGH_VALUE
IF kyc_level == 'NONE'                            -> +15, code WEAK_KYC
```
Rules exist so that the demo still works if the model fails to load. Ship rules first.

### Tier 1 — Model
LightGBM binary classifier, `predict_proba` → 0–1. Scaled to 0–100 and blended:

```
final_score = clamp(0, 100, round(0.65 * model_score + 0.35 * rule_score))
```

Both weights live in `config.py`. Do not scatter magic numbers.

### Tier 2 — Bands
```
0  – 39   ACCEPT   green
40 – 74   CAUTION  amber   "proceed with extra verification"
75 – 100  BLOCK    red     "do not accept without independent confirmation"
```
Thresholds are configurable and the UI exposes a slider so judges can watch precision and
recall move. That interaction is a scoring moment — build it.

### Reason codes
SHAP values ranked by absolute contribution; take the top 5 with |contribution| above a floor;
map each to its `plain_english` string from the feature registry. Never show a raw feature name
to a receiver-side user.

Example output:
```json
{
  "score": 82,
  "band": "BLOCK",
  "reasons": [
    {"code":"THIRD_PARTY_SENDER_SEVERE","text":"The payer's name does not match the person you are dealing with. This is the most common cause of account freezes.","weight":0.31},
    {"code":"RAPID_DRAIN","text":"Money that reaches this account usually leaves within minutes.","weight":0.24},
    {"code":"HIGH_FAN_IN","text":"This account received money from 41 different people in the last 24 hours.","weight":0.19}
  ]
}
```

---

## 6. Evidence integrity

No blockchain. Use this and describe it accurately:

1. Collect the record set for an `order_ref`: counterparty claim, every assessment, the
   observed transaction, and any user-uploaded proof.
2. Canonicalise each record to sorted-key JSON, UTF-8, no whitespace.
3. `record_hash = SHA256(canonical_json)`.
4. Order records by `created_at`, then `chain_hash = SHA256(concat(record_hashes))`.
5. Sign `chain_hash` with an Ed25519 key generated at first run; ship the public key in the PDF.
6. `POST /v1/evidence/{id}/verify` recomputes and compares.

When a judge asks whether it is blockchain: *"No. It is a signed hash chain — the same integrity
guarantee for this use case, without needing a distributed ledger or its cost."* That answer
scores better than saying blockchain.

---

## 7. Privacy and data handling

Build these in from hour one; retrofitting costs more than doing it.

- No Aadhaar, PAN, full account numbers, or government IDs anywhere in the schema — synthetic
  or otherwise. Handles and display names only.
- Names are compared, never stored raw in `assessments`. Store `name_match_score` and a salted
  hash, not the string.
- The receiver-side check accepts only information the user already has about their own
  transaction. There is no lookup-by-person capability, and there must not be one.
- `feature_snapshot` in `assessments` stores numeric features only.
- One-line data-retention statement on the UI: assessments are kept so evidence bundles remain
  verifiable; nothing is shared with third parties.

---

## 8. Testing requirements

Tests are a visible quality signal. Judges have explicitly rewarded hackathon projects that
shipped real test suites. Target **35–50 tests**, all fast.

Required:
- `test_no_label_leakage.py` — no API response contains `is_mule` or `is_fraud_proceeds`
- `test_receiver_feature_isolation.py` — receiver model's feature list is a strict subset of
  receiver-observable features
- `test_topologies.py` — each generator produces the structural property it claims
  (fan-in generator actually creates high fan-in, etc.)
- `test_features_deterministic.py` — same input + same `as_of` gives identical features
- `test_rules.py` — each Tier-0 rule fires exactly when specified
- `test_reason_codes.py` — every assessment returns ≥1 reason; no raw feature names leak
- `test_evidence_chain.py` — tampering with any record breaks verification
- `test_api_contract.py` — response shapes match `05-API-SPEC.md`
- `test_latency.py` — p95 assessment under 500 ms on the demo dataset

---

## 9. Performance budget

| Operation | Budget | Strategy |
|-----------|--------|----------|
| Receiver assessment | p95 < 500 ms | Local features only; model loaded once at startup |
| Account assessment | p95 < 1.5 s | Cached global features; ego-network ≤2 hops |
| Network subgraph API | < 800 ms | Cap at 300 nodes, server-side truncation with a flag |
| Evidence PDF | < 10 s | Template pre-rendered; WeasyPrint called once |
| Full dataset generation (10k accounts) | < 60 s | Vectorised numpy, no per-row Python loops |
| Model training | < 90 s | LightGBM, 300 trees, early stopping |

---

## 10. Configuration

Everything tunable lives in `config.py` and is overridable by environment variable:

```python
SCORE_WEIGHT_MODEL      = 0.65
SCORE_WEIGHT_RULES      = 0.35
BAND_CAUTION_THRESHOLD  = 40
BAND_BLOCK_THRESHOLD    = 75
NAME_MATCH_SEVERE       = 0.40
NAME_MATCH_WARN         = 0.70
MAX_SUBGRAPH_NODES      = 300
EGO_NETWORK_HOPS        = 2
MODEL_VERSION           = "prahari-lgbm-v1"
```

No magic number appears anywhere else in the codebase. There is no test for this, but a judge
reading your source will notice.
