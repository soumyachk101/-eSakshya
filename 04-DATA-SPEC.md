# 04 — Data Specification

This is the most important document in the package. The quality of the synthetic data decides
whether your model looks credible or looks fake.

---

## 1. Why synthetic, stated properly

You do not have access to bank or payment-rail data. Neither does any other team. Rather than
hiding this, make it a design decision:

> "We built a parameterised generator that reproduces the laundering topologies documented in
> public enforcement records — fan-in collection, layering chains, smurfing, and round-tripping —
> mixed with legitimate high-velocity traffic that is deliberately hard to separate. We report
> our metrics on held-out data from this generator and we label them as synthetic."

That is a stronger position than a team claiming a real dataset they cannot show.

---

## 2. The realism trap

A naive generator makes mules trivially separable. Your model scores 0.99 AUC, a judge asks one
question, and the whole thing collapses.

**Three mandatory difficulty injections:**

1. **Legitimate confusables.** Generate merchant accounts with genuinely high fan-in (a shop
   receives from 200 customers/day) and fast outflow (daily settlement sweep). These look like
   collector mules on fan-in and drain-speed alone. The model must learn to use the combination
   of features, not one.
2. **Label noise.** Flip 2% of `is_mule` labels. Real enforcement labels are imperfect and your
   metrics should reflect that.
3. **Partial mules.** 20% of mule accounts should also carry real personal traffic — because
   real mules are often rented accounts belonging to real people who keep using them.

**Target after injections:** ROC-AUC in the **0.88–0.94** range. If you see 0.99, your generator
is too easy. Go back and increase confusable density. A judge who has worked in fraud will
recognise 0.99 as synthetic-easy immediately.

---

## 3. Generator specification

### CLI
```bash
python -m prahari.datagen.generate \
  --accounts 10000 \
  --mule-fraction 0.04 \
  --victim-fraction 0.08 \
  --merchant-fraction 0.06 \
  --days 90 \
  --label-noise 0.02 \
  --seed 42 \
  --out artifacts/dataset.db
```

Fixed seed is mandatory. You will regenerate this many times and you need reproducible metrics.

### Account population

| Type | Fraction | Characteristics |
|------|----------|-----------------|
| `INDIVIDUAL` normal | ~78% | 5–40 txns/month, salary in, bills/P2P out, stable pattern |
| `MERCHANT` legit | 6% | High fan-in (50–300 senders/day), daily sweep out — **the confusable class** |
| `INDIVIDUAL` victim | 8% | Normal until a fraud event, then one large outbound to a mule |
| `MULE` collector | 1.6% | Extreme fan-in from victims, fast drain to layers |
| `MULE` layer | 1.6% | Mule-to-mule only, short holding time, cross-PSP hops |
| `MULE` cashout | 0.8% | Terminal node, large withdrawals, often ATM/merchant channel |

### Account attributes
- `opened_at` — normal accounts uniform over 1–8 years; mules skewed to last 120 days
  (but 30% of mules must be old accounts, or account age becomes a giveaway feature)
- `kyc_level` — `FULL` 85%, `MIN` 12%, `NONE` 3%; mules over-represented in `MIN`/`NONE`
  but not exclusively
- `display_name` — from a name pool; mule display names must be drawn from the *same* pool
  as everyone else. Never encode muleness into the name string.
- `psp` — 12 synthetic PSP codes; mule layer accounts biased toward cross-PSP diversity

---

## 4. Mule topologies

Implement each as a function in `datagen/topologies.py` returning a list of transactions.

### 4.1 Fan-in collector
```
victim_1 ─┐
victim_2 ─┤
   ...    ├──► COLLECTOR ──► layer_1
victim_N ─┘
```
- N between 15 and 60 victims within a 24–72 hour window
- Individual amounts ₹5,000 – ₹4,00,000, log-normal
- Drain to layer within **90 seconds to 30 minutes** of each credit
- Drain in 1–3 outbound transactions, 92–99% of inflow

### 4.2 Layering chain
```
COLLECTOR ──► LAYER_1 ──► LAYER_2 ──► LAYER_3 ──► CASHOUT
```
- Depth 2–5 hops
- Each hop retains 1–4% (the cut)
- Each hop holds 2–45 minutes
- At least one hop crosses to a different PSP

