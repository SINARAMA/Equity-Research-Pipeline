# Requisition Manual — the handout for route (b), user-supplied files

**New in v25.** This file exists for one reader: the person at the terminal. `data-sources.md` §3 remains the **authority for every setting** — this file never restates a value, it points at the row and adds what §3 does not carry: where the report lives, what to click, and what to hand over for a scope smaller than a full run.

**Print it scoped.** A full run prints the Required set; an F1-only run prints the CORE block and nothing else. Printing the full Required set when only the CORE block is wanted is the failure this route exists to avoid. *(P11.22, v69 — this sentence read "fourteen rows when **five** are wanted"; the F1-only set is **seven** rows, because row 12 is CORE in every scope and `f1_engine.adequacy()` raises without the drawdown analogue it supplies. The counts are not restated here at all now: `data-sources.md` §3's CORE tags are the authority, per this file's own opening line, **superseded**.)*

---

## 1. How to print it

Head the handout with the standing settings, because they apply to every export and getting one wrong silently corrupts everything downstream:

> **Standing settings — every export:** Cell values = **Values**, never "Data Downloading codes" or "=FDS codes" · Basis **GAAP**, not non-GAAP · Format **Excel** · Action **New Workbook** · reporting currency (check the toolbar dropdown — **it inherits the previous session and a EUR default has been caught mid-run**).

Then the table below, filtered to scope, then the two closing lines from `data-sources.md` §7 (primitives count, and what the set produces).

**Name the ticker in every row.** "Pull the statements bundle" is ambiguous when the previous run was a different company; "Pull the RKT statements bundle" is not.

---

## 2. The files — where they are and what to click

Navigation is the FactSet web workstation. Every report is reachable by URL, which is faster and safer than the search boxes (§8 explains why the search boxes are banned — the global bar **appends** rather than replaces, and result cards mix entity, people and document rows):

```
https://my.apps.factset.com/workstation/navigator/company-security/<slug>/<TICKER-REGION>
```

| §3 row | Report | Slug | Where / what to click | Settings that are easy to get wrong |
|---:|---|---|---|---|
| **1** | Financials — as-reported bundle | `income-statement` | Global toolbar **download icon** (top right) → dialog → **Report dropdown → "Download All Statements"** → Download. **One export returns IS + BS + CF together** — do not export the three separately | **Periods = 25** · Cell Values = **Values** · as-reported, not standardized. Cash flow arrives **YTD**, which is expected — discrete quarters are derived, do not go looking for a quarterly CF view |
| **3** | Prices → Price Summary | `price-summary` | **No export.** Screenshot the volatility panel — raw / adjusted / unlevered beta × 90d / 52w / 3y / 5y with R², plus trailing σ. The **"As of"** line on the same page is the price timestamp | Send the whole panel, not one beta. The band across windows is a required disclosure, and one number cannot produce it |
| **4** | Estimates → Guidance History | `guidance-history` | **No export** — the table is DOM text. One screenshot at default zoom captures it | Default 3-year lookback is correct. If the newest quarter's guide is missing that is a known vendor lag, not a pull error — the transcript covers it |
| **8** | Financials → Ratios | `ratios` | **No export** — one screenshot | **Annual, all available years.** Per-share rows are unreliable on multi-class names (computed on the listed class) — those get recomputed from the bundle, so do not worry about them |
| **13** | Transcripts & Slides | `transcripts-events` | Scroll the results list, then **double-click** the target row — single-click only highlights it and leaves the previous document open. It opens in a **second tab** where the text is selectable | Latest earnings call. The part that matters is the **CFO's forward guide**, roughly the last third of prepared remarks. The full transcript is fine; the guide alone is enough |
| **9** | Overviews → Snapshot | `snapshot` | Screenshot | Only the **next earnings date** is CORE (it sets score expiry). EV and 52-week range are cross-checks |
| **12** | Prices → Price History | `price-history` | Toolbar download icon → **"Download…"** → radio **New Spreadsheet** → OK. **Two exports: the stock, then the benchmark** (`SPY-US`, or `QQQ-US` **only where the issuer is IN the Nasdaq-100** — *P6.11, corrected v61: read “for Nasdaq listings”, **superseded** by 218z row 15, “0.08 against QQQ only where the issuer is in that index”, which governs on every route and every scope*) | **Daily, not weekly** — the default is often weekly and it is the single most common silent error. 10 years or from listing, whichever is shorter |
| **6** | Estimates → Estimate History | `estimate-history` | **No export** — screenshot. To change fiscal period use the **keyboard** on the value combobox; clicking the "Fiscal Quarter" label only opens a tooltip | Default view (~24 monthly snapshots of the selected period) is what is wanted |
| **7** | Estimates → Surprise History | `surprise-history` | **No export** — screenshot | ~20 quarters. **Include the price-reaction column** — the reaction per event is the point, not the beat/miss alone |
| **5** | Estimates → All Estimates | `all-estimates` | Toolbar download icon → "Download…" → the dialog accepts extra identifiers, useful for batching peers | Current + 2 forward years. **The page header shows consensus rating and target** — send it only when the full run is past its lock, or crop the header |
| **10** | Peer fundamentals | same slugs, peer tickers | The **2–3** peers committed at Phase 0 (cut from 4–6, v28), same reporting window | Same settings as row 1 for each peer |

