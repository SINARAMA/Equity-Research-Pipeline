# Data Sources — Phase 0 Requisition Catalogue

Read this at the START of any analysis, before Phase 1. It defines what to ask the person for, in their own vendor's naming, with the exact settings, and what happens if a report cannot be supplied. Terminal-specific mechanics for agentic mode live in §8 (FactSet web), §9 (API complements and their budget), and §10 (Capital IQ as second terminal).

> **Menu paths and report names below are as observed in FactSet's Company Reports and may differ by entitlement or release. Match on CONTENT, not on the exact label** — if a name doesn't appear, describe what the report contains and let the person find it. Where the person corrects a report's name, adopt their name in all future requisitions — the catalogue serves their menu, not the other way around.

---

## 1. The Requisition Rule

> **On receiving a company to analyse, print the retrieval topology and the tailored requisition list as a record, and PROCEED straight to Phase 1. Never ask whether the databases are ready, how to source the data, which terminal or browser to use, which route to take, or which scope to run — all five are settled by standing order (SKILL.md Phase 0-pre, v28).**

**Fixed topology (certified 214/222).** The terminal combination is standing: **FactSet web workstation (primary) + S&P Capital IQ classic (second terminal)**, both in the user's signed-in Chrome; EDGAR, treasury.gov and the Damodaran pages per §9 — **no API connector is part of the topology (v16: Alpha Vantage struck; its free tier gated every series call and cost three retries on one run)**. Print **five** lines before the requisition: **the terminal browser** (name, platform, deviceId) · **the folder-bridge device and its connected folders** · **the verified download destination** (§8 — `~/Downloads` root on the owner's machine, NOT the connected folder) · **`Alpha Vantage: n/25 used this run`** (§8c) · **`Firecrawl: n credits this run`** (§12a). *(P11.31, corrected v69: this read “Print four lines before the requisition” and then enumerated four, which is **superseded** — §12a has mandated the Firecrawl line “in the topology block beside the Alpha Vantage line” on every run since v35, and route (c)'s own block in §11 said “four lines” and named five. The topology block is the receipt the owner reads to see the spend BEFORE it is spent, and two legs were printing blocks of different length for the same run. It is five lines everywhere, and the Firecrawl line is a member of the enumeration, not an aside beside it.)*

> **The terminal browser is the macOS one, selected by platform (owner-set 2026-08-27, v28).** More than one Chrome extension is connected to this account. Call `list_connected_browsers` and drive the entry whose `osPlatform` is `macOS`; **the Windows browser is never driven by this skill.** Select on the platform field — never the display name (user-editable, defaults to connection order) and never the deviceId (changes on extension reinstall). One macOS entry → take it silently. **Zero → a connection failure, and never a fallback to Windows.** Two or more → ask once, the single browser question that is not ceremony. Full rule, and the observed deviceIds for cross-checking only, in SKILL.md Phase 0a. **The only Phase-0 stop is a connection failure** — no macOS browser reachable through the extension, a FactSet or Capital IQ tab landing on a login page, or the folder bridge not bound to the terminal's machine with the download destination verified per §8 (**`~/Downloads` root on the owner's machine — NOT `Downloads/Claude`, and NOT the connected folder**) — one line naming what is missing; the sanctioned fix is binding the session to the terminal's machine and re-verifying that destination. Manual attachment of exports is a one-time fallback after such a stop, disclosed in the evidence line, with the pull budget's +20-minute allowance — **a forced fallback, never the chosen route (b), which v28 stopped offering.**
>
> **Agentic mode.** Where a browser tool with access to the person's data terminal is connected (e.g. Claude in Chrome driving a signed-in FactSet tab from Cowork), the requisition becomes Claude's own retrieval plan: show the person the same list first, then execute the downloads directly, applying the exact standing settings (Values, GAAP, quarters, frequency, currency) at each export dialog. Every retrieved file passes the same receipt checks as a person-supplied one — workbook row count vs extraction, currency verification against a filed figure, placeholder tells — and these matter MORE in this mode, since no second pair of eyes saw the export screen. Pause and ask the person for: anything the terminal will not export, any login or CAPTCHA, any ambiguous export dialog, and any file that fails verification twice. Never navigate beyond the data terminal's own pages; the tab group stays limited to the terminal. Expect the first runs to be supervised — the person corrects settings and report names once, and the corrected sequence becomes the standing plan (a saved shortcut where the browser tool supports it).

A half-run analysis that is later revised is worse than one clean run: assumptions pre-registered against thin data anchor the rerun, and the price-blind lock cannot be honestly re-taken once market data has been seen.

The requisition list must:

1. **Classify the economic profile first**, from fundamentals only — sector, capital intensity, leverage, share structure, whether the company guides. **Do not retrieve price to build the list.**
2. **Name each report with its settings** — window, GAAP/as-reported, quarters, units.
3. **State what each feeds** — the primitive, the factor, or the memo section. A person who knows why a file matters can decide to skip it.
3b. **Tag each line PHASE 1 or POST-LOCK.** Fundamentals, guidance, the beta page and the ratio history are Phase 1; **the price-history narrative and every price level read off the series**, valuation charting, the full snapshot, ownership activity and anything carrying targets or ratings are post-lock *(P11.21, corrected v69: this tag read “price history” — the file — which is **superseded** at rule 182 below and in §3 row 12 for the same reason: the series itself is pinned `pre_lock` and truncated at the prior month-end, and it is the LEVEL that is post-lock)*. Where everything arrives at once, read in that order and open the post-lock set only after the lock line is written.
4. **State the fallback** if unavailable — what the analysis does instead, and what degrades.
5. **Group as Required / Conditional / Skip**, where Conditional is driven by the profile.
6. **Close with the primitives ledger preview** — which of the nine primitives arrive from which file, so the person can see before spending effort whether the 7-of-9 hard gate will clear.
7. **Offer the fast path**: the Required set alone produces a complete scored memo. Conditional items raise specific factor scores from judgment toward computation.

Where the person supplies nothing and asks to proceed anyway, run from public sources and say plainly in the memo which factors are weaker as a result.

---

**The requisition is a retrieval plan, not a request (180).** The person no longer exports by hand; pull the full **Required AND Conditional** sets by default without asking which conditionals to fetch, and add any file that moves a factor from judgment toward computation — each added file states what it feeds. Time is not a binding constraint; relevance is: a file no rule consumes is not retrieved.

**Default additional pulls where the profile fits (181):** Ownership Summary + Activity and short interest (F6 crowding); debt maturity ladder / credit detail (the survivability ladder); Event Calendar next 6 months (dated tripwires for the decisive-evidence term); Deal Summary / precedents (takeout floor); 5-year valuation charting (the actual F6 percentile); last 4–8 quarterly transcripts (guidance-record reconstruction, latest guide); Key Developments (CapIQ).

**The price-blind wall survives the expansion (182).** Everything may be *retrieved* at any time, but the post-lock-tagged set — **the price-history NARRATIVE and every price LEVEL read off the series**, valuation charting, ownership activity, targets/ratings, the full snapshot — is staged and **not opened or parsed** until the lock line is written. Incidental exposure remains disclosed in one line. *(P11.21, corrected v69: this list named the price-history FILE — “post-lock-tagged files (price history, …) are staged and not opened or parsed” — which is **superseded** by the registry. `price_history_10y` and `envelope_close` are both pinned `pre_lock` in `sources.REGISTRY`, and the 217b-mandated Phase-0 envelope test cannot be built any other way: `envelope.envelope_test(shares_outstanding, close, as_of)` consumes the held-aside trailing bar before the requisition is even printed, so a leg that staged the file unopened could not run rule 3b at all. The registry governs, and what this wall fences is the LEVEL, not the file — the pre-lock read is truncated at the prior month-end by `sources.truncate_series(dates, values, at=as_of)`, so nothing pre-lock sees the trailing partial month, and the narrative, the drawdown episodes, the all-time high and every quoted price stay behind the lock line.)*

**Terminal inventory at Phase 0 (176, conformed to 222).** The terminal combination is fixed — FactSet workstation primary, Capital IQ classic second, both signed in before the run and never asked about; the topology check (§1) verifies the connections, and the requisition names which item comes from which terminal. The catalogue is a menu; the fixed topology decides the plan.

## 2. Standing Settings

Apply to every download unless stated otherwise. Restating these each time wastes the person's attention.

| Setting | Value | Why |
|---|---|---|
| Cell values | **Values** | "Data Downloading codes" and "=FDS codes" resolve only inside the Excel add-in; downloaded elsewhere they arrive as formula strings and must be treated as absent data |
| Basis | **GAAP** (not non-GAAP) | Owner earnings starts at CFO and *subtracts* SBC — the largest non-GAAP add-back. A non-GAAP feed has already added back the thing being removed |
| Statement version | **Standardized AND as-reported** | Standardized makes peer and multi-year comparison valid; as-reported carries SBC and ties to the filing |
| Quarters | **25** (max) | 8 for the guidance record, 12 for 3-year normalization, 20 for Factor 5's five-year ROIC spread |
| Price history | **10 years** | Factor Q's survivability context, the bear-value reconciliation's drawdown analogue and the Risk Class σ test need the two worst prior drawdowns *and* their recovery times. A 4-year window silently truncates the last full cycle |
| Valuation charting | **5 years** | `c`'s receptivity axis reads the multiple as a percentile of its own five-year range (v33, rule 205) |

**Currency declaration — mandatory for any non-USD reporter.** The requisition states, per file, the currency the export is expected to arrive in ("fundamentals in EUR — the reporting currency; prices in USD — the listing currency"), and asks the person to flag any file that arrives otherwise. On receipt, verify one known figure per file against a filed number before use. The memo's provenance then carries one reconciliation line: *"Fundamentals EUR (verified: Q2 revenue matches the interim report), prices USD; spot EURUSD X.XX on [date]; conversion applied only at [the per-share value / the market-comparison table]."* Detection by cross-check is the backstop, not the plan — the person should never have to wonder whether the mixed currencies were noticed.

**One download often contains more than expected.** The Financials export returns the income statement, balance sheet and cash flow stacked in a single sheet — clicking each statement separately produces identical files.

---

## 3. The Required Set

**The count is whatever the company needs — never pad or trim to a round number.** Ten is the generic baseline; a leveraged multi-class foreign filer may require thirteen, a simple domestic mid-cap eight. Number the list from 1 to n and say n.

**Name factors by what they measure, never by index.** "Expected return", "durability, terminal & structural risk", "the convergence fraction", "operating momentum", "durability", "sentiment & expectations", "governance & insider buying" — a person deciding whether to fetch a file should not need the scoring rubric open to understand what the file is for.

**Terminal split by data shape (certified from live runs).** FactSet supplies the **four bulk files** — (1) the `Download All Statements` as-reported bundle, (2) Price History daily 10-yr **for the stock and its matched benchmark (**QQQ only where the issuer is IN that index — the Nasdaq-100 — SPY otherwise**; one extra export or one Alpha Vantage series call), opened together**, (3) Estimate History FY+1/FY+2, (4) Surprise History — plus **two on-screen reads** (the Price Summary volatility panel; Segment History Sales/Operating Income by Business and Geographic). **Capital IQ classic (HTML) supplies everything that is a single table**: capital structure & contractual obligations, 5-yr multiples history (the F6 percentile), key developments, short interest, public ownership, investor activism, corporate governance/compensation, the own-regression beta, the guidance page. The transcript comes from FactSet's **Transcripts & Slides** page (slug `transcripts-events`, certified 2026-08-25), the Treasury yield from the treasury.gov daily feed (`scripts/macro.py`), the Form 4 feed from EDGAR (`scripts/edgar.py`) — no API connector (§9). Standardized statements are requested only where standardized-vs-as-reported drift is load-bearing. HTML reads are 5–10× faster than canvas exports — route every single-table need to the classic terminal.

