# stock-analysis run log

**Canonical copy lives in the connected folder** (`stock-analysis-runlog.md`); Google Drive holds a delivery-time **backup only**, never read as state. Read canonical at Phase 0 — last five entries **and the full hypothesis register**; append at delivery, then overwrite the backup. Retrospective every fifth entry (SKILL.md "Run log"). One entry per run, newest last, **each stating the machine it was written from**. Keep each entry under ~350 words; the corrections list is the part that matters.

---

## Entry #N — TICKER — run date YYYY-MM-DD · **as-of T₀ YYYY-MM-DD** · route (a) agentic / (b) supplied · scope: full / F1 only · written from: <machine> · browser: <platform>

**Marks (min):** pull xx (budget 15) · lock xx (30) · files-in-hand → lock xx · delivery xx (50). Route: connected-folder / manual-attach. **Marks are NOT re-based for the v28 cuts (rule 177) — record them against the v25 budgets so the saving is measurable; three v28 entries are needed before any re-base.** **State the route and scope even though both now default (rule 171): the stamp exists so a non-default run is visible on sight. State the browser platform (rule 172).**
**AND STATE T₀ IN THE HEADER, ON A LIVE RUN AS WELL AS A BACKTEST (v67 / P10.26).** The header stamped route, scope, machine and browser and **not the as-of date**, and its single date was `YYYY-MM-DD`, undefined as between the run date and T₀. T₀ appeared in one place only — the pattern-log line inside the grading block below — and that block is appended **at grading time, which is normally a later session than delivery**, so between delivery and grading a backtest entry was **indistinguishable from a live one** and no as-of violation in it was checkable after the fact. That is not a small gap in the only accumulating state this skill has (SKILL.md, "Run log"): the hypothesis register's counts are computed from these entries, and a count that cannot say which entries were as-of runs is counting two different experiments together. **The two dates are separate fields now and both are always filled: on a live run T₀ *is* the run date, and writing it down is what makes that a claim rather than an assumption** — the same reason rule 171's route and scope stamps survived their own defaults. Where they differ the entry is a backtest and `backtesting.md`'s wall governs every line of it.
**Score line** (v6 weights, v33: **0.70E + 0.30Q** — state `E x.x / Q x.x`, the **convergence fraction `c`, which two receptivity reads moved it, and the score at c = ⅙/⅓/½**, the **measured acceleration and its dispersion**, whether the **leading-indicator cap on E** bound, the **score at the market-implied bear**, and for the first v33 entry the score under both weight versions v5 and v6; **v34 adds:** the **group weights and the 50/50 base value beside them** (rule 213), the **bridge metric system** (207b), **which bear reference bound and on which side** (209a), and where the cap binds, every sensitivity as **capped (uncapped)** pairs): score x.x · verdict · buy price · expiry · primitives n/9 · spread x%.
**Routes that failed → fix:** (source, what happened, what was done, minutes lost)
**Coordinate / selector corrections:** (module, control, position or key sequence)
**Company data quirks:** (statement presentation, non-GAAP definitions, share classes, anything the next run of this name needs)
**Adversarial pass changed:** (what moved, or "rebutted — left standing: …")
**Candidate rule changes:** (one line each, with the evidence sentence)
**Open items:** (anything left unverified, with what would settle it)

---

## Backtest grading block — MANDATORY on every as-of run (v19)

Appended to the entry **at grading time**, which is normally a later session than delivery. Never edit the delivered memo — it is the artifact being graded (`backtesting.md` §5). Fill every row; `n/a` with a two-word reason where genuinely inapplicable.

### 1. Outcome, decomposed

| | Value |
|---|---|
| Measured at | date · x.x of the 6 scored months (state if the horizon is incomplete) |
| Raw return from T₀ | |
| Benchmark over the identical window | |
| **Company-specific residual** | |
| Modelled horizons — bear / base / bull | |
| Cell reality landed nearest, **on the residual** | |
| Cell reality landed nearest, on the raw | |

### 2. Path, not just the endpoint

The 6-month mark is one point on a path the reader could have acted anywhere along. Report: **maximum drawdown from T₀ and its date**; **maximum gain and its date**; whether the price ever traded into the modelled bear range; how much of the total move arrived in the single largest 1–3 session window, and what caused it. **State the best exit available and when** — a call graded only on the endpoint learns the wrong lesson from a path that spent months underwater or delivered everything in two days.

### 3. The money question — answered in the direction the verdict actually ran

