# HANDOFF — stock-analysis skill, v59
**Written 2026-08-31. Hand this file to a new chat as the first message.**

---

## READ THIS FIRST — WHAT THE NEW CHAT MUST DO, IN ORDER

**STEP 0 — ASK THE OWNER THE OPEN DECISION.** It is stated in full in §9 below. Do not
start work until he answers it. It is the only thing in this project that is genuinely
his call and not mine.

**STEP 1 — RUN A CHECK-THE-SYSTEM PASS ON v59.** Not a stock run. A pass over the
specification and the code, line by line, looking for anything catchable *without* burning
a two-hour run. Fix what you find, ship the next version, and then **do it again**.

**STEP 2 — REPEAT STEP 1 UNTIL A PASS FINDS NOTHING.** The owner's exact standard:

> *"We have to keep on running until we run it one time and really say, 'Okay, we have
> nothing else to fix, and we fixed nothing in this version. It's the same as the previous
> version,' and only then can we make a new run."*

A version that is **materially identical to its predecessor** — no fixes, no new rules, no
new tests — is the signal. Until then, **do not run an acceptance pair.**

**STEP 3 — ONLY THEN, run the twin blind acceptance pair.**

---

## 1. WHAT THIS PROJECT IS

A **`stock-analysis` skill**: a specification plus a code package that scores any
US-listed company with a market cap ≥ $10bn on a **0–10 Investment Opportunity Score**,
calibrated to a **long-only, six-month horizon**.

The design principle, and the reason the project exists in this shape:

> **Code does everything deterministic. The LLM is called only for genuine judgment.**

Every number that appears in a published analysis must be reproducible by machine. The
model's job is the parts a machine cannot do — reading a filing for meaning, judging
whether a management target is credible, deciding whether two sources actually disagree.

**The gate to shipping is a twin blind acceptance pair.** Two independent legs analyse the
same company from the same specification without seeing each other's work, and their
outputs must agree. It has not passed yet. That is the whole remaining task.

---

## 2. WHERE WE ARE

**Current version: v59.** Shipped and sitting on the Mac at
`/Users/<you>/Desktop/Claude/stock-analysis-v59.skill` (548 KB).

**Verified from the shipped package, not the working tree** (this distinction matters —
see rule 219):

```
consensus     37/37      identity     26/26      envelope     12/12
receptivity   43/43      sources    140/140      regression     5/5
acceptance    21/21      crossrules   11/11
GATE PASS · 38 files byte-identical · C10 / C11 / C12 clean
```

**Acceptance record — six pairs, six failures:**

| Version | Name | Verdict | Cause |
|---|---|---|---|
| v33 | — | FAIL | the CAP manufactured agreement |
| v34 | — | FAIL | the FLOOR manufactured agreement |
| v36 | — | FAIL | boundary |
| v38.2 | MUSA | FAIL | **honest disagreement** — the one legitimate failure |
| v42 | GWW | FAIL | floor-manufactured again |
| v57 | WM (route a) | FAIL | **rulebook price leak** — I wrote WM's live close into the version header, both legs read it at Phase 0 |

Read that table as the project's actual history: **five of the six failures were defects in
my own instrument, not disagreements about the company.**

---

## 3. THE ARCHITECTURE

**Working tree in the cloud session:** `/home/claude/v37/`
(SKILL.md ≈ 257 KB / 1,084 lines · CHANGELOG.md ≈ 243 KB · `references/` · `scripts/` ·
symlinked `pipeline/` and `harvest/`)

**Everything delivered lives on the Mac at:** `/Users/<you>/Desktop/Claude/`

### `pipeline/` — the code that enforces the specification

| File | Role |
|---|---|
| `sources.py` | **The pinned provider registry.** 27 fields, one provider each. `PROVIDERS`, `REGISTRY`, `ROUTE_A_OVERRIDES`, `COMPOSITES`, `REJECTED`, `CERTIFIED_SLUGS`, `SLUG_TRAPS`, `PAGE_MASKED`. Key functions: `pin`, `pin_for_route`, `plan`, `failed`, `audit`, `audit_composites`, `composite_legs`, `beta_providers`, `cite`, `audit_citations`, `is_search_sourced`, `resolve_slug`, `assert_right_report`, `price_bearing`, `page_masked`, `strip_quote_banner`, `assert_clean`, `read_labelled`, `read_short_interest_page`, `rejected`. |
| `consistency.py` | **The release gate, C0–C12.** See below. |
| `crossrules.py` | **C13 — executes the specification against itself.** New in v59. Mandated plans vs pins · rulebook phases vs registry phases · dual-phase pages · page-masking · pinned constructions vs the engine's actual arithmetic. Separates **blocking `problems`** from **non-blocking `decisions`**. |
| `regression.py` | **C11 — release-over-release loss detector.** Diffs the new package against its predecessor; any disappearance fails the build unless the new package carries an explicit deletion marker. |
| `acceptance.py` | **Rule 222.** `compare(leg_a, leg_b)`, `informative()`, `report()`. `HEADLINE_TOL = 0.5`, `RAW_LEG_TOL = 0.05`. |
| `receptivity.py` | **Rule 217c.** Route-conditioned as of v59: `plan(ticker, phase, route)`, with `ROUTE_A_REQUESTS` pointing at FactSet. |
| `primitives.py`, `consensus.py`, `envelope.py`, `interventions.py` | the analytical engine and its supporting machinery. |

