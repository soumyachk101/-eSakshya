# 05 — API Specification

Base URL: `http://localhost:8000`
All routes prefixed `/v1`. JSON in, JSON out. No auth in the hackathon build.

FastAPI generates interactive docs at `/docs` — this is a free demo artifact, make sure the
descriptions and examples are filled in.

---

## 1. Conventions

### Error envelope
Every non-2xx response uses this shape:
```json
{
  "error": {
    "code": "UNKNOWN_HANDLE",
    "message": "No account is associated with this handle.",
    "field": "sender_handle"
  }
}
```

| HTTP | `code` values |
|------|---------------|
| 400 | `INVALID_PAYLOAD`, `AMOUNT_OUT_OF_RANGE` |
| 404 | `UNKNOWN_HANDLE`, `UNKNOWN_ACCOUNT`, `UNKNOWN_ORDER`, `UNKNOWN_BUNDLE` |
| 422 | `VALIDATION_ERROR` (FastAPI default, reshaped by a handler) |
| 500 | `INTERNAL_ERROR` |

### Common types
```
Band       = "ACCEPT" | "CAUTION" | "BLOCK"
Score      = integer 0..100
Timestamp  = ISO-8601 with timezone, e.g. "2026-12-11T09:14:03+05:30"
```

### Reason object
```json
{
  "code": "THIRD_PARTY_SENDER",
  "text": "The payer's name does not match the person you are dealing with.",
  "detail": "This is the most common reason honest receivers get their accounts frozen.",
  "weight": 0.31,
  "severity": "HIGH"
}
```
`severity` ∈ `LOW | MEDIUM | HIGH`. `weight` is the normalised absolute SHAP contribution.

---

## 2. `POST /v1/assess/receiver`

The primary product endpoint. Called before accepting a payment.

### Request
```json
{
  "order_ref": "TRADE-2026-1187",
  "sender_handle": "rk8829@synthpsp",
  "claimed_name": "Rahul Kumar",
  "expected_amount": 85000.00,
  "declared_purpose": "P2P USDT sale",
  "as_of": "2026-12-11T09:14:03+05:30"
}
```

| Field | Type | Required | Notes |
|---|---|---|---|
| `order_ref` | string | ✓ | Receiver's own reference. Groups multiple checks for evidence. |
| `sender_handle` | string | ✓ | UPI-style handle |
| `claimed_name` | string | ✓ | Who the receiver believes they are dealing with |
| `expected_amount` | number | ✓ | > 0 |
| `declared_purpose` | string | ✗ | Free text, max 200 chars |
| `as_of` | timestamp | ✗ | Defaults to server now. Present so demos are reproducible. |

### Response `200`
```json
{
  "assessment_id": "asm_01JQ8M4K2P",
  "order_ref": "TRADE-2026-1187",
  "score": 82,
  "band": "BLOCK",
  "headline": "Do not accept this payment without independent confirmation.",
  "reasons": [
    {"code":"THIRD_PARTY_SENDER","text":"The payer's name does not match the person you are dealing with.","detail":"This is the most common reason honest receivers get their accounts frozen.","weight":0.31,"severity":"HIGH"},
    {"code":"NEW_SENDER","text":"The sending account was opened 2 days ago.","detail":null,"weight":0.22,"severity":"MEDIUM"},
    {"code":"THRESHOLD_SHAPING","text":"The amount appears shaped to stay just under a reporting limit.","detail":null,"weight":0.14,"severity":"MEDIUM"}
  ],
  "next_steps": [
    "Ask the counterparty to pay from an account in their own name.",
    "Do not release goods or funds until the name matches.",
    "This check has been saved. If your account is later frozen, you can generate an evidence bundle for this order."
  ],
  "model_version": "prahari-lgbm-v1",
  "assessed_at": "2026-12-11T09:14:03+05:30"
}
```

**Constraint:** the response never contains raw feature names, raw feature values, or anything
derived from ground-truth labels. `reasons[].text` is always the plain-English string from the
feature registry.

---

## 3. `POST /v1/assess/account`

Analyst / bank-side assessment. Uses the full feature set.

### Request
```json
{ "account_id": "ACC_04412", "as_of": "2026-12-11T09:14:03+05:30" }
```

### Response `200`
```json
{
  "assessment_id": "asm_01JQ8M6X9T",
  "account_id": "ACC_04412",
  "score": 91,
  "band": "BLOCK",
  "reasons": [ /* Reason[] */ ],
  "features": [
    {"name":"median_time_to_drain_s","value":214.0,"contribution":0.28,"group":"temporal"},
    {"name":"fan_ratio","value":37.0,"contribution":0.24,"group":"structural"},
    {"name":"drain_ratio_24h","value":0.97,"contribution":0.19,"group":"temporal"}
  ],
  "model_version": "prahari-lgbm-v1",
  "assessed_at": "2026-12-11T09:14:03+05:30"
}
```

