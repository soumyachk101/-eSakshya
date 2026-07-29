# 07 — Demo Script and Judge Q&A

SIH judging weighs novelty, technical complexity, working prototype, scalability,
cost-effectiveness, and impact potential. This document is built backwards from those six.

Rehearse this five times. Twice with a teammate playing a hostile judge.

---

## 1. The 5-minute demo

### 0:00 – 0:35 · The gap, not the problem
Do not open with fraud statistics. Every team in this theme opens with fraud statistics.

> "Everyone here knows India loses over ₹22,000 crore a year to cyber fraud. So here is the part
> that is not on anyone else's slide.
>
> Every mule-detection system in the country works from inside the bank. But the person who
> actually absorbs the loss is the one who *receives* the money — the P2P trader, the freelancer,
> the small merchant. They accept a payment, and three weeks later a cyber cell traces stolen
> funds into their account and freezes it. They did nothing wrong, and they had no way to know.
>
> Nobody builds for them. We did."

### 0:35 – 1:45 · Live: the receiver check
Screen: `/check`. Scenario A pre-loaded (see §2).

> "This is a trader about to accept ₹85,000 from a stranger. He enters the handle and the name
> of the person he's actually dealing with."

Submit. Score renders.

> "82 — block. And notice it does not just give a number. The payer's name does not match the
> counterparty. The account is two days old. The amount is shaped to sit just under a reporting
> threshold.
>
> That first reason is the important one. Name mismatch — a third-party payment — is the single
> most common reason honest people get their accounts frozen. Our user now knows that *before*
> he releases anything."

Pause on `next_steps`.

> "And this line: the check has been saved. That matters in ninety seconds."

### 1:45 – 3:00 · Live: the network view
Screen: `/analyst`. Enter the flagged account.

> "Same account, seen from the bank's side."

Graph renders. Let the drain animation run.

> "Forty-one senders in twenty-four hours, all draining to two accounts, median holding time
> under four minutes. That is a collector mule, and the shape is visible without reading a
> single number.
>
> Now the honest part."

Open the metrics panel.

> "ROC-AUC 0.91 on held-out synthetic data — and we label it synthetic, because no team in this
> hall has real bank data. At our block threshold: precision 0.92, recall 0.61.
>
> This block here is the one we care about most." — point at `false_positive_subgroups` —
> "Our false positive rate on legitimate high-volume merchants is 11%. We measured the harm our
> own system can do, because blocking an innocent payment is a real cost. That is why we have a
> warn tier as well as a block tier — the user keeps the final decision."

Move the threshold slider. Precision and recall move live.

> "And you can tune where that trade-off sits, per institution."

### 3:00 – 4:15 · Live: the evidence bundle
Screen: `/evidence`.

> "Now the scenario nobody else covers. Suppose he accepted anyway, and three weeks later the
> account is frozen. Today, that person has to reconstruct proof from screenshots and memory,
> then find which cyber cell issued the lien. It is entirely manual.
>
> Because he ran that check, we already have the record."

Generate. PDF appears in under 10 seconds.

> "Transaction trail, counterparty claim, every assessment with its timestamp, laid out in the
> field order a cyber-cell complaint expects. And a SHA-256 hash chain over every record, signed
> with an Ed25519 key.
>
> Which means — " click the tamper button, then verify — "if anyone alters a single record, the
> chain breaks and we can name which one. Record three."

### 4:15 – 5:00 · Close on the seam
> "Three things we deliberately did not do. We did not scrape any government portal — the public
> suspect repository is a CAPTCHA form with no API, and building on it would be dishonest
> engineering. We did not claim access to bank data we do not have. And we did not put a
> blockchain in this to match the theme name — a signed hash chain gives the same integrity
> guarantee at a fraction of the cost.
>
> What we built instead are three clean integration seams — payment rail, suspect registry,
> complaint sink — each one adapter class away from production. And the receiver-side signal is
> most valuable when it is shared across institutions, which is exactly what the national suspect
> registry already does. We are not trying to replace it. We are built to feed it."

---

## 2. Fixed demo scenarios

Seed these with known IDs. Never improvise inputs live.

| # | Scenario | Setup | Expected |
|---|---|---|---|
| **A** | Collector mule | Handle maps to a 41-sender collector, 2 days old, ₹49,500 | Score 78–88, BLOCK, `THIRD_PARTY_SENDER` first |
| **B** | Legitimate trader | Name matches, established account, normal amount | Score 8–20, ACCEPT — proves you do not just flag everything |
| **C** | Ambiguous merchant | High-volume legit merchant, high fan-in | Score 45–60, CAUTION — proves the warn tier is meaningful |

Always demo **B after A**. A system that only ever says "block" is not a system. Showing a clean
accept is what makes the block credible.

