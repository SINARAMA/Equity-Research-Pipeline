# stock-analysis — skill retrospective, entries #1–#5

**Trigger:** the every-fifth-entry rule (SKILL.md, "Run log", item 3). Written 2026-08-27, covering **RKT · MSFT (backtest) · BSX · TMUS · NVO**, run against skill versions v15 → v25.
**Deliverable alongside this file:** `stock-analysis-v26.skill`. **Nothing in either changes anything until the skill file is saved.**

---

## 1. What the five entries actually show

Five runs, three of them full-scope, one backtest, one F1-only that was later widened. The corrections they generated fall into four groups, and the groups are not equally interesting.

**Group A — defects that survived being found.** Four separate rule or script defects were identified, written into the run log with evidence, and then *worked around again on the next run instead of being fixed*: the Factor 4 weight (12% in the rubric heading, 10% in the formula — raised in entry #2, again in #4, worked around in #5); the download-destination claim in `data-sources.md` §8 (cost entry #3 an entire export route, settled in entry #4, still wrong at entry #5); the F2 hard stop's missing option set (raised in #3, confirmed in #4, hit again in #5); and `damodaran_betas()` returning `vintage: None` (four consecutive runs). **This is the most important finding of the retrospective, and it is about the process, not the analysis.** The run log was doing its job — recording the defect with evidence every time — and the loop that turns a recorded defect into a shipped fix was not running. All four are fixed in v26.

**Group B — one wrong assumption about the world.** The skill assumed a US domestic filer everywhere it touched the filing stream. NVO is a foreign private issuer, and v25 had no idea what that meant: wrong XBRL taxonomy, wrong currency treatment, and — the consequential one — the belief that no transaction-level insider record exists. **The memo shipped that belief in its headline failed-reads line before it was caught.** The record does exist, under EU MAR Article 19, furnished on Form 6-K, and it is *more* informative than a Form 4 because the nature-of-transaction field is prose.

**Group C — a rule that fires on every case it is applied to.** The sensitivity-concentration test fired on TMUS, BSX and NVO — three consecutive runs, always on the discount rate. That is not three findings; it is one structural property of the method family, reported three times as though it were news.

**Group D — the things that worked and should not be touched.** The price-blind wall held on every run including the backtest. The year-1 guidance bridge caught a mis-specified model on NVO before it could reach the lock. Score expiry did exactly what it was built for on the MSFT backtest, forcing a re-run three months before the decisive print. The dual-basis owner-earnings rule surfaced the 287% gap that *is* the NVO investment question. None of these needed changing and none was changed.

---

## 2. Proposed rule changes, with the evidence sentence for each

Eleven changes, all implemented in `stock-analysis-v26.skill`. Rule numbers are the CHANGELOG entries.

| # | Change | Evidence |
|---|---|---|
| **155** | New `data-sources.md` §8b — foreign private issuers: annual filing, XBRL taxonomy, insider record, currency, terminal identifiers | The NVO memo's headline failed-reads line said "no transaction-level insider sweep is possible"; nine Article 19 announcements covering 36 transactions were in the 6-K stream and took four calls to retrieve |
| **156** | The Article 19 sweep is certified in `research.md` §4, and "no insider record exists" may not be written without running it | The sweep distinguished a CFO who sold 100% of an LTI award **without** a tax-cover label from two colleagues who sold 28.6% and 50.0% of the same award **with** one — a distinction the issuer drew, not the analyst |
| **157** | An independent verification read is mandatory before the pre-delivery checklist (`memo.md` §8.0), briefed on five defect classes | It found **eight substantive defects in an already-self-checked memo**, including an index return used for two different date windows and two insider transactions missing from a table the prose beneath it cited by name |
| **158** | Horizon dividends come from the issuer's ex-date calendar, never a run-rate | NVO's 2026 interim went ex nine days *before* the horizon opened and the final pays *after* it closes; half an assumed run-rate overstated every scenario by 2.5 points of return |
| **159** | The sensitivity-concentration test runs on the rate-neutral residual; a firing on the shared rate alone is a disclosure with a certified response, not a failure | It fired on TMUS, BSX and NVO — three consecutive runs, always on the discount rate, because any two groups discounted at the same rate share that rate as their dominant input |
| **160** | The F2 hard stop names its three options in the question itself | The stop fired on BSX, TMUS and NVO, and each time the option set was invented at the point of asking, making the three choices non-comparable |
| **161** | Factor 4's weight is 10% everywhere | Raised in entry #2, again in entry #4, worked around a third time in entry #5 |
| **162** | `data-sources.md` §8 no longer claims downloads land in the connected folder | Entry #3 lost the entire statements-bundle route to this; entry #4 found the file sitting in a folder the session could not see |
| **163** | Every recorded coordinate carries its viewport | Entry #4's coordinates replayed at a different viewport opened the Coverage menu instead of the search box — a **silent** mis-fire, because a menu opening looks like a page responding |
| **164** | `edgar.py` and `macro.py`: `submissions()` returns a list, `latest_results_8k()` returns a tuple, `damodaran_betas()` vintage regex fixed, `mar_article19()` and `mar_governance()` added | The vintage regex was tag-anchored against text that renders across tag boundaries, so it could never match — four consecutive runs. It now returns `January 2026` |
| **165** | Hypothesis register: H1 takes its first refuting observation; H4 opens | NVO's Group B ran at **149%** of Group A at a *higher* capex intensity than MSFT's 65% — opposite signs at the same trigger. And NVO's discarded own-regression beta was worth **4.3 points of score** |

---

## 3. What was deliberately NOT changed, and why

**The adversarial pass has failed to revise the score on four consecutive full runs** — MSFT, BSX, TMUS, NVO. On its face that is a rule that does not work: a check that never changes anything is ceremony. It was left alone, and the reason is entry #5.

On NVO the "score is 1.0 too high" case moved the total **3.03 → 3.03** — literally no change — because Factor 1 was already floored at 0.2 out of 10 and could not fall further. That is a fact about the scale's resolution at the bottom, which the investor profile deliberately compresses ("below 4.0 the only actionable message is *do not buy*"), not evidence of a soft pass. The pass also did real work on TMUS, where Case A carried the score across the 6.0 boundary — the only threshold that verdict turned on.

**The pre-registered trigger, recorded so the next retrospective does not have to rediscover it: a fifth non-revision on a case where the score is NOT floored is the evidence that the pass needs teeth.** Two candidate teeth, neither adopted now: require the pass to name a specific input and re-run the model rather than argue in prose (already the practice, not yet the rule); or require that where neither case moves the score by 0.5, the memo state which factor's *anchor table* — not which input — would have to be wrong for the case to succeed.

**Also left alone:** the length rule (v17 removed the word bar; five runs later nothing suggests bringing it back — the NVO memo ran long because the company is complicated, and the sections that ran longest are the ones a reader interrogates); the requisition manual and route (b), which have one run of evidence and need more before anyone tunes them; and the 25/50/25 probability anchor, which has not once produced a result the evidence argued against.

---

## 4. The open items no rule change fixes

These are carried forward as open, not solved:

1. **A second industry-beta source.** Named as the largest weakness in entry #4 and again in entry #5, on the input that decides the verdict in both. Damodaran is currently a single point of failure for the leg that moved NVO's score by 4.3 points and TMUS's F1 by 2.8. **This is the highest-value unresolved item in the log.**
2. **H1's mechanism.** Two observations, opposite signs, same trigger. The count is meaningless until someone explains why MSFT's accounting lens penalised and NVO's rewarded. The untested working explanation — that the sign depends on whether the DCF leg carries a terminal impairment the depreciation schedule does not — is checkable on the next build-phase company.
3. **A sector price series.** `n/m` in the price-history table for three consecutive runs. It is one export.
4. **F2's episode pool.** Three consecutive hard stops. v26 fixes how the question is *asked*; it does not fix that the data to answer it properly — an estimate series reaching back more than five years — is not available from the current terminal set.
5. **The Drive backup format.** Entry #4 logged that a whole-log snapshot carries transcription risk, because the Drive route takes file content inline. v26's delivery uses **per-entry backup files** instead, which is the fix entry #4 proposed; the older whole-log snapshots remain and are named in the new backup's header. Worth one more run before calling it settled.

---

## 5. How to read the score history so far

| Entry | Company | Scope | Score | Verdict | Note |
|---|---|---|---|---|---|
| #1 | RKT | full | 2.3 | SELL | |
| #2 | MSFT | full, backtest T₀ 2026-04-01 | 4.2 | SELL | Graded: **wrong call**; errors identified at T₀ did not explain the gap. Not threshold-eligible — selected after the outcome was known |
| #3 | BSX | F1 → full | 5.4 | HOLD | F2 INCOMPLETE |
| #4 | TMUS | F1 → full | 6.3 | HOLD | Machinery read BUY; verdict was a stated override. F2 INCOMPLETE |
| #5 | NVO | full | 3.0 | SELL | F2 INCOMPLETE. Score is 7.3 at the company's own measured beta — the widest distribution yet produced |

**Three of five carry `F2 INCOMPLETE`, and the fourth was a backtest.** That is the single most repeated qualification in the log, and item 4 above is why.

**One graded outcome exists.** One is not a track record, and the one that exists was not pre-registered, so it counts toward no threshold. **The programme has no evidence yet about whether these scores predict anything** — every hypothesis in the register is open, and the honest statement is that the framework's discipline is currently justified by its internal consistency, not by measured results.