**Be exact about settings.** Every line that has a frequency, window, currency or period option states it: "daily, not weekly", "25 quarters", "from listing date", "annual, all available years", "in reporting currency (state which)". A person given "Price History, max range" will reasonably pick weekly; if the drawdown work needs daily, the line must say daily. **Any setting left unstated is the requisition's fault, not the person's.**

| # | Report | Exact settings | Phase | Feeds → factor · scope | If unavailable |
|---|---|---|---|---|---|
| 1 | **Financials — as-reported bundle** (`Download All Statements`) | one export: IS/BS/CF, all fiscal years + 25 fiscal quarters, SBC and finance-lease principal lines included · reporting currency · **cash-flow columns are YTD (only Q1 populates on the quarterly view): discrete quarters come by YTD subtraction from the EDGAR R-file renders (`scripts/edgar.py rfiles()/rfile_rows()`), tied to the 10-K annual, with the bundle's annual CF as the cross-check — no second export, no vendor statements**. Export route certified (§8 table) | 1 | **E Q M** · CORE — Revenue, CFO, capex, cash, debt, shares, SBC, lease principal; the four-quarter trend; the whole price-blind phase | Reconstruct from filings — slow, multi-year series usually lost |
| 2 | **Financials — standardized** (conditional) | only where standardized-vs-as-reported drift is load-bearing · GAAP/IFRS · 25 quarters | 1 | cross-check · optional — Cross-check on classification drift | Skip — the as-reported bundle is the requisition |
| 3 | **Prices → Price Summary** | current | 1 — beta block only; returns table post-lock | **E** · CORE — **Beta** across 90d/52w/3y/5y in raw, adjusted, unlevered — the discount rate | **`sources.failed('beta_own')` — STOP, report the raise code, and do not source the beta anywhere else.** *(P9.52, corrected v67: this cell read “Web-search betas; the valuation band widens materially”, which is **superseded** by rule 220. `beta_own` pins to ONE provider per route — `factset_pw` `price-summary` on (a)/(b), the in-session regression on the certified series on (c) — and `sources.failed()` raises `provider_failed`: “NO FALLBACK — re-run when the provider recovers, or change the pin in a release.” `research.md`:59 already names **web-searched betas** as its first prohibited example, and §7 of this file forbade the cell itself, 87 lines below, at “never a degraded source”. The cost is not theoretical: defensible window choices alone span ~0.3 of beta, the WDC pair split 1.20 against 1.45 — 107bp of Ke — and a beta moves the score by about 1.2 points, so a leg that web-searched one and a leg that stopped were never comparable runs.)* |
| 4 | **Estimates — Guidance History** | default 3-yr lookback · **on-screen read — the table is DOM text, one screenshot; no export** | 1 | **E** · CORE — Management's guidance-vs-actual record → **the measured guidance error (mean + dispersion, quarterly and annual separately)** that adjusts the year-1 anchor and widens its legs (v31) | **`sources.failed('guidance_history')` — STOP and report the raise code.** The record is not rebuilt by a second retrieval. Where the pinned route DOES answer, the window it is read over is unchanged: **rule 197's capped window — 8 guided periods for a quarterly guider, 4 for an annual guider, FIRST ISSUANCE ONLY** *(P6.2, corrected v61: read “8 quarters”, which is **superseded**; on an annual guider it counts re-issuances as observations and drags the measured bias toward zero)*; the table is often incomplete, and an incomplete table is REPORTED as `n = k of the window`, never topped up from elsewhere. *(P11.27, corrected v69: this cell read “Paired retrieval over rule 197's capped window …; often incomplete” as its If-unavailable disposition, which is **superseded** by rule 220 — the field is pinned on every route, and a paired retrieval assembled because the pinned provider did not answer is a second provider, the act SKILL.md names in its never column. The line 87 rows below has forbidden it since v67: “where the field is PINNED (rule 220) the disposition is `sources.failed('<field>')`”. It is not a small field — the guidance record feeds the year-1 bias correction, worth up to +9.712% of the anchor by P6.2. **WHICH provider it pins to on each route is a separate question, OPEN and registered as P11.19, and is not answered here.**)* |
| 5 | **Estimates — All Estimates** (key items & segments) | current + 2 forward years · **the page header shows the consensus rating and target — open post-lock only, after the four factors are scored (v16)** | post-lock | context · FULL (post-lock) — Segment consensus, GAAP↔non-GAAP bridge, composition of unusual items | Deck/filing segments only |
| 6 | **Estimates — Estimate History** | default view shows ~24 monthly snapshots of the selected period · **on-screen read; to switch fiscal period use the keyboard on the value combobox (clicking the "Fiscal Quarter" label only opens a tooltip)** | 1 | **M** · FULL — Analyst up/down revision breadth over time → operating momentum | Revision component dropped and the omission stated |
| 7 | **Estimates — surprise history** | ~20 quarters visible · **on-screen read** | 1 *(price-impact column = disclosed incidental exposure)* | **S** · FULL — Beat/miss record **with price reaction per event** → sentiment & expectations | **`sources.failed('earnings_surprise')` — STOP and report the raise.** *(P9.52, corrected v67: this cell read “Last 4 quarters from news; weaker”, which is **superseded** by rule 220 — the field pins to ONE provider (`alpha_vantage` `EARNINGS` on route (c), `factset_pw` `surprise-history` on (a)/(b)) and a news sweep is a second provider consulted because the first did not answer, which is the exact act SKILL.md:652 lists in its never column. It is also a different quantity: the row is retrieved for the **price reaction per event**, which no news summary carries, so the substitute silently replaces a beat/miss-with-reaction record by a beat/miss record and scores it as though it were the same read.)* |
| 8 | **Financials → Ratios** | annual · all available years · **on-screen read; per-share rows are unreliable for multi-class names (FactSet computes on the listed class) — compute ROE/ROTE from the bundle** | 1 | **Q**, and **E**'s warranted multiple · CORE — ROIC / CFROIC / margin series → the durability factor's five-year excess-return spread | Compute from statements; long history lost |
| 9 | **Overviews → Snapshot** | current | post-lock | expiry + EV cross-check · CORE (light) — EV-bridge cross-check, **next earnings date** (sets score expiry), segments, 52-week range | **`sources.failed('report_calendar')` — STOP and report the raise code.** The next earnings date is a pinned field on every route and sets the score expiry printed in every memo; it is not "found separately". The EV bridge is a different object and is unaffected: it is a CROSS-CHECK computed from files already in hand, which is arithmetic, not a second source. *(P11.27, corrected v69: this cell read “Compute EV manually; find the date separately”, which is **superseded** by rule 220 — “find the date separately” is an instruction to source a pinned field from wherever it can be got, and the line 81 rows below has required `sources.failed('<field>')` here since v67. Two legs finding the expiry date "separately" print two different expiries for the same memo.)* |
| 10 | **Peer fundamentals** | **the 2–3 pre-committed peers (cut from 4–6, v28)**, same reporting window — committed at Phase 0. **Comparability beats count (v12): pick the closest 2–3 and name why each matches; never pad to a number** | 2 | research cross-check · FULL — The **fundamental peer cross-check** (`research.md` §1) and the origin-axis episode classification — peers feed neither the discount rate (v16) nor, since v28, a required episode axis | State the omission; cross-check weakens |
| 11 | **Damodaran inputs — fetched live from the Stern pages every run (web-first, certified; `scripts/macro.py damodaran_erp()/damodaran_betas()`)** | industry betas from `datafile/Betas.html` (annual, January vintage; the cash-corrected unlevered column feeds the industry leg); implied ERP from the home page's monthly update — the **trailing 12-month, adjusted-payout** variant, dated, paired with the spot 10-yr; `datafile/ctryprem.html` **every run, not only where the country leg is non-zero** — the premium is REVENUE-WEIGHTED and the weights are the geographic revenue split from the pinned `segment_history`, never the domicile, so a zero is a COMPUTED zero printed with its weights and not an absent number; each cited with the vintage line printed on the page | 1 | **E** · CORE (auto-fetched, no user action) — The industry leg of the beta, the ERP, and the **country risk premium**, which `valuation.md` §5 makes a mandatory printed row of the Ke build-up | **Fetch fails → `sources.failed('beta_industry')`, `sources.failed('erp')` and `sources.failed('country_risk_premium')` — STOP and report the raise. Where the fetch SUCCEEDS and only the industry ASSIGNMENT is ambiguous, both candidate industries are printed with their unlevered betas, chosen by the GICS→Damodaran mapping and disclosed as the discount-rate judgment** — that is a judgment about which published row applies, not a second provider, and it is unchanged. *(P9.52 + P9.59, corrected v67: this cell read “Connected-folder xls copy (`betas.xls`, `indname.xls`, `ctryprem.xls`), disclosed with its download date, only when the fetch fails”, and that half is **superseded**. Both fields pin to `damodaran` and both raise; “only when the fetch fails” is precisely the runtime failover rule 220 forbids. It also had **no staleness bound** — every other vintage rule in this corpus sets one (`valuation.md`:386: “ERP from the most recent published vintage — monthly where the source publishes monthly”), so a two-year-old `betas.xls` satisfied “disclosed with its download date” and fed the discount rate anyway — and **route (c) cannot reach a connected folder at all**, so the cell silently split the routes it was supposed to serve equally. **A staged local copy, if it is wanted, is a PIN: a `damodaran_local` provider row in `sources.REGISTRY` with an explicit maximum age, changed in a release with a CHANGELOG line and a C1 entry — never a decision a run makes for itself while it is running.** `valuation.md`:380 carried the same staging instruction and is corrected at that site.)* *(P11.26, corrected v69: the cell named two of the three Damodaran addends and the row's settings fetched the third “where the country leg is non-zero”, which is **superseded**. The country risk premium is a MANDATORY PRINTED ROW of `valuation.md`'s Ke table and it had **no registry row on any route** — `sources.failed('country_risk_premium')` raised `unpinned_field`, so a discount-rate addend had no provider, no phase, no failure disposition and no C9 coverage, and on a non-US-revenue name one leg built a revenue-weighted premium while the other read 0 with nothing raising. It is pinned to `damodaran` `datafile/ctryprem.html` now — the same publisher as `erp` and `beta_industry`, so the three addends of one build-up share one basis — and it fails the same way they do. The vintage question these three share on a backtest is a different one and is still OPEN: register row **P10.22**, reserved to the owner.)* |
| 12 | **Prices → Price History** | **daily — not weekly** · from listing date or 10 years, whichever is shorter · state price currency · **two exports: the stock, then the benchmark (`SPY-US`; `QQQ-US` **only where the issuer is IN the Nasdaq-100** — *P6.11, corrected v61: read “for Nasdaq listings”, which is **superseded** by 218z row 15, “0.08 against QQQ only where the issuer is in that index”; 218z governs on every route and every scope, and the episode pool, the rule-210 analogue and the bear rail all move with the benchmark*) — the benchmark export is fired only after the stock's receipt is confirmed, and the entity header is zoom-verified after the URL switch (an immediate switch bounced back to the stock on one run)** · parsed by `scripts/drawdowns.py` | **1 (series) / post-lock (levels)** — the series is READ PRE-LOCK and truncated at the prior month-end by `sources.truncate_series(dates, values, at=as_of)`; the withheld trailing partial month is released only into `envelope.envelope_test(shares_outstanding, close, as_of)`, and the price-history narrative, the drawdown episodes, the all-time high and every price LEVEL stay post-lock *(P11.21, corrected v69: this cell read “post-lock”, which is **superseded** by the registry — `price_history_10y` and `envelope_close` are both pinned `pre_lock`, `sources.plan([...,'envelope_close'],'pre_lock')` is ACCEPTED, and the 217b-mandated Phase-0 envelope test cannot be built any other way. A leg reading this cell staged the export unopened per rule 182 and could not run rule 3b, which is the same phase-disagreement P2.2 and P5.11 record for `short_interest`. The truncation is what makes the pre-lock read admissible: nothing before the lock line sees the trailing month, and no level is quoted from it. **This corrects the PHASE and nothing else. Whether the pinned public series is a substitute route for this row's “Pause and ask” disposition is a different question, OPEN and registered as P11.20, and it is not answered here.**)* | **E**'s bear reconciliation (the drawdown analogue) and the **Risk Class** σ test · **CORE (v29)** — All-time high; the two worst drawdowns **and their recovery times**, benchmark-relative depth → **the all-time-high and price-attribution narrative, the bear-value reconciliation's drawdown analogue, and the Risk Class σ test. NOT scored anywhere (v30) — no base rate, and the episode table is built in working state but not delivered** | **Pause and ask — there is no substitute route.** Still required for a full run (the price-history section, the bear reconciliation and Risk Class), but **no longer feeds any score directly (v30)** (the Alpha Vantage free tier is gated for every full series) |
| 13 | **News, Research & Filings → Transcripts & Slides** (slug `transcripts-events`) | latest earnings call — the corrected transcript renders as text in the right pane; read the outlook/guidance paragraphs by zoom or page text | 1 | **E** · CORE — The latest guide's components (expense guide, one-off phasing, synergy timing) → the year-1 bridge | **`sources.failed('transcript')` — STOP and report the raise.** *(P9.52, corrected v67: this cell read “Company IR webcast transcript (web, web-search grade); the press release alone carries the headline range”, which is **superseded** by rule 220 — `transcript` has one pinned route per route (`sources.pin('transcript')` names it) and a web-grade webcast page is a second provider for a field that feeds the year-1 bridge. The press release is not that field: its headline range arrives through `filings_8k`, its OWN pinned field, and a run that holds the range but not the components reports the components raise and says the components were unavailable — it never lets the range stand in for them, because the components are what the bridge consumes.)* |
| 14 | **Treasury 10-year** — official daily feed, `scripts/macro.py treasury_10y(as_of)` (as_of REQUIRED, v61) | analysis-date close | 1 | **E** · CORE (auto-fetched, no user action) — Risk-free rate, dated; Damodaran's spot rate printed beside it for the pairing rule | **`sources.failed('risk_free')` — STOP and report the raise.** *(P9.52, corrected v67: this cell read “FRED DGS10 (web)”, which is **superseded** by rule 220. The pin's own recorded reason says why in terms: “FRED DGS10 is the same series one publication step later and is not used, to keep one basis.” One publication step is a different rate on the day it matters, and the ERP is paired against this exact spot figure, so a leg on FRED and a leg on treasury.gov disagree on the discount rate before either has made a judgment.)* |