The `features` array is present here (analyst audience) and absent on the receiver endpoint.
That asymmetry is deliberate — do not unify the response models.

---

## 4. `GET /v1/network/{account_id}`

Subgraph for visualisation.

**Query:** `hops` (default 2, max 3), `max_nodes` (default 200, hard cap 300),
`since` (ISO timestamp, optional)

### Response `200`
```json
{
  "root": "ACC_04412",
  "truncated": true,
  "node_count": 200,
  "edge_count": 418,
  "nodes": [
    {"id":"ACC_04412","risk_score":91,"band":"BLOCK","account_type":"INDIVIDUAL","psp":"SYNTH07","is_root":true},
    {"id":"ACC_00913","risk_score":12,"band":"ACCEPT","account_type":"INDIVIDUAL","psp":"SYNTH02","is_root":false}
  ],
  "edges": [
    {"source":"ACC_00913","target":"ACC_04412","amount":48500.00,"ts":"2026-12-10T23:41:02+05:30","channel":"UPI","seconds_to_onward":198}
  ]
}
```

`seconds_to_onward` on the edge is what lets the UI animate the drain. That animation is the
single most effective visual in the demo — a judge sees money arrive and leave in seconds.

Never include `is_mule` on a node. The `risk_score` is the model's output, not the label.

---

## 5. `GET /v1/metrics`

Serves `artifacts/eval.json` for the metrics panel.

### Response `200`
Exactly the eval report shape defined in `04-DATA-SPEC.md` §7.

---

## 6. `POST /v1/metrics/threshold-sweep`

Powers the interactive threshold slider.

### Request
```json
{ "thresholds": [30, 40, 50, 60, 70, 75, 80, 90] }
```

### Response `200`
```json
{
  "points": [
    {"threshold":30,"precision":0.38,"recall":0.94,"f1":0.54,"false_positives":412},
    {"threshold":75,"precision":0.92,"recall":0.61,"f1":0.73,"false_positives":21}
  ]
}
```

Precomputed from the test set at startup; this endpoint does no model inference.

---

## 7. `POST /v1/evidence/bundle`

### Request
```json
{
  "order_ref": "TRADE-2026-1187",
  "include_attachments": true,
  "user_note": "Counterparty insisted on paying from a friend's account."
}
```

### Response `201`
```json
{
  "bundle_id": "evb_01JQ8N2R7Y",
  "order_ref": "TRADE-2026-1187",
  "record_count": 6,
  "chain_hash": "9f2c...a41b",
  "signature": "MEUCIQ...",
  "public_key": "MCowBQYDK2VwAyEA...",
  "generated_at": "2026-12-11T09:31:44+05:30",
  "pdf_url": "/v1/evidence/evb_01JQ8N2R7Y/pdf"
}
```

---

## 8. `GET /v1/evidence/{bundle_id}/pdf`

Returns `application/pdf`. `404` with `UNKNOWN_BUNDLE` if absent.

---

## 9. `POST /v1/evidence/{bundle_id}/verify`

### Response `200` — intact
```json
{
  "bundle_id": "evb_01JQ8N2R7Y",
  "valid": true,
  "chain_hash_match": true,
  "signature_valid": true,
  "records_checked": 6,
  "verified_at": "2026-12-11T09:33:10+05:30"
}
```

### Response `200` — tampered
```json
{
  "bundle_id": "evb_01JQ8N2R7Y",
  "valid": false,
  "chain_hash_match": false,
  "signature_valid": true,
  "records_checked": 6,
  "first_mismatch_index": 3,
  "verified_at": "2026-12-11T09:33:10+05:30"
}
```

Tampering returns `200` with `valid: false`, not an error status. The verification succeeded;
its answer was negative.

**Demo requirement:** add a hidden dev-only route `POST /v1/dev/tamper/{bundle_id}` that mutates
one record. Live-tampering a bundle and watching verification fail is a 20-second demo moment
worth building. Guard it behind `DEV_MODE=true`.

---

## 10. `GET /v1/health`

```json
{"status":"ok","model_loaded":true,"model_version":"prahari-lgbm-v1","graph_nodes":10000,"graph_edges":412887,"dev_mode":true}
```

If `model_loaded` is `false`, the system is running rules-only. The UI must display a visible
banner in that state rather than silently degrading.
