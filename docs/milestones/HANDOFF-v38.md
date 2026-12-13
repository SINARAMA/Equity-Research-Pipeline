# Handoff — stock-analysis v38 → next session

**2026-08-30 · owner: the author · everything below is current as of this file.**
Read this first, then `stock-analysis-runlog.md` **Entry #15** for the full detail. Every file named here is already in `~/Desktop/Claude/` unless marked **NEW**.

---

## 0 · How the owner wants this run

Stated this session, and it governs:

- **Find the problem, implement the solution.** Do not hand back recommendations — build them, test them, and only then report.
- **Reports are short.** Problem → solution → proof. No jargon walls. Assume the report may not be read closely.
- **Ask only when genuinely blocked**, in one clear sentence naming exactly what is needed. Otherwise finish and say *"Ready for the next step. Say go."*
- **"Go" means proceed to the next step without further discussion.** The owner should not have to find the issues or suggest the improvements — do that unprompted.
- **Lose nothing.** Anything found mid-run gets implemented or recorded, never dropped.

---

## 1 · The end goal

**A tool that scores any US-listed company ≥ $10bn on a 0–10 Investment Opportunity Score, calibrated to a long-only six-month horizon — where code does nearly everything deterministically and the LLM is called only for genuine judgment.**

Two properties make it trustworthy, and both are testable:

1. **Reproducibility** — two independent analysts running the same name on the same day land on the same score *by the same route*, not by coincidence. This is what the acceptance test measures.
2. **A shrinking judgment surface** — every run that hits an ambiguity turns it into code, so the tool needs the LLM less over time.

The tool has **failed three acceptance tests** (v33, v34, v36) and every failure was the same species: **manufactured convergence** — two legs agreeing on a score while disagreeing on the inputs beneath it. A cap did it once, an anchor-table floor did it once, an asymmetry-leg boundary did it once. **v38 has not taken the test.**

---

## 2 · The roadmap

| phase | | status |
|---|---|---|
| 1 | Harden the rulebook against the three failure modes | ✅ v33 → v38 |
| 2 | **Arithmetic into code** (rule 217 · `f1_engine.py`) | ✅ v36 proved it — every POOL number reproduced exactly from its own `inputs.json` |
| 3 | **Sourcing into code** (`pipeline/primitives.py` + the exception handler) | 🔶 **built and measured — 16/30 names clean, 24 raises down from 156 — but NOT YET WIRED INTO THE SKILL.** See §3b |
| 4 | **Turn the ratchet** — drive sourcing toward ~90% clean by promoting recurring fixes | 🔄 in progress |
| 5 | **Shrink the judgment surface** — `inputs.json` has **22 chosen cells**; each one moved into code is one fewer place a run can split | ⬜ next after 4 |
| 6 | **Pass the acceptance test** on v38 | ⬜ **the gate to shipping** |
| 7 | Ship as an application | ⬜ |

**Phase 5 is also the answer to the price-lock question.** The lock exists to protect those 22 cells, not the arithmetic. When the count reaches zero the lock is genuinely redundant. Until then it stays — but it is now scoped to **one file** rather than a whole run phase: *price may not be read by any process that writes `inputs.json`; every other process reads it freely.* Sourcing therefore runs unlocked and cached, which is where the speed comes from.

---

## 3 · Where things stand

```
conformance gate            PASS · 17 checks / 12 engine controls (fresh-extract verified)
pipeline/test_consensus.py  11/11
pipeline/test_identity.py   26/26
corpus, 30 names            16/30 zero-raise · 24 blocking raises  (was 156 at harvest)
non-guider raises           JUDGMENT -> 0   (now ENV cache-miss or STRUCTURAL)
```

**Clean (16):** AOS · BSX · CAT · CTAS · GWW · HD · LMT · MUSA · NDSN · ODFL · ORLY · PAYX · PEG · POOL · TSCO · WM

