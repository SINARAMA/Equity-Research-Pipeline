# Scoring — Factors, Rubrics, Risk Class and Comparison

Read in full before scoring.

1. Probability-weighted return framework
2. **Factor E — Expected return / asymmetry (70%)** — absorbs S's receptivity via `c` and M's trend via the growth paths (v33)
3. *(Factor M — dissolved v33. See SKILL.md rule 206.)*
4. **Factor Q — Durability, terminal & structural risk (30%)** — absorbs the survivability ladder (v31)
5. *(Factor S — dissolved v33. See SKILL.md rule 205.)*
6. Governance & insiders — reported, UNSCORED
7. Anti-double-counting map
8. Interpretation and Risk Class
9. Comparison mode

> **Score = 0.70E + 0.30Q** (owner-set 2026-08-29, v33). **Two scored factors.** Three questions that were once factors are now inputs to the valuation, each moved into the units the valuation is built from: **realization** sets the convergence fraction `c` (v31); **sentiment** sets `c`'s receptivity axis (v33, rule 205); **operating momentum** sets the scenario growth paths, the year-1 anchor's width and bias, and a cap on E (v33, rule 206). The survivability ladder sits in Q. **The price path is scored nowhere — the owner reads the 10-year chart himself.**

**Anchor tables are read as continuous piecewise-linear functions**, never as lookups. **One decimal throughout.**

**The anchor tables are compressed at the negative end because this profile is long-only.** Below 4.0 the only actionable message is "do not buy," so resolution there would be wasted. A score of 1.0 and a score of 3.0 mean the same thing in practice.

**Factor E is computed end to end. Factor Q is a stated judgment** — anchor descriptions, explicit gates, and a mandatory sentence naming the evidence. Earlier versions gave the judged factors weighted sub-formulas; those formulas did not discipline the judgment, they decorated it. The judgment is unchanged; the false precision is gone.

---

## 1. Probability-Weighted Return Framework

> **PW Intrinsic Value = Σ (scenario probability × locked scenario intrinsic value)**
> **PW Intrinsic Return = (PW Intrinsic Value ÷ current price) − 1**

> **Holding-period total returnᵢ = (expected price at horizonᵢ + expected distributionsᵢ − current price) ÷ current price**
> **PW Expected Return (6m) = Σ (scenario probability × holding-period total returnᵢ)**

Locked intrinsic values never change because of current price, market reaction, or the resulting expected return. Horizon prices are **not** intrinsic values — they come from the warranted-multiple bridge in SKILL.md.

If probabilities genuinely cannot be defended, write `n/m (probabilities not defensible)`, explain why, and do not manufacture precision.

Identify what evidence lands inside six months: earnings releases, product or customer ramps, regulatory decisions, margin inflections, restructuring milestones, estimate revisions, or a persistent growth trajectory.

State: **Scored horizon: 6 months. Qualitative overlay: 3m / 12m / none — because [specific evidence path].**

### Required scenario table

| Scenario | Probability | Locked intrinsic value | Intrinsic return vs current | Forward metric at horizon | Exit multiple (source) | Expected price at horizon | Distributions | Horizon total return | Probability rationale |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| Bear | | | | | | | | | |
| Base | | | | | | | | | |
| Bull | | | | | | | | | |
| **PW** | **100%** | | | | | | | | |

Every cell filled. One sentence of rationale per scenario, drawn from operating evidence — never from price, and citing the scenario driver; the trend's direction itself now lives in the growth paths (rule 206). **Print the warranted multiple beside the exit-multiple column, and the convergence fraction `c` actually used**, so the base case's convergence is auditable (SKILL.md — `c` is ⅙/⅓/½ on named evidence, never a fixed third since v31).

---

## 2. Factor E — Expected Return / Valuation Asymmetry (70%)

> **E = 0.60 × holding-period return score + 0.25 × intrinsic return score + 0.15 × asymmetry score**

The heaviest factor, and the only one computed end to end from the locked valuation and the ledger probabilities.

### Holding-period expected return (6m)

| PW expected return | Subscore |
|---|---:|
| ≥45% | 10 |
| 35 to <45% | 9 |
| 25 to <35% | 8 |
| 18 to <25% | 7 |
| 12 to <18% | 6 |
| 6 to <12% | 5 |
| 0 to <6% | 4 |
| −10 to <0% | 2 |
| <−10% | 0 |

### PW intrinsic return

| PW intrinsic return | Subscore |
|---|---:|
| ≥60% | 10 |
| 45 to <60% | 9 |
| 35 to <45% | 8 |
| 25 to <35% | 7 |
| 15 to <25% | 6 |
| 5 to <15% | 5 |
| −5 to <5% | 4 |
| −20 to <−5% | 2 |
| <−20% | 0 |

### Asymmetry

> **Asymmetry ratio = (bull intrinsic value − current price) ÷ (current price − bear intrinsic value)**

**The denominator is the locked bear intrinsic value, not the structural floor.** Substituting the structural floor blends the factors and double-counts the same uncertainty. Reconcile the bear *value* instead, per SKILL.md. *(P11.41, v69 — this read ~~the survivability floor~~, a name that reinforced a phantom object: the survivability ladder in §4 is four BALANCE-SHEET tests and takes no per-share value, so there is no survivability floor for anything to substitute. The floor this sentence is about is the growth-free method's **structural floor** (`valuation.md` §3 rule 211), whose consumers are rule 209's bear adequacy test and rule 213's closed defect list — not Factor Q's ladder. The wording is **superseded**; the same file already states the live form at the end of this section, "never a survivability or structural floor".)*