### The gate checks

- **C0** vacuity guard — every check declares its denominator against a floor; below the floor is a FAIL, not a pass
- **C1** contradictions · **C2** enumerations · **C3** deletions · **C4** module refs
- **C5** mandated calls — imports in a subprocess with an explicit minimal `sys.path`, asserting resolution *inside the package*
- **C6** packaging · **C7** version · **C8** tree ↔ package byte-identity · **C9** pinned fields
- **C10** composites reconcile the registry against the rulebook
- **C11** regression (via `regression.py`)
- **C12** the Phase-0 version header carries no security price
- **C13** cross-rule contradictions (via `crossrules.py`)

### The build

`v37/scripts/release.sh` is **the only sanctioned build path.** It runs 8 suites → header
check → build → C13 → gate → C11, and `fail()` **deletes the package**. A failed gate
therefore leaves nothing to ship. That is deliberate: v43 shipped a gate that had never
been run against the thing it was gating, and this makes that combination structurally
impossible.

```
scripts/release.sh v60
```

---

## 4. THE RULES

These are load-bearing. Every one of them exists because something broke.

| Rule | What it says |
|---|---|
| **217** | **The engine mandate.** Every published number must reproduce exactly from that run's own `inputs.json` via `f1_engine.run()`. |
| **217b** | **The sourcing mandate.** Named `pipeline/` calls. No admissible alternative route. A raise is **REPORTED**, never hand-sourced around. |
| **217c** | The `c`-axis half-score was a **concession to absence, not a licence**. |
| **219** | **The release gate.** Verified against *that release's own extracted package* — never the working tree. |
| **220** | **The pinned provider registry.** One field, one provider. `sources.failed()` **RAISES** and never falls back. |
| **221** | **The search seam.** The **search SELECTS, the document VERIFIES.** Cite `document_id` + chunk. Never re-run a search to justify a number after the fact. |
| **222** | **The floor fix.** The score is right to floor at 0; the **TEST** was reading the wrong number. Headline when informative, RAW LEGS when pinned. |

**Doctrines that sit above the numbered rules:**

- **§7 override** — *"A converged score built on disagreeing inputs is a FAIL."*
- **Select-then-verify** — the project's core instrument doctrine.
- **"Never assert below your resolution."**

**Vocabulary that has tripped people up:**

- **Factors are E and Q only**, weighted **0.70 E + 0.30 Q**, frozen since v33.
- **F1 and F2 are scored factors.**
- **F7 is a findings-register ID, not a factor.** "F7-floor" = finding #7, *"the FLOOR
  manufactures agreement exactly as the cap does"* (v35).
- **Route (a)** = attended, FactSet via Playwright. **Route (c)** = unattended, public
  sources only.
- **There is no limit on unspent names.** The whole universe is available. Any count you
  see of the form `131/131` is a *test* count, not a name budget.

---

## 5. HOW TO WORK WITH THIS OWNER

Non-negotiable, and the most common way a new chat goes wrong:

- **Find the problem, implement the solution.** Never hand back a list of
  recommendations for him to action.
- **Reports are short: problem → solution → proof.**
- **Ask only when genuinely blocked.** "Go" means proceed.
- **Lose nothing.** Anything found mid-run is either implemented or recorded. Nothing
  gets silently dropped between versions — this has happened, he caught it, and C10 and
  C11 exist because of it.
- Lead with the assessment. If you disagree, say so in the first sentence. State the
  strongest objection before executing. End with a recommendation or a plain statement of
  what you already did — he should never have to derive your actions from your prose.

---

## 6. MISTAKES ALREADY MADE — DO NOT REPEAT THEM