**What v38 added:** rule **197c** (the non-guider anchor — consensus replaces guidance as the forecaster, four mandatory verifications), **C21** (a live self-contradiction on exactly those names — WSO's anchor was overstated ~39%), the **per-share accounting identity** (`EPS × diluted shares == net income`, which unblocked a promotion the gate had refused), a **value-aware promotion gate**, and the **event-driven consensus cache** that makes Alpha Vantage's 25/day limit a non-issue (~6.5 calls/day for 250 names).

---

## 3b · ⚠ THE PIPELINE IS BUILT BUT NOT WIRED IN — read this before planning anything

**`pipeline/primitives.py` and `pipeline/consensus.py` are not part of the skill.** `stock-analysis-v38.skill` ships eight scripts — `constants, drawdowns, edgar, f1_engine, macro, public_px, valuation_model, xbrl` — and the pipeline is none of them. It has been measured against a 30-name corpus and never once run inside a live analysis.

So a leg today is:

| | who does it |
|---|---|
| **Arithmetic** — F1, discount rates, exit multiples, adequacy | **code** — `f1_engine.py`, rule 217 ✅ |
| **Sourcing** — resolving tags, stitching generations, deriving quarters, splits, calendars, exhibits | **still the LLM, by hand** ❌ |
| **Judgment** — the 22 chosen cells in `inputs.json` | LLM ✅ (correct, by design) |

**Consequence: running the MUSA acceptance pair today would test v38'''s RULES, not the new architecture.** Both legs would still source by hand, which is the layer the pipeline exists to remove and where a large share of the v33/v34/v36 divergence lived. The test would still be worth something, but it would not answer the question the last two sessions were built to answer.

**Wire it first. That is step 0 below.**

---

## 4 · THE EXACT NEXT STEP

Four items, in this order. **Step 0 was discovered after the first handoff draft and supersedes it** — the original plan went straight to the backfill and would have tested the wrong thing.

### Step 0 — Wire the pipeline into the skill · THE BLOCKER · do this first

Without it, everything downstream measures the wrong thing.

1. **Ship the modules inside the skill.** Copy `pipeline/primitives.py` and `pipeline/consensus.py` into `scripts/`, alongside `xbrl.py` and `edgar.py` which they already import. Fix the import paths (they currently assume `/home/claude/pipeline/`) and make the cache path relative, not absolute — the same portability defect C1 fixed in `edgar.py`.
2. **Write the rule that makes the layer mandatory.** Every sourcing quantity is read from `primitives`, never hand-derived — the exact wording and force of rule 217, applied one layer up. *Hand-deriving a sourcing quantity is a defect of the same class as restating a constant, whether or not it lands on the same number.*
3. **A `SourcingRaise` stops the row.** It is escalated and logged to `interventions.json` — never improvised around, never silently downgraded. This is rule 199'''s discipline extended to the sourcing layer.
4. **Add the pipeline'''s controls to the conformance gate**, so a run cannot start with a broken sourcing layer. Candidates already proven: POOL FY2025 quarters sum to 580.2 exactly · WDC next FY end resolves to 2027-07-02 · FAST raises and ODFL releases on the identity · CAT and LIN produce zero events.
5. **Re-run `test_consensus.py` (11/11), `test_identity.py` (26/26) and the conformance gate from a fresh extract**, then package **v39**.

**Verification that it actually took:** run one name end to end and confirm the leg paper cites `primitives` for every sourced number, with `interventions.json` written. If the paper still shows hand-stitched tags, the wiring failed.

### Step 1 — Backfill the consensus cache · ~8 API calls · minutes

Four of the five non-guiders in the corpus are **cache misses, not failures**: WSO, COST, GOOGL, JBHT. ROL is already cached and its 197c path runs end to end.

```
for each of WSO, COST, GOOGL, JBHT:
    mcp__Alpha_Vantage_MCP_Server__EARNINGS_ESTIMATES(symbol)   -> consensus.store(sym, "EARNINGS_ESTIMATES", payload)
    mcp__Alpha_Vantage_MCP_Server__EARNINGS(symbol)             -> consensus.store(sym, "EARNINGS", payload)
then:  python3 harvest/probe6.py WSO COST GOOGL JBHT
```

**Expect GOOGL to RAISE on V1** — its FY2026 annual field is 42% off its own quarterly sum. That is the verification working, not a bug. **Watch for a second split-convention case** in GOOGL's estimate history (the July 2022 20:1). Alpha Vantage free tier is **25 calls/day**; roughly 6 were spent on 2026-08-30.

### Step 2 — Tabletop pair #3 on v38's new rules · minutes · no name spent

v38 adds 197c and the identity check and **neither has been tabletop-tested.** The standing order is explicit that this comes before a live pair: *a live pair costs an hour and a clean name; a tabletop pair costs minutes and nothing.* Two blind agents answer a construction quiz from the rulebook alone — no company, no data. Every divergent answer is a defect fixed before step 3.

**Questions the quiz must include** (each is a place where two readers could reasonably diverge):
- On a non-guider, what exactly is the year-1 anchor, and from which four periods?
- The consensus annual field and the sum of its quarters disagree by 6%. What happens?
- The measured surprise bias is +1.2% and the rounding resolution is ±1.9%. What is the anchor?
- A filer has a tagged 2:1 and the identity fails at ratio 1.09. Block or not, and why?
- An identity failure sits 11 years back. Block or not?
- Two names score 6.5; one anchor is `GUIDED`, the other `CONSENSUS`. May they be ranked against each other?

*Prior tabletop pairs found **6 defects inside 20 hand-drafted, reviewed fixes — 30%**. Do not skip this.*

### Step 3 — Standing-order step 2: twin route-(c) acceptance pair on MUSA under v38

Two blind route-(c) legs, same name, same day, same data world — so **any divergence is pure rule ambiguity**, not a route seam. Full discipline: pre-registration stamped before dispatch · contamination grep · conformance gate · both `inputs.json` diffed directly plus the per-input tolerance table · comparison report · run-log entry · Drive backup.

**MUSA is the name** (POOL is spent — entry #13). Ladder after MUSA: **CASY**, then **SPOT last** as the IFRS extension. **Keep the orchestrator third-opinion pass** — five of six findings last round were unreachable by diffing two agents against each other.

**A converged score built on disagreeing inputs is a FAIL (§7 override).** That clause is what caught all three prior failures.

---

## 5 · Also carried (do not lose)

- **Split three over-coarse codes** — `tag.none_found`, `quarters.insufficient`, `annual.insufficient_overlap` each carry two or three root causes, which is why the gate's "resolutions disagree" limb keeps blocking them.
- **`public_px`'s docstring is wrong** — it claims "RAW CLOSE" but the certified feed is split-adjusted, and **the certification never tested a split** (TMUS and PEG neither split in the window). The identity check now guards rule 40c's exposure, but the docstring still lies.
- **BSX route-(a) re-run** under v38 · **M-band recompute** under F6+C5 (POOL's point recorded, not banded).
- **Re-scope the price lock in prose** — the decision is made (§2 above) but not yet written into `SKILL.md`.

---

## 6 · Files

**Already in `~/Desktop/Claude/` — do not re-deliver:**
`stock-analysis-v38.skill` (the current release) · `stock-analysis-runlog.md` · `v38-state-2026-08-30.md` · `consensus-and-identity-2026-08-30.md` · `exception-handler-2026-08-30.md` · `fixture-harvest-2026-08-30.md` · `harvest-addendum-RC4-RC5.md` · `oos-validation-2026-08-30.md` · `oos2-results-2026-08-30.md` · all v36 POOL acceptance files · `pipeline/{primitives,interventions,consensus,test_consensus,test_identity}.py` · `pipeline/state/{interventions,promoted}.json` · `harvest/{probe,probe4,probe6,taxonomy}.py`

**NEW in this handoff — these did not exist in the folder before:**

| | |
|---|---|
| `stock-analysis-runlog.md` | **replaced** — Entry #15 appended (147,705 → 158,615 bytes) |
| `pipeline/state/consensus_cache/ROL.*.json` | the cached ROL consensus + surprise record; reproduces the 197c run with **zero API calls** |
| `harvest/out/*.json` | **the fixture corpus — this is the regression suite.** Every name's raise set is a fixture and the reachability table is the metric the pipeline optimises |
| `HANDOFF-v38-2026-08-30.md` | this file |

**To resume:** the pipeline modules expect `/home/claude/pipeline/` and the v38 scripts on the path. Unzip `stock-analysis-v38.skill` to get `scripts/{xbrl,edgar,f1_engine,constants,...}.py`, which `primitives.py` imports.

---

## 7 · The five things most worth knowing

1. **Select, then verify.** Every instrument that worked this session has this shape — declared document type *then* content check; filed dates *then* the accounting identity; the quarterly sum *then* the annual cross-check. Every instrument that failed inferred identity from a surface pattern (a filename regex, a year-over-year ratio).
2. **A ratio between periods can never identify a split**, because real earnings changes ride on top of the factor. A within-period identity can, because all three facts move together.
3. **Never assert below your resolution.** Two decimals on a $0.25 EPS carries ±2% — the same order as the bias being measured. This bit twice (the consensus bias term, the identity check) and both now carry their resolution explicitly.
4. **Controls earn their keep by failing you.** TMUS, PG, POOL, CAT and LIN each caught a false positive this session before it shipped. Run new instruments against them first, always.
5. **The judgment surface is 22 cells.** That is the number the whole project is driving to zero. Everything else is scaffolding.
