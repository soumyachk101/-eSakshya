# 01 — Product Requirements Document

**Project:** Prahari
**Version:** 1.0 (hackathon scope)
**Theme:** Blockchain & Cybersecurity — Smart India Hackathon 2026
**Edition:** Software (36 hours)

---

## 1. Problem statement

India runs the world's largest real-time payments system. That same speed is the attack
surface. Fraud proceeds move through **mule accounts** — real bank accounts, opened in real
people's names, rented or coerced into laundering stolen money within minutes of it arriving.

The scale is public record:

- In 2025, Indians lost roughly ₹22,495 crore to cyber fraud across ~28.1 lakh complaints,
  a 24% year-on-year rise in complaint volume.
- In the same year, authorities froze about 13.3 lakh mule accounts and deactivated 1.2 million
  SIM cards, recovering ₹5,489 crore.
- A CBI investigation found that 700+ bank branches had opened approximately 8.5 lakh mule
  accounts, many without proper KYC or any initial risk assessment.
- I4C's national suspect registry, launched September 2024, has helped block fraudulent
  transfers worth over ₹8,000 crore.

Every one of those systems is **bank-side and post-hoc**. Two problems remain unowned:

### Problem A — the receiver is blind
A P2P crypto trader, a freelancer taking client payments, a small merchant: none of them can
tell whether incoming money is clean. They accept it. Weeks later a cyber cell traces stolen
funds into their account and places a lien. The receiver is not the criminal — they are the
last honest node in the laundering chain, and they absorb the loss.

### Problem B — lien removal is entirely manual
Once frozen, the account holder must independently reconstruct proof of a legitimate
transaction, identify which cyber cell issued the lien, and pursue it. Most people do not
know the evidence they need until after they have lost it. There is no tool for this.

---

## 2. Users

| User | Context | Primary need |
|------|---------|--------------|
| **P2P trader / small merchant** (primary) | Accepts payments from strangers daily | Screen a sender *before* accepting; keep provable records |
| **Freelancer / gig worker** (primary) | Irregular payers, high third-party payment rate | Same, lower volume, lower technical skill |
| **Frozen-account victim** (primary) | Already has a lien; panicking | Assemble a correct evidence packet fast |
| **Bank / PSP risk analyst** (secondary) | Reviews flagged accounts | Network view + explainable reasons, not a black-box score |
| **Cyber cell investigator** (secondary) | Handles lien and complaint volume | Receive complaints in a consistent, complete format |

The hackathon build targets the three primary users end-to-end and gives the secondary users
a read-only analyst view. Do not attempt full workflows for secondary users.

---

## 3. Goals

**G1 — Pre-acceptance risk signal.** Given what a receiver can legitimately observe about an
incoming payment, return a risk score in under 500 ms with reason codes a non-technical user
understands.

**G2 — Network-level mule detection.** Given a transaction graph, identify accounts that
behave as mules based on structural and temporal signals, not just individual transaction
attributes.

**G3 — Explainability by default.** Every score carries reason codes. No output is ever a bare
number.

**G4 — Evidence capture from the first interaction.** From the moment a user runs a check, the
system is already building the record that would be needed if a lien follows.

**G5 — One-click evidence bundle.** Produce a tamper-evident, complaint-ready PDF containing
the transaction trail, counterparty claims, timestamps, and integrity hashes.

**G6 — Honest false-positive economics.** Report precision, recall, and the operational cost of
a false positive explicitly. A wrongly blocked payment is a real harm and the product must
treat it as one.

---

## 4. Non-goals

Write these on a slide. Judges reward teams that know their own boundaries.

- **Not** a replacement for bank-side mule detection. Complementary vantage point.
- **Not** an identity resolution or people-search tool. Prahari never tries to find out who
  someone is beyond what the payment rail already reveals.
- **Not** connected to live bank, NPCI, or government systems in this build. All integration
  points are defined as interfaces with a mock implementation.
- **Not** a fund-recovery service. It produces evidence; recovery remains with authorities.
- **No** blockchain ledger. Tamper-evidence is achieved with hash chaining and signatures.
- **Not** a real-time interceptor of UPI transactions. It advises the receiver; it does not sit
  in the payment path.

---

## 5. User stories

### Epic A — Pre-acceptance check

**A1.** As a P2P trader, I enter the sender's UPI handle, the claimed counterparty name, and
the expected amount, so that I get a risk score before I release goods or crypto.
*Accept:* Response in <500 ms; score 0–100; at least one reason code; a clear
Accept / Caution / Do-not-accept band.