Every one of these cost real time. They are listed so the next chat pays for them once.

1. **The gate was defective (v43)** — C5 imported from the developer's working copy; C6
   globbed a nonexistent directory and passed vacuously; C4 false-alarmed. Fixed by rule
   219 + C0 + C8 + `release.sh` deleting failed builds.
2. **The registry silently dropped Capital IQ from beta.** The owner caught it.
   `valuation.md` §5.4 requires cross-provider averaging, and the spread *sizes the ±0.15
   band*. Capital IQ is not redundant. → v52, `beta_providers()`, and a C1 regression entry
   that blocks the sentence "Capital IQ is redundant" from ever reappearing.
3. **The registry silently dropped Kenneth French.** The owner caught this one too.
   → v53 restored `beta_industry_ff` on a `ken_french` provider, and **C10** was added
   because `audit()` had only ever validated the registry *against itself*.
4. **I claimed Playwright could not drive FactSet.** The owner pushed back and was right —
   the profile persists. → v48 struck the passage and certified the route.
5. **v48's `PRICE_BEARING_PAGES` allowlist failed OPEN** — `cash-flow` carries the quote
   banner too. → v49 inverted the rule. Three sub-bugs surfaced from fixtures: `$[\d,]`
   missed `$ 1,306.30` with a space; a label-only strip left `33.16` behind; `\b` after `)`
   never matches.
6. **I over-claimed "8× faster."** I had compared a *step* to a *whole run*. Measured
   truth: the FactSet pull is ~2.4 min of a ~55 min leg — **4%**.
7. **I wrote WM's live close into the v57 version header** while documenting the WM
   verification, then ran a **price-blind** pair on WM. Both legs read the price at Phase 0.
   **This is what failed the v57 pair.** → C12.
8. **I said v58 "fixed everything"** when it had only added C12. Corrected in v59.
9. **My own test bugs, caught by fixtures:** `open(path,"w")` truncating before the nested
   `read()`; a regex missing `**202d**`; `>= 3 prior periods` conflating a delta with a
   trend; asserting 4-dp values against an unrounded `5/9`.

**The pattern across all nine: the instrument breaks more often than the analysis does.**
That is exactly why the owner's next step is another check-the-system pass and not another
run.

---

## 7. WHAT v59 ACTUALLY FIXED

The WM route-(a) legs found four defects at a cost of two hours. All four are fixed.

**The root cause of two of them was a single conflation of mine: I tagged a FIELD as
post-lock because the PAGE it is read from carries a price.** Those are different things.
A field is post-lock when the **quantity** is price-derived (`current_close`,
`multiple_percentile`). A field is **pre-lock** when the quantity is not price-derived,
*even if the page it is printed on shows a quote* — **beta is not a price.** That page
needs **masking**, not deferral.

The damage: **the entire discount-rate stack was phase-blocked.** `plan(pre_lock)` raised
on `beta_own`, `beta_industry`, `beta_industry_ff`, `erp` and `risk_free` — while the
rulebook builds the discount rate *at Phase 1*, to discount the DCF that produces the lock.
`page_masked()` now carries what `phase` was wrongly carrying.

Fixed in v59:

1. The discount-rate stack plans **pre-lock**.
2. `receptivity.plan()` is **route-conditioned** — 217b mandates the call and rule 220 pins
   route (a) to FactSet; until v59 the mandated call returned a plan that **violated the
   pin**.
3. `assert_clean` is no longer a naive `$`-detector. It now catches the five-year monthly
   P/E series, the 52-week range, the dividend yield, market cap and EV multiples that leg
   A found sailing past it on pre-lock pages — and it **stops false-positiving on
   `$26.275 billion`** in prose.
4. Both dual-phase pages carry a **declared single-read protocol** (`estimate-history` and
   `price-summary`), worth ~4 calls and ~3 minutes per run.

**And the proof the owner asked for:** **C13 replayed against v57 finds eight
contradictions in milliseconds** — including both of the defects that the two legs each
spent about an hour working around by hand. They were catchable by reading the
specification against itself. No run was required. That is the standard the next pass
should hold itself to.

---

## 8. TIMING — WHY THE LAST RUN TOOK TWO HOURS

Obtained from leg A's own post-mortem of its 49 minutes:

| Phase | Calls | Time | Note |
|---|---|---|---|
| Spec read | 30 | 9 min | |
| FactSet pull | 38 | 19 min | **~half wasted** — 8 reader-development and dead-end calls, 6 double-reads caused by my own dual-phase pins |
| EDGAR + macro | 18 | 6 min | 7 were the leg's own crashes on `primitives` return shapes |
| Engine | 17 | 6 min | zero debugging |
| Reasoning | — | 4 min | |
| Writing | — | 5 min | |