| Ratio | Subscore |
|---|---:|
| ≥4.0x | 10 |
| 3.0–4.0x | 8.5 |
| 2.0–3.0x | 7 |
| 1.5–2.0x | 5.5 |
| 1.0–1.5x | 4 |
| 0.5–1.0x | 2 |
| 0–0.5x | interpolated from the 0.0x anchor — **not flat zero** |
| 0.0x, and any negative ratio (price at or above the locked bull) | 0 |

> **This table is CONTINUOUS THROUGH THE ORIGIN and is interpolated like every other anchor table here (P6.10, corrected v61).** Its bottom row read `| <0.5x | 0 |` — the pre-209b table, which floored the whole band flat at zero. That is **superseded** by rule 209b and by the engine, whose `T_ASYM` is `[(0.0, 0), (0.5, 2), (1.0, 4), (1.5, 5.5), (2.0, 7), (3.0, 8.5), (4.0, 10)]` in `scripts/valuation_model.py`. **At a ratio of 0.30 the old table reads 0.0 and the engine 1.2 — 0.13 of score; at 0.49 the gap is 1.96 subscore points, 0.29 of Factor E.** The flat floor is exactly the discontinuity 209b was written to remove, and a leg reading this table instead of the engine re-creates it.

If price sits above bull value the bull has failed its positioning test and **is re-run** — but from v37 the asymmetry leg is **DEFINED and scored near zero there, not `n/m`** (rule 209b). `n/m` is reserved for `price ≤ locked bear`. See the out-of-range treatment below.

> **The bear side is governed by the adequacy test, SKILL.md rule 209 (v33), which replaced the old cliff at the current price.** Where that test forced a substitution, the denominator is the substituted reference, named. **Where the test's backstop fires — no reference sits below price — asymmetry is `n/m` and its 15% redistributes to the two legs that remain defined:** `E = E_HOLD_NM × holding-period + E_INT_NM × intrinsic`, both from `scripts/constants.py` (rule 214) — derived as `0.60 ÷ 0.85` and `0.25 ÷ 0.85`, never hand-typed.