## 4. Conditional — by profile, not by sector label

Presented so the person can decide from the table alone. Each line: the trigger, the file, and one or two lines on what it could change.

| When this is true of the company | Report · exact settings | How it could help — and what it could change |
|---|---|---|
| Carries real debt, refinancing risk, or covenants | **Debt Summary** + **Credit Analysis** · current | Maturity ladder and holder concentration. Could move downside & recovery materially, and often supplies a dated thesis-breaker |
| Multi-class shares, founder/family/state control | **Capital Structure** (Phase 1) + **Corporate Governance** (post-lock) · current | Votes per class and minority protections. Could move governance & insider buying, and decides which share class is being valued |
| Insider signal or comp alignment in question | **Management & Board** · current · Phase 1 | Holdings, tenure, comp. Open-market buying is the one scored insider signal — could lift governance & insider buying |
| Crowding or large recent holder moves suspected | **Ownership Summary + Ownership Activity** · current · post-lock | Institutional %, short interest, who entered and exited. Could move sentiment & expectations |
| A campaign exists or is plausible | **Corporate Activism** · 18-month lookback · post-lock | Settles the activism pass in one file **where rule 175's vote-count gate leaves it to run** (below 50% control); at or above 50% the pass is the EDGAR filing leg only and this file is skipped with the structure stated. An empty result plus its structural reason is itself the finding |
| Peers are genuinely comparable and reported recently | **Comps — Named Competitors** · current · post-lock | Whether a bear-case trend is company-specific or sector-wide — could reframe bear items and sentiment |
| The expectation-bar read is load-bearing | **Charts** · **5 years · daily** · the multiples that fit the profile (EV/Sales & fwd EV/EBITDA for thin-profit growth; P/E only where earnings history is clean) · post-lock | Turns the sentiment percentile from estimate into computation |
| M&A is part of the thesis, or serial-acquirer test near 20% | **Deal Summary (Transactions)** · all history · post-lock | Deal sizes vs cumulative CFO. Could trigger acquisition-adjusted owner earnings |
| Dated catalysts matter inside the horizon | **Event Calendar** · next 6 months · post-lock | Earnings, investor days, regulatory dates → realization & catalysts tripwires |
| Revenue mix or country exposure disputed | **Geographic Revenue / RBICS** · latest FY · Phase 1 | Sets the revenue-weighted country risk premium in the discount rate |
| Company-vs-sector attribution unclear | **Sector Intelligence** · current · post-lock | Separates a sector de-rating from a company story in the price-history attribution |
| Bank, insurer, REIT, miner, utility, shipping | The vendor's industry pack for that profile | See `valuation-industry.md` for the method, then request its specific inputs |

## 5. Expect Empty Reports — and Report Them

An empty result is a finding, not a failure, and the memo says so:

- **Guidance vs actual** returns almost nothing for the many companies that do not guide. That IS the answer to "what is their guidance record," and it means the guidance-bias measurement cannot run, and **year 1 is built per rule 197c — consensus, summed from the four QUARTERLY estimates — falling back to the TTM basis only where 197c does not run (fewer than 6 usable estimate/actual pairs in the 8-quarter window), with the reason stated** — **never on a quarter annualised**, which C21 reversed and the seasonality prohibition forbids outright. Where the issuer guides COMPONENTS without a headline, rule 197d's `COMPONENT-BRIDGED` branch governs; where it guides nothing at all, rule 197c's consensus anchor does. *(v40 — this line still carried the pre-C21 text through four releases and is read in full at Phase 0, so it was instructing every run that reached it.)* *(P6.1, corrected v61: the bullet then carried BOTH readings in one sentence — “year 1 is built on the **TTM basis**” and 197c's consensus anchor. The flat-TTM half is **superseded**; it anchored a non-guider growing 10% a year ~10% low, silently, and SKILL.md's rule 197 is corrected at the same site.)*
- **Corporate Activism** is often empty for small caps and for companies whose control structure makes a campaign futile. Both are stated, with the reason.
- **Comps** mislead for conglomerates, unique business models and distressed names — request them, then say why they were not used.
- **Segment detail** does not exist for single-segment companies.
- **FactSet Capital Structure** can return no data even on mega-caps. An empty pane is a PROVIDER FAILURE, and the disposition is **`sources.failed('capital_structure')` — report the raise code and STOP.** Do not retry it, and do not take the ladder from a second terminal: capital structure sets the D/E that relevers the industry beta under rule 202b, and a leg on FactSet's ladder and a leg on another's relever at different D/E and lock different discount rates with nothing raising. **The field is pinned (v69): `edgar` companyfacts — the as-filed debt and equity lines with the latest 10-K/10-Q debt note behind them — on route (c), and `factset_pw` `capital-structure` on routes (a)/(b) as a ROUTE OVERRIDE DECLARED BEFORE THE RUN in `sources.ROUTE_A_OVERRIDES`.** That distinction is the whole of rule 220 at this site: a route override is written in the registry, is the same for every run on that route, and is decided in a release — which is exactly what the reroute this bullet used to instruct was not. *(P11.25, corrected v69: this bullet read “→ reroute to Capital IQ classic `CapStructureSummary` without retrying”, which is **superseded** — it is the same runtime reroute P9.55 corrected in `memo.md` in v67, at its source, and rule 220 forbids the act rather than one worked example of it. `valuation.md` records that rule 211b exists because unpinned rate inputs left two floors 8.2% apart. When this defect was raised the field carried NO PIN AT ALL, so `sources.failed('capital_structure')` answered `unpinned_field` — the operator was told the field does not exist rather than that its provider failed. It is pinned now and the raise is `provider_failed`, naming the pin. **Whether Capital IQ can be a provider in the registry at all remains a separate question, OPEN and registered as P11.18, and nothing here answers it.**)*
- **Guidance History** default 3-yr lookback covers **rule 197's capped window for a QUARTERLY guider** (8 guided periods = 2 years) — do not fight the lookback selector. **An ANNUAL guider's window is 4 guides over 4 years**, so widen the lookback or print `n = k of the window`. *(P6.2, corrected v61: read “suffices for the 8-quarter record”, which is **superseded** — there is no 8-quarter record on an annual guider.)*
- **Key Developments** pagination is a JS postback and not scriptable — read page 1 and cover the rest via the 8-K stream.

---

## 6. Reading Vendor Exports Safely

Two failure modes, both silent, both capable of corrupting every number downstream.

**Truncation.** Text-extraction helpers cap large sheets. A 2,530-row price history extracted to ~1,000 lines looks complete and yields a confident, wrong answer — a four-year window instead of ten, missing the last full drawdown cycle.

> **For any file where completeness matters, verify the row count directly** (`load_workbook(..., read_only=True)` and count rows) and compare against the extraction. Where they disagree materially, parse the workbook, not the extraction.

**Placeholders and gates.** See `research.md` §1 — premium-gated endpoints return well-formed fabricated data that parses cleanly.

**Settings drift — route (b) only, and mandatory (v25).** A file the agent exported was exported to spec by construction. A file a human exported was not, and every way it can be wrong is silent: weekly where daily was asked for, FDS formula strings where Values was asked for, a currency inherited from the previous session, fewer than 25 periods, standardized where as-reported was asked for, the wrong share class.