- **Verdict was SELL or HOLD:** what did the reader forgo? Give the raw and the residual return from T₀, and the return from the stated buy price if it was ever reached. **State plainly whether the score cost money, and how much.**
- **Verdict was BUY:** did it work at the entry? Give the realised return from the entry price at horizon **and at the best exit**. **Did the exit ladder capture the move** — were T1 (score 5.0, sell half) and T2 (score 4.0, sell rest) reached, on what dates, and did the ladder exit too early, too late or about right?
- **Either way:** compare against simply holding the benchmark over the same window. A verdict that forwent a move which was mostly beta is a different error from one that forwent genuine alpha.

### 4. Did the machinery catch it?

| Mechanism | Fired? | Date | Right direction? |
|---|---|---|---|
| Thesis-breaker 1 / 2 / 3 | | | |
| The **two** 2-point observables — E and Q *(P6.20, v61: read “The three”; M was dissolved in v33, **superseded**)* | | | |
| Score expiry | did it fall before or after the decisive move? | | |
| Downside exit rule (breaker fired → full exit at next open) | would it have exited in time, and at what price? | | |

**A wrong verdict that a breaker would have corrected on schedule is a different failure from one nothing would have caught.** Say which this was.

### 5. Verdict grade

One of: **correct call** · **wrong call, error identified at T₀** · **wrong call, no error identified** · **right call for the wrong reason**. The third and fourth are the ones worth the most; record them without softening.

### 6. Two-key separation

- **Demonstrable at T₀** (arithmetic, scope, an internally asymmetric rule, a process step that tested a proxy) — these may ship as rule changes now.
- **Visible only with hindsight** — these may NOT ship. They go to the pattern log below and wait for a count.
- **Score after all defensible corrections**, and whether it changes the verdict. **Where it does not, say so** — the unexplained remainder is the finding.

### 7. Hypothesis register — score EVERY open hypothesis

Mandatory, and mechanical. For each hypothesis standing in the register at the top of the run log, mark **confirming / refuting / not applicable** against its stated single-entry observable, with the figure that decided it. Record the mark whether or not it flatters the run. Update the register's running count in the same edit.

| # | Hypothesis | Observable on this entry | Figure | Mark |
|---|---|---|---|---|
| | | | | |

**A hypothesis at its refuting threshold is closed and struck.** State any closure and its reasoning.

### 8. Pattern log contribution

One line per entry, so a later retrospective can **count signs rather than argue from anecdote**:

`TICKER · T₀ · verdict · grade · scenario range: too narrow up / too narrow down / bracketed · factor running hot: [none|E|Q|M|S] · factor running cold: [...] · regime tag: [sector, macro driver] · selection: [pre-registered | chosen after seeing the chart]`

---

## Hypothesis register rows — current wording (v27)

| # | Claim | Predicted direction | Single-entry observable | Count | Threshold |
|---|---|---|---|---|---|
| **H1** *(re-specified v27)* | The accounting-return group's bias tracks **how much of a company's economics sits on its balance sheet**, not capex intensity | Group B reads **HIGH** where book capital is a large share of intrinsic value, **LOW** where it is small | **(Group B ÷ Group A) against (invested capital ÷ Group A equity value)** — positively related | **2 confirming** — NVO: IC 40.8% of value → B/A 1.49 · MSFT: asset-light → B/A 0.65 | 8 entries · ≥6 same sign · ≥2 regimes |
| ~~H1-old~~ | ~~over-penalises build-phase companies, trigger capex/revenue ≥1.5×~~ | — | — | **STRUCK v27 — mis-specified.** MSFT and NVO gave opposite signs at the same trigger | — |
| **H2** | The mega-cap beta override sets the discount-rate level too high for the best mega-caps | Score biased **down** for index constituents above ~2% weight | Fundamental beta − own-regression beta, where realised drawdown is milder than the beta implies | **1 confirming** (MSFT) | 8 entries · ≥6 same sign · ≥2 regimes |
| **H4** | The representativeness rule that disqualifies an own-regression beta fires hardest where that regression is most informative — a stock that decoupled from the index | Score biased **down** for decoupled securities | Own-regression β below the industry β **and** benchmark-relative drawdown worse than −50% | **1 confirming** (NVO: 0.35 vs 1.024, −79% relative) | 6 entries · ≥5 same sign |
| ~~H3~~ | ~~Six-month horizon penalises single-print theses~~ | — | — | **CLOSED — refuted analytically** | — |

> **Two hypotheses have now been disposed of analytically rather than by spending entries** (H3 refuted, H1 re-specified). **Check first whether a register row is answerable by reasoning or by one computation before committing eight runs to it** — the register is for claims that genuinely need repeated observation, not for questions nobody has sat down with.