> **The arithmetic of the alternative, so nobody re-invents it.** Scoring the leg zero instead of redistributing gives `0.60h + 0.25i`, which is **exactly 0.85 × the redistributed score, always.** It is not a judgement about asymmetry at all — it is a flat **15% haircut applied for the offence of having a price outside the modelled range.** On the v33 certification run that was **1.11 points** (7.43 → 6.32); at a true E of 9.0 it is 1.35. And the direction is backwards **on the branch this paragraph is about**: a price below the bear means the market sits under even the pessimistic case, which is *favourable* asymmetry, while zero asserts the worst available reading of a quantity just declared unmeasurable. **(v37: read this paragraph as scoped to `price ≤ bear`, which is the only branch that is now `n/m`. Applying it to the above-bull case — as v34/v35 did — produced rule 209b's discontinuity, because above the bull the quantity is measurable and the low reading is the RIGHT one.)** **Not 10, and not 0.** Ten is the maximum, and awarding a maximum for an undefined quantity precisely where the model has demonstrated it cannot locate a downside inverts what the number means; zero would be a penalty the model has not earned. The quantity is simply unmeasurable, and the memo says so.

### Guardrails

- These anchors measure **opportunity, not safety**. Do not downgrade Factor 1 because a company is risky; risk lives in Factor Q and in the Risk Class. Do not upgrade it because the company is excellent.
- Being below base intrinsic value is not by itself a high score.
- A large bull target does not compensate for a low probability. **A high expected return created by one extreme bull case must be challenged in the adversarial pass by name.**
- Never use analyst price targets as scenario prices unless independently justified.
- **Where the six-month leg and the intrinsic leg point in opposite directions, say so in one sentence.** That divergence is the most useful thing Factor 1 produces: it distinguishes "this trade may work" from "this investment is sound," and the memo should not let the blended number hide it.

**2-point observable:** name the single assumption whose change would move PW expected return by roughly 15 percentage points.

---

### Asymmetry out-of-range treatment

Outside the bear–bull range the asymmetry formula returns a negative number in **both** directions, meaning opposite things — so it is never scored raw. Report **n/m** and re-examine the scenario set. **Both branches now carry the SAME obligation (v18):**

- **Price ≤ bear** → **SUPERSEDED v33 by the adequacy test, SKILL.md rule 209.** The old rule tested the bear against the current price, which put a cliff on an arbitrary boundary — a bear at price + $2 re-ran and then scored 10; a bear at price − $2 scored 10 on a $2 denominator. The test now compares the bear to three references and never mentions price; it catches both cases for the same reason. Kept here as the ledger record of what changed.
- **Price > bull** → **the bull has failed the positioning test. Re-run the bull**, with the same rigour and the same evidence standard. If it survives, **asymmetry is DEFINED and scores at or near zero on the continuous `T_ASYM` (v37, rule 209b)** — it is **not** `n/m`, and its 15% does **not** redistribute. *v18 made the two branches symmetric in their obligation to RE-RUN the bull; v34/v35 then made them symmetric in scoring too, and that was the error. `n/m`'s justification below — "a price below the bear means the market sits under even the pessimistic case, which is favourable" — is written about ONE side. Above the bull the quantity is not unmeasurable; it is measurable and maximally bad, and redistributing its weight onto the two better-scoring legs multiplied E by 1/0.85 exactly when every modelled scenario loses money. Worse, it made F1 non-monotone in the bull: on the POOL pair a bull 0.5% LOWER scored 0.5 HIGHER, and the two acceptance legs landed on opposite sides of an 11.5%-wide dead zone. The gate now checks monotonicity and boundary continuity.* *The sentence that stood here from v18 — "asymmetry = 0" — contradicted 209a(iii) and the conformance-gated code by exactly the 0.85× haircut; both WDC legs flagged it independently, the third consecutive pair to find a live prose/code contradiction of this class (entry #11).*

> **Why this changed.** v17 and earlier made the two branches asymmetric: a price below the bear forced a re-run, while a price above the bull merely set asymmetry to zero and moved on. That is a **systematic bias against expensive-looking quality compounders** — precisely the population where a disciplined analyst is most likely to have modelled the upside too narrowly, and precisely where the framework's own quality, sentiment and recovery factors will be scoring well while Factor 1 drags the total down. The asymmetry was visible in the rulebook independent of any outcome. (Diagnosed on the MSFT backtest, where the market sat 26% above the modelled bull and the rule required nothing.)

**The bull re-run is a specific procedure, not a re-read.** Answer four questions in writing, each with a dated ≤-analysis-date source or an explicit "none found":

1. **Which leg of the bull lattice is capped below what the evidence supports?** Name the leg, its probability and its cap.
2. **What is the most aggressive *defensible* terminal margin and terminal return on capital** — at management's stated ceiling, not above it — and what does the bull become there?
3. **Is any central method excluded, down-weighted or specified in a way that suppresses the bull?** Re-run the bull with the group weighting moved to its most generous defensible setting and print that value beside the locked one.
4. **What would the market have to know that the analysis does not?** Name it concretely — an unmodelled option, a disclosure read differently, a rate the market applies that CAPM does not — or state that no such candidate exists.

**Print the re-run's output beside the locked bull, both values, and say which the verdict rests on.** The locked value does not move unless the re-run surfaces genuinely new *fundamental* information (`valuation.md` §1) — but a reader is entitled to see the most generous defensible case stated in full rather than inferred from a zero.

The denominator is always the **locked bear intrinsic value**, never a survivability or structural floor.

### Within-band placement (all factors)

Band selection carries the evidence burden; placement within a band follows the three-position convention: **bottom (x.0–x.2)** when the evidence barely clears the band's entry test; **middle (x.4–x.6)** when it comfortably fits the band description; **top (x.8 up)** when it presses against the band above but fails one named element of it. The final tenth is judgment and is never defended. **`x` is the band's LOWER bound, and on a band more than one point wide the top position runs from `x.8` to the band's upper edge** *(P11.46, v69 — the convention was written for a band exactly one point wide and every ladder it governs had one until Factor Q's numeric ladder was read against a bottom band THREE points wide: `x` was undefined there, and two legs both judging “comfortably fits the band description” read **0.4–0.6 against 2.4–2.6**, 2.0 points of Q and 0.60 of the Investment Opportunity Score. `x` is fixed here because the convention's own semantics fix it — the bottom position is "barely clears the band's ENTRY test", and a band is entered at its lower edge. The ladder itself is repartitioned at §4 so no band is more than two wide.)*

## 3. Factor M — DISSOLVED (v33)

> **Factor M no longer exists.** It was not independent of E: a business decelerating is *what makes a stock cheap*, so M read the operating trend directly while E read its consequence through the price — r = −0.58 across six delivered memos, which is one fact entering twice with opposite signs, not two facts disagreeing. **On BSX the same observation — growth falling from 22.8% to 7.5% — was charged three times:** in the bear scenario's growth path, in the probability ledger (`+5pp, second consecutive guide cut`), and again as M = 2.0.

**Where its four components went, in full: SKILL.md rule 206.** Acceleration → the scenario growth paths, printed and named. Dispersion → the year-1 anchor's leg width. Estimate revisions → the year-1 anchor's bias term. **Leading-indicator divergence → a cap on E at 6.0**, which is the only component that carried information E did not already have, because it is the thing that falsifies management's guidance — and guidance is E's own anchor.

**Register rows H6 and H7 test whether this was right.** H6: if M's information really was inside E, dissolving it leaves E materially unchanged — six entries, new E differing by >0.5 on ≥2 falsifies it. H7: the cap must behave as a gate, not a hidden weight cut — binding on ≥4 of 6 falsifies it.

## 4. Factor Q — Business Durability, Terminal & Structural Risk (30%)

> **Re-weighted and widened 2026-08-27 (v31, owner-set); re-weighted again v33.** Q rose from 10% to 20% at v31 and **to 30% at v33, where it stands — `Score = 0.70E + 0.30Q`, `W_Q = 0.30` in `scripts/constants.py`, TWO scored factors** *(P6.8, corrected v61: this sentence stopped at “Q rises from 10% to 20%”, a v31 weight that is **superseded** by this section's own heading two lines above it, by `Score = 0.70E + 0.30Q` at the top of this file, and by the engine)*, and becomes the framework's single home for *"can this company be structurally hurt."* It now carries three things: the **economic-spread and moat read** (unchanged, below), the **structural-bear gate** (v29.2), and the **survivability ladder** relocated from the retired Factor R (v31). Risk Class still reads the survivability class directly, unchanged.

> How likely is the business to stay relevant, profitable and defensible if the position must be held to the 12-month maximum?

At **30%** it is the second of the framework's **two** factors *(P6.8, corrected v61: read “At 20% it is the second-heaviest factor”, which is **superseded** — M and S were dissolved in v33, so there is no third or fourth factor for Q to be heavier than)*, reflecting a mild preference for quality compounders temporarily mispriced **and** its role as the only place structural harm is scored.

Anchor the economics numerically. **ROIC = NOPAT after SBC ÷ invested capital *including goodwill and acquired intangibles*** — the capital actually deployed, with acquisition prices charged — for each of the last five fiscal years, against the WACC from the discount-rate table. **Print the five annual spreads and state the period over which the spread has been positive.** Fewer than five listed years → the available years, shortfall stated. An ROIC distorted by a one-off (impairment, tax holiday, restructuring) is normalised and the adjustment named. The **tangible-capital ROIC** (goodwill and acquired intangibles stripped) is printed beside the anchor as disclosure — it may inform placement within the band, never the band.

| Sustained ROIC − WACC | Contribution |
|---|---:|
| >10pp over 5 years | 9–10 |
| 5–10pp | 7–8 |
| 0–5pp | 5–6 |
| **Negative** — weak differentiation, low switching costs, heavy competition, poor capital efficiency or credible structural erosion | **3–4** |
| **Negative** — material secular decline or existential displacement risk | **0–2** |

> **This table is a LOOKUP and is read under the band convention stated in this section's survivability ladder below — half-open `[lo, hi)`, a band owns its lower edge and a value on its upper edge belongs to the band holding larger values. So a spread of exactly 5.0pp reads 7–8, and exactly 0.0pp reads 5–6.** *(P11.39, v69 — the convention at the survivability ladder stated its scope two ways in one sentence, generally over every discrete tier table in this file and then by an enumeration naming only two ladders, and this table is one of the two it did not name. Under one reading exactly 5.0pp is claimed by `5–10pp → 7–8` and under the other by `0–5pp → 5–6`: **2.0 points of Q at mid-band placement, 0.60 of the Investment Opportunity Score**, and the same again at exactly 10.0pp. The scope is now stated at the convention itself and this table is named in it.)*
>
> **RESERVED TO THE OWNER, and a run STATES which reading it took: whether `>10pp` is read strictly, so that a spread of exactly 10.0pp reads 7–8, or as `≥10pp`, so that it reads 9–10.** The convention's outer-row limb — a strict inequality that would leave its endpoint in no band reads as `≥` — was written for the CAP rows of the survivability and Risk Class ladders, and whether it reaches the top row of a judgment-range table is not this pass's to decide (P11.39). **Exactly 10.0pp is therefore the one value in this table with no assigned owner**; where a run lands on it, print both contributions and name the reading the band rests on. Every other value on the line, negative through 10.0pp exclusive, has exactly one owner.
>
> *(P11.46, v69 — the bottom row read ~~Negative | 0–3~~, a band THREE points wide, while the qualitative anchors below partition the same 0–10 quantity as {9–10, 7–8, 5–6, 3–4, 0–2}. The reconciliation rule below makes the NUMERIC band govern and the moat read set placement within it under the three-position convention, and that convention — bottom `x.0–x.2`, middle `x.4–x.6`, top `x.8` up — is written for a band ONE point wide and has no defined `x` on a three-wide one: two legs both judging "comfortably fits the band description" read Q **0.4–0.6 against 2.4–2.6**, up to 2.0 points of Q and **0.60 of the Investment Opportunity Score**, on any company with a negative sustained spread. This section's own basis note says roughly half of firms earn below their cost of capital, so that is the modal branch outside the quality universe. The bottom row is **superseded** by the two rows above, which carry the anchors' own words for the same two bands: the numeric ladder and the anchors are now ONE partition, every band one point wide, and the three-position convention executes on all five. **No threshold in pp is invented to split the negative branch** — the two new rows carry the anchors' own two descriptions of it, word for word, so the reconciliation rule below has two comparable partitions to reconcile instead of one three-wide band and one one-wide pair.)*

*(Basis: the spread measure and its mapping to durability are research — the economic-profit and persistence/fade literature; the 10/5/0 cut-offs are established-practice calibration. On the January-2026 cross-section the aggregate US spread is ≈ +2pp and roughly half of firms earn below their cost of capital, so the typical firm lands at 5–6 and 9–10 is ≈ the top decile.)*

Then weigh the **moat inventory** *(a practitioner synthesis of the competitive-strategy literature, labeled as such)*: recurring demand, pricing power, switching costs, network effects, proprietary data or IP, distribution, brand, scale, ecosystem control, regulatory advantage, customer captivity, supplier dependence, capital intensity, reinvestment runway, balance sheet, capital allocation, technological displacement, AI or platform risk, secular demand risk, and durability of the company's role in its value chain. **Name the mechanisms that explain the measured spread — a moat that does not show in returns is asserted, not evidenced — and the single most credible terminal-risk pathway with its first evidence.**

**Where the company licenses rather than owns its core input**, state who holds the pricing power at renewal and treat that as a bounded moat, not an unbounded one.

**No label-based premium.** Never award points for being a mega-cap, an index constituent, or widely admired. **Reconciliation convention:** where the qualitative anchors below and the numeric band disagree, **the numeric band governs and the moat read sets placement within it** under the three-position convention — top position when the moats read a band higher and the failing element is named; bottom when they read lower. The moat read never moves the band.

**Anchors. 9–10** exceptional economics, fortress finances, multiple reinforcing advantages, minimal credible terminal risk. **7–8** strong and durable with one meaningful vulnerability. **5–6** average-to-good; survivable, no exceptional moat. **3–4** weak differentiation, low switching costs, heavy competition, poor capital efficiency or credible structural erosion. **0–2** material secular decline or existential displacement risk.

> **Structural-bear gate (owner-set 2026-08-27, v29.2) — the surviving half of the retired bear-cause classifier.** Ask the two *structural* limbs of that classifier about the **modeled bear**: **(i) does it rest on a loss of competitive position?** **(iii) does it imply an out-year (yr-3+) consensus cut of more than 20%?** Either limb firing → **cap Factor Q at 6.0**, naming the limb and its evidence. **State the gate triggered or not on every run.**
>
> **Why here, and why only two of the three limbs.** The classifier's third limb — a multiple-only re-base while earnings hold — is not a durability question at all; it is a statement that the business is fine and the *rating* fell, which is now the receptivity axis of `c` (v33, rule 205) and is accounted for there. Limbs (i) and (iii) are durability questions in the plainest sense: one is a moat breach, the other is the market cutting the terminal years. **A bear case whose mechanism is the erosion of the franchise, sitting beside a 9–10 durability score, is an internal contradiction** — and the ROIC−WACC spread cannot catch it, because the spread is backward-looking and the structural bear is precisely the forward-looking claim that contradicts it.
>
> *Evidence: NVO scored **Q = 9.0, its highest factor by a wide margin**, on a thesis whose bear case was a dated patent cliff — the run log records EPV being ruled inadmissible on exactly that ground ("assumes an exclusivity that ends in 2032 lasts forever"). The durability factor and the valuation section were making opposite claims about the same company in the same memo, and nothing in the framework noticed.*

### Survivability cap ladder

Survivability asks one question: **can the company be forced into value-destroying action while wounded** (a balance-sheet test, distinct from the moat and spread read above it in this same factor). **A company that can be forced into a dilutive raise or a fire sale cannot reliably deliver the +10% move, whatever its base rate or catalyst — which is why this ladder caps Factor Q (v31 — relocated from the retired Factor R).** Four tests plus one override; **class = the worst tier any test assigns; `Q_final = min(computed Q, class cap)`** (v31: this ladder caps Factor Q, and its class still feeds Risk Class). All figures pro-forma announced transactions.

> **BAND CONVENTION, STATED ONCE AND GOVERNING EVERY DISCRETE TIER LOOKUP IN THIS FILE. There are FOUR of them and they are named here, exhaustively: (1) this survivability ladder; (2) the Risk Class ladder in §8; (3) the ROIC − WACC contribution table in §4; (4) the Interpretation ladder in §8** *(P11.39, v69 — this sentence stated its own scope two ways: a general half, ~~governing every discrete tier table in this file~~, against an em-dash clause enumerating ~~this ladder and the Risk Class ladder in §8~~ and nothing else. The two halves disagree on exactly the two tables the enumeration omits, and both of them cost score: the ROIC − WACC table gives **0.60 of the Investment Opportunity Score** at a spread of exactly 5.0pp, and under the literal general reading the Interpretation ladder's top row became half-open and a legal score of **10.0 landed in no band at all** — as did 8.9, 7.9, 6.9, 5.9 and 4.9, every one legal under this file's "One decimal throughout". The enumeration is now closed and complete, and both omitted tables are made to tile at their own sites. The two-member enumeration is **superseded**. **The piecewise-linear ANCHOR tables — Factor E's three subscore tables and the asymmetry table — are not tier lookups and are not governed here**: they are interpolated, which this paragraph's own last sentence already distinguishes.)* **Every band is half-open `[lo, hi)`: a band OWNS its lower edge, and the value sitting on its UPPER edge belongs to the adjacent band that holds LARGER values** — which reads the same way on an ascending test (Leverage) and a descending one (Coverage), so there is one rule and not two. Where an outer row is written with a strict inequality that would leave its endpoint in no band (`>4.5×`, `>8×`, `>60%`), read it as `≥`; where an outer row is written to include an endpoint the neighbouring band also claims (`≤20%`), read it as `<`. **These are LOOKUPS, not the piecewise-linear anchor tables — nothing is interpolated between tiers, so a shared endpoint is not a rounding question, it is two different answers.** *Measured: at ND/EBITDA exactly **3.0×** one leg caps Q at **8.0** (tier B) and the other at **5.5** (tier C) — **2.5 points of Q, 0.75 of score.** Under this convention 3.0× is tier C.*

| Test | A | B | C | D |
|---|---|---|---|---|
| Leverage (ND/EBITDA) | net cash or <1.5× | 1.5–3.0× | 3.0–4.5× | >4.5× |
| Coverage (EBIT/interest) | >8× | 4–8× | 2–4× | <2× |
| Maturity funding (≤24-mo maturities vs cash + undrawn committed facilities + run-rate FCF) | covered → pass | — | not covered | not covered AND maintenance-FCF-negative |
| Cash generation (maintenance basis) | maintenance FCF ≥ 0 → pass (disclose where reported FCF is negative on growth capex) | burn, runway >36 mo | burn, 18–36 mo | burn, <18 mo |

Maintenance FCF = OCF − maintenance capex (proxy: D&A, or management-stated maintenance capex; basis stated). Runway = (cash + undrawn committed facilities) ÷ trailing maintenance-burn rate. **IG floor:** an investment-grade issuer rating (≥BBB−/Baa3, agency named, dated) floors the leverage, coverage and maturity tiers at B; a negative watch/outlook is stated beside the floor; the cash test and the override are never floored. **Financial institutions:** the ratio tests are inapplicable — survivability reads regulatory-capital distance above the firm's own requirement and funding stability, judgment with named evidence, same caps. **Override:** covenant-waiver or going-concern language → D regardless. A test inapplicable by construction (no debt → coverage) passes — that is a FACT about the company (no debt implies infinite coverage), and tier A is the right answer to it. **A test that cannot be MEASURED is a THIRD state and is not that one (v67 / P9.60): where the inputs a test needs are not disclosed — undrawn committed facilities, the standing case, which both the maturity-funding test and the runway leg of the cash test consume — the test records `n/m`, ASSIGNS NO TIER, and the class line prints `class X on k of 4 tests measured · j n/m` with each `n/m` test named.** *The ladder distinguished "inapplicable" from "failing" and never from "unmeasurable", so an absence of MEASUREMENT fell through the inapplicable-by-construction clause and was read as tier A. Since class = the worst tier any test assigns and `Q_final = min(computed Q, class cap)`, **a test that assigns no tier cannot assign the worst one, so the cap on Factor Q silently disappeared** — worth up to 4.5 points of Q against a C class, 1.35 of the Investment Opportunity Score at Q's 30% weight — and nothing in the delivered output let a reader tell a genuine tier A from a test that never ran. Naming the state does not invent a cap the evidence does not support: an `n/m` test neither raises nor lowers the class, and what it stops is the absence being invisible.* **Caps: A none / B 8.0 / C 5.5 / D 3.0.** The memo names the binding test in one sentence when the cap binds.

**Anti-double-counting with Factor E:** Q asks whether the business survives and stays relevant; **E asks what the cash flows are worth and how fast the market recognises it.** A fortress compounder with no mechanism inside the horizon now scores high on Q while its *convergence fraction* in E's horizon bridge drops to ⅙ — that separation used to live between two factors and now lives between a factor and an assumption, which is where it belongs. **Never let a structural risk both cut the bear cash flows and cut Q unless it genuinely answers both questions.**

**Required justification:** one sentence naming the moat mechanism, the most credible terminal-risk pathway, and **whether the structural-bear gate fired** (with the limb, if it did).

---

**2-point observable:** the single disclosure or reported metric whose arrival would move this factor by 2 points — a covenant reset, a refinancing, a competitive-displacement datapoint, or a ROIC-spread inflection.

### Post-lock diagnostic

The 52-week-low reading is reported as a post-lock diagnostic, never scored. **⚠ UNRESOLVED 2026-08-31 (P6.14) — OWNER'S CALL, do not decide it in a run.** This sentence and `memo.md`'s delivery-checklist row *“Bear downside triangulated … post-lock 52-week-low diagnostic reported”* require the reading in the memo; the row five below it in that same checklist — *“**No price-path statistic anywhere in the delivered memo** — no base rate, no σ, no drawdown reading, no episode table (v30)”* — and SKILL.md's v30 line (*“no price statistic is delivered”*) forbid it. **A 52-week low IS a price-path statistic, so a leg cannot satisfy both.** State which reading was taken and why.

## 5. Factor S — DISSOLVED (v33)

> **Factor S no longer exists.** The decisive evidence was not the overlap, it was that **S did not discriminate**: across six delivered memos it scored **8.0, 8.0, 8.0, 8.5, 6.8, 6.0** — **three identical** — contributing between 0.60 and 0.85 to a 10-point score. *(v64 / P8.32: this read ~~four identical~~ at both this site and SKILL.md rule 205's copy; the most-common value in the list, 8.0, occurs three times. The spread of 0.25 and the mean contribution of 0.7550 quoted in the next sentence both reproduce from the list exactly as printed, so the list was right and the count was wrong. Three of six names on one value is still a level shift, which is the argument.)* **Its entire spread across six names was 0.25 points.** It was functioning as a constant of roughly +0.76, which is a level shift, not a score. The overlap was real too (r = +0.72 with E, both driven by the same current multiple), but weaker as an argument: S's expectation bar compares the multiple to *its own five-year range* while E compares it to the *warranted* multiple — related, not arithmetically identical the way retired Factor R's measure was.

**Where it went: the receptivity axis of the convergence fraction `c`, SKILL.md rule 205.** All three reads survive intact — the expectation-bar percentile, the reaction-asymmetry read on the last four prints, and the crowding-and-discoverability read including control blocks. They now move the horizon price in the units the valuation is built from, capped at one rung, rather than producing a decorative 0–10 beside it.

**Register row H5 puts the axis on probation.** If it moves `c` the same direction on five of six entries it is as inert as S was, and it is deleted outright rather than kept out of politeness.

## 6. Governance & Insiders — Reported, UNSCORED (owner-set 2026-08-25)

**This factor no longer carries weight in the score (owner-set 2026-08-25).** The evidence base for half of what it used to measure does not exist — selling has essentially no predictive power — and the surviving half, insider buying, has only modest power: too thin to move a decision at any defensible weight. The work below is still performed in full and delivered as its own information section, because it tells the reader whether informed parties corroborate the case. A genuine insider exit or a governance rupture is escalated into the bear case and the probability ledger, where it moves cash flows rather than a decorative weight.

### Insider selling is reported, not scored

The academic literature — Lakonishok & Lee; Jeng, Metrick & Zeckhauser — finds insider *buying* carries modest predictive power while insider *selling* carries essentially none, because selling is dominated by diversification, liquidity, tax and option-expiry mechanics. Earlier versions of this skill applied a severity table escalating on the size and breadth of disposals. That table pointed the wrong way against the evidence.

> **Insider selling is reported factually and carries no score consequence** — unless it constitutes an outright exit: a named officer or founder disposing of substantially all economic exposure, direct and derivative, without a mechanical explanation.

Report it properly, because it is still information the reader wants: who sold, how much, at what price, under what plan, and what they retain. Resolve every material transaction to its cause — discretionary sale, Rule 10b5-1 (with adoption date), tax withholding on vesting, option exercise with a stated expiry, gift or trust transfer. **Where shares are sold to fund a strike price or the tax on a spread, quantify the mechanical portion before describing any residual as discretionary.** Never infer a plan from cadence; never infer motive or knowledge from a sale.

### Insider buying is the half the evidence supports — reported, not scored (heading corrected v28)

**This subsection was headed "Insider buying is scored" from v17 through v27.1, inside a section titled UNSCORED and two paragraphs below "this factor no longer carries weight in the score" — a leftover from before v18 removed the factor, and exactly the class of defect the entries-1–5 retrospective named Group A (found, recorded, and worked around rather than fixed). Nothing here is scored (v28).** Meaningful open-market purchases by informed insiders — CEO, CFO, founder, executive chair — are the half of the *signal* the evidence supports, especially after a drawdown, and are the reason the pass still runs at full standard. **Breadth is distinct from size:** two officers buying independently is stronger evidence than one officer buying twice as much. State how many distinct insiders bought.

### Governance

Dual-class and minority protections, board independence and vacancies, staggered boards, related-party transactions, compensation aligned to per-share value creation, shareholder rights, and the capital-allocation track record. **Where a control structure makes an activist campaign structurally impossible, say so** — the absence of a campaign is then not evidence of shareholder satisfaction.

### Anchors

**9–10** meaningful open-market buying by multiple informed insiders plus strong alignment and clean governance. **7–8** some buying, or clean governance with good capital allocation and no concerns. **5–6** neutral — no buying, unremarkable governance, selling explicable by mechanics. **3–4** notable governance limitations: entrenched control with weak minority protections, misaligned compensation, or a poor allocation record. **0–2** severe governance problems, self-dealing, or a genuine insider exit.

**Required justification:** one sentence stating the buying record and the governance read.

---

## 7. Anti-Double-Counting Map

- Current price vs value → **Factor 1**
- **Whether a credible dated mechanism gets the thesis recognised inside six months → the convergence fraction `c` in E's horizon bridge, NOT a factor** (v31). **Whether the company can be structurally hurt → Factor Q** (survivability ladder + structural-bear gate). **The price path itself is scored nowhere: the owner supplies it.**
- Current KPI direction → **the scenario growth paths in E** (rule 206; §3 above), NOT a factor
- Long-run competitive relevance → **Factor Q** (§4 above: "how likely is the business to stay relevant, profitable and defensible")
- Expectation bar and relative rerating → **`c`'s receptivity axis in E** (SKILL.md rule 205; §5 above), NOT a factor

> *(P11.43, v69 — these three rows read ~~Factor 4~~, ~~Factor 5~~ and ~~Factor 6~~, and no definition of any of those three numbered factors survives anywhere in the corpus: the score has been `0.70E + 0.30Q` on two scored factors since v33, as the top of this file says. This is the anti-double-counting map, whose whole stated job is that every piece of evidence enters the score through EXACTLY ONE mechanism, so half its rows pointed at nothing. The live destinations were already written in this same file — long-run competitive relevance IS Factor Q, the expectation bar IS `c`'s receptivity axis, current KPI direction IS the scenario growth paths — and are now named. Measured on the one routing that is numerically clean: the expectation-bar read is capped at one rung of `c`, worth **0.10 to 0.14 of the Investment Opportunity Score**, and a leg booking it against a numbered factor that does not exist never moves the rung at all. The three dissolved-factor destinations are **superseded**.)*
- Governance and insider buying → **reported, unscored** (a genuine exit or governance rupture escalates into the bear case and the ledger)

**Bear loss magnitude is Factor E's** (probability-weighted, in the asymmetry denominator and both PW legs) **and the Risk Class's** (the plausible-downside test) — it has no factor of its own and never did since v3.

One fact may legitimately touch several factors where each answers its distinct question. Technological disruption weakens Factor Q on both its limbs — the moat read and the structural-bear gate — and it cuts the convergence fraction. That is not double counting: one is what the business is worth, the other is how fast the market agrees. But do not also penalize Factor 1 unless disruption changes the locked scenarios or their evidence-based probabilities.

**Industry and macro get no separate factor.** Route the evidence: secular demand → the scenario growth paths; cyclicality → Durability; barriers to entry → Durability; sector euphoria → `c`'s receptivity axis; industry estimate revisions → the year-1 anchor's bias term; regulation → Durability, or `c`'s mechanism axis, depending on mechanism.

**Estimate revisions are scored once (v33): the year-1 anchor's bias term, and nowhere else.** Their recognition-mechanism reading still informs `c`, as a *choice of rung* rather than a second score. **The old three-way routing — direction to M, mechanism to `c`, decomposition to S — is gone with the factors that received it.**

> **What this map is telling you, and v33 acted on it.** A framework that needs a map to stop its factors double-counting is reporting that the factors are not separable. Three of the original six are now inputs to the valuation instead of scores beside it, and the map shrank accordingly. **The remaining rule is one line: every piece of evidence enters the score through exactly one mechanism, and the memo names which.**

**Idiosyncratic risks formerly priced in the discount rate now land here or in the cash flows** — see `valuation.md` §5 for the routing table. Do not let a risk be modelled in the bear case *and* penalize a factor that does not ask about it.

---

## 8. Interpretation and Risk Class

| Score | Interpretation |
|---|---|
| **≥9.0** | Exceptional; extremely rare |
| **8.0–9.0** | Highly attractive |
| **7.0–8.0** | Attractive |
| **6.0–7.0** | Moderately attractive / selective BUY territory |
| **5.0–6.0** | Roughly balanced / HOLD territory |
| **4.0–5.0** | Unattractive |
| <4.0 | Do not buy — resolution below this point is not meaningful for a long-only book |

**Read under the band convention in §4: half-open `[lo, hi)`, so 8.9 is Highly attractive and 9.0 is Exceptional. The top row is written `≥9.0` because the scale ENDS at 10.0 and there is no adjacent band above it to own that edge.** *(P11.39, v69 — the rows read ~~9.0–10.0 · 8.0–8.9 · 7.0–7.9 · 6.0–6.9 · 5.0–5.9 · 4.0–4.9~~. Under the convention's general half those bands become half-open and a score of **10.0 belongs to no interpretation band** — a value this section's next paragraph says exists, "10/10 is rare" — and neither do 8.9, 7.9, 6.9, 5.9 or 4.9, every one legal under this file's "One decimal throughout". Under the narrow reading they closed and tiled, and nothing in the file said which reading held. The written bands are **superseded** by the form above, which tiles the whole 0–10 line with exactly one owner per value under ONE convention and moves no verdict: 8.9 was Highly attractive and still is.)*

Interpretation anchors, **not automatic rating rules**. A 6.4 can be a BUY where evidence quality is high and downside/recovery excellent. An 8.0 can be a HOLD or small position where the score is driven by upside but the risk class is speculative.

**10/10 is rare.** Small differences are not precision — do not imply 6.2 beats 6.1. **Where the score sits within 0.3 of a band boundary, say so** rather than letting the band do work the number cannot support.

### Risk Class — assigned separately

Ladder: **Low / Medium / High / Speculative.** Class = the **worst tier reached on three tests plus one override**, all from data already retrieved (assigned post-lock at execution step 27; never caps the score):

**Band convention: half-open `[lo, hi)` — stated once at the survivability ladder in §4 and governing this table too (P6.13, v61). At σ exactly 25% the class is Medium; at a plausible downside of exactly 20% it is Medium; at exactly 40% it is High.**

| Test | Low | Medium | High | Speculative |
|---|---|---|---|---|
| Survivability class (Factor Q's ladder) | A | B | C | D |
| Trailing 3-yr annualized σ | <25% | 25–40% | 40–60% | >60% |
| Plausible downside (= the decline implied by the locked bear intrinsic value) | ≤20% | 20–40% | 40–60% | >60% |

**Override:** no positive owner earnings in the trailing twelve months, or fewer than 2 years of public trading history → **Speculative** regardless. Name the binding test in one clause.

**No automatic score cap.** Make the impairment pathway explicit, reflect it in probabilities and in Factor Q, and state position context. A high-scoring speculative idea is a **small-position candidate**. Given this profile's 10% position ceiling, a Speculative name should be framed well below that.

### Evidence disclosure

Replaces the former confidence level. Report **Primitives sourced: n/9** and **Method spread: x%** per SKILL.md, plus one sentence on what those two figures mean for how hard to act. Fewer than 7 of 9 primitives → no numeric score.

---

## 9. Comparison Mode

### Normalization before ranking

- Similarly fresh reporting periods; **no live score ranked against an expired one**.
- Same market date for every price; single reporting currency; FX treatment stated and identical.
- Normalize ADR ratio, share and unit differences, withholding tax.
- Same market-backdrop assumption across all names.
- Economically appropriate valuation bases; each company independently locked.
- Same anchors and the same evidence standard for probabilities.
- Distinguish risk classes explicitly.

Do not force identical growth or margin expectations across industries. **Do not manually alter Factor 1 to "fix" a comparison.**

### Ranking

**Near ties — companies within 0.5 points are tied on score alone.** Separate them by, in order — **one test per rung, taken strictly in order, the first rung that separates them decides (P6.29, corrected v61)**:
1. higher PW holding-period expected return;
2. higher convergence fraction `c` on named evidence;
3. stronger survivability class;
4. more primitives sourced;
5. narrower method spread;
6. more primitives sourced on the catalyst evidence specifically;
7. lower terminal-risk class.

> *Rungs 2–3 and 4–5 were one compound `and` test each until v61 — “higher convergence fraction `c` on named evidence, **and** a stronger survivability class” and “more primitives sourced **and** a narrower method spread”. Where A has the higher `c` and B the stronger class, a compound rung is satisfied by NEITHER name, so it separates nobody and two legs fall through to different later rungs and rank the pair differently. **Ranking two or more stocks is a first-class entry point for this skill**, so a tie-break that does not resolve is a defect in the output, not a detail. The compound form is **superseded**; the order within each split preserves the old ordering.*

**Qualitative override** is allowed only where a factor the arithmetic cannot capture is decisive — a filing rendering a scenario obsolete, a pending binary event making point probabilities misleading, an unmodeled legal discontinuity, or portfolio concentration. Never override silently: state which score would have won mechanically, what fact overrides it, and why the framework does not capture it.

**Portfolio-fit check.** State each name's sector, and flag where adding it would push technology above roughly half the portfolio or any single position above 10%. Three names with the same macro driver are one position, not three.

### Required close

1. explain the largest score differences;
2. rank the companies;
3. state the single biggest reason the ranking could be wrong;
4. make the forced choice:

> **"If I had to buy one today, I would buy X because…"**
