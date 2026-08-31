# Valuation — Industry Annex

**Load this file only when the company's profile matches one of the sections below.** For ordinary operating companies — software, consumer, industrial, media, services, subscription platforms — `valuation.md` alone is sufficient and this file should be skipped. Attention spent reading vessel NAV before analysing a subscription business is attention not spent on the two methods actually being run.

All rules in `valuation.md` — the price-blind wall, independence test, discount-rate build-up, terminal discipline, the equity bridge — apply unchanged here.

---

## Profile → method map

| Company profile | Preferred primary | Independent cross-check |
|---|---|---|
| Bank | Justified P/TBV | Residual income or FCFE |
| Life insurer | Embedded value / appraisal value | Justified P/TBV |
| P&C insurer | Normalized combined ratio + investment income | Justified P/TBV |
| Asset manager / exchange | Fee-stream DCF on AUM or volume | Owner-earnings DCF |
| REIT / property | NAV on stabilized NOI and market cap rates | AFFO valuation or FCFE |
| Regulated utility | Rate base × allowed ROE | Dividend discount |
| Telecom | FCFE DCF | CBCV |
| Semiconductor / cyclical hardware | Mid-cycle earnings power | Replacement cost |
| Shipping / tankers / dry bulk | NAV on vessel values | Mid-cycle earnings power |
| Airline | Mid-cycle earnings power | Fleet NAV / replacement cost |
| Homebuilder / developer | Inventory-adjusted NAV | Mid-cycle earnings power |
| Mature miner / commodity producer | NAV / mid-cycle project valuation | Normalized production economics |
| Pre-production resource | Project NAV | Real options or unit/resource valuation |
| Royalty / streaming | Asset-by-asset NPV | Unit / resource valuation |
| Pre-revenue biotech | Probability-weighted rNPV | Real options on platform value |
| Infrastructure / project | Project DCF | Capacity / unit economics |
| Conglomerate / holdco | SOTP with Tier 1 segment methods | NAV with stated holdco discount |
| Serial acquirer | Acquisition-adjusted owner-earnings DCF | Residual income |
| Distressed / near covenant breach | Liquidation value | Real options on equity |
| Cash-rich shell / post-asset-sale | NAV | Liquidation value |

**The two columns are the two GROUPS, not the method count.** `valuation.md` §4's minimum — **four central methods in two independent groups of two** — applies unchanged: the *Preferred primary* seeds group 1 and the *Independent cross-check* seeds group 2, and each group's second method is a rearrangement of the same variables drawn from `valuation.md` §3's arsenal (owner-earnings DCF + FCFF DCF is the model of a pair). The two columns are chosen to be independent of each other on the §4 test, which is the property the spread gate runs on — between the two group averages, never within a group. **Where disclosure supports fewer than four admissible central methods, §4's shortfall clause governs: run every admissible one, group what can be grouped, and state the shortfall in the evidence disclosure.**

*(P11.40, v69 — this map delivers exactly TWO methods per profile while this file's opening says every rule in `valuation.md` applies unchanged here, and `valuation.md` §4 requires four in two groups of two. A leg reading the map as the method COUNT locked a base off two methods, one per group; measured on one constructed set that is a **30.0% spread against 17.6%, gate row 2 against gate row 1, and a locked base 3.60% apart** from the four-method reading of the same evidence. The map was never a count — it names the two independent lenses for a profile, which is the hard judgment; the count comes from §4 and is stated here so the two files cannot be read apart.)*

---

## Specialist methods

**Justified P/TBV for financials.** `P/TBV = (ROTE − g) ÷ (COE − g)`. **The correct primary method for most banks** — state it as a formula with named inputs, not as a peer observation.

**Embedded value / appraisal value.** Adjusted net worth plus the present value of in-force business, plus the value of new business. State the risk discount rate and whether the figure is company-reported or reconstructed.

**Unit / capacity / resource valuation.** EV per subscriber, per MW, per tonne of reserve, per bed, per rig. For asset-defined businesses. Qualifies as a growth-free method.

**Probability-weighted rNPV.** Risk-adjusted NPV across development stages. For pre-revenue biotech and staged projects.

**Real options / option-adjusted NAV.** Where value is dominated by optionality on an uncertain continuous variable — an undeveloped mine as an option on the commodity price, a land bank, distressed equity as a call on enterprise value. Decision tree at minimum; Black-Scholes framing where the underlying and volatility are estimable. Distinct from rNPV, which handles binary technical outcomes but not continuous price optionality.

**Precedent transactions / private-market value.** Tier 2. What acquirers have paid for comparable assets, with control premium and synergy stated separately. Useful as a downside-floor input and for takeover candidates. Never a locked method.

---

## Industry-specific traps

- **NAV for miners** states the price deck, the discount rate (industry convention is often 5–8% real, which is *not* comparable to an equity cost of capital), and whether resources beyond reserves are included and at what haircut.
- **rNPV** states phase-transition probabilities and their source, separates technical from commercial probability of success, and models the exclusivity cliff explicitly.
- **Justified P/TBV** is highly sensitive to ROTE persistence. State whether the ROTE used is trailing, normalized or through-cycle, and why.
- **REIT NAV** states the cap rate's source and whether it is a market observation (Tier 2 contamination) or derived. Where derived from market pricing, the NAV is Tier 2.
- **Embedded value** is a company-reported figure resting on the company's own assumptions. Treat an unreconstructed EV as management's number, not an independent estimate, and say so.
- **Bank FCFE** must respect regulatory capital minima; distributable cash flow is capped by the capital ratio, not by earnings.
- **Utility rate-base valuation** depends on a regulatory outcome that has a date. Treat the next rate case as a scenario, not an assumption.
- **Cyclicals:** do not build a terminal value off a peak-cycle year. Mid-cycle earnings power exists precisely to prevent this.

---

## Ratio sets by profile

- **Commodity / mining:** EV/EBITDA at spot and mid-cycle, EV/reserve, realized price vs AISC, net debt/EBITDA, price/NAV.
- **Financials:** price/tangible book, P/E, return on tangible equity, CET1 or equivalent.
- **REITs:** price/FFO, price/AFFO, implied cap rate, NAV premium/discount, net debt/EBITDA.
- **Insurers:** price/embedded value, price/book, combined ratio, return on equity.
- **Utilities:** price/rate base, P/E, dividend yield and coverage, regulated ROE vs allowed.