*(P11.28, corrected v69: this table carried a sixth column, **Feeds**, and it was a restatement of `data-sources.md` §3's Feeds cells in the one file whose opening paragraph says “this file never restates a value”. A restatement drifts, and both of these had. Row 12 read “**R** — the +10% base rate, median days-to-move AND the drawdown episodes” where §3 says the object is “NOT scored anywhere (v30) — no base rate, and the episode table is built in working state but not delivered”; row 8 read “**F5**, **F1**'s warranted multiple”, **superseded** by §3's “**Q**, and **E**'s warranted multiple”. Factor R was dissolved in v33 and F5 has no referent at all, against §3's own instruction “Name factors by what they measure, never by index.” A leg handing the row-12 export to the memo per this column computed and delivered a +10% base rate and a median days-to-move that no §3 leg delivers — two different memos out of one requisition. The column is DELETED rather than corrected, because a corrected restatement is still a restatement and drifts again at the next release; §3 is the authority and this file points at it. Nothing the operator needs is lost: the **§3 row** number in the first column is the pointer, and **which rows are CORE is §3 of this file below — the F1-only preset names them, rows 1, 3, 4, 8, 9, 12, 13** — which is what “print it scoped” filters on.)*

**Rows 11 (Damodaran) and 14 (Treasury 10-yr) are never requested.** They are fetched from public pages by `scripts/macro.py`. Do not go looking for them.

**Conditional files** (`data-sources.md` §4) are requested only when that company's profile triggers them — debt summary, capital structure, ownership, activism, multiples charts. Each is named with its trigger so the reason is visible.

---

## 3. Scope presets

| Scope | Files requested from the user | Roughly |
|---|---|---|
| **F1 only** | Rows **1, 3, 4, 8, 9, 12, 13** — row 9 for the earnings date, row 12 because rule 209's bear adequacy test needs the drawdown analogue *(P11.22, corrected v69: this cell read “Rows 1, 3, 4, 8, 13 — plus 9 for the earnings date; **12 optional in F1-only ONLY**” and counted “5–6”, which is **superseded**. `data-sources.md` §3 and §2 of this file both tag row 12 **CORE (v29)**, and §7's skeleton defines CORE as “needed for the lock”, so the preset marked a CORE file optional. Reproduced: `f1_engine.adequacy(bear_iv=78.0, floor=60.0, analogue=None, mib=65.0, price=100.0)` raises — “rule 209 (adequacy): reference 'analogue' = None is not a finite number” — so an F1-only run taking the preset at its word hard-stops at rule 209 AFTER the user has already handed over five files. §3 governs and the word “optional” goes. P9.57 corrected the disposition five lines below in v67 and left this cell and its count standing.)* | **7** |
| **Full run** | The Required set for that company's profile, plus triggered conditionals | 11–14 |

**F1-only trades breadth for time, never rigour.** Every rule that builds the lock still runs. What is given up is **Factor Q (30%, weights v6 — `0.70E + 0.30Q`, v33)** and the trading verdict *(P6.8, corrected v61: read “the three non-E factors (Q at 20%, M and S at 10% each — weights v5, v31)”, which is **superseded** — M and S were dissolved in v33 and there are two scored factors)* — see SKILL.md, *Scoped runs*.

**Row 12 is REQUIRED in an F1-only run and in a full run alike** *(P11.22, corrected v69: this opened “Row 12 is the judgement call in F1-only”, which is **superseded** by the disposition in the rest of this same paragraph — a file whose absence STOPS the run at rule 209 is not a judgement call, and the preset above no longer offers it as one)* — the price-history section, the bear-value reconciliation's drawdown analogue and the Risk Class σ test all need it. Supplied, the bear value is reconciled against the historical drawdown analogue. **Withheld, rule 209's bear adequacy test is NOT RUN: the run STOPS at that step and asks for the file.** *(P9.57, corrected v67: this read “the reconciliation loses one of its two legs and the run says so”, which is **superseded** — and it was wrong twice over. Rule 209 (SKILL.md:1011) computes **THREE** references, not two, and "the run says so" is a disclosure rather than a disposition: without the drawdown analogue both rails of `deepest ≤ bear IV ≤ shallowest` move, the backstop's `max(refs below price)` answers differently, and rule 209's both-rails cap on the bear horizon price silently becomes a no-op. P8.66 priced one reference substitution at 25.0% of the bear intrinsic rail and 0.32 of the Investment Opportunity Score. `data-sources.md` §3 row 12 already carries the matching disposition — "Pause and ask — there is no substitute route" — and SKILL.md's core-file-set note is corrected at the same time.)* Two extra exports; worth it where the bear is doing real work in the thesis.

---

## 4. What happens when the files arrive

1. **Conformance check first, before any number is used** (`data-sources.md` §6). Reported as a table: file · expected · found · OK/mismatch. A mismatch is named and that one file re-requested — the run never silently adapts to a file it did not ask for.
2. **Nothing is re-requested that can be DERIVED ARITHMETICALLY from a file already in hand**, and the derivation is named in one line. **A conformance mismatch never changes route:** where the mismatched file carries a field pinned under rule 220, the file is re-requested, or the disposition is `sources.failed('<field>')` and the raise code is reported. *(P11.27, corrected v69: this read “or pulled from a certified public route (EDGAR, treasury.gov, Damodaran — §9), that route is taken and named in one line”, which is **superseded** at `data-sources.md` §6, the line this one restates — a pinned provider answering wrongly is the exact trigger rule 220 refuses to let a run route around, and a certified public route consulted because the first source answered wrongly is still a second provider.)*
3. **The clock starts at the last file in hand**, not at the request.

**Common silent errors, in the order they actually happen:** weekly price history where daily was asked for · FDS formula strings instead of values · a currency inherited from the previous session · fewer than 25 periods · standardized where as-reported was asked for · a report pulled on the wrong share class. The conformance check exists for exactly this list, and each item on it has corrupted a real run somewhere.
