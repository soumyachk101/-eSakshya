# Prahari — Build Documentation Package

**Prahari** (प्रहरी, "sentinel") — a receiver-side mule-account risk and evidence system for
India's real-time payment rails.

Built for **Smart India Hackathon 2026**, Blockchain & Cybersecurity theme.
Target: Software Edition, 36-hour build, team of 6.

---

## The one-line pitch

> Before money lands in your account, know if the sender belongs to a fraud network —
> and if your account gets frozen anyway, have the evidence packet ready in one click.

---

## Why this angle (read this before anything else)

Every existing mule-detection system in India works **bank-side**: the bank looks at its own
account and decides if it is a mule. That leaves two gaps nobody covers:

1. **The receiver has zero visibility.** An honest P2P trader, freelancer, or small merchant
   accepts a payment, and only later discovers the money was fraud proceeds. Their account
   gets a lien. They did nothing wrong.
2. **Lien removal is 100% manual.** The victim of the freeze has to reconstruct evidence
   from screenshots, chat logs, and memory, then physically chase the cyber cell that issued
   the lien.

Prahari occupies both gaps. It does **not** compete with bank-side detection — it consumes
the same signal space from the other side of the transaction, and it owns the workflow that
starts after a freeze.

---

## Document index

| # | File | What it covers | Read it when |
|---|------|----------------|--------------|
| — | `README.md` | This index, positioning, guardrails | First |
| — | `CLAUDE.md` | Instructions for Claude Code — conventions, commands, guardrails | Before any coding session |
| 01 | `01-PRD.md` | Problem, users, goals, non-goals, user stories, success metrics | Defining scope |
| 02 | `02-TRD.md` | Stack, data model, feature engineering, model design, eval targets | Technical decisions |
| 03 | `03-ARCHITECTURE.md` | Components, data flow, deployment, scale path | System design |
| 04 | `04-DATA-SPEC.md` | Synthetic data generator spec, mule topologies, feature catalogue | Building the data layer |
| 05 | `05-API-SPEC.md` | Endpoint contracts, request/response schemas, error model | Backend + frontend contract |
| 06 | `06-BUILD-PLAN.md` | Hour-by-hour 36-hour plan, role split for 6 people, cut-lines | Day of the hackathon |
| 07 | `07-DEMO-SCRIPT.md` | 5-minute judge demo, expected questions, SIH criteria mapping | Final 4 hours |

---

## How to use this with Claude Code

1. Create a fresh repo and drop this whole folder in at `docs/`.
2. Copy `CLAUDE.md` to the **repo root** (Claude Code reads root `CLAUDE.md` automatically).
3. Start a session and give it a scoped task, not the whole project:

   ```
   Read docs/04-DATA-SPEC.md. Implement only the synthetic data generator
   described in section 3, plus its unit tests. Do not touch the API layer.
   ```

4. Work milestone by milestone in the order given in `06-BUILD-PLAN.md`. Each milestone in
   that file is written to be a single self-contained Claude Code task.

**Do not** paste the whole package into one prompt and ask for the whole system. It will
produce a plausible-looking skeleton that does not run. One milestone per session.

---

## Hard guardrails (non-negotiable)

These exist because breaking any of them will lose you the round, not just cost you points.

1. **No real bank, NPCI, or UPI data.** You will not get access, and claiming you have it is
   a credibility failure in front of judges who work with these systems. All development and
   demo runs on the synthetic generator in `04-DATA-SPEC.md`.
2. **No scraping of `cybercrime.gov.in` or any government portal.** The public suspect
   repository is a CAPTCHA-protected web form with no API. Building on it is brittle and will
   be the first thing a judge questions. Model it as a *pluggable interface* instead — see
   `03-ARCHITECTURE.md` §6.
3. **No blockchain unless it earns its place.** Do not add a chain to match the theme name.
   Theme fit comes from the cybersecurity half. If you want tamper-evidence on the evidence
   bundle, use a hash chain + signed timestamps and say exactly that — do not say "blockchain".
4. **This is a detection and evidence tool only.** It does not attempt to identify individuals,
   does not scrape social media, and stores no personal data beyond what the user enters about
   their own transaction. Design for this from hour one — see `02-TRD.md` §7.
5. **Never claim to beat bank-side systems.** Position as complementary. If asked directly,
   the answer is: "different vantage point, different signals, designed to feed the same
   registry rather than replace it."

---

## Success definition

The build is a success if, at the end of 36 hours, you can do all four of these live:

- [ ] Generate a fresh synthetic network and show the model finding mule clusters it has
      never seen, with precision and recall numbers on screen
- [ ] Run a receiver-side check that returns a score **and** human-readable reason codes
- [ ] Show the network graph of a flagged account so a non-technical judge sees the shape
      of the fraud
- [ ] Produce a signed evidence PDF for a frozen-account scenario in under 10 seconds