**The price-blind wall cost ~2 real minutes out of 49**, and **leg A independently
recommended keeping it.** The owner had wondered whether to drop it; the measurement says
it is not the expense.

**Leg A's estimate for a fresh name on a fixed instrument: 22–25 min cold, 15–18 min warm.**
The owner's stated tolerance is 8–12 min for an F1-only analysis, so there is still a gap
to close — but the gap is instrument waste and double-reads, not the price-blind protocol.

---

## 9. ⚠️ THE OPEN DECISION — ASK THE OWNER THIS BEFORE ANY WORK

**218z row 18 — `term_roic` in an owner-earnings cell. Worth +14.4% of base.**

When the model values a company it forecasts about ten years explicitly and then puts a
single "terminal value" on everything after that. In the explicit years the model uses
**owner earnings** — profit *after* subtracting the money spent on equipment and facilities
(capex). But the terminal value formula uses a *different* measure: **NOPAT**, which is
profit *before* capex. To compensate, the formula subtracts a reinvestment charge
calculated as `growth ÷ term_roic`. **Rule 218z row 18 currently pins `term_roic` to zero.**
Dividing by zero is undefined, so the code treats the reinvestment charge as zero — meaning
**the terminal value assumes the company can grow forever without ever spending another
dollar on trucks, landfills or equipment.** That is obviously wrong, and leg B measured it
at **+14.4% on the base valuation** of WM. The rule's *intent* was right — "don't subtract
capex twice, it's already in the owner-earnings cell" — but the *number zero* is wrong for
this particular engine, because the terminal doesn't use the owner-earnings cell at all.
**What you need to decide: should `term_roic` be set to the company's actual terminal return
on invested capital (so that growth costs something), or should the engine's terminal
formula be rewritten to use owner earnings the way the explicit years do?** Either fixes it;
they are different amounts of work and they change the score by different amounts.
**I did not change this myself because it is a pinned construction, and the whole v40
pinning pass exists to stop pinned constructions moving quietly.** C13 reports it on every
build as an OPEN DECISION and blocks nothing.

The code in question, in `scripts/valuation_model.py`:

```python
nopat_T1 = rev * (1 + g) * s.term_opm * (1 - inp.tax)
reinv    = g / s.term_roic if s.term_roic else 0.0
tv       = nopat_T1 * (1 - reinv) / (r - g)
```

---

## 10. CARRIED, UNRESOLVED

Nothing here blocks a build. All of it is recorded so it cannot be lost.

1. Rule 213's closed list mixes group-level and run-level tests.
2. The Group-2 capital-path choice.
3. The BSX route-(a) re-run.
4. The M-band recompute.
5. `public_px`'s "RAW CLOSE" docstring.
6. The within-row split-convention break (GOOGL, 2022-06-30).
7. V7's 5% tolerance.
8. **The WM legs' 18 conflicts and 25 silences** — catalogued, not yet worked through.
9. **The 90.71% Group-1 / Group-2 method spread** on WM's ROIC−WACC persistence, with no
   admissible test method sourceable. This is the largest known open analytical question.

---

## 11. WHAT THE NEW CHAT NEEDS

**This file is enough.**

Everything else is already on the Mac at `/Users/<you>/Desktop/Claude/`, which a new chat
reaches directly through the device bridge — every `.skill` from v16 to v59, the run log
(26 entries, 223 KB), both WM leg papers, both pre-registrations, every acceptance report,
the source maps, and the connector and paid-plan assessments.

The new chat needs exactly three things:

1. **This handoff file.**
2. **`stock-analysis-v59.skill`** — already on the Mac.
3. **The Mac awake, with FactSet and Capital IQ signed in** — only needed when you get to
   step 3 and actually run a pair. The check-the-system passes need none of it.

**Note on connectors:** there is no API entitlement for FactSet or Capital IQ. Route (a)
drives FactSet **through Playwright on the Mac**, using the signed-in browser profile,
which persists. That route is certified. The FactSet MCP server shown in some sessions is
**not** authorized and is not the route.

---

## 12. THE ONE-LINE SUMMARY

**v59 is clean, the gate is honest, and six acceptance pairs have failed — five of them on
my instrument rather than on the analysis. The owner's instruction is to stop running pairs
until a check-the-system pass finds nothing to fix. Ask him the `term_roic` decision in §9
first, then start passing.**