### 4.3 Smurfing star
```
           ┌──► mule_1 (₹49,000)
SOURCE ────┼──► mule_2 (₹48,500)
           ├──► mule_3 (₹49,500)
           └──► ... 10–40 mules
```
- Individual amounts clustered just below round thresholds
  (₹49,000–₹49,900 / ₹99,000–₹99,900) — this drives the `round_amount_ratio` feature
- All within a 2-hour window

### 4.4 Round-trip / wash cycle
```
A ──► B ──► C ──► A
```
- Cycle length 3–6
- Near-identical amounts, completing within 6 hours
- Purpose: creates apparent transaction history on a fresh account

### 4.5 Dormant burst
- Account with 4–14 months of near-zero activity
- Then 20–200× its historical median volume within 48 hours
- Then dormant again

### 4.6 Legitimate confusables (build these with equal care)
- **High-volume merchant** — 50–300 unique senders/day, single daily settlement sweep at a
  fixed hour, stable day-over-day. Distinguisher: *regularity* and *fixed sweep destination*.
- **Salary disbursal account** — high fan-out to many accounts monthly. Distinguisher:
  monthly periodicity, same beneficiary set.
- **Legitimate P2P trader** — moderate fan-in from strangers, but consistent counterparty
  name matching and no onward rapid drain to a single node.

That third one is your product's own user. If the model flags them, your product is unusable.
Include them and check your false-positive rate on that subgroup specifically.

---

## 5. Feature catalogue

Every feature declares: name, group, whether it is receiver-observable, formula, reason code,
and plain-English text. This table is the source for `features/registry.py`.

### 5.1 Fan-in / fan-out (group: `structural`)

| Feature | Recv? | Formula | Reason code | Plain English |
|---|---|---|---|---|
| `fan_in_24h` | ✗ | count of inbound txns in [as_of-24h, as_of] | `HIGH_FAN_IN` | Received money from many different people in 24 hours |
| `unique_senders_24h` | ✗ | distinct `from_account` in window | `HIGH_FAN_IN` | (same) |
| `unique_senders_7d` | ✗ | distinct senders over 7 days | `SUSTAINED_FAN_IN` | Sustained pattern of many unrelated senders |
| `fan_out_24h` | ✗ | count of outbound txns | `HIGH_FAN_OUT` | Money is being pushed out to many destinations |
| `fan_ratio` | ✗ | `unique_senders_24h / max(1, unique_receivers_24h)` | `COLLECTOR_SHAPE` | Money comes in from many, leaves to very few |

### 5.2 Temporal (group: `temporal`)

| Feature | Recv? | Formula | Reason code | Plain English |
|---|---|---|---|---|
| `median_time_to_drain_s` | ✗ | median seconds from credit to next debit ≥80% of credit | `RAPID_DRAIN` | Money that arrives here usually leaves within minutes |
| `drain_ratio_24h` | ✗ | `outflow_24h / max(1, inflow_24h)` | `FULL_PASSTHROUGH` | Almost everything received is immediately sent onward |
| `dormancy_days` | ✗ | days between account open/last activity and first burst | `DORMANT_BURST` | Account was inactive for months and suddenly became very active |
| `burst_amplification` | ✗ | `volume_24h / median_daily_volume_90d` | `DORMANT_BURST` | (same) |
| `night_activity_ratio` | ✗ | fraction of txns between 00:00–05:00 IST | `ODD_HOURS` | Unusual share of activity late at night |

### 5.3 Network position (group: `network`, precomputed)

| Feature | Recv? | Formula | Reason code | Plain English |
|---|---|---|---|---|
| `layering_depth` | ✗ | max BFS depth of rapid-transfer chain from this node | `LAYERING_CHAIN` | This account sits in a chain that moves money through several hops |
| `in_cycle_k6` | ✗ | participates in a directed cycle of length ≤6 within 6h | `ROUND_TRIP` | Money moves in a circle and returns to where it started |
| `betweenness` | ✗ | normalised betweenness centrality | `NETWORK_HUB` | Acts as a hub that many money paths pass through |
| `community_mule_density` | ✗ | fraction of labelled-suspicious nodes in its Louvain community | `SUSPICIOUS_CLUSTER` | Connected to a cluster with known suspicious activity |
| `cross_psp_ratio` | ✗ | distinct PSPs among counterparties / total counterparties | `CROSS_PSP_HOPPING` | Moves money across many different banks |