> **Check every supplied file against its §3 row before any number is used, and report the result as a table — file · expected · found · OK/mismatch.** A mismatch is named and that one file re-requested. **The run never adapts silently to a file it did not ask for**, because adapting is how a four-year price window becomes a ten-year conclusion. Nothing is re-requested that can be **DERIVED ARITHMETICALLY from a file already in hand** — a derivation is not a source, and it is named in one line. **A MISMATCH NEVER CHANGES ROUTE.** Where the mismatched file carries a field pinned under rule 220, the file is re-requested, or the disposition is `sources.failed('<field>')` and the raise code is reported: the pinned provider answering wrongly is precisely the trigger rule 220 refuses to let a run route around. *(P11.27, corrected v69: this read “Nothing is re-requested that can be derived from a file already in hand **or from a certified public route (§9) — that route is taken and named in one line instead**”, which is **superseded** — and it was the worst of the five sites P9.52 left standing, because its TRIGGER is a conformance mismatch and its instruction was to switch route, “a second provider consulted because the first did not answer”, the exact act SKILL.md lists in its never column. §7's skeleton has required the coded raise here since v67. The derivation half stands unchanged; only the second-route half is struck.)*

**Other export quirks worth checking every time:**

- **Duplicate downloads.** Repeated exports differ only in the embedded price stamp. Hash the content before treating them as distinct sources.
- **Unit labels are often wrong.** A block headed "Billions" may carry millions. Check one known figure against the Snapshot before trusting a whole table.
- **Dates arrive as Excel serials or as datetimes** depending on the export. Convert explicitly; never assume.
- **Standardized and as-reported disagree** on capex, revenue and other lines by small amounts. Pick one basis per calculation, state which, and do not mix.
- **Consensus rows do not reconcile with each other.** Estimate lines are compiled from different broker subsets, so CFO − capex will not equal the stated free-cash-flow line even when the actual years tie exactly. **Consensus is a market-expectation benchmark for the reverse DCF — never a forecast skeleton.**
- **Share class matters.** A report pulled on the non-voting class carries that class's share count and price. State which class is being valued and use the matching count.

---

## 7. Requisition Output Format

**Route (a) — agentic.** The requisition is printed **as a record** and the run proceeds straight to Phase 1 with no wait; the only stop is a connection failure (§1).

**Route (b) — user-supplied.** The requisition is the handout, printed per `references/requisition-manual.md`, **filtered to the scope named in the user's own request** (full unless they asked for F1 only — v28: the scope is never asked), and the run waits. Do not print the agentic form to a human — it names what a file feeds but not where to find it or what to click.

Both forms share this skeleton:

```
Standing settings: Values (not FDS codes) · GAAP · 25 quarters · 10-year price history · 5-year charting.

REQUIRED — [n] files  (n = what this company needs, not a fixed count)
  1. [Report name] — [EXACT settings: frequency, window, currency, periods]
     → feeds: [named factor — "Q, durability & structural risk", or "the convergence fraction c", never an index]
     → scope: CORE (needed for the lock) / FULL | FULL (full run only)
     → [route (b) only] where: [slug + the click path] · easy to get wrong: [the silent failure]
     → if unavailable: [a reliable derivation, or 'pause and ask' — never a degraded source;
       where the field is PINNED (rule 220) the disposition is `sources.failed('<field>')`,
       whose raise code is REPORTED and the run stops — v67/P9.52: §3 named a second
       provider for six pinned fields while this line forbade exactly that]
  ...

CONDITIONAL for this company — table: trigger | report + settings | how it could help (1-2 lines)

PRIMITIVES: [x] of 9 arrive from the Required set — [list any gap and its source]

The Required set alone produces a complete scored memo. Conditional files move
specific factors from judgment toward computation.
```

**The scope line is not optional in either route.** It is what lets the owner requisition an F1-only run without reading the whole catalogue, and it is the column that turns §3 from a checklist into something that can be filtered.

---

## 8. Agentic Playbook — FactSet Web Workstation

Written from the first full agentic runs (GOOG, SPOT, MSFT, Aug 2026). Everything below was bought with live time; follow it and the Phase 1 pull takes minutes, not half an hour. Where the UI has changed since, adapt, and record the correction for the next version.

**Getting in.** The browser tool sees only its own tab group — it cannot read the person's existing FactSet tab. Navigate a fresh tab to `my.apps.factset.com`; authentication is shared browser-wide, so a signed-in session carries over. If a login page or CAPTCHA appears instead: pause and ask. Navigation stays confined to the terminal's own pages.

**Entity switches bounce once (v17).** Navigating the same slug to a different ticker frequently lands back on the previous entity — observed in both directions on the MSFT run with no download pending, so run #1's "only during a pending export" reading was too narrow. **Treat one bounce as expected: re-navigate immediately, then zoom-verify the entity header before reading or exporting anything.** A second bounce is a real failure; stop and re-open the module from the left tree.

**Navigate by URL, never by the search boxes.** The route pattern is:

```
https://my.apps.factset.com/workstation/navigator/company-security/<slug>/<TICKER-REGION>
```

Slugs confirmed in-session: `snapshot`, `capital-structure`, `income-statement`, `balance-sheet`, `cash-flow`, `ratios`, `segments`, `guidance-history`, `all-estimates`, `estimate-history`, `surprise-history`, `price-summary`, `price-history`, `transcripts-events` (Transcripts & Slides; certified 2026-08-25). ETFs take the same route (`price-history/SPY-US`). The left report tree shows the rest (Estimate Summary, Broker Outlook, Targets & Ratings, Ownership, Corporate Actions, Return Analysis…); their slugs follow the same kebab-case pattern — verify on first use. Entity switches for peers are the same URL with the peer's ticker — no identifier box involved.

**Why the search boxes are banned:** the global "Search FactSet" bar captures keystrokes typed anywhere on the page and APPENDS rather than replaces (Ctrl+A does not select within it; clearing requires End + Backspace×N); the small entity box top-left of Company/Security resists synthetic focus; and search-result cards mix entity, people and document rows — one mis-click lands in the People module. URL routing removes all three hazards.

**Per-module setup order, before any export:** (1) **currency** — check the toolbar dropdown FIRST; it inherits the previous user session (a EUR default was caught mid-run) and the table footer states the unit; (2) **frequency** — statements offer Fiscal Years / Interim / YTD, but **Cash Flow has no Interim** — only YTD, so discrete quarters are derived by subtraction (already mandatory) and the YTD file is the derivation cross-check; (3) **periods** — set 25.

**Export dialogs come in three shapes.** Financial-statement reports: section download icon (top-right of the statement title bar) → dialog with Format=Excel / Action=New Workbook / **Cell Values=Values** (confirm Values every time). Estimates reports: global toolbar download icon → small menu → "Download…" → dialog with an identifier list — this dialog accepts extra identifiers, useful for batching peers. Price reports: radio dialog (New Spreadsheet / PDF) → OK. **Bundled statements: the Financials export can return income statement, balance sheet and cash flow stacked in one workbook** (see §2) — prefer it; two files (annual + interim/YTD) cover all statements instead of five separate exports.

**Reading vs exporting.** The financial-statement grids are canvas-rendered: text extraction returns only the navigation chrome — it does NOT fail loudly, it returns something that looks like a page with no data in it. **The estimates tables (Guidance, Surprise, Estimate History), Segment History and Ratios are DOM text and read fully from one screenshot or page-text call — do not export them (certified 2026-08-25: six reads, zero exports, ~12 s each).** **The Transcripts pane is the exception and does NOT read this way — see the certified transcript route below.** Read small fixed blocks (the Price Summary Volatility panel: raw/adjusted/unlevered beta × 90d/52w/3y/5y with R², plus trailing volatility) by zooming a screenshot region — that is the fast route for the **company's own regression rows across all windows** (the all-window disclosure line and the trailing-3-yr σ that the episode gate consumes); peers no longer feed the beta, so no peer sweep is run for the discount rate. Export anything wide, long, or load-bearing, because only the file supports row-count receipt checks.

### Transcripts — certified route (v17, from the MSFT run)

Three failures, all now settled; do not rediscover them.

1. **`get_page_text` on the Transcripts & Slides page returns navigation chrome only.** It does not error — it returns a page-shaped object with no transcript in it, exactly the canvas failure mode. This answers run #1's open item: the pane is NOT page-text readable. Do not retry it.
2. **`find` cannot see the results table.** The result rows are virtualised, so the accessibility tree contains no rows at all and `find` returns a confident "not present." **Click by coordinate**, after scrolling the results list at (500, 250) to expand it.
3. **Single-click only highlights the row** — the right-hand pane keeps showing whichever document was open by default (in backtest mode that is the NEWEST call, which is usually post-T₀). **Double-click** the row: the document opens in a **second tab** (`viewer-fusion`) where the transcript body renders as selectable DOM text and reads cleanly by screenshot and zoom. Close that tab with `tabs_close_mcp` before continuing — it is not part of the terminal tab group's working set.

> **v35 UI correction (WDC run):** the workstation now renders the document **in-pane, with in-document search — no second `viewer-fusion` tab**. Follow the live UI (open in-pane, search the outlook section, read by zoom); the double-click / second-tab route above is retained for older workstation builds. Either way this pane is the **fallback** since v34 — Firecrawl §12a is the primary on both routes.

**Where in the document the guidance sits.** Prepared remarks run CEO then CFO; the forward guide is the last third of the CFO section. From the top of the document, four scroll batches of ten ticks at (650, 550) lands on it; the segment guide sits one batch above the total-company guide. Read the total-company block (revenue, cost of sales, operating expense, tax, capex direction) and the "rest of the fiscal year" block — those two carry everything the year-1 guidance bridge needs.

**Timing.** The workstation renderer blocks for several seconds after module switches; screenshots time out (~30s) while it is busy. Wait 8–15 seconds after every navigation before screenshotting — **that wait is for page loads, not exports: after firing an export, no navigation, tab switch or selector for ≥40 s or until the receipt poll confirms, whichever comes first**; batch click–wait–screenshot sequences; a timed-out screenshot means busy, not broken — wait and retry once before re-navigating.

**Downloads land where Chrome is configured to save, which is NOT the connected folder (corrected v26).** On the owner's machine the destination VERIFIED at Phase 0 and printed in the topology block is **`~/Downloads` (the root)** — not `~/Downloads/Claude`, and not the connected `Desktop/Claude` folder. **Rule 1c governs the path itself: it is read from the session at Phase 0 and printed, never assumed from this line.** *(P6.22, v61: this is the EXPORT destination and nothing else. **The RUN LOG is a different object and does not live here** — its canonical location is **the connected folder** (SKILL.md, “Run log”), and `memo.md`'s delivery checklist hard-coded it to `Downloads/Claude/` against both this line and rule 1c. Corrected at that site.)* Entry #3 lost an entire export route to this and entry #4 settled it. **Phase 0 must request access to `~/Downloads` (root), snapshot it plus `~/Downloads/Claude` plus the connected folder before the first export fires, and print `download destination = <verified path>` in the topology block.** Files arrive as `download (N).xlsx` for dialog exports and `<Report> (N).xlsx` for radio exports. Map files to reports **by modification time, not name**. **This is exactly why Phase 0 sweeps the prior run's exports before the first export fires (SKILL.md, v23)** — a stale `download (7).xlsx` from a different company parses cleanly and silently supplies the wrong fundamentals. Sweep first, then map by mtime against a folder that contains only this run's files. Stage everything in ONE batch after all exports fire, then run receipt checks together.

**Known content lags and quirks.** Guidance History may not contain the newest quarter's forward guidance for some time after the call — the transcript is the primary source for the latest guide, always. The next earnings date sits in every report header (no calendar pull needed). The As-Reported tab can silently fail to switch; the fallback for as-filed detail (SBC, finance-lease additions, note-level items) is EDGAR: fetch the filing's `FilingSummary.xml`, locate the note's `R##.htm` render, and fetch that — never the full 10-K document, which is megabytes.

**Exposure discipline.** Every workstation page carries a live price banner, and search cards flash consensus targets — exposure is unavoidable and does not breach the wall; acting on it does. Keep the Phase 1 itinerary to the Phase-1-tagged reports, open post-lock reports only after the lock line is written, and disclose the incidental exposure in one line of the memo.

---

### Export mechanics — certified operations rules

**Post-lock price files: the receipt check reads dates, never prices (v17).** For any file tagged post-lock, the receipt verifies row count and the first/last date only. Reading the price column to "confirm the export worked" surfaces the last close before the lock line is written — a self-inflicted wall leak. Same rule in backtest mode, where the last close ≤ T₀ is the figure at stake (`backtesting.md` §3).

