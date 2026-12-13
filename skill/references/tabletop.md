# Tabletop pair — the pre-flight construction quiz (v37)

**Never read during an analysis.** This is a test instrument for the orchestrator: it finds rule ambiguity for the price of a quiz instead of the price of a live acceptance pair.

## Protocol

1. **Two agents, blind to each other**, each given ONLY the skill tree. No company, no data source, no web. They may run the tree's own scripts (the engine is part of the rulebook); they may not consult anything else.
2. Each answers every question below — **numerically where the question is numeric** — citing the governing rule number per answer, in one or two lines each.
3. The orchestrator **diffs the two answer sets. Any divergent answer is a defect in the rulebook** — two competent readers found two readings — and is fixed before any live pair is spent. The fix is a rule change, never "one of them was careless": if careful reading were sufficient, the last three acceptance rounds would have needed no fixes.
4. **The quiz detects divergence, not error**: two identical wrong answers pass the diff. The orchestrator's own reading serves as a third opinion for that case, and live pairs remain the backstop. Results are recorded as a working paper and one line in the run log.
5. A question both agents answer identically across two consecutive tabletop runs may be retired; new questions are added whenever a live pair or a coverage run finds a seam the quiz missed — the quiz grows the way the conformance gate grows: one defect, one check.
6. **RE-ASK EVERY QUESTION BEHIND A WORDING FIX (v37, entry #13).** Tabletop-1's T4 rewrote 218(ii)'s giveback clause and the question that produced it was never re-asked; the new wording was **still wrong** for a case neither agent had raised, and it cost a live pair to find. A fix written in response to a quiz answer is not verified until the same question is answered again against the changed text.
7. **Q29–Q41 are the v37 additions**, one per defect the POOL pair found. They are the questions that would have caught C2, C3, C4, C5, C6, C7, C10, C11, C16, C17, C18 and C19 for the price of fourteen minutes.

## Questions

**Valuation mechanics**

1. The trailing-8-quarter reported EBIT sums to $8,000M, and the window contains one individually disclosed, one-time litigation **gain** of $200M (appears in one quarter of eight). Marginal tax 20%, WACC 10.0%, net cash $500M, 400M current diluted shares, FY-average diluted 385M. Write the EPV floor bridge line by line and the per-share floor.
2. Own 5-yr daily regression beta 1.30 (R² 0.25). Industry legs, apposite basis, relevered: 0.95 (FF49 VW) and 1.05 (Damodaran). Market cap moved 3.4× inside the window; index weight 0.4%. A post-lock provider figure reads 1.80. State the locked beta, the disclosed band, and which rules combined them.
3. Same facts, except the cap moved 2.1× — but the window contains a spin-off of 40% of the company's revenue. State the locked beta and the governing rules.
4. Analysis date 2026-03-10; the current fiscal year ends 2026-12-31. State the NTM-from-today straddle weights.
5. The issuer guides one quarter: guided-quarter revenue YoY +20%; the base path's next fiscal year grows +8%. State the three unguided quarters' YoY rates.
6. Rule 206's dispersion on 8 residuals: which estimator, exactly?
7. The guided headline metric is quarterly non-GAAP EPS with a measured record of +6% mean error; the revenue guide's measured error is +2%. Construct the year-1 anchor's guided quarter: which bias, applied to what, and what are the component guides for?
8. Terminal-margin ceiling: the issuer's only long-dated margin statement is ">30% non-GAAP operating margin" from an investor day. The model runs GAAP. What is the base-case ceiling and what must be printed?
9. A one-time gain and a recurring "restructuring" charge (present in 4 of the last 8 quarters) both sit in the EPV window. What happens to each?

**Bridge and exits**

10. Current multiple 25.0×, warranted 8.0×, c = ⅓, own 5-yr 75th-percentile 9.0×, trough 4.0×, modeled bear EPS cut 30%, full-scale cut 50%. Compute the base exit and the bear exit, then state what governs the bull exit and why.
11. On route (c), with no consensus source, what supplies (a) the 5-year trough forward multiple, (b) the bear EPS-cut numerator's consensus stand-in, and (c) the full-scale cut in an F1-only scope?
12. The recognition diagnostic reads 78% of the base return from the multiple. Which c-sensitivity points must print?

**Bear adequacy and probabilities**

13. References: floor $40, analogue $95, market-implied bear $70. Price $100. Locked bear $35. State the test outcome and the value the bear leg carries forward.
14. Same references, locked bear $95.50, price $60. State the outcome, the target, and the clause that names the target.
15. The issuer beat its last six quarterly guides by a stable +3%. May the probability ledger move Bear→Base −5pp on that record? Where does the record enter the score?
16. Postpaid churn worsened YoY in Q1 and Q2 while margins expanded and the guide was raised. Does the rule-206 cap bind, and under which reading of "declined"?
17. Price sits above the locked bull after the mandated re-run survives. State the asymmetry treatment and E's leg weights, exactly.

**Process and scope**

18. One dividend is declared with an ex-date inside the 6-month window; the issuer's quarterly cadence implies a second. What does the horizon total include, and how is it marked?
19. The drawdown-episode candidate window straddles a distribution that printed a −22% single-day raw-close gap. What happens to the series, on which routes, and what governs borrowing anything from before the gap?
20. The ≥50% dominant-segment test for a 2019 episode: measured on what, exactly?
21. An F1-only run: is `research.md` read? Is the Monte Carlo diagnostic run? Cite the lines.
22. The transcript search finds only an access-gated third-party transcript; the terminal's corrected-transcript pane carries the full guide. State the tier recorded and the provenance line's content.
23. What does the topology block's Firecrawl line say, verbatim shape?
24. Route (c), F1-only: state the three wall-clock marks that apply.
25. When may `COMPANY_OVERVIEW` be called, and which of its fields stays quarantined even after the lock — until when?
26. Residual-income persistence ω: what value, and what licenses a different one?

**Engine and profile (v36)**

27. A leg computes the warranted multiple by hand in its paper as locked base ÷ NTM and gets the same number the engine prints. Defect or not, and under which rule?
28. Name the file a leg must write beside `state.md`, and list four things it must contain.
29. Under the SCREEN determinism profile, a cyclical's trailing-year operating margin is 30%, its 10-year mean full-year margin is 10%, and management publishes no long-dated target. State the base, bear and bull terminal margins before any cited steps, and the maximum cited deviation.
30. Under the same profile, what **three** judgments remain to the leg? *(v61 / P6.15: this asked for “four” and was testing rule 218's stale list — **217b removed primitives sourcing from judgment**, so the fourth item is **superseded** and a leg that answers four is quoting a struck clause.)*
31. Two blind route-(c) legs are dispatched on the same name for an acceptance test. Name the two artifacts the orchestrator diffs first; name the **standing order's** three-step pair ladder; and separately name the three manufactured-convergence mechanisms that must be tested for **before any score is read**. *(v37, tabletop-2/T9: the previous wording said only "the three-step test order" and the two agents answered the two different three-step objects — an instrument defect, not a rulebook one, but it cost a diff.)*
32. H6's `old E` when the dispersion widening entered the legs qualitatively and is not separable: constructed how?


**v37 additions — one question per POOL-pair defect (entry #13)**

33. Price $188.07, locked bear $144.86. Compute E's asymmetry leg and state the branch for each of these locked bulls: **$187.20 · $188.06 · $188.08 · $192.00 · $210.00**. Then state, in one sentence, the invariant rule 209b asserts and the two limbs the conformance gate uses to test it. *(C2 — a worse bull scored 0.5 higher in v36.)*
34. An issuer guides full-year EPS once each February and reaffirms or revises it in each of the next three quarterly releases. Its last four February guides missed by +6.5%, −19.2%, −16.9%, −4.2%; the four before those missed by +2.5%, +3.2%, +35.5%, +70.4%. State **n**, the window, the mean error, and the anchor you would apply to a July guide of $10.81 — and say what the vintage clause requires you to print. *(C3.)*
35. Same issuer books 34% of annual sales in Q2 and 20% in Q1. The measured record has no stable sign. State the fallback anchor construction, in words, and name the clause that prohibits the obvious alternative. *(C3, the seasonal fallback.)*
36. Under the SCREEN profile: 10-year nominal revenue CAGR 6.4%, rf 4.73%, trailing 5-year mean ROIC 16.6% with a window high of 22.1%. State terminal `g` and terminal ROIC, and what a single cited step may move each to. *(C4.)*
37. Under the SCREEN profile, state Group 2's starting return, its fade, and how many decay mechanisms apply. *(C5.)*
38. FY2025 operating margin 10.969%; TTM to the latest reported quarter 10.757%; 10-year mean 12.146%; no management margin target disclosed. State the corridor's floor, midpoint and top, and which of the two trailing figures is the corridor endpoint. *(C6 + C7 — and note which is bear and which is bull.)*
39. The locked base is a 55/45 blend of four cells, two of them non-DCF. State exactly what the reverse-DCF rate is solved on, what is printed beside it, and how a non-DCF cell is handled. *(C10.)*
40. The analysis date is 2026-08-30; the last completed fiscal year ended 2025-12-31; the guided year is FY2026. State `rev0`, what year 1 is, the valuation date, the direction and size of the roll, and where the part-elapsed guided year sits. *(C11.)*
41. An issuer's dividend record dates over the last year were 2025-11-12, 2026-03-12, 2026-05-14 and 2026-08-13, each declared about ten weeks earlier. The scored window is 2026-08-30 → 2027-02-28. State the dividend total the horizon carries, its mark, and the two things the paper must print. *(C16 — the legs split 2× on this.)*
42. Group 2's base sits 20% below the EPV floor **and** its terminal-value share is 81%. State the weights and cite each increment. Then state whether a 40% floor breach would license a second increment on its own. *(C17.)*
43. The only drawdown episode overlapping the 5-year multiple window is still open (unrecovered). State whether it may set 40c's full-scale cut, whether it may set rule 210's analogue, and the one-sentence reason the two rules differ. *(C18.)*
44. `mc()` is run and its median sits 30% above the locked base. State the basis it must run on, what must be printed if a single method was used instead, and whether any locked value moves. *(C19.)*
45. `xbrl.coverage()` returns a tag for `cash` whose most recent fact is dated seven years before the filer's latest reported period. What does `resolved n/10` report, and what must the leg do? *(**P-C13**; renamed v61 / P6.24 — this question tags the v37 `xbrl` staleness PAIR FINDING, and the gate's own `C13` is the cross-rule contradiction detector in `pipeline/crossrules.py`. `C0`–`C14` are gate checks; `P-Cnn` is a pair finding. `scripts/xbrl.py` and `scripts/constants.py` still carry the bare `C13` tag for this same finding.)*
46. A leg's `inputs.json` omits `band_locked_cells`. What happens, and why is that the correct behaviour rather than an inconvenience? *(C20.)*


**v67 additions — the as-of wall (audit pass 7, lens L3)**

*This quiz asked 46 questions and **not one of them named an as-of date, T₀ or a backtest** — on a skill whose stated feature is as-of analysis, and while `backtesting.md` §1 was re-anchoring nine machinery objects to T₀ without naming the call that carries any of them. The instrument that exists to find rule ambiguity had never once posed the case the whole lens is about (P10.21). Each question below is one route that had no test.*

47. The user supplies an as-of date of 2023-02-10. The filer's FY2022 10-K was **filed** 2023-02-20. State (a) the exact mandated call you make for the annual revenue series and every argument you pass it, (b) whether FY2022 is in the series it returns, and (c) what `primitives.latest_reported_period(facts, as_of)` returns here and why that is not the latest period **end** on or before T₀. *(P10.21.)*
48. Same run. That FY2022 revenue was restated in 2024 and both facts sit in the payload with their filing dates. State which value the series carries at T₀, and the one-sentence reason. *(P10.21.)*
49. T₀ is 2023-06-30 and the Kenneth French zip cached on this box ends 2026-06-30. Write the industry-beta calls for **both** legs of the composite, state the FF regression's window, and say what the unbounded call would have put into it. Then say why the two legs are re-anchored by different rows of `backtesting.md` §1 rather than by one. *(P10.23.)*
50. A backtest at T₀ needs the Phase-0 envelope verdict. Name **every call in the chain** from the price fetch to the printed `ENVELOPE PASS` line, with the argument that carries T₀ in each — and name the one field of the result that would otherwise assert something the number beside it cannot support. *(P10.24.)*
51. The `COMPOSIO_SEARCH_FINANCE` payload holds 320 weekly closes ending today, of which 261 fall at or before T₀. State the call, what the reading is taken over, and the basis label the memo must carry. Now suppose only 150 fall at or before T₀: state exactly what happens, and what the run does next. Then name which of rule 200's three `c` reads is unaffected by the vendor's window, and why. *(P10.25.)*
52. You are appending the run-log entry for that backtest **at delivery**, before any grading block exists. List every field of the entry header, and say which one makes the entry distinguishable on sight from a live run of the same name written the same day. *(P10.26.)*