### 5.4 Receiver-observable (group: `receiver`) — **the differentiator**

These are the only features the receiver model may use.

| Feature | Recv? | Formula | Reason code | Plain English |
|---|---|---|---|---|
| `name_match_score` | ✓ | token-set ratio (rapidfuzz) between `claimed_name` and rail-returned payer name, 0–1 | `THIRD_PARTY_SENDER` | The payer's name does not match the person you are dealing with |
| `is_third_party` | ✓ | `name_match_score < 0.70` | `THIRD_PARTY_SENDER` | (same) |
| `distinct_senders_for_order` | ✓ | count of distinct senders against one `order_ref` | `SPLIT_PAYMENT` | One payment was split across several different accounts |
| `sender_account_age_days` | ✓ | `as_of - opened_at` (rail-exposed or proxied) | `NEW_SENDER` | The sending account is very new |
| `amount_delta_ratio` | ✓ | `abs(actual - expected) / max(1, expected)` | `AMOUNT_MISMATCH` | The amount received does not match what was agreed |
| `psp_mismatch` | ✓ | claimed bank ≠ actual PSP | `PSP_MISMATCH` | Payment came from a different bank than stated |
| `handle_kyc_level` | ✓ | rail-exposed KYC tier | `WEAK_KYC` | Sender's account has limited verification |
| `round_amount_flag` | ✓ | amount within ₹1,000 below a ₹50k/₹1L threshold | `THRESHOLD_SHAPING` | Amount appears shaped to stay under a reporting limit |

### 5.5 Feature hygiene rules

1. Anything derived from `is_mule` or `is_fraud_proceeds` is **not a feature**. It is a label.
   `community_mule_density` uses *reported-suspicious* status from the mock registry, not ground
   truth. Get this wrong and your AUC will be 0.99 for the wrong reason.
2. Every feature must be computable at `as_of` using only data with `ts <= as_of`.
3. Receiver features must not require reading any other account's transaction history.
   Enforced by `test_receiver_feature_isolation.py`.

---

## 6. Train / validation / test split

Split **by account**, never by transaction — otherwise the same account appears in train and
test and your metrics are inflated.

```
train 60% | validation 20% | test 20%, stratified on is_mule, seeded
```

Additionally, hold out **one entire mule network cluster** from training. Evaluate on it
separately and report that number. Being able to say *"the model found a laundering ring whose
structure it had never seen during training"* is the single most persuasive sentence available
in your demo.

---

## 7. Evaluation report

`prahari.scoring.evaluate` writes `artifacts/eval.json`, read by the frontend metrics panel:

```json
{
  "model_version": "prahari-lgbm-v1",
  "dataset": {"accounts": 10000, "transactions": 412887, "mule_fraction": 0.04, "seed": 42, "synthetic": true},
  "overall": {"roc_auc": 0.91, "pr_auc": 0.62},
  "at_block_threshold": {"threshold": 75, "precision": 0.92, "recall": 0.61, "f1": 0.73},
  "at_warn_threshold":  {"threshold": 40, "precision": 0.47, "recall": 0.88, "f1": 0.61},
  "confusion_matrix": {"tp": 244, "fp": 21, "fn": 156, "tn": 9579},
  "holdout_cluster": {"description": "layering ring, unseen in training", "recall": 0.58},
  "false_positive_subgroups": {
    "legit_high_volume_merchant": 0.11,
    "legit_p2p_trader": 0.04,
    "salary_disbursal": 0.02
  },
  "top_features": ["median_time_to_drain_s","fan_ratio","name_match_score","drain_ratio_24h","unique_senders_24h"]
}
```

`false_positive_subgroups` is the block that separates a serious team from a demo. Put it on
screen. It shows you measured the harm your own system can cause.