**A2.** As a trader, I see that the actual payer name does not match the person I am dealing
with, so that I recognise a third-party payment before it burns me.
*Accept:* `THIRD_PARTY_SENDER` reason code fires whenever name-match score < 0.7; explanation
text names this as the single most common cause of account freezes.

**A3.** As a trader receiving one order paid from three different accounts, I am warned about
split payments.
*Accept:* `SPLIT_PAYMENT` fires when ≥2 distinct senders map to one order reference within
the session window.

### Epic B — Network detection

**B1.** As a risk analyst, I submit an account ID and receive a risk assessment derived from
its position in the transaction graph.
*Accept:* Score plus a ranked list of contributing features with their values.

**B2.** As an analyst, I view the sub-graph around a flagged account, so that I can see the
fan-in / fan-out structure visually.
*Accept:* Interactive graph, ≤2 hops, mule-labelled nodes visually distinct, renders <2 s for
200 nodes.

**B3.** As an analyst, I see model performance on a held-out set so that I can judge whether
to trust the score.
*Accept:* Precision, recall, F1, and confusion matrix displayed in the UI, not just in a
notebook.

### Epic C — Evidence

**C1.** As a user whose account has been frozen, I generate an evidence bundle for a past
transaction.
*Accept:* PDF generated in <10 s containing transaction trail, counterparty claim, all check
timestamps, and a SHA-256 chain over the record set.

**C2.** As a user, I can verify that an evidence bundle has not been altered since generation.
*Accept:* A verify endpoint recomputes the hash chain and reports match/mismatch.

**C3.** As a user, my evidence bundle is laid out in the field order a cyber-cell complaint
expects, so I do not have to reformat it.
*Accept:* Section headings map to the standard complaint fields; a reviewer can transcribe it
without asking follow-up questions.

---

## 6. Scope for 36 hours

### Must have (demo fails without these)
- Synthetic transaction network generator with labelled mule topologies
- Graph feature extraction pipeline
- Rule engine (deterministic tier)
- Trained model (gradient-boosted trees) with held-out evaluation
- Reason-code generation
- `POST /v1/assess/receiver` and `POST /v1/assess/account`
- Receiver-facing check screen
- Analyst network graph view with metrics panel
- Evidence bundle PDF + verify endpoint

### Should have (add if ahead of schedule)
- Hindi language toggle on the receiver screen
- Bulk CSV assessment for analysts
- Score threshold slider showing the precision/recall trade-off live

### Will not have (say so out loud)
- Real payment rail integration
- User accounts and authentication (single-session demo mode)
- Mobile app (responsive web only)
- Any live external data source

---

## 7. Success metrics

### Model quality (measured on held-out synthetic data)
| Metric | Target | Why |
|--------|--------|-----|
| Precision at BLOCK threshold | ≥ 0.90 | A false block harms an innocent user |
| Recall at BLOCK threshold | ≥ 0.60 | Catch the majority of clear cases |
| Recall at WARN threshold | ≥ 0.85 | Warnings are cheap; catch the long tail |
| ROC-AUC | ≥ 0.92 | Overall separability |
| Assessment latency (p95) | < 500 ms | Must fit inside a live payment decision |

### Product quality
| Metric | Target |
|--------|--------|
| Reason codes per assessment | ≥ 1 always, ≤ 5 shown |
| Evidence bundle generation | < 10 s |
| Graph render, 200 nodes | < 2 s |

### False-positive economics (put this on a slide)
State the cost model explicitly: at BLOCK precision of 0.90, one in ten blocks is a legitimate
payment delayed. Compare that against the current baseline where the receiver has no signal at
all and absorbs the full loss. The argument is not "we are perfect" — it is "a 10% delay rate
beats a 100% blindness rate, and the WARN tier exists so users keep the final decision."

---

## 8. Risks and mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Synthetic data is too easy; model scores 0.99 and looks fake | Judges lose trust | Inject label noise, overlap legitimate high-velocity merchants with mule patterns, report a realistic AUC and *say* it is synthetic |
| Team over-invests in ML, ships no UI | No demo | ML is capped at 6 hours by `06-BUILD-PLAN.md`; rule engine alone is demo-sufficient |
| Graph library is slow at demo scale | Live demo stalls | Cap demo network at 5,000 nodes; precompute features; never compute betweenness live |
| Judge asks "how is this different from what RBI already does" | Credibility hit | Rehearse the answer in `07-DEMO-SCRIPT.md` §4 |
| Evidence PDF looks amateur | Undercuts the strongest feature | Fixed template, real typography, integrity hashes visible on page 1 |