Keep a fourth account ready in case a judge asks you to try a different one. Have an answer for
"what if I make one up": *"It returns UNKNOWN_HANDLE — we do not fabricate scores for accounts we
have no data on."*

---

## 3. Slide deck (8 slides, no more)

1. **Title** — Prahari, one-line pitch, team, PS ID
2. **The gap** — one diagram: bank-side detection exists; receiver-side and post-freeze are empty
3. **Solution** — three panels: check, detect, evidence
4. **Architecture** — the diagram from `03-ARCHITECTURE.md` §1, simplified to 6 boxes
5. **How detection works** — three feature groups with one plain-English example each
6. **Results** — metrics table + the false-positive subgroup block + held-out cluster result
7. **Cost and deployment** — per-assessment cost, the three integration seams, the scale table
8. **Impact** — who is protected, at what scale, and what changes if this ships

Slide 6 wins you the round. Slide 7 is what most teams forget. Cost-effectiveness is an actual
SIH scoring criterion and almost nobody puts a number on it — so put a number on it.

---

## 4. Judge Q&A — rehearse every one of these

**"How is this different from what RBI and the banks already do?"**
> Different vantage point. Bank-side systems see one institution's own accounts and decide if
> they are mules. We score from the receiving side, using only signals a receiver can legitimately
> observe, and we own the workflow that starts after a freeze — which nothing currently covers.
> We are designed to feed the national registry, not to compete with it.

**"Where is your data from?"**
> A parameterised generator we wrote, reproducing laundering topologies documented in public
> enforcement records — fan-in collection, layering, smurfing, round-tripping — mixed with
> legitimate high-velocity traffic that is deliberately hard to separate. We report metrics on a
> held-out split and we label them synthetic. Nobody in this room has real bank data, and we
> would rather be accurate about that than impressive about it.

**"Your AUC is 0.91. Is that good?"**
> It is honest. We could have made it 0.99 by generating easy mules. We deliberately added
> legitimate merchants with the same fan-in and drain profile as collector mules, plus 2% label
> noise. The number we actually care about is precision at the block threshold — 0.92 — and our
> false positive rate on legitimate merchants, which is 11% and which we report openly.

**"What if you block a genuine payment?"**
> That is a real harm and we treat it as one. It is why there are three bands, not two. Block is
> tuned for precision. Caution is tuned for recall and leaves the decision with the user. And we
> publish the false-positive rate per subgroup so an institution deploying this can choose its own
> operating point — the slider you saw.

**"Is this blockchain? It is the Blockchain & Cybersecurity theme."**
> No, and we think that is the right call. We use a SHA-256 hash chain with Ed25519 signatures,
> which gives the same tamper-evidence for this use case without a distributed ledger, consensus
> cost, or a chain to operate. Adding a blockchain here would have been decoration.

**"How would this actually get deployed?"**
> Three ways, same API. As an internal risk service a bank or PSP calls. As an SDK a P2P
> platform or exchange embeds at the point of payment acceptance. Or as a citizen-facing web app.
> The three external dependencies are defined as interfaces with mock implementations — each is
> one adapter class from real.

**"What does it cost to run?"**
> Per assessment: local feature computation plus one tree-model inference — sub-500ms, commodity
> CPU, no GPU. At the scale of a mid-size PSP that is a single-digit-rupee-per-thousand-assessments
> order of magnitude on standard cloud. The expensive part of fraud is not detection compute, it
> is the ₹22,000 crore that moves while nobody is looking.

**"Could a fraudster evade this?"**
> Some signals, yes — an attacker who controls the sending account can match names. Which is
> exactly why we do not rely on any single signal, and why the graph features matter: matching a
> name is cheap, but restructuring an entire laundering network's fan-in and drain timing is not.
> And the evidence layer keeps its value regardless of evasion.

**"What is next if you had three months?"**
> Real consortium data through a privacy-preserving exchange, a proper Neo4j backend, drift
> monitoring on the model, and a native Android app — because the users who need this most are on
> phones, not laptops.

---

## 5. Rules for the room

- **The person who built a component demos that component.** Judges ask follow-ups and it shows
  immediately when someone is narrating code they did not write.
- **Never say "we didn't have time."** Say "that was out of scope for this build; here is where
  it sits on the roadmap."
- **If something breaks live, do not apologise twice.** State it, switch to the backup scenario,
  keep moving. Judges have seen a hundred demos break. They notice how you recover.
- **Have the laptop on mains power and hotspot ready.** Venue wifi will fail. Your app must run
  fully offline — it does, and if a judge notices that, say so: *"no external calls, entirely
  self-contained."*
- **When you do not know, say you do not know**, then say what you would do to find out. That
  answer scores higher than a confident guess every single time.