**Per-export receipt is a poll, not a check (169, sharpened; v16 cadence).** After every Download click, wait ~25 s (one `wait` chain in the same browser batch), then list the Downloads folder once; if no new file, list again at ~50 s — never three fixed 10-s waits, and never a screenshot in between. Expected 10–60 s depending on dialog type, cap 90 s. **The bundle landed at ~20 s and both price exports at ~25 s on the certified run.** **No navigation, selector change or screenshot before it lands** — navigating away silently cancels the export (six exports were lost this way in one live run). Nothing after 90 s → retry the click once; still nothing → stop and ask. Never batch receipt checks to the end of the pull.

**Bundled statements export (170).** For financials, use the **global toolbar download icon at the top-right of the screen** (not the per-table icon on the statement title bar) → choose **All statements**. One export returns as-reported income statement, balance sheet and cash flow — all fiscal years plus 25 fiscal quarters — in a single workbook; it ignores the frequency/period selectors. **The cash-flow columns are YTD** (only Q1 populates as a discrete quarter): derive discrete quarters by YTD subtraction from the EDGAR R-file renders, tied to the annual (§3 row 1). **Never export a second copy at another frequency; hash-check duplicates.**

**Set-periods-once itinerary (171).** Frequency/period selectors are per module and each switch re-renders (~8 s). Order the pull so each module is visited once and both period views are exported in that single visit; never return to a module.

**Spinner-poll waits (172).** After navigation or a selector change, wait until the header spinner clears (poll, cap 15 s) rather than a flat wait. Never click an export while the spinner is visible — that is the swallowed-click failure mode.

**Dropdowns keyboard-first (219).** Operate selector dropdowns with Up/Down + Return — tooltips cover options and mouse targets shift with window width; use the mouse only where the keyboard fails (the quarterly-basis toggle). **Re-screenshot after any window-width change before the next click** — the coordinate table is valid only at the verified width.

**Cached UI coordinates & batching (173).** Dialog buttons and toolbar icons sit at fixed positions per module type; record them in the coordinate table below and batch navigate → wait → set → click → receipt-list in one call. The folder listing replaces the post-export screenshot. **Viewport guard:** before any export, verify the toolbar download icon is actually on screen; a screenshot narrower than ~1500 px means the window shrank — `resize_window` and re-verify; if it shrinks again, ask the person to leave the browser maximized for the pull. The coordinate table is valid only at the recorded resolution and is re-verified by screenshot whenever the size differs.

**Coordinate / route table (fill and maintain on live runs):**

| Module | Control | Position / route (certified 2026-08-25 at a 1460×812 screenshot; re-verify by screenshot if the size differs) |
|---|---|---|
| Statements (any statement page) | Global toolbar download icon → dialog (Format Excel · Action New Workbook · Cell Values **Values**) → **Report dropdown → "Download All Statements"** → Download | icon (1419, 41) → Report dropdown (789, 497) → option (746, 534) → Download (874, 546); one export = IS/BS/CF all years + 25 quarters |
| Price History (stock and benchmark) | Toolbar download icon → small menu "Download…" → radio dialog New Spreadsheet → OK | icon (1377, 41) → "Download…" (1422, 61) → OK (845, 489); file name `PriceHistory (N).xlsx`; header row 16, columns Date/Price/CVol/…/Total Return (Gross) |
| Price Summary | Beta panel (raw/adjusted/unlevered × 90d/52w/3y/5y, R², σ) | zoom region (700, 520, 1140, 680); no export |
| Guidance / Surprise / Estimate History, Segments, Ratios | Read from the screenshot | full table visible at default zoom; no export |
| Transcripts & Slides | Left tree → News, Research, and Filings → Transcripts & Slides (or the slug); scroll the results list at (500, 250); **double-click** the target row at (598, y) | opens a SECOND tab (viewer-fusion) where the body is DOM text; read by screenshot/zoom at ~1532×802; close the tab with `tabs_close_mcp` when done |
| Capital IQ classic | HTML pages — no exports | §10 routes; search box at (345, 20) by **coordinate click**, not ref-click |

> **Every recorded coordinate carries its viewport, and a coordinate without one is not reusable (v26).** Entry #4's Capital IQ coordinates were captured at 1460×812; replayed at 1512×791 the search-box click at (337,48) opened the Coverage menu instead — a **silent** mis-fire, because a menu opening looks like a page responding. The correct values at 1512×791 are search (348,51) and Multiples Go (773,215). Record `(x,y) @ WxH` always, and re-verify by zoom after the first click at any new viewport rather than trusting the second.

## 8b. Foreign Private Issuers — a different filing stream, not a thinner one (v26)

**Determine filer type in Phase 0b, from fundamentals, before the requisition is written.** A foreign private issuer changes five things, and every one of them is a silent failure if missed.

| What changes | Rule |
|---|---|
| **Annual filing** | **20-F**, not 10-K. Filed once; there is no 10-Q. Everything interim — quarterly results, board changes, managerial transactions, general-meeting notices and resolutions — arrives as **6-K**. A 6-K has no item codes, so the stream is selected by title regex over the fetched primary documents, not by metadata. |
| **XBRL taxonomy** | **`ifrs-full`**, not `us-gaap`. `d['facts']['ifrs-full']` and a different tag for every line. Budget one call for the switch and re-derive tag names rather than guessing US equivalents. |
| **Insider record** | **No Section 16, no Form 4s — and this is NOT an evidence gap.** EU issuers disclose every managerial transaction under **Article 19 of MAR 596/2014**, furnished on 6-K at full transaction level. `research.md` §4 carries the certified sweep. Never write "no insider sweep is possible" without running it. |
| **Currency** | **Model in the currency of the cash flows.** Discount at *that currency's* government-bond risk-free rate, convert at spot only at the per-share line, and state that spot FX is held flat. Discounting DKK cash flows at a US Treasury rate mis-prices by the full rate differential — roughly 160bp and a third of base value on the NVO run. |
| **Terminal identifiers** | The US ADR line may be dead in a vendor module while the home-market line is not a valid identifier at all (FactSet: `NVO-US` Price Summary empty, `NOVOB-DK` invalid). **Try the home-market ticker on the second terminal before declaring a read failed**, and log which identifier worked. |

**Non-EU FPIs.** Japan, Canada and the UK each have their own managerial-disclosure regime (TSE, SEDI, and the FCA's own Article 19 successor). The principle is the same: **the transaction record almost always exists somewhere in the 6-K stream — find it before recording a gap.**

---

## 8c. Industry betas — TWO certified sources (v27; **cut from three, v61 / P6.6**)

| # | Source | What it is | Route | Cost |
|---|---|---|---|---|
| 1 | **Damodaran, *Betas by Sector*** | Equal-weighted average of individual firm regressions; annual January vintage | `macro.damodaran_betas(regex)` — vintage now parses (v26) | 1 fetch |
| 2 | **Kenneth French 49-industry portfolios** (Tuck/Dartmouth) | Value-weighted **and** equal-weighted industry portfolios, daily from 1926, built from CRSP. The beta is **computed**, so its window and R² are yours to state — **and so is its upper bound: `as_of` is REQUIRED (v67 / P10.23), because a computed regression has no vintage to fall back on** | `macro.ff_industry_beta(name, years, as_of)` | 2 zip fetches, cached |
| ~~3~~ | ~~**Named peer set**~~ | ~~Median / equal- / value-weighted mean of comparables' provider betas~~ | ~~`macro.peer_betas([...])` on Alpha Vantage `COMPANY_OVERVIEW`~~ | **ROW DELETED v61 / P6.6 — a named peer set is NOT a discount-rate source.** `valuation.md` §5.3b's own opening sentence already said so (*“Peers no longer feed the discount rate in any way”*), `sources.COMPOSITES` composes `beta_industry` from exactly two legs, and the leg ran on `COMPANY_OVERVIEW`, which rule 202 makes **POST-LOCK** — unreachable at the moment the industry composite is built. Measured construction spread between weighting bases: **0.60 of beta**. Peers are retained for the fundamental cross-check only (`research.md` §1) |

**French industry names** are the file's own column headers: `Drugs · MedEq · Hlth · Softw · Hardw · Chips · Telcm · Banks · Insur · Rtail · Oil · Util · Autos · Trans · …` (49). Data updates monthly with a **1–2 month lag** — print the end date the function returns; on 2026-08-27 it ended 2026-06-30.

**The end date is an INPUT before it is a receipt (v67 / P10.23).** This row named the call with its two leading arguments for four releases and the as-of argument that bounds the regression appeared **nowhere in `SKILL.md` or `references/`**, so "print the end date the function returns" was the only as-of discipline on it — a receipt for a window nothing had chosen. Pass T₀ and the returned `end` becomes a *confirmation* of the bound the caller set, which is what a receipt is for. Measured on a French cache with a beta break at T₀ 2023-06-30: unbounded 1.278 against 0.601 bounded at T₀, on a table whose own measured construction spread is **0.60 of beta** and worth about 2 points of score. Row 1's Damodaran leg is re-anchored by vintage in `backtesting.md` §1; **this one is computed here, so it is re-anchored by argument, and the row that does it is in that same table.**

**Report BOTH with their construction, and name the weighting basis you used.** `valuation.md` §5.3b is the rule; this table is only the route. *(P6.6, corrected v61: read “Report all three”, which is **superseded** with source 3.)*

> ### The Alpha Vantage quota rule — HARD BUDGET (v27.1)
>
> **The account's free tier allows 25 requests per DAY, shared across every session.** Sources 1 and 2 cost nothing against it — Damodaran and Kenneth French are plain public files, cached on disk, unlimited. ~~**Source 3 is the only one that spends quota, and it is the weakest of the three**, so it is rationed accordingly.~~ **SUPERSEDED v61 / P6.6 — source 3 is deleted, so no beta leg spends quota at all.** **What still spends it is DERIVED, never hand-maintained: `sources.route_c_budget()` is the authority for every digit in the table below.** It sums the `av_cost` column of `sources.REGISTRY` over the fields a route-(c) F1 run plans, and it publishes the rows themselves — **`alpha_vantage_line_items`**, one `(field, provider, endpoint, cost)` per charged call, and **`alpha_vantage_free_riders`**, the Alpha Vantage fields that cost nothing — beside `alpha_vantage_calls`, `names_per_day`, `run_ceiling` and `within_run_ceiling`. The line items must total `alpha_vantage_calls` or the function REFUSES with `sources.budget_line_items_disagree`, so citing it as the derivation is a claim the code enforces rather than a promise the prose makes. **Run it; do not restate it from memory.** On the registry as it ships this release that is **3 calls per run** and **8 names per day** against the 25-call cap — but the number a leg prints in the topology block is the one the function returns on the day, not the one written here. *(P11.24, corrected v69: this sentence read “What still spends it: rule 200b's mandatory `EARNINGS_ESTIMATES` call and the post-lock `COMPANY_OVERVIEW` corroboration of rule 202”, and the table's first row read “Every run — the subject's own company beta | 1”. Both are **superseded**. `COMPANY_OVERVIEW` is in `sources.REGISTRY` NOT AT ALL — v45 retired it from the pre-lock path — and `beta_own` moved to `stockanalysis` at `av_cost` 0 in the same release, so the table charged a call to a field pinned to a zero-cost provider while the two fields that DO spend, `EARNINGS` and `SPLITS`, were named in no prose budget anywhere. A leg budgeting from the table expected 1 and could not account for 3; a leg budgeting from the registry expected 3 and could not account for the beta row. A hand-maintained restatement of a registry column goes stale on the release that moves a pin, so this table now cites the function that computes it.)*
>
> | What spends it — read off `sources.route_c_budget()` | Alpha Vantage calls |
> |---|---:|
> | **`alpha_vantage_line_items` — `consensus_estimates` (`EARNINGS_ESTIMATES`), `earnings_surprise` (`EARNINGS`), `splits` (`SPLITS`)** | **1 each — summing to `alpha_vantage_calls`, measured 3 this release** |
> | **`alpha_vantage_free_riders`** — `estimate_revisions` (`EARNINGS_ESTIMATES` again: 200b has already made the call and `consensus.py` caches it) and `report_calendar` (`EARNINGS_CALENDAR`, one bulk call a day for the whole market, amortised across every name) | **0 — pinned to Alpha Vantage, priced at zero marginal cost in their own registry rows** |
> | **`beta_own`** | **0 — pinned to `stockanalysis`, computed from the 10-year series (moved off Alpha Vantage v45)** |
> | Sources 1 and 2 agree within ~0.3 | **0 more.** A third source that will not change the answer is not worth 4% of a daily quota |
> | ~~Sources 1 and 2 disagree by more than ~0.3~~ | ~~**up to 4 more**, largest listed comparables only~~ **— ROW DELETED v61 / P6.6: this was the peer-beta escalation, and the peer leg is deleted. Where the two sources disagree by more than ~0.3, §5.3b's print-all-and-treat-the-range-as-the-discount-rate-judgment rule governs — never a third source bought with quota** |
> | **Hard ceiling, any single run** (`run_ceiling`; `within_run_ceiling` is the per-RUN test, `names_per_day` the per-DAY one) | **5** |
>
> **The gap between the ceiling 5 and the measured 3 is an OPEN question, registered as P7.4, and is deliberately not closed here.** This pass only fixed WHICH FIELDS spend; whether the ceiling should be lowered to the measured cost is the owner's call and nothing in this table anticipates it.
>
> **Cache every response** to `/home/claude/<ticker>/av_<SYMBOL>.json` and read the cache before calling — a re-run, a widened scope, or a second look at the same name the same day costs **zero**.
>
> **The v16 strike on the time-series endpoints stands.** Price and benchmark series come from a terminal export, never from Alpha Vantage — `TIME_SERIES_MONTHLY_ADJUSTED` does work on the free tier, but a benchmark series is one more call against the same 25 and the export route already exists.
>
> **Print the count.** The topology block carries `Alpha Vantage: n/25 used this run` so the spend is visible before it is spent, not discovered afterwards.
>
> **Evidence for the ceiling:** building this rule on 2026-08-27 consumed **14 of the 25** in a single afternoon — one SPY series, ten pharma peers, three telecom. That is the failure mode the ceiling exists to prevent, and it happened while writing the rule that lacked one.

---

## 9. No API Connector — the Certified Non-Terminal Routes (v16)

Alpha Vantage is struck from the topology. On the certified run its free tier returned a premium gate for every full price series (daily-adjusted, daily-full, weekly) and a rate limit on the sixth call; each failure cost a retry and ~90 s. **A gated or rate-limited payload is never retried in another form — the route below is taken at once.** Every non-terminal input now has a primary-source route with a script in `scripts/`:

| Input | Route (certified 2026-08-25) | Script / call | Fallback |
|---|---|---|---|
| Risk-free rate (10-yr, analysis date) | treasury.gov daily yield-curve XML feed | `macro.treasury_10y(as_of)` — **`as_of` REQUIRED v61 / P4.3**; it used to read the wall clock, so every backtest's risk-free rate was today's | **`sources.failed('risk_free')` — no fallback.** *(P9.52, corrected v67: read “FRED DGS10 page (web)”, **superseded** — one field, one provider (rule 220); the registry's own rationale records FRED as “the same series one publication step later”, deliberately not used so the run keeps one basis.)* |
| Implied ERP (monthly, trailing-12m adjusted payout) and the spot rate it pairs with | Damodaran home page | `macro.damodaran_erp()` | **`sources.failed('erp')` — no fallback.** *(P9.52, corrected v67: read “previous month's line on the same page”, **superseded** — that is a DIFFERENT VINTAGE of the pinned field, and `valuation.md`:386 requires “the most recent published vintage — monthly where the source publishes monthly”. Two legs, one on this month's line and one on last month's, price the same company at two discount rates and neither run says so.)* |
| Industry unlevered / levered betas (January vintage) | Damodaran `datafile/Betas.html` | `macro.damodaran_betas(regex)` | print both candidate industries, choose by GICS mapping, disclose |
| Latest earnings-call transcript (the guide's components) | **Firecrawl, tiered — §12a (v34, certified). Primary on BOTH routes.** | `firecrawl_search` → `firecrawl_scrape(parsers:["pdf"])` | **`sources.failed('transcript')` — no fallback.** *(P9.52, corrected v67: read “FactSet Transcripts & Slides on-screen read (route (a) corroboration); then the press release + 10-Q, stating the components were unavailable”, **superseded** — a failover chain is what rule 220 forbids, and the last link substitutes a document that does not carry the components for one that does. The route's pinned reader is `sources.pin_for_route('transcript', route)`; where it does not answer, the run reports the raise. The 8-K headline range remains available under `filings_8k`, its own pinned field, and is never printed as though the components had been read.)* |
| Insider transactions, 12–24 months, full Section 16 population | EDGAR Form 4 XMLs — code, 10b5-1 flag, footnote adoption date, post-holdings | `edgar.form4s(cik, since, as_of)`, `edgar.form4_summary(txs)` — **`as_of` is REQUIRED (v61 / P4.3) and is what `backtesting.md` §1's "Form 4 feed filtered to filings ≤ T₀" is carried by; this cell named the call with an empty argument list, which routed nothing (v67 / P10.23's general form)** — **split the lookback into ≤6-month windows for any issuer with a large Section 16 population (v17): a 12-month MSFT call timed out at 120 s; the same query in two 6-month halves returned 38 transactions in ~40 s each** | none needed — this IS the primary source |
| 13D / 13G holders, campaigns, exits | EDGAR Schedule 13D/13G primary docs | `edgar.sched13(cik, since, as_of)` — **`as_of` is REQUIRED (v67 / P10.15); this cell named it with no window at all, on the sole route to 13D/13G holders, campaigns and exits** | none needed |
| Filing stream (8-K items, 10-Q R-files, press-release exhibits) | EDGAR submissions JSON + `index.json` + `FilingSummary.xml` | `edgar.submissions()`, `edgar.rfiles()`, `edgar.rfile_rows()`, `edgar.exhibit_text()` | none needed |
| Peer fundamentals in the same window | the peers' results 8-K exhibit 99.1 | `edgar.latest_results_8k(cik, start, end)` — **the window is BOTH-ENDED and `end` is T₀ on a backtest (v67); RAISES v61 / P4.20** where it used to return a silent `(None, None)`; it locates the year-1 guidance anchor + `edgar.grep_lines()` | 10-Q R-files |
| Current price with timestamp | **ONE source per route, post-lock:** routes (a)/(b) — FactSet `price-summary` `Latest Price` with its "As of …" line; route (c) — `POLYGON_GET_PREVIOUS_CLOSE`. The route's pinned reader is `sources.pin_for_route('current_close', route)` | screenshot / `find` (a)/(b) · the Polygon call on (c) | **`sources.failed('current_close')` — STOP and report the raise code.** *(P11.23, corrected v69: this row read “FactSet Price Summary "As of …" line (first source); Capital IQ profile "Last (Delayed)" (second)” with a Fallback of “none needed”, which is **superseded** by rule 220 — an ordered first/second pair is the failover shape 220 exists to forbid, and “none needed” is not a disposition. A FactSet delayed quote, a Capital IQ `Last (Delayed)` and a Polygon previous close are three different numbers on the same afternoon, and this field is the denominator of every return in the memo, the input to the T1/T2 ladder and the argument to `f1_at_price`. Whether Capital IQ can be a pinned provider at all is a separate question, OPEN and registered as **P11.18** — it is not answered here, and nothing in this row makes it one.)* |
| Benchmark and peer price series | FactSet Price History exports (§3 row 12) | `drawdowns.py` | pause and ask — no substitute |

**Transcript timing.** FactSet carried the corrected transcript the same evening as the call; where the pane is empty for the newest call, the press release's outlook line plus the 10-Q carry the headline guide and the memo says the components were not available.

**Capital IQ classic transcripts are not a route:** the left-menu "Transcripts" link and the "Latest Transcript" toolbar button open JavaScript pop-ups the browser tool cannot see (tested 2026-08-25). Do not retry them.

---

## 10. Second Terminal — S&P Capital IQ (classic web platform)

The second terminal is **S&P Capital IQ (classic)** at `https://www.capitaliq.com/CIQDotNet/…` — **not Capital IQ Pro** (`capitaliq.spglobal.com`), which is not entitled and must not be attempted. Authentication is shared browser-wide: a signed-in tab in the person's browser carries over to a fresh tab. Pages are plain HTML — read a whole table in one page-text call and discover left-menu routes from link refs; no exports, no receipt checks, no canvas hazards. **One terminal is primary per analysis; the second exists for cross-checks and its specialty data, never for duplicate wholesale exports.**

**Company routes take `?companyId=<CIQ id>` — discover the id per company from the ticker search box or the profile URL, never hard-code it** (certified mechanics: click the search box by **coordinate** (345, 20) — a ref-click typed nothing on the certified run — type the name, wait 3 s, click the first suggestion; the profile URL then carries `companyId=`; every later page is navigated by URL with that id); most sub-pages inherit the current company from session state once the profile page has been opened. **Routes come only from hrefs read off the left menu (page-text / link refs) — never compose a URL by guess** (a guessed InvestorActivism URL 404'd in a live run). **`javascript_tool` is blocked on classic and postback pagination fails** — never retried; Key Developments stays page 1 + the 8-K stream.

| Need | Classic route (after the profile page sets the company) |
|---|---|
| Profile / key stats | `company.aspx?companyId=<id>` — **never page-text this page** (the index-membership block alone is ~9k tokens); take Beta 5Y, Shares Sold Short, Float %, S&P issuer rating and the quote line with `find` or a zoom of the Stock Quote block |
| Capital structure & contractual obligations | `Financial/CapStructureSummary.aspx` |
| 5-yr multiples history (the F6 percentile) | `Financial/Multiples.aspx?companyId=<id>` — `form_input` the Frequency combobox to **Annually**, then click **Go by coordinate** (772, 184 at 1512×791; the postback does not fire from a ref-click), then **zoom the table** (region ≈ 180, 230 → 950, 680) — the quarterly default shows only 8 columns |
| Key developments (filing-stream accelerant) | `KeyDevs/KeyDevelopments.aspx` — page 1 + the 8-K stream (pagination is a JS postback) |
| Short interest | `ShortInterest` page from the left menu |
| Public ownership / holders | left menu → Ownership |
| Investor activism | left menu → Investor Activism |
| Governance & compensation | left menu → Corporate Governance |
| Own-regression beta | profile/trading pages |
| Guidance page | left menu → Estimates → Guidance |
| Takeover defenses | `TakeoverDefenses` page |

What classic CapIQ adds over a FactSet-primary run, in priority order:

1. **Every single-table need** (see §3's terminal split) — HTML reads run 5–10× faster than FactSet canvas exports.
2. **A second beta and a second consensus panel.** Provider divergence on beta is the figure the framework most distrusts (`valuation.md` §5); with two terminals open, a single-provider industry leg is a PAUSE condition, not a fallback.
3. **Credit detail.** Debt structure, maturity ladders and ratings context feed survivability.
4. **Precedent transactions** for the takeout leg of the floor triangulation and the serial-acquirer deal history.
5. **Private-market rounds** for marks on private stakes — sourced, labelled E.
6. **Key Developments** as the filing-stream accelerant.

Where the two terminals disagree materially on a load-bearing figure, state both, name which was used, and prefer the one closer to the primary filing.


---

## 11. Route (c) — the public-source topology (v32, certified 2026-08-27)

**Reachable only on the `SCREEN-F1 <TICKER> route=c` sentinel.** The fixed topology in §1 is unchanged for every other run; this section does not amend it, it names a parallel one that uses no browser and no terminal session.

**Topology, five lines, printed before the requisition exactly as §1 requires — but different lines:** `sources: public only` · `EDGAR UA: <string>` (**unattended runs use the convention `stock-analysis vXX route-c <ticker> <owner contact e-mail>` — v37/P-C12 *(renamed v61 / P6.24: tagged `C12` here, which is also the gate's price-blind header check; `P-Cnn` marks a PAIR finding, `C0`–`C14` are gate checks — SKILL.md's gate-check table carries the namespace note)*. The v35 convention read `(owner contact on file)` and carried NO ADDRESS, and `www.sec.gov` answers a UA without one with HTTP 403, *"Your Request Originates from an Undeclared Automated Tool"*. `data.sec.gov` accepts it, which is why this survived four route-(c) runs: every one of them leaned on `companyfacts` and never touched the Archives host. On the POOL pair one leg lost ~20 minutes to 5 UAs × 4 paths × 3 retries and then routed the entire filing stream through Firecrawl at **21 credits against a 3–4 budget**, while the other appended an address and spent 7 — 28 credits for the pair against ~6 planned, which at batch scale is ~280 credits for a 20-name screen instead of 60. Set it once with `edgar.set_ua()` / `SEC_UA`; the address is not optional**) · `price feed: <host>, receipt <n> rows` · `Alpha Vantage: n/25 used this run` · `Firecrawl: n credits this run` (§12a-budget). There is no terminal browser line, no folder-bridge line and no download-destination line, because route (c) downloads nothing to the owner's machine and touches no folder of his. *(P11.31, corrected v69: this block read “Topology, four lines” and then named five — the fifth written as a parenthetical “plus `Firecrawl: n credits this run`” — which is **superseded**. §1's count is five on every route and the Firecrawl line is a member of it; a count that disagrees with its own list is how two legs print topology blocks of different length for the same run.)*

| Need | Route (c) call | Notes |
|---|---|---|
| Owner-earnings primitives | `data.sec.gov/api/xbrl/companyfacts/…` **through `scripts/xbrl.py` — never a raw `facts['us-gaap']` lookup (rule 215)** | Resolves both taxonomies by candidate tag. FY2009+ for a mature US filer; FY2017-18+ for a foreign private issuer |
| Note-level detail (SBC, leases, finance-lease additions) | `edgar.rfiles` / `rfile_rows` on the filing's `R##.htm` renders | Never the full 10-K document |
| Guidance record over **rule 197's capped window** — 8 guided periods quarterly, 4 annual, first issuance only *(P6.2, v61: read “last 8 guides”, **superseded**)* | `edgar.latest_results_8k(cik, start, end)` + `edgar.exhibit_text` per guided period — **the window is both-ended and `end` is T₀ on a backtest (v67)** | The `-index.htm` regex with `99` alone, per the v26 correction |
| Shares, fiscal calendar, beta | **shares: `dei:EntityCommonStockSharesOutstanding` (where `pipeline/envelope.py` has always read them) · fiscal calendar: companyfacts, as filed · beta: the own regression (rule 202a) blended with the two-leg industry composite (§8c)** — **rule 220 (v45)** | **`COMPANY_OVERVIEW` IS RETIRED FROM THE PRE-LOCK PATH (220), and under rule 202 it and `GLOBAL_QUOTE` are POST-LOCK calls: “Neither is made before the lock, for any reason, including the beta.”** *(P6.4, corrected v61: this row read “`COMPANY_OVERVIEW`, **script-extracted** … **Rule 202** — … Print six fields, never the payload”, and that text is **superseded**. It routed three PRE-LOCK fields through the call rule 202 names as the worst price-blind-wall hazard in the system — the connector is an MCP tool, so the entire payload, price and analyst target included, lands in the transcript before any script can touch it. Rule 202 says it is “replaced, not patched”. Post-lock, the vendor beta is corroboration only.)* |
| Industry beta, VW and EW | `macro.ff_industry_beta(name, years, as_of)` · `macro.damodaran_betas` — **TWO legs, exactly as `sources.COMPOSITES` composes `beta_industry`**; ~~`macro.peer_betas`~~ **is DELETED from the discount rate (P6.6, v61 — §8c row 3 carries the full correction)** | The VW/EW basis is stated every time (the NVO finding) |
| Daily price + benchmark, 10-yr | `public_px.load_public_px(sym, 10, 'c')` then `split_guard` | **Raw close.** Certified exact against the TMUS and PEG route-(a) memos |
| Risk-free rate | `macro.py` treasury feed | Unchanged from route (a) |
| Current price | `POLYGON_GET_PREVIOUS_CLOSE` — the route-(c) pin, `sources.pin_for_route('current_close', 'c')` | **Post-lock only**, and ONE source: `sources.failed('current_close')` is the disposition, never a second feed. *(P11.23, corrected v69: this row read “`GLOBAL_QUOTE` or the feed's latest close”, which is **superseded** twice over — `GLOBAL_QUOTE` is an Alpha Vantage call the registry RETIRED in v45 and does not carry at all, so it would have spent quota the §8c budget does not account for; and “or the feed's latest close” is a second provider chosen at runtime for a pinned field, which rule 220 forbids.)* |
| Bear-exit trough / percentile objects | **Rule 40c (v39): price ÷ the denominator that was KNOWN AT EACH OBSERVATION DATE** — the FY+1 consensus EPS as of that date where the estimate history reaches, else the trailing-twelve-month actual, stamped as a trailing basis and carried consistently into the warranted multiple | Inside the rule-216-severed, ≥50%-segment window. **Where the estimate history cannot reach back across the window: the trough is the 10th-PERCENTILE observation, not the minimum, and any observation whose realized-forward denominator exceeds its trailing denominator by more than 25% is excluded from both the trough and the percentile.** *(P6.3, corrected v61: this row still mandated the pre-v39 construction — “Realized-forward series per **rule 40c (v35)**: price ÷ next-4Q actual headline EPS” — which 40c (v39) **DELETED as a HINDSIGHT object**. Route (a) takes an observation percentile of the multiple actually paid, which is expectational; a realized-forward denominator manufactures a trough that never traded on any issuer with a post-window earnings spike. On MUSA both legs independently derived 5.77–6.01× against a series median of 15.4×. The correction is worth **+0.6 to +0.9 of F1**.)* |
| Terminal-margin ceiling document | Investor-day / CMD 8-K + exhibits via `edgar.py` (**named requisition object, v35**) | A transcript-only pull misses it — the WDC leg's gap (entry #11) |

**Routes tested and rejected, so they are not re-tried:**

- **Yahoo Finance** (`query1`/`query2` chart API) — HTTP **429** from the container *and* from the device VM, cookie-seeded or not, on every attempt. Both egress through datacenter address space. It works from the owner's own browser; it is not an unattended route.
- **Stooq CSV** — returns HTTP 200 carrying a JavaScript bot-challenge page, not CSV. Silent failure of exactly the canvas-read kind: it does not error, it returns something page-shaped with no data in it.
- **Alpha Vantage `TIME_SERIES_DAILY_ADJUSTED`** — premium-gated on this key (re-verified 2026-08-27). `TIME_SERIES_DAILY` at `outputsize=full` is the fallback of last resort and costs one of 25 daily calls; the certified feed costs none.
- **`api.nasdaq.com` historical** — read timeout at 30s.

**Struck with no public equivalent, and therefore the reason route (c) is F1-only:** Estimate History, short interest, the five-year multiple percentile, Key Developments, ownership and activism.


---

## 12. Connector routes (v34) — certified, brokered, and rejected

Three connectors were evaluated against the topology on 2026-08-29. **Each entry states what was tested, not what was expected.**

### 12a. Firecrawl — CERTIFIED. It closes row 13, the last open route.

**The transcript route (`data-sources.md` §3 row 13) was the only uncertified item left after entry #7, and it is a CORE file for F1** because it carries the latest guide's components. It is now certified on **both** routes:

```
firecrawl_search "<company> Q<n> <year> earnings call transcript"
  → the issuer's IR event page
  → firecrawl_scrape(<transcript PDF url>, parsers:["pdf"], formats:["markdown"])
```

**Certified 2026-08-29 on TMUS Q2'26:** returned the full **LSEG StreetEvents edited transcript** — speaker-attributed, prepared remarks and Q&A — as clean markdown from a free issuer-hosted `q4cdn` URL, in **two calls and zero screenshots**.

> **This supersedes the FactSet transcript route on route (a) as well.** The certified FactSet path is navigate → double-click the results row → wait for a viewer-fusion tab → screenshot-and-zoom reads, because the pane returns navigation chrome to page-text and **does not error** (entry #1's open item, settled entry #2). Firecrawl is fewer calls, no screenshots, an order of magnitude less context, and no dependence on the owner's machine. **Where both are available, Firecrawl is the primary and FactSet is the corroboration.**

**The route is TIERED, and the provenance line names which tier ran — they are not the same object:**

| Tier | Source | Provenance line |
|---|---|---|
| **1** | Issuer-hosted LSEG/StreetEvents edited transcript (typically `q4cdn`) | `transcript: issuer IR, LSEG edited, <url>, <date>` |
| **2** | Reputable third-party edited transcript, fully readable | `transcript: third-party edited (<publisher>), <url>, <date>` |
| **2p** | Third-party transcript located but **access-gated or partial** (v35) | `transcript: third-party partial (<publisher>), <url>, <date> — components carried by <the named fallback>`. A full terminal corrected-transcript read is the certified fallback that carries the guide's components, and the tier line names **both** |
| **3** | None available | The press-release outlook line plus the 10-Q carry the headline guide, **and the memo says the call's components were not available** |

*Tested: TMUS returned tier 1. BSX returned tier 2 — its IR hosts no transcript PDF. **WDC returned tier 2 on one leg and tier 2p on the other, the same day — retrieval is nondeterministic across runs, which is exactly why the tier line exists (entry #11).** Do not assume tier 1 and do not report a tier-2 read as a transcript without the label.*

> **Pre-lock hygiene (v35).** The transcript is a pre-lock CORE fetch, and third-party transcript pages routinely carry **price, beta, returns and consensus chrome** — on the WDC pair the certified route itself delivered a live quote through the wall. Three obligations: the scrape's **guidance components are extracted into working state**; every market figure on the page is **inventoried** under incidental exposure; and the anchoring audit clears the pre-registration **against that inventory, line by line** (the route-(c) exposure-audit form, adopted as the audit's standard shape wherever pre-lock exposure occurred). **The search step is capped at 2 queries** before falling back to the terminal pane (route (a)) or the press-release + 10-Q route (route (c)) — a tier chase spent 11 credits on one WDC leg against a 3–4-credit budget.

**Firecrawl is also the certified fallback fetcher for any public page the container's plain HTTP cannot reach.** Yahoo Finance's chart API returns **HTTP 429 to the container and to the device VM** (both egress through datacenter address space) and **200 through Firecrawl's proxy**, with full adjusted-close series. The certified price feed (`public_px`) is unchanged and remains primary — it reproduces the terminal exactly (rule 203) — but Yahoo via Firecrawl is now an admissible **second price source**, and the NVO run is the standing evidence for why a single uncorroborated number is dangerous.

**`firecrawl_monitor_create` — the tripwire mechanism the framework has always described and never had.** Every memo carries dated thesis-breakers with tripwires and a score expiry (the earlier of the next earnings date or 45 days). A monitor per tripwire fires when one trips instead of the score going quietly stale. **Optional, never required for a score**, and never a source of scored evidence — a monitor's alert is a prompt to re-run, not an input.

### 12a-budget. Firecrawl credit budget — free tier, and where it actually binds (v34)

**Free tier: 1,000 credits per month, recurring, no card. Concurrency: 2.** Costs: scrape / crawl / map / monitor **1 credit per page**; search **2 credits per 10 results**; interact 2 per browser-minute.

**Per analysis run the skill spends 3–4 credits:**

| Call | Credits |
|---|---:|
| `firecrawl_search` for the transcript | 2 |
| `firecrawl_scrape` the transcript PDF | 1 |
| *(optional)* Yahoo as the second price source | 1 |

**That is ~250 single-name runs a month, or ~12 twenty-name screens.** The analysis path is nowhere near the ceiling and will not be. **Print `Firecrawl: n credits this run` in the topology block beside the Alpha Vantage line (v35 — the monthly counter is not queryable in-session; both WDC legs reported the impossibility independently, so the line now asks for the number a run can actually know).**

**Two places it does bind, and both are avoidable:**

1. **Monitors are the real consumer.** One credit per page per check. **Twenty tripwires checked daily is 600 credits a month — 60% of the tier for a feature that never touches a score.** Weekly is 80. **Default the tripwire cadence to WEEKLY, cap the register at 20 monitored tripwires, and never monitor anything that is not a dated thesis-breaker.** A monitor is a prompt to re-run, never a scored input — so a missed day costs nothing.
2. **Concurrency 2 is below the batch's fan-out.** The orchestrator runs 4–6 subagents in parallel; if each calls Firecrawl at once they queue or fail. **Serialize the transcript step in a batch** — the same treatment the Alpha Vantage 25-call budget already gets, and for the same reason.

**If the tier is ever exceeded** the failure is a refusal, not bad data, and the disposition is **`sources.failed('transcript')` — report the raise code and stop.** The 8-K headline range remains available under `filings_8k`, its OWN pinned field, and the memo says the call's components were unavailable; it is never printed as though the components had been read. *(P11.27, corrected v69: this read “the documented fallbacks stand: the FactSet pane on route (a), the press release plus the 10-Q on route (c)”, which is **superseded** by rule 220 and by §3 row 13's own v67 correction. `transcript` is pinned to Firecrawl as PRIMARY ON BOTH ROUTES (§9), so the FactSet pane is a second provider consulted because the first did not answer, and a press release plus a 10-Q is a different document class that does not carry the guide's components at all — the field the year-1 bridge consumes.)* **No retry loops** — the budget is spent for the month, and a run that burns it on retries takes the next run's credits with it.

### 12b. Composio — BROKERED, not connected. It reaches exactly the struck list.

The three inputs struck from route (c) were estimate revisions, short interest and the five-year multiple percentile. Composio brokers tools for all three:

| Tool | Feeds | Rule |
|---|---|---|
| `TWELVE_DATA_EPS_REVISIONS` | the year-1 anchor's **bias term** | 206 |
| `POLYGON_GET_SHORT_INTEREST` | FINRA bi-monthly + days-to-cover → **`c` receptivity read 3** | 205 |
| `TWELVE_DATA_INSTITUTIONAL_HOLDERS` | ownership and float → same read | 205 |
| `TWELVE_DATA_GET_STATISTICS` | valuation statistics | — |

**None is connected.** Each needs `COMPOSIO_MANAGE_CONNECTIONS` and a provider key. **None of that gates `c` any more: 217c (v44) closed all three receptivity inputs from sources route (c) already carries — `EARNINGS_ESTIMATES` for revisions (rule 200b makes the call mandatory anyway), and `pipeline/receptivity.py` for the short-interest and five-year-percentile reads — so the axis is RUN IN FULL and `receptivity(..., strict=True)` RAISES if an input is skipped while its source is live.** *(P6.25, corrected v61: this read “route (c) keeps running `c` on the mechanism axis alone (rule 200)”, repeating rule 200's own stale clause. **Superseded by 217c**, and rule 200 is corrected at its site. The connectors above would add convenience, not the axis.)*

> **`BENZINGA_GET_CONSENSUS_RATINGS` is inadmissible pre-scoring.** `research.md`'s analyst-view quarantine holds: consensus **estimates** are data about expectations and may be used pre-lock; consensus **ratings and price targets** are conclusions and wait until after both factors are scored. A connector does not change what a number is.

**The `mechanism axis only` stamp is RETIRED (217c, v44) — it is not printed on a run whose three receptivity inputs all resolved, which on route (c) is now every run.** *(P6.25, v61: this line read “**When these connect**, route (c) gains `c`'s receptivity axis and the orchestrator's `mechanism axis only` stamp is retired — but not before”. It made the axis contingent on connectors that are still unconnected, four releases after 217c supplied the axis from sources the route already carries. **Superseded.** Where an input genuinely does not resolve, `receptivity(..., strict=True)` raises and the run reports the raise code — it does not quietly reprint the old stamp.)*

### 12c. Playwright — TESTED AND REJECTED for the terminals. Recorded so it is not re-proposed.

~~**Playwright launches its own browser context with no cookies. Tested 2026-08-29: it does not share the owner's signed-in Chrome session, so it cannot drive FactSet or Capital IQ.**~~ **SUPERSEDED v48, 2026-08-30 — the conclusion was right about the mechanism and WRONG about the consequence.** Playwright does not inherit Chrome's session, and it never will. **But its profile PERSISTS, so the owner signs in ONCE and the session carries across runs** — the 2026-08-29 test stopped at the sign-in page and inferred a dead end from it, which is the difference between "no cookies today" and "cannot be used".

**THE PLAYWRIGHT ROUTE IS NOW CERTIFIED (2026-08-30, GWW).** `browser_navigate` to `my.apps.factset.com/workstation/navigator/company-security/<slug>/<TICKER>-US`, then read the report with `browser_evaluate` walking `iframe.contentDocument.body.innerText`. **The workstation's iframes are SAME-ORIGIN, so the report text comes back as structured text in ONE call — no screenshots, no coordinate tables, no canvas exports.** That is the whole reason the Claude-in-Chrome route cost ~30 minutes per name: it was reading pixels where the DOM was readable all along.

**Guidance History is the proof, and it is strictly better than the transcript-derived build route (c) must use.** One call returned a dated table — Date Issued · Period · Item · Guid(Low) · Guid(High) · Mean · **Mean Surp %** · Actual · **Actual Surp %** · **Price Impact %** — across ten metrics per guide date (Sales, EPS, EPS non-GAAP, Gross Income, Gross Margin, Operating Income, CFO, Capex, Constant-Currency Revenue Growth, Share Repurchase), with actuals filled in for closed periods. **And FactSet's OWN precomputed accuracy line: `EPS Guidance (3Yr Avg.) Beat By +0.4%`, `SALES Guidance (3Yr Avg.) Missed By −0.0%`.** That is rule 207b's measured guidance error, already computed, where route (c) derives it by hand from transcripts.

**⚠ THE GUIDANCE-HISTORY PAGE PRINTS THE LIVE QUOTE IN ITS HEADER** (`$1,306.30` on the certification run, beside `Next Rpt Date`). **`sources.page_masked('guidance-history')` returns True, so the page is read ONCE, PRE-LOCK, MASKED: `sources.strip_quote_banner(...)` then `sources.assert_clean(...)` before anything else on the frame is read.** *(P6.7, corrected v61: this sentence read “It is on `sources.PRICE_BEARING_PAGES` and **must not be opened before the lock line.**” Both halves are **superseded**. `sources.PRICE_BEARING_PAGES` **was REMOVED** in v49, which destroyed the allowlist by counter-example — “a wall check that fails OPEN is worse than no check” — and the field `guidance_history` is pinned **pre_lock**, because rule 197's bias correction and the year-1 anchor are built before the lock. A leg that deferred this page to post-lock had NO guidance record at the anchor. The wall is held here by MASKING, under the declared single-read protocol, not by deferral.)* Found only because the certification run read the whole frame; a run that had scraped just the table would have carried the leak silently.

Its attractive capabilities are real and do not help here: `browser_snapshot` returns an accessibility tree rather than pixels, which would have solved the canvas-grid problem; `browser_network_requests` could capture the terminal's own JSON instead of scraping rendered output. **All of it is behind a login it cannot pass.**

> **Do not attempt to log in inside the Playwright context.** That is a second concurrent FactSet session, and entry #1 records exactly that outcome: *"FactSet session was disconnected by a second login."* The workaround is worse than the gap.

**Playwright is not part of the topology.** For public pages needing JS rendering, **Firecrawl is strictly better** — server-side, no machine required, and therefore usable on route (c), which is the whole point of route (c).


---

## 13. XBRL is two taxonomies, and reading one of them excluded every foreign issuer (v34.2)

> ### 215. Resolve concepts through `scripts/xbrl.py`. A raw `facts['us-gaap']` lookup is a defect.

**XBRL coverage is not the constraint — knowing which taxonomy to read is.** Every SEC domestic filer has filed XBRL since the 2009–2011 phase-in, and foreign private issuers reporting under IFRS have filed the IFRS taxonomy since periods ending on or after roughly December 2021. **There is no "handful of covered companies."** What varies is the tag name, and a filer may use any of several valid tags for one concept.

**A `us-gaap`-only lookup reports "not found" for data that is present**, and the run then discloses an omission that does not exist. Measured 2026-08-29:

| | Taxonomy | Resolved | History from |
|---|---|---:|---|
| BSX · WDC · MSFT | `us-gaap` | **10/10** | FY2009–2010 |
| NVO | `ifrs-full` | 9/10 | FY2017 |
| SPOT | `ifrs-full` | 8/10 | FY2018 |

*NVO carries debt as `Borrowings`, not `LongTermDebt`; NVO and SPOT both carry SBC as `ExpenseFromSharebasedPaymentTransactionsWithEmployees`, not `ShareBasedCompensation`. Same concepts, different names — and a one-taxonomy reader sees none of them.*

**Three real limits for IFRS filers, each disclosed rather than worked around:**

1. **Capex is tagged inconsistently.** `xbrl.IFRS_WEAK` names the fallback order: the R-file render of the cash-flow statement (`edgar.rfiles` / `rfile_rows`), then the PP&E note's additions line. **Name the route used in the provenance line.**
2. **History is shorter** — FY2017–18 rather than FY2009. Enough for the 8-quarter trend and the trailing-8Q EPV base; **not enough for a ten-year ROIC series.** Say so rather than computing a shorter series and labelling it the same.
3. **The reporting currency is usually not USD.** `data-sources.md` §2's currency-declaration rule applies in full on route (c): state the currency per concept, verify one known figure against a filed number, and print the reconciliation line.

**Print `xbrl.coverage()`'s resolution table in the topology block on every route-(c) run** — taxonomy, resolved n/10, and any missing concept with the fallback taken. A primitive is never reported missing until the resolver has run.
