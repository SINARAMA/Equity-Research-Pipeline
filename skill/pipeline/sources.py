"""
pipeline/sources.py — THE PINNED PROVIDER REGISTRY (rule 220, v45).

THE PROBLEM THIS SOLVES IS NOT QUOTA. IT IS RUN-TO-RUN IDENTITY.

If a field comes from Alpha Vantage on Monday and from Polygon on Tuesday because the first
one was rate-limited, then two runs of the same name are not comparable, and the acceptance
test -- whose entire premise is that two independent legs on the same day should agree --
is measuring vendor drift instead of the skill. **A silent failover is the single most
dangerous thing a multi-provider setup can do**, and it is dangerous in exactly the way that
is hardest to see: it produces plausible numbers.

So: EVERY FIELD HAS EXACTLY ONE PROVIDER, NAMED HERE, IN CODE. A pinned provider that fails
RAISES with the field name. It does NOT fall back. Changing a pin is a release, with a
CHANGELOG line and a C1 regression entry -- never a runtime decision.

--------------------------------------------------------------------------------------------
WHAT THE FREE TIERS ACTUALLY SERVE, probed 2026-08-30 rather than assumed.

*(I assumed once already this session -- that Twelve Data's revision endpoints were free --
and was wrong. Every row below is a live call.)*

  ALPHA VANTAGE   25 requests/DAY. The binding constraint on the whole system, by a wide
                  margin, and the only quota that has ever forced a scheduling decision.
  POLYGON         5 requests/MIN, no daily cap. Daily bars limited to a TWO-YEAR ROLLING
                  WINDOW -- a request from 2016-01-01 returned its oldest bar at exactly
                  today minus two years. Serves SHORT INTEREST, which nothing else free does.
                  NOTE: `POLYGON_GET_STOCKS_CUSTOM_BARS` returns 401 "API Key was not
                  provided" through this integration; `POLYGON_GET_AGGREGATES` works. Use
                  the latter.
  TWELVE DATA     800/day, 8/min -- and USELESS TO US. Every endpoint we would want is
                  plan-gated on the free `basic` tier: /statistics, /profile, /splits,
                  /dividends, /earnings, /income_statement, /eps_revisions, /eps_trend all
                  return 403. It is pinned to NOTHING and is kept connected only because a
                  live connection costs nothing and documents the gate.
  COMPOSIO_SEARCH No authentication, no published cap. Weekly price series to MAX.
  EDGAR           No quota. AS-FILED. Requires a contact address in the User-Agent or
                  www.sec.gov returns 403.
  stockanalysis.com  No quota. Ten years of daily closes, which no free API serves.

--------------------------------------------------------------------------------------------
THE STRUCTURAL FINDING, and it is the opposite of "spread the load".

There is no three-way spread available: Twelve Data serves nothing we need, and Polygon's
two-year window cannot carry the ten-year drawdown history. **The real headroom is not in
moving fields BETWEEN vendors. It is in moving fields OFF vendors entirely, onto EDGAR and
the public feeds, which have no quota at all AND are as-filed rather than vendor-derived.**

That is why `COMPANY_OVERVIEW` is the centrepiece of the v45 relocation. It was carrying
three fields -- shares, fiscal calendar, beta -- and it is also the single worst
price-blind-wall hazard in the system: rule 202 has to say "print six fields, never the
payload" precisely because the response smuggles price, market cap, PE and the analyst
target into a PRE-LOCK call. Moving shares and the fiscal calendar to EDGAR does not just
save a call against a 25/day cap. **It deletes a contamination hazard, and replaces a
vendor's derived field with the number the company actually filed.**
"""

RAISE = "sources."


class Raise(Exception):
    """A named refusal. Never caught to try another provider -- that is the whole point."""
    def __init__(self, code, detail=""):
        self.code, self.detail = RAISE + code, detail
        super().__init__(f"{self.code}: {detail}")


# ---------------------------------------------------------------- provider capabilities
PROVIDERS = {
    "edgar":      dict(cap=None, unit="none", basis="as-filed XBRL", note="contact UA required"),
    "stockanalysis": dict(cap=None, unit="none", basis="raw close", note="10y daily; field='c'"),
    "alpha_vantage": dict(cap=25, unit="day", basis="vendor-standardised",
                          note="THE binding constraint"),
    "polygon":    dict(cap=5, unit="minute", basis="consolidated tape",
                       note="daily bars only 2y back"),
    "composio_search": dict(cap=None, unit="none", basis="vendor quote",
                            note="weekly series; no auth"),
    "twelve_data": dict(cap=800, unit="day", basis="vendor-standardised",
                        note="FREE TIER SERVES NOTHING WE NEED — pinned to no field. Reached "
                             "TWICE, by two different routes (Composio toolkit and the Twelve "
                             "Data MCP connector): SAME ACCOUNT, same 800/day, same 403s. The "
                             "MCP connector is REDUNDANT, not a second entitlement. Do not "
                             "re-test it."),
    "bigdata": dict(cap=None, unit="pay-as-you-go", basis="SEARCH over PRIMARY documents",
                    note="metered, ~26 units per full workup; SELECTION is a search, so "
                         "rule 221 governs — cite the document id, never re-run the search"),
    "factset_pw": dict(cap=None, unit="none", basis="FactSet workstation, DOM text",
                       note="PLAYWRIGHT-DRIVEN, certified 2026-08-30. Reports read via "
                            "same-origin iframe innerText — structured text, NO screenshots. "
                            "Attended routes (a)/(b) only: needs the owner's machine awake and "
                            "one manual sign-in per profile."),
    "damodaran":  dict(cap=None, unit="none", basis="published dataset", note="annual vintage"),
    "ken_french": dict(cap=None, unit="none", basis="CRSP 49-industry portfolios",
                       note="Tuck/Dartmouth, value- AND equal-weighted, daily from 1926, two "
                            "cached zip fetches, no quota. `macro.ff_industry_beta(name, years, "
                            "as_of)`. The beta is COMPUTED, so its window and R-squared are ours "
                            "to state — and so is its UPPER BOUND, which is why the as-of date is "
                            "named here (v68/P10.14: the window ran to the last date in whatever "
                            "zip was on the box, so a backtest regressed past its own T0)."),
    "treasury":   dict(cap=None, unit="none", basis="official", note="daily feed"),
    "terminal":   dict(cap=None, unit="none", basis="vendor export",
                       note="routes (a)/(b) only; absent on route (c)"),
}

# v64 · P8.61. THE BUDGET CHECK COMPARED A PER-RUN TOTAL AGAINST A PER-DAY CAP. `plan()` read
# the Alpha Vantage row's cap figure — 25 — and ignored the `unit` key sitting beside it in the
# same dict, which says `day`. The two quantities are not the same constraint: a single run
# costing 25 Alpha Vantage calls, FIVE TIMES the rulebook's hard single-run ceiling, reported
# `within_budget=True`. (With distinct fields the reachable maximum is 3, so the boolean was in
# practice a constant True and could never bind — a check that cannot fail, which is the same
# vacuity family as C5 in v43.) The run ceiling is now ITS OWN NAMED CONSTANT, compared against
# the per-run total, and the daily cap is reported separately so the two units cannot be read as
# one number again.
#
# THE NUMBER IS `references/data-sources.md`'s LIVE, UNSTRUCK ROW: "Hard ceiling, any single
# run | 5". It is deliberately in ONE place. Defect P7.4 is OPEN and records that this 5 stands
# against rule 220's measured "3 calls per route-(c) F1 run"; that contradiction is not settled
# here and is not settled in code — whoever closes P7.4 changes this one constant.
ALPHA_VANTAGE_RUN_CEILING = 5

# ---------------------------------------------------------------- the pins
# field -> (provider, endpoint, phase, av_cost, why this provider and not another)
REGISTRY = {
  # ---- fundamentals. EDGAR is as-filed; every vendor here would be a standardisation.
  "fundamentals_quarterly": ("edgar", "companyfacts", "pre_lock", 0,
      "as-filed beats every vendor standardisation. `primitives.quarterly` already owns it."),
  "fundamentals_annual": ("edgar", "companyfacts", "pre_lock", 0,
      "as-filed, same source as the quarterly rows so the annual cross-check compares "
      "like with like — a vendor annual against an as-filed quarterly would make "
      "`primitives` disagree with itself."),
  "shares_outstanding": ("edgar", "dei:EntityCommonStockSharesOutstanding", "pre_lock", 0,
      "MOVED v45 off COMPANY_OVERVIEW. `envelope.py` has always read it here, so the two "
      "were already disagreeing about where shares come from."),
  "fiscal_calendar": ("edgar", "companyfacts fy/end", "pre_lock", 0,
      "MOVED v45 off COMPANY_OVERVIEW. The fiscal-calendar defect family (v38.1's +2.89% "
      "anchor error) came from inferring the calendar rather than reading it as filed."),
  "insider_form4": ("edgar", "form4s", "pre_lock", 0, "no vendor carries Form 4 as filed"),
  "filings_8k": ("edgar", "latest_results_8k", "pre_lock", 0, "the guide's primary source"),

  # ---- prices. Ten years is the requirement and only the public feed serves it.
  # PHASE CHANGED v60, AND THIS IS A PINNED CONSTRUCTION MOVING, SO IT IS STATED LOUDLY.
  # v59 moved `beta_own` to pre_lock and left THE TWO SERIES IT IS COMPUTED FROM at post_lock,
  # so `plan(pre_lock)` still raised on the inputs to the field it had just unblocked -- the
  # same defect one layer down, and the one that cost leg B an hour on WM.
  # But a 10-year daily close series IS the price: its last bar is today's quote, so this is
  # NOT the beta case (a beta is not a price) and it may not simply be re-phased.
  # THE CONSTRUCTION: the pre-lock read is TRUNCATED AT THE PRIOR MONTH-END via
  # `sources.truncate_series()`, and the trailing partial month is HELD ASIDE exactly as
  # `strip_quote_banner` holds the banner aside, released only by the lock line. Rule 202a's
  # beta is a FIVE-YEAR MONTHLY regression and rule 202c's >3x market-cap check is a
  # month-scale test; neither uses the trailing partial month, so nothing is lost and the
  # wall is intact by construction rather than by discipline.
  "price_history_10y": ("stockanalysis", "history?range=10Y&period=Daily — PRE-LOCK READS ARE "
      "TRUNCATED AT THE PRIOR MONTH-END by `sources.truncate_series(dates, values, at=as_of)` "
      "(v60; the as-of argument written out in v68/P10.39, because a date-bearing call named "
      "bare is the same defect as one named with the wrong arguments)", "pre_lock", 0,
      "POLYGON FREE CANNOT DO THIS — its daily bars stop at two years, verified. "
      "Alpha Vantage's series endpoints are premium-gated. Certified on TMUS and PEG, "
      "field='c' reproduced every dated figure from the terminal exports; field='a' none."),
  "benchmark_history_10y": ("stockanalysis", "history SPY/QQQ — SAME TRUNCATION as the own "
      "series, or the regression is run on mismatched windows", "pre_lock", 0,
      "same feed, same basis"),
  "current_close": ("polygon", "POLYGON_GET_PREVIOUS_CLOSE", "post_lock", 0,
      "MOVED v45 off GLOBAL_QUOTE. Verified against two independent sources on GWW: "
      "Polygon $1306.30 = COMPOSIO_SEARCH_FINANCE $1306.30 = the acceptance pair's close."),

  # v61 · P5.9. `envelope.envelope_test` reads SHARES AND A CLOSE AT PHASE 0 ON EVERY ROUTE --
  # its own docstring says so, and 217b makes the call mandatory -- while the only close this
  # registry pinned was `current_close`, POST-LOCK. So the module's claim and the registry
  # contradicted each other: `plan(["shares_outstanding", "current_close"], "pre_lock")` RAISES
  # phase_violation, which is precisely why `close=None` reached `envelope_test` at all. The
  # `None` branch was reachable BECAUSE the second input was unobtainable at Phase 0.
  #
  # THE WALL DOES NOT MOVE. `current_close` stays POST-LOCK: it is genuinely price-derived and
  # any consumer may print it. What is admissible pre-lock is a NARROWER, SEPARATELY NAMED
  # field -- the trailing bar that `truncate_series` ALREADY HOLDS ASIDE from the 10-year
  # series, released into `envelope.envelope_test` and nothing else, a function that returns a
  # verdict and never a level and whose `assert_no_level` is the gate on the way out. Same
  # construction as the held-aside quote banner: the quantity enters a bounded computation and
  # is discarded inside it. A general pre-lock close would be the wall coming down; a named
  # one-consumer pin is the exemption written where rule 220 says exemptions are written.
  # v67 · P10.5. THIS ROW SPECIFIED THE CLOSE BY ITS POSITION IN A SERIES AND NEVER BY ITS
  # DATE — "the trailing bar" — and `truncate_series` held aside a tail with no upper bound, so
  # on a backtest the pin resolved to today's close while `envelope_test` stamped the as-of
  # date beside it. The pin has not moved and cannot: same provider, same page, same one
  # consumer. What it says is now WHICH BAR — the last one AT OR BEFORE `at`.
  "envelope_close": ("stockanalysis", "history?range=10Y&period=Daily — THE HELD-ASIDE "
      "TRAILING BAR from `sources.truncate_series(dates, values, at=as_of)`, i.e. the last bar "
      "AT OR BEFORE the as-of date, released ONLY into "
      "`envelope.envelope_test(shares_outstanding, close, as_of)`",
      "pre_lock", 0,
      "ZERO MARGINAL CALL: the 10-year series is already fetched pre-lock on every route, and "
      "the tail `truncate_series` withholds IS this number. It is NOT `current_close` under "
      "another name -- that field stays post-lock and unrestricted; this one is admissible "
      "pre-lock ONLY as the argument to a function that cannot return a level."),

  # ---- rule 200's `c` axis (217c, v44)
  # PHASE CHANGED v60. `receptivity.plan()` emitted `short_interest` PRE-LOCK on both routes
  # while the registry pinned it POST-LOCK, so two calls both mandated by 217b assigned the
  # same field opposite phases and `sources.plan(["short_interest"], "pre_lock")` raised on a
  # field the mandated plan had just asked for. Short interest is a POSITIONING quantity, not
  # a price-derived one -- v59's own distinction. Route (a) reads it from `ownership-summary`,
  # which prints consensus and a target price: that page needs MASKING, not deferral.
  "short_interest": ("polygon", "POLYGON_GET_SHORT_INTEREST", "pre_lock", 0,
      "the ONLY free source for this. 24 semi-monthly periods with days-to-cover."),
  "multiple_percentile": ("composio_search", "COMPOSIO_SEARCH_FINANCE", "post_lock", 0,
      "POST-LOCK ONLY — it returns a price. `receptivity.plan` omits it pre-lock."),
  "estimate_revisions": ("alpha_vantage", "EARNINGS_ESTIMATES", "pre_lock", 0,
      "ZERO MARGINAL COST — 200b already makes this call and consensus.py caches it. "
      "The counts were in the cache all along."),

  # ---- the consensus anchor (197c). No free alternative exists; Twelve Data 403s.
  "consensus_estimates": ("alpha_vantage", "EARNINGS_ESTIMATES", "pre_lock", 1,
      "no free alternative — twelve_data /eps_* and /earnings all 403 on basic"),
  "earnings_surprise": ("alpha_vantage", "EARNINGS", "pre_lock", 1,
      "no free alternative — twelve_data /earnings is 403 on basic. Append-only, so "
      "`refresh_plan` recaches it on report events rather than per run."),
  "report_calendar": ("alpha_vantage", "EARNINGS_CALENDAR", "pre_lock", 0,
      "ONE BULK CALL PER DAY for the whole market, amortised across every name"),
  "splits": ("alpha_vantage", "SPLITS", "pre_lock", 1,
      "twelve_data /splits is 403 on basic. Kept here, but `primitives.per_share_identity` "
      "is the load-bearing split test and needs no vendor at all."),

  # ---- the gaps that were terminal-only until v46. Bigdata indexes PRIMARY documents --
  # its DEF 14A hits link to sec.gov/Archives, its transcripts carry a stable document id --
  # so the SELECTION is a search and the CONTENT is re-fetchable. Rule 221 governs the seam.
  "guidance_history": ("bigdata", "bigdata_search TRANSCRIPT/EARNINGS_CALL", "pre_lock", 0,
      "THE HIGHEST-LEVERAGE GAP, and no vendor sells it structured under $50. Bigdata does "
      "not sell it structured either — it returns the CALL, verbatim and dated, and the "
      "guide-vs-actual record is built from that. GWW: FY25 guide $39.00-41.50 (Jan-25), "
      "revised $39.00-39.75 (Oct-25), actual $39.48 (Feb-26)."),
  "transcript": ("bigdata", "bigdata_search TRANSCRIPT + bigdata_fetch_document", "pre_lock", 0,
      "Quartr transcripts, quarterly, with a stable document id per call."),
  "segment_history": ("bigdata", "tearsheet revenue_segmentation", "pre_lock", 0,
      "five fiscal years, product AND geographic, as reported."),
  "public_ownership": ("bigdata", "tearsheet fund_trends_history", "post_lock", 0,
      "53 periods of holder stats plus the top-20 holder table."),
  "governance_comp": ("bigdata", "bigdata_search FILING/SEC_DEF_14A", "post_lock", 0,
      "hits link to sec.gov/Archives — the citation is the as-filed proxy, not a restatement."),
  "activism": ("bigdata", "bigdata_search FILING", "post_lock", 0,
      "SC 13D/G through the same filings index; `edgar.sched13` remains the free cross-check."),

  # ---- discount rate
  "beta_own": ("stockanalysis", "computed from the 10y series", "pre_lock", 0,
      "MOVED v45 off COMPANY_OVERVIEW — and this one is a CHOICE, not a relocation: a "
      "regression we run is not the same number as a vendor's 5y-monthly beta. Priced and "
      "declared in the changelog; the vendor beta is printed beside it for one release."),
  # ⚠ THE INDUSTRY LEG IS A COMPOSITE OF TWO PUBLIC SOURCES, NOT ONE.
  # `valuation.md` §5 names both, and v37/C9 pins how they combine: FRENCH PUBLISHES A LEVERED
  # portfolio beta and no industry D/E, so there is nothing to unlever it with -- take the FF
  # figure AS PUBLISHED and relever only Damodaran, which publishes an unlevered beta with a
  # stated capital structure. The composite therefore mixes one relevered and one as-published
  # figure, and the run must say so. 218z row 12 pins the VW/EW basis at the $10bn boundary.
  #
  # v45 pinned `beta_industry` to Damodaran alone and never recorded French. That is the SECOND
  # time this registry silently narrowed a beta rule -- see `beta_own` in v52 -- and both had
  # the same cause: THE REGISTRY WAS BUILT FROM THE SOURCING LAYER'S VIEW AND ONLY EVER
  # CHECKED AGAINST ITSELF, never against `valuation.md`. C10 is the fix.
  "beta_industry": ("damodaran", "datafile/Betas.html — cash-corrected UNLEVERED column, "
      "annual January vintage, RELEVERED per 202b. ONE OF TWO LEGS; see beta_industry_ff.",
      "pre_lock", 0,
      "publishes an unlevered beta with a stated capital structure, which is what makes "
      "relevering possible at all."),
  "beta_industry_ff": ("ken_french", "`macro.ff_industry_beta(name, years, as_of)` — the 49-industry "
      "portfolio, value- and equal-weighted. TAKEN AS PUBLISHED, NEVER RELEVERED (v37/C9): "
      "French publishes a LEVERED beta and no industry D/E, so 'relever each per 202b' is "
      "UNSATISFIABLE for it. The POOL legs split here — one unlevered it at Damodaran's D/E "
      "and relevered (composite 0.8127), the other took it as published (0.8336).",
      "pre_lock", 0,
      "a regression on ONE portfolio, daily from 1926, so the window and R-squared are ours "
      "to state rather than a vendor's undisclosed choice. Free, cached, no quota."),
  "erp": ("damodaran", "home page implied ERP", "pre_lock", 0,
      "the trailing-12-month adjusted-payout variant, dated and paired with the spot "
      "10-yr; a historical-average ERP would silently change the discount rate."),
  "risk_free": ("treasury", "daily yield curve feed", "pre_lock", 0,
      "the official daily curve, dated to the analysis date; FRED DGS10 is the same "
      "series one publication step later and is not used, to keep one basis."),

  # v69 · P11.26. A MANDATORY PRINTED ROW OF THE COST-OF-EQUITY BUILD-UP HAD NO REGISTRY ROW ON
  # ANY ROUTE. `valuation.md`'s Ke table makes "+ Country risk premium" a line every memo
  # carrying a forecast must print; `data-sources.md` row 11 already names the page it is read
  # from and says each Damodaran input is cited with the vintage line printed on it; and
  # `backtesting.md` already requires the CRP at the provider's vintage nearest before T0. The
  # registry carried `erp` and `beta_industry` on that provider AND NO COUNTRY PREMIUM AT ALL:
  # both `failed('crp')` and `failed('country_risk_premium')` raised `unpinned_field`, so a
  # DISCOUNT-RATE ADDEND had no provider, no phase, no failure disposition and nothing for C9 to
  # look at. On a name with non-developed-market revenue one leg built a revenue-weighted
  # premium and one printed 0, and nothing raised on either. This is not a choice between two
  # defensible publishers -- it is the pin the corpus already states, written where rule 220
  # says a pin is written.
  #
  # PHASE: pre_lock, the phase both its siblings on this provider carry. The discount rate is
  # built at Phase 1 to discount the DCF that produces the lock, and a country premium is no
  # more price-derived than an ERP is -- v59's own distinction, and the one whose conflation
  # blocked the whole discount-rate stack.
  #
  # THE VINTAGE QUESTION IS NOT ANSWERED HERE, and this row must not be read as answering it:
  # P10.22 is open on WHICH vintage a backtest reads for every Damodaran field. This row says
  # who serves the field and nothing whatever about when.
  "country_risk_premium": ("damodaran", "datafile/ctryprem.html — the country risk premium "
      "table, cited with the vintage line printed on the page. REVENUE-WEIGHTED per the Ke "
      "table, and the weights are the geographic revenue split carried by the pinned field "
      "`segment_history` (product AND geographic, as reported) — never the domicile. Zero is "
      "admissible ONLY for pure developed-market revenue, and it is then a COMPUTED zero with "
      "its weights shown, which is a different object from the absent one this field used to be.",
      "pre_lock", 0,
      "the page the catalogue already names for the country leg, and the same publisher as "
      "`erp` and `beta_industry`, so the three addends of one build-up share one basis — a "
      "country premium from a second publisher would move the discount rate against an ERP it "
      "was never estimated beside."),

  # v69 · P11.25. THE FIELD THAT SETS THE D/E HAD NO PIN, AND THE CATALOGUE INSTRUCTED A RUNTIME
  # REROUTE FOR IT. `failed('capital_structure')` raised `unpinned_field`, so an operator whose
  # provider had returned nothing was told THE FIELD DOES NOT EXIST rather than that its
  # provider had failed -- and the catalogue's own disposition for that case was to switch
  # provider mid-run without retrying, which is the act rule 220 forbids and the act P9.55
  # corrected in `memo.md` in v67 while leaving the source sentence standing. The field sets the
  # D/E that relevers the industry beta under rule 202b, and `valuation.md` records that 211b
  # exists because unpinned rate inputs left two floors more than eight points apart: two legs
  # relevering at different D/E lock different discount rates with nothing in the memo to show
  # that a provider changed. It is pinned now, on both routes, so the disposition is a coded
  # raise the operator reports.
  "capital_structure": ("edgar", "companyfacts — the as-filed debt and equity lines, with the "
      "debt note of the latest 10-K/10-Q behind them for the maturity ladder", "pre_lock", 0,
      "route (c) cannot reach a terminal at all, and the D/E rule 202b relevers at is an "
      "as-filed quantity: a vendor ladder is a standardisation of exactly these lines. Route "
      "(a)/(b) take the terminal's own module, declared in ROUTE_A_OVERRIDES before the run "
      "rather than reached for after a failure."),
}

# Fields that ONLY a terminal can serve. Naming them is how route (c) knows what it lacks.
# v46: six of the original seven moved to `bigdata` above. What remains here is what STILL
# has no public route -- and it is now one field, not seven.
TERMINAL_ONLY = {"surprise_history_vendor"}


# ---------------------------------------------------------------- C9 · the Ke build-up's own
# denominator (v69 · P11.26)
#
# `audit()` CHECKED THAT EVERY PIN WAS WELL-FORMED AND NEVER THAT THE RULEBOOK'S OWN INPUTS WERE
# PINNED AT ALL. That is the same blindness C10 records one section down, at a different seam:
# a check whose denominator comes from the registry cannot see a field the registry never had.
# The country risk premium is a MANDATORY PRINTED ROW of `valuation.md`'s cost-of-equity table
# and it had no row here for four releases, and no limb of any gate could have said so, because
# every limb counted the pins that existed.
#
# So the denominator is taken FROM THE RULEBOOK: the Ke table's rows, in the table's own order,
# each naming the field(s) that serve it. Composite rows are expanded through `composite_legs`,
# so the beta row is checked as the legs `valuation.md` composes it from rather than as one
# name. A row added to the Ke table with no pin now fails C9 at the release that adds it.
KE_UNPINNED = "UNPINNED — DECLARED HERE, NOT DEFAULTED AWAY"

KE_BUILD_UP = {
    "Risk-free rate": ("risk_free",),
    "× Beta": ("beta_own", "beta_industry"),
    "× Equity risk premium": ("erp",),
    "+ Country risk premium": ("country_risk_premium",),
    # The size bucket is assessed from market capitalisation at Phase 0, and both of its inputs
    # are pinned fields rather than a vendor's own market-cap figure.
    "+ Size premium": ("shares_outstanding", "envelope_close"),
    # NOT PINNED, AND NAMED RATHER THAN OMITTED. The illiquidity row's two triggers are a
    # trailing-three-month median daily dollar volume and a free-float percentage, and NO
    # REGISTRY ROW SERVES EITHER: the pinned ten-year series carries closes and no volume, and
    # float appears only inside a route-(a) short-interest reading. Choosing a volume feed and a
    # float provider is a PIN DECISION, which rule 220 makes a release with a CHANGELOG line and
    # a C1 entry -- never a side effect of a neighbouring fix -- so it is declared open here and
    # reported, not guessed at. Leaving the row out of this table entirely would have hidden it
    # in exactly the way P11.26 records.
    "+ Illiquidity premium": KE_UNPINNED,
}

KE_UNPINNED_WHY = {
    "+ Illiquidity premium":
        "trailing-3-month median daily dollar volume and free float are served by no pinned "
        "field; the ten-year price series carries closes and no volume. A run that must print "
        "this row states which reading it applied and that neither input is pinned. Pinning "
        "them is a release, not a runtime decision.",
}


def ke_inputs():
    """Every input the Ke table's printed rows are built from, with its pin or its absence.

    The rulebook's view of the cost-of-equity build-up, not the registry's. `pin()` answers
    'who serves this field'; this answers 'what does the printed table actually need'."""
    out = []
    for row, fields in KE_BUILD_UP.items():
        if fields == KE_UNPINNED:
            if row not in KE_UNPINNED_WHY:
                raise Raise("ke_row_unexplained",
                            f"Ke row {row!r} is declared unpinned with no reason beside it. An "
                            f"unpinned row of a MANDATORY printed table is a finding to report, "
                            f"and a marker with no reason is how it stops being one.")
            out.append(dict(row=row, pinned=False, fields=(), reason=KE_UNPINNED_WHY[row]))
            continue
        legs = [l for f in fields for l in composite_legs(f)]
        out.append(dict(row=row, pinned=True, fields=tuple(legs),
                        providers=tuple(REGISTRY[l][0] for l in legs if l in REGISTRY)))
    return out


def pin(field):
    """The one provider for a field. Raises rather than guessing."""
    if field in TERMINAL_ONLY:
        raise Raise("terminal_only", f"{field} has no public-source route; route (c) omits it")
    if field not in REGISTRY:
        raise Raise("unpinned_field",
                    f"{field} has no pinned provider. Add one in the same release that "
                    f"introduces the field — an unpinned field is how a silent failover starts.")
    p, endpoint, phase, cost, why = REGISTRY[field]
    return dict(field=field, provider=p, endpoint=endpoint, phase=phase,
                alpha_vantage_cost=cost, basis=PROVIDERS[p]["basis"], rationale=why)


def plan(fields, phase="post_lock"):
    """The calls a run must make, grouped by provider, with the AV budget totalled.

    A pre-lock plan silently DROPS nothing: a post-lock field requested pre-lock RAISES,
    because quietly omitting it is how a run ends up with a hole it never notices."""
    if phase not in ("pre_lock", "post_lock"):
        raise Raise("bad_phase", phase)
    out, av = {}, 0
    for f in fields:
        row = pin(f)
        if row["phase"] == "post_lock" and phase == "pre_lock":
            raise Raise("phase_violation",
                        f"{f} is POST-LOCK ({row['provider']}) and was requested pre-lock")
        out.setdefault(row["provider"], []).append(row)
        av += row["alpha_vantage_cost"]
    # v64 · P8.61. `within_budget` used to test the run total against the provider table's own
    # cap figure — a per-RUN total against a per-DAY quota. The `unit` key that says which is
    # which, and which sat unread beside that figure the whole time, is CONSULTED now rather
    # than ignored, so a later edit that re-bases the cap to some other period cannot slide
    # through this comparison unnoticed.
    cap, unit = PROVIDERS["alpha_vantage"]["cap"], PROVIDERS["alpha_vantage"]["unit"]
    if unit != "day":
        raise Raise("budget_unit_mismatch",
                    f"alpha_vantage's cap is quoted per {unit!r}, and `within_budget` is a "
                    f"PER-RUN test against ALPHA_VANTAGE_RUN_CEILING. Restate the daily cap or "
                    f"the ceiling — comparing a run total against a cap in another unit is "
                    f"exactly the defect P8.61 records.")
    return dict(by_provider=out, alpha_vantage_calls=av,
                alpha_vantage_run_ceiling=ALPHA_VANTAGE_RUN_CEILING,
                alpha_vantage_daily_cap=cap, alpha_vantage_cap_unit=unit,
                within_budget=av <= ALPHA_VANTAGE_RUN_CEILING)


def failed(field, detail=""):
    """What a run calls when a pinned provider does not answer.

    IT RAISES. It does not return an alternative. If Alpha Vantage is rate-limited the run
    stops and says so; it does not quietly ask Polygon, because a number sourced differently
    from the run beside it is worse than no number at all."""
    row = pin(field)
    raise Raise("provider_failed",
                f"{field} is pinned to {row['provider']} ({row['endpoint']}) and it failed"
                f"{': ' + detail if detail else ''}. NO FALLBACK — re-run when the provider "
                f"recovers, or change the pin in a release.")


def audit():
    """C9's backing check. Every field has exactly one provider; every provider is known."""
    problems = []
    for f, (p, ep, ph, cost, why) in REGISTRY.items():
        if p not in PROVIDERS:
            problems.append(f"{f}: unknown provider {p}")
        if ph not in ("pre_lock", "post_lock"):
            problems.append(f"{f}: bad phase {ph}")
        if cost and p != "alpha_vantage":
            problems.append(f"{f}: non-AV provider carries an AV cost")
        if not why:
            problems.append(f"{f}: no rationale — a pin without a reason cannot be reviewed")
    overlap = TERMINAL_ONLY & set(REGISTRY)
    if overlap:
        problems.append(f"fields both pinned and terminal-only: {sorted(overlap)}")
    # THE GAP THIS CLOSES: audit() iterated REGISTRY only, so `factset_pw` sat in
    # ROUTE_A_OVERRIDES unregistered and the audit still reported PASS. Same vacuity family as
    # v43's C5 -- a check that does not look at a thing cannot fail on it.
    for f, (prov, endpoint, why) in ROUTE_A_OVERRIDES.items():
        if prov not in PROVIDERS:
            problems.append(f"route override {f}: unknown provider {prov}")
        # v61 · P5.11. The endpoint used to be SLICED OUT OF `why` at the first dot, so there
        # was nothing to audit and no way for the audit to notice that the slice had truncated
        # `activism` mid-token. An endpoint that is its own element can be checked for being
        # present at all, which is the least this audit can do about it.
        if not endpoint or not str(endpoint).strip():
            problems.append(f"route override {f}: no endpoint — a pin whose endpoint is "
                            f"recovered from prose is how a truncated one reached a caller")
        if not why or len(why) < 20:
            problems.append(f"route override {f}: no rationale")
        if f not in REGISTRY and f not in TERMINAL_ONLY:
            problems.append(f"route override {f}: overrides a field that is neither pinned "
                            f"nor terminal-only")
    # v69 · P11.26. THE LIMB WHOSE DENOMINATOR IS THE RULEBOOK'S AND NOT THIS FILE'S. Everything
    # above iterates things the registry already holds, so the country risk premium -- a
    # mandatory printed row of the Ke table with no pin on any route -- was invisible to all of
    # it: `audit()` returned PASS while a discount-rate addend had no provider at all. It walks
    # `valuation.md`'s own table now, and a Ke row whose field is unpinned is a C9 failure.
    for row in ke_inputs():
        if not row["pinned"]:
            continue
        for f in row["fields"]:
            if f in REGISTRY:
                continue
            problems.append(
                f"Ke row {row['row']!r} names {f!r} and the REGISTRY DOES NOT PIN IT — "
                f"valuation.md's cost-of-equity table PRINTS that row in every memo carrying a "
                f"forecast, so an unpinned input is a number two legs build differently with "
                f"nothing raising")
    return problems


def route_c_budget():
    """The Alpha Vantage cost of one route-(c) F1 run, which is the number that matters."""
    fields = [f for f, v in REGISTRY.items() if v[2] == "pre_lock"] + \
             ["current_close", "short_interest", "multiple_percentile", "price_history_10y"]
    p = plan(sorted(set(fields)), phase="post_lock")
    # v69 · P11.24. THIS FUNCTION RETURNED A TOTAL AND NOTHING A TABLE COULD BE BUILT FROM, so
    # `data-sources.md`'s Alpha Vantage budget table RESTATED THE DIGITS BY HAND and drifted off
    # them: it charged a call to the subject's own company beta, which moved off this provider
    # in v45 and is pinned to a zero-cost one, and it named an endpoint that is in REGISTRY not
    # at all, while the two fields that DO spend beside the estimates call appeared in no prose
    # budget anywhere. A leg budgeting from the table expected one call and could not account
    # for three. The line items are published now -- field, provider, endpoint, cost -- so the
    # table is GENERATED from the pins rather than maintained beside them, which is the only
    # form of agreement that cannot drift. NO COST VALUE AND NO CEILING MOVES HERE: P7.4 is open
    # on the ceiling against the measured total and is not touched.
    #
    # The free riders are published beside them because the registry's own claim about them --
    # "ZERO MARGINAL COST", the same endpoint already paid for -- is exactly what a reader of a
    # generated table would otherwise have to take on faith.
    charged = sorted((r for rows in p["by_provider"].values() for r in rows
                      if r["alpha_vantage_cost"]), key=lambda r: r["field"])
    free = sorted((r for rows in p["by_provider"].values() for r in rows
                   if r["provider"] == "alpha_vantage" and not r["alpha_vantage_cost"]),
                  key=lambda r: r["field"])
    line_items = tuple(dict(field=r["field"], provider=r["provider"], endpoint=r["endpoint"],
                            alpha_vantage_cost=r["alpha_vantage_cost"]) for r in charged)
    # The total and its own line items are ONE number twice. Publishing both without tying them
    # together is how the prose table drifted in the first place, so the tie is asserted here
    # rather than assumed by whoever reads them.
    if sum(i["alpha_vantage_cost"] for i in line_items) != p["alpha_vantage_calls"]:
        raise Raise("budget_line_items_disagree",
                    f"the per-field line items total "
                    f"{sum(i['alpha_vantage_cost'] for i in line_items)} against a plan total of "
                    f"{p['alpha_vantage_calls']}. A table generated from these rows would print "
                    f"a receipt the run cannot reconcile — which is the defect the line items "
                    f"exist to end, not one they may reintroduce.")
    # v64 · P8.61. `names_per_day` is the ONE place the per-DAY cap belongs — a daily quota
    # divided by a per-run cost gives runs per day. The per-RUN question ("is this one run
    # inside the hard ceiling?") is a different comparison and is now published beside it under
    # its own name, because collapsing the two into one `within_budget` is what P8.61 records.
    return dict(alpha_vantage_calls=p["alpha_vantage_calls"],
                alpha_vantage_line_items=line_items,
                alpha_vantage_free_riders=tuple(
                    dict(field=r["field"], endpoint=r["endpoint"],
                         alpha_vantage_cost=r["alpha_vantage_cost"]) for r in free),
                names_per_day=(PROVIDERS["alpha_vantage"]["cap"] // p["alpha_vantage_calls"]
                               if p["alpha_vantage_calls"] else None),
                run_ceiling=ALPHA_VANTAGE_RUN_CEILING,
                within_run_ceiling=p["within_budget"],
                providers={k: len(v) for k, v in p["by_provider"].items()})


# ---------------------------------------------------------------- rule 221 · the search seam
#
# A SEARCH RANKING IS NOT REPRODUCIBLE. A structured endpoint returns the same row today and
# tomorrow; a relevance-ranked search does not. If leg A and leg B each search "GWW guidance"
# and get different chunks, the acceptance pair is measuring SEARCH VARIANCE, not the skill --
# the same failure shape as a silent provider failover, arriving through a different door.
#
# But the CONTENT behind a Bigdata hit is a fixed primary document: its DEF 14A hits link to
# sec.gov/Archives, and every chunk carries a stable `document_id` that `bigdata_fetch_document`
# re-fetches verbatim. So the seam splits exactly along this project's own doctrine:
#
#     THE SEARCH SELECTS.  THE DOCUMENT VERIFIES.
#
# Rule 221 therefore: a run searches ONCE, records every document id it relied on in its own
# `inputs.json`, and cites `document_id` + chunk for every number taken from that content.
# Re-verification re-fetches the document by id. A RUN MAY NEVER RE-RUN A SEARCH TO JUSTIFY A
# NUMBER AFTER THE FACT -- it cites the document it actually read, or it has no citation.

SEARCH_PROVIDERS = {"bigdata"}


# ---------------------------------------------------------------- route-conditioned pins
#
# Route (a) is ATTENDED -- the owner's machine is awake and FactSet is reachable. Route (c) is
# UNATTENDED and public-only. The same field therefore has a different best source depending on
# the route, and that is NOT the failover rule 220 forbids: a failover picks a provider because
# the first one FAILED, at runtime, invisibly. A route override is declared BEFORE the run
# starts, is the same for every run on that route, and is written here rather than decided.
#
# The test that separates them: could two runs of the SAME name on the SAME route disagree
# about the provider? Under a failover, yes. Under a route override, never.
# v61 · P5.11. THE VALUE WAS `(provider, why)`, AND `pin_for_route` RECOVERED THE ENDPOINT FROM
# THE PROSE with `why.split(".")[0]` -- a sentence splitter pointed at strings that carry dots
# for other reasons. `activism` came back as 'SC 13D/G via `edgar', truncated mid-token, and
# that fragment is what every route-(a) consumer was handed as the endpoint -- the string an
# operator reads when a pin has to be reported. (`failed()` itself calls `pin()` and not
# `pin_for_route()`, so on route (a) it still names the route-(c) endpoint; that is a separate
# question and is not silently changed here.) An endpoint is a thing, not the first sentence
# of its justification, so IT IS NOW ITS OWN
# ELEMENT: (provider, ENDPOINT, why). The endpoint strings are the ones the slug-keyed checks
# already matched inside the prose, so C13's page map is unchanged by the move.
ROUTE_A_OVERRIDES = {
    "guidance_history": ("factset_pw", "guidance-history",
        "guidance-history — dated guide table, 10 metrics per guide date, PLUS FactSet's own "
        "precomputed 3-yr accuracy line. Route (c) derives this by hand from transcripts."),
    "surprise_history_vendor": ("factset_pw", "surprise-history",
        "surprise-history — 21 fiscal years of Actual vs Mean with Surp %, estimate counts and "
        "guide range. THE FIELD THAT HAD NO ROUTE AT ALL."),
    "segment_history": ("factset_pw", "segments",
        "segments — 10 years by business, % of total and growth, with restatement breaks "
        "visible."),
    "consensus_estimates": ("factset_pw", "estimate-history",
        "estimate-history — monthly consensus with Mean, Num of Est, Low, High, Std Dev. "
        "RETIRES an Alpha Vantage call."),
    "estimate_revisions": ("factset_pw", "estimate-history",
        "estimate-history — `Num Up` / `Num Down` per month, FIVE YEARS DEEP, against Alpha "
        "Vantage's single trailing-30-day count."),
    "earnings_surprise": ("factset_pw", "surprise-history",
        "surprise-history — RETIRES an Alpha Vantage call, and gives 21 years where rule C3's "
        "window needs 8 quarters."),
    # ⚠ SINGLE-PROVIDER BY DEFAULT, AND THAT IS A DECLARED DEGRADATION, NOT A CLEAN WIN.
    # `valuation.md` §5.4: "Where a second terminal is connected, take the own-regression and
    # industry legs from BOTH providers, average, and name both. One provider -> use it alone
    # and SAY SO." And the ±0.15 sensitivity band widens to "cover the provider spread" where
    # two providers disagree by more than that.
    #
    # So Capital IQ is NOT redundant. It is a structural input to the beta: it supplies the
    # second leg of the average, and the SPREAD BETWEEN THE TWO SIZES THE BAND. With FactSet
    # alone the band is a fixed ±0.15 ASSUMPTION rather than a measured disagreement -- and the
    # band is what the memo prints as the plausible range around the discount rate.
    #
    # v50 pinned this to factset_pw without recording that, which silently narrowed a rule to
    # its degraded branch. `beta_providers()` below makes the state explicit and printable.
    "beta_own": ("factset_pw", "price-summary [MASKED pre-lock read]",
        "price-summary [MASKED pre-lock read] — beta RAW/ADJUSTED/UNLEVERED x 90d/52w/3y/5y "
        "with R-squared and sigma. SINGLE-PROVIDER unless Capital IQ is also connected; "
        "valuation.md §5.4 requires the cross-provider average where a second terminal is "
        "available, and the provider spread sizes the ±0.15 band."),
    "public_ownership": ("factset_pw", "ownership report",
        "ownership report — replaces the Bigdata tearsheet."),
    "transcript": ("factset_pw", "transcripts-events",
        "transcripts-events — the corrected transcript, DOM text."),
    "current_close": ("factset_pw", "price-summary",
        "price-summary — `Latest Price`, POST-LOCK. Retires the Polygon call."),
    "report_calendar": ("factset_pw", "shell header `Next Rpt Date` (any workstation page)",
        "every workstation page prints `Next Rpt Date` in the shell header — the score-expiry "
        "date arrives free with any page already being read."),
    "multiple_percentile": ("factset_pw", "estimate-history",
        "estimate-history — `P/E (x)` MONTHLY over five years, which is the multiple "
        "percentile ITSELF rather than the price-percentile substitution route (c) has to "
        "label. POST-LOCK."),
    # These two need no terminal at all -- they were on a metered provider only because route
    # (c) has no other route to them. Route (a) has EDGAR and the owner's machine.
    "activism": ("edgar", "SC 13D/G via `edgar.sched13`",
        "SC 13D/G via `edgar.sched13`, WHICH ALREADY EXISTS. As-filed, free."),
    "governance_comp": ("edgar", "DEF 14A as filed",
        "DEF 14A. As-filed, free — and Bigdata's own DEF 14A hits link back to sec.gov anyway, "
        "so this removes a middleman, not a source."),
    "splits": ("edgar", "corporate actions as filed",
        "corporate actions as filed. `primitives.per_share_identity` is and remains the "
        "load-bearing split test, and it needs no vendor at all."),
    # v69 · P11.25. THE TERMINAL ROUTE FOR THIS FIELD EXISTED ONLY AS A SENTENCE IN THE
    # CATALOGUE, AND THAT SENTENCE WAS A RUNTIME REROUTE: read one terminal's Capital Structure
    # module, and where it comes back empty switch to the other terminal's summary without
    # retrying. A switch decided while the run is running is a failover however it is phrased,
    # and the field is the D/E rule 202b relevers at. The route is DECLARED here instead, before
    # the run, the same for every run on the route -- and an empty module is now
    # `failed('capital_structure')`, a coded raise the operator reports, not a second provider.
    # The slug is NOT in CERTIFIED_SLUGS: it has not been read through the Playwright route on a
    # live name, so `assert_right_report` is what a caller checks the loaded page against, and
    # certifying it is a separate release with its own measurement.
    "capital_structure": ("factset_pw", "capital-structure",
        "capital-structure — the debt and equity ladder by class, Phase 1, which is where the "
        "conditional catalogue already puts it. UNCERTIFIED SLUG: verify the page title with "
        "`assert_right_report` before reading it, because a bad slug on this workstation "
        "redirects silently to `snapshot` and renders in full."),
    "short_interest": ("factset_pw", "ownership-summary",
        "ownership-summary — `Short Interest  3.0 Days/2.13% of Float`. THE LAST METERED FIELD "
        "ON ROUTE (a), and it CROSS-CHECKS: FactSet's 3.0 days against Polygon's 3.03 "
        "days-to-cover for settlement 2026-08-14, measured independently. Route (a) now uses "
        "ZERO third-party providers."),
}

# The ONE field with no REGISTRY row (`TERMINAL_ONLY`) has no phase to inherit, and a route row
# with no phase is exactly the defect P5.11 records. So it is WRITTEN DOWN, with its reason,
# rather than left to be inferred: a surprise history is an as-reported fundamentals record,
# not a price-derived quantity -- v59's own distinction -- so it is PRE-LOCK, and the page it
# is read from carries the quote banner, which is `page_masked`'s job and not `phase`'s.
TERMINAL_ONLY_PHASE = {"surprise_history_vendor": ("pre_lock", 0)}


WORKSTATION_HOST = "my.apps.factset.com"

# NOTE THE `\s*`. The page renders `$ 1,306.30` WITH A SPACE, and the v48 detector used
# `\$[\d,]+` -- which returned hasPrice:False on `price-summary`, the single most
# price-saturated page in the terminal. A false negative in a wall check is the failure mode
# that matters, and it was one missing character.
import re as _re

# v64 · P8.49. ONE AMOUNT PATTERN FOR EVERY PRICE DETECTOR IN THIS FILE, AND IT IS THE SAME
# STRING THE GATE USES. Every detector here hard-required TWO decimal places, so `$180.5` and
# `USD 1,306.3` walked straight through `assert_clean` and straight past `strip_quote_banner`
# — the identical one-decimal hole P8.25 had just closed in C12/C12b's header limb, still open
# in the RUNTIME half, which is the half a live analysis actually calls. A wall whose gate
# refuses a price its runtime accepts is not a wall.
#
# The resolution is one-OR-TWO decimals, never one-or-more: a threshold is a round magnitude
# ($10bn, $50/month, 2.5%) and `_MAGNITUDE` plus the trailing `\b` refuse `$10.5bn` and
# `$26.275 billion`, which is the false positive leg A hit in a transcript. MEASURED, not
# argued, because P1.9 (this family of regex once carried the very hole it was written to
# catch) and P2.3 (a regex fix that narrowed while its test watched a dead detector) both
# happened here: over the real v63 package's 555,505 runtime characters the widened form
# reports 43 quote matches, exactly what the two-decimal form reported — zero additional hits.
#
# It is DEFINED here rather than imported from `consistency._PRICE_AMOUNT` on purpose: this
# module ships and runs inside an analysis, the gate does not, and a runtime module that
# imports the build gate is a dependency the package should not carry. The two are held equal
# by a test instead (`test_sources.py`, P8.49), so a future edit to either one fails the build
# rather than silently re-opening the gap between them.
_PRICE_AMOUNT = r"\d[\d,]*\.\d{1,2}\b"

# QUOTE_RE was REMOVED v60 — it was superseded by QUOTE_STRICT in v59 but left defined,
# and test_sources.py went on asserting against it while the live detector regressed.
# A dead detector that still has a passing test is worse than no test.
# v64 · P8.49: the STRIP half moves with the DETECT half. It required an EXACTLY-TWO-DIGIT
# decimal, so a banner reading `(GWW-US) $ 1,306.3` was left standing by the stripper — and
# once the detector below was widened, that line would have been detected and then
# unstrippable, which fails closed but leaves a run with no way through. Strip and detect
# share the amount pattern now.
BANNER_RE = _re.compile(
    r"[^\n]*\(\s*[A-Z.\-]{1,8}\s*\)\s*\$\s*" + _PRICE_AMOUNT + r"[^\n]*", _re.M)
# Post-lock-only fields that ride in the same shell and must go with the banner.
# THE LABEL AND ITS VALUE ARE ON SEPARATE LINES. The workstation renders `PE\n33.16`, so a
# label-only pattern strips the word and LEAVES THE NUMBER -- which is worse than not stripping
# at all, because the surviving figure is now unlabelled and reads as fundamentals. The
# trailing group consumes the value line too. Found by the fixture, on my own first draft.
SHELL_LEAK_RE = _re.compile(
    r"^\s*(Latest Price|Prev Close|Open|VWAP|PE|P/E|Mkt Cap \(M\)|Market Cap|Shares Out \(M\)|"
    # `\b` HERE WAS A BUG. After an alternative ending in `)` -- `Shares Out (M)`,
    # `Mkt Cap (M)`, `Price Imp (%)` -- the next char is `\n`, and `)` and `\n` are BOTH
    # non-word, so there is no boundary and `\b` fails. Only `PE` (ending in a word char)
    # ever matched. Market cap and share count sailed through the stripper untouched.
    # `(?!\w)` asserts the same intent without requiring a transition.
    # v78 · P11.134. THESE TWO ALTERNATIVES REQUIRED THE PERCENT SIGN IN PARENTHESES —
    # `Price Imp \(%\)|Price Impact \(%\)` — and the only rendering of that column the corpus
    # records from a certified live read writes it BARE: the GWW guidance-history header in
    # references/data-sources.md ends `… Actual Surp % · Price Impact %`. Measured on that
    # recorded header, the strip took one line, `assert_clean` PASSED and the price-impact
    # column was still standing in pre-lock text, while the parenthesised variant of the same
    # header raised `derived_price_leak`. The parentheses are OPTIONAL in both halves of the
    # pair now, so the wall catches both renderings.
    r"Intraday Range|Post-market|Volume|VWAP|Price Imp(?:act)?\s*\(?\s*%\s*\)?|"
    # v60 -- the four leg A watched survive on a real `price-summary` shell.
    r"Target Price|Price Target|Div(?:idend)? Yield|52[- ]?W(?:ee)?k (?:Range|High|Low)|"
    r"Enterprise Value|EV \(M\)|% of 52 Week High)(?!\w)[^\n]*"
    # v60. `[^A-Za-z\n]` REQUIRED THE VALUE LINE TO START WITH A NON-LETTER. FactSet
    # prefixes the currency code, so `Latest Price\nUSD  1,306.30` stripped the label and
    # LEFT THE PRICE -- the identical "label-only strip left 33.16 behind" defect this
    # block's own comment says it fixed. The continuation now takes the next line unless
    # that line is itself a new Label (capital followed by lower-case), which is the only
    # thing it must not eat.
    # ...and the lookahead form of that fix WAS ITSELF BROKEN by `_re.I` on the same
    # compile: under IGNORECASE `[A-Z][a-z]` matches any two letters, so `USD  1,306.30`
    # satisfied the negative lookahead and the value line survived anyway. Caught by the
    # fixture on the first run of the fix. The continuation is now POSITIVE and
    # case-independent: take the next line when it is a VALUE -- an optional currency token
    # followed by a signed number -- and never when it is another label.
    r"(?:\n[ \t]*(?:USD|CAD|EUR|GBP|\$|£|€)?[ \t ]*[-+(]?[\d,]+(?:\.\d+)?[^\n]*)?$",
    _re.M | _re.I)


CERTIFIED_SLUGS = {
    "guidance-history": "dated guide table, 10 metrics/date + FactSet's own 3-yr accuracy line",
    "surprise-history": "21 fiscal years, Actual vs Mean, Surp %, Num of Est, Guid low/high",
    "segments":         "10 years sales by business, % of total, growth; shows the FY21 restatement break",
    "price-summary":    "beta RAW/ADJUSTED/UNLEVERED x 90d/52w/3y/5y with R-squared and sigma, "
                        "plus the dividend ex-date enumeration",
    "cash-flow":        "as-reported cash flow, 25 periods — and the counter-example that "
                        "proved the quote banner is global",
    "estimate-history": "monthly consensus 5y: Mean, Num of Est, NUM UP / NUM DOWN, Low, High, "
                        "Std Dev, and P/E (x) — revisions, rule-206 dispersion and the real "
                        "multiple percentile in one page",
    "ownership-summary":"Short Interest (days + % of float), float, WACC, Beta 3Y Adj, EV/EBITDA, "
                        "consensus and target price",
}

# Slugs that LOOK right and are not. `ownership` and `short-interest` both resolve — silently —
# to `snapshot`, returning a VALID PAGE FOR THE WRONG REPORT. A run that trusted the URL would
# have scraped the snapshot and labelled it ownership. Verify the title, never the URL.
SLUG_TRAPS = {"ownership": "ownership-summary", "short-interest": "ownership-summary",
              "guidance": "guidance-history", "surprise": "surprise-history",
              "estimates": "estimate-history", "prices": "price-summary"}


def resolve_slug(slug):
    """Map a plausible-but-wrong slug to the real one, or return it unchanged."""
    s = str(slug).strip("/").lower()
    return SLUG_TRAPS.get(s, s)


def assert_right_report(page_title, expected_slug):
    """RAISE unless the loaded page is the report that was asked for.

    A wrong slug does not 404 here — it redirects to `snapshot` and renders fully. That is the
    worst failure shape available: a valid page, for the wrong report, at the URL you asked for.
    The page TITLE is the only honest signal (`Company/Security - Company Summary - FactSet`)."""
    want = resolve_slug(expected_slug).replace("-", " ")
    got = (page_title or "").lower()
    if "factset" not in got:
        raise Raise("not_a_report", f"title {page_title!r} is not a workstation report page")
    if "snapshot" in got and "snapshot" not in want:
        raise Raise("slug_trap",
                    f"asked for {expected_slug!r} and got the SNAPSHOT page. A bad slug "
                    f"redirects silently — the real slug may be "
                    f"{SLUG_TRAPS.get(str(expected_slug).strip('/').lower(), '(unknown)')!r}.")
    return True


def price_bearing(slug):
    """True for ANY FactSet workstation page — the quote banner is in the shell.

    Certified by counter-example: `cash-flow` carries it. There is no safe allowlist."""
    s = str(slug).strip().lower()
    segs = set(s.strip("/").split("/"))
    # A BARE SLUG COUNTS TOO. An earlier draft required a URL, so `price_bearing("cash-flow")`
    # returned False -- and a caller holding a slug rather than a full URL is exactly the
    # caller who most needs the answer.
    return (WORKSTATION_HOST in s
            or s.strip("/").startswith("workstation")
            or bool({"navigator", "company-security"} & segs)
            or bool(set(CERTIFIED_SLUGS) & segs))


# v66 · P9.49. `text or ""` MADE A PAGE THAT NEVER LOADED LOOK LIKE A PAGE WITH NOTHING ON IT.
# `strip_quote_banner(None)` returned `('', 0)` and `assert_clean(None)` returned True — so the
# single most load-bearing "return True" in this package, the price-blind wall itself, PASSED an
# absent page. `envelope.assert_no_level` was given exactly this shape check in v61/P5.9 for
# exactly this failure and this pair was left behind, though `assert_clean`'s own docstring says
# it MIRRORS it. The pair then mis-attributed the failure downstream: the empty string reached
# `read_short_interest_page` and raised `no_short_interest`, "ownership-summary carries no SHORT
# INTEREST label", which is the confusion between a PARSER FAILURE and a name without short
# interest that this module's docstring forbids — the fetch failure was reported as a fact about
# the company. An absent page is now a coded `no_page` refusal at both entry points, so it is
# routable by `interventions.Handler` and can never be read as clean text.
def _page_or_raise(text, where=""):
    """The extracted page text, or a coded refusal. An absent page is not a clean one.

    The message does NOT assert WHICH absence it is — a page that never loaded and a page
    stripped to nothing arrive here identically, and naming one of them would be the same
    mis-attribution P9.49 records one function down. It names the two candidates and stops."""
    if not isinstance(text, str) or not text.strip():
        raise Raise("no_page",
                    f"no page text to check{' from ' + where if where else ''} — got "
                    f"{type(text).__name__} {str(text)[:40]!r}. Either the page never loaded or "
                    f"it stripped to nothing; both are conditions the caller REPORTS, and "
                    f"neither is a clean pre-lock read. It is certainly not evidence about the "
                    f"company: an empty string carries no quote, which is why this used to "
                    f"return True.")
    return text


def strip_quote_banner(text):
    """Remove the shell's quote banner and its post-lock siblings from extracted page text.

    Returns (clean_text, n_removed). A PRE-LOCK read MUST go through this — and because the
    check is `assert_clean` below rather than a habit, a run cannot forget.

    An absent or blank page RAISES `no_page`: stripping nothing out of nothing and reporting
    zero removals is how an unloaded page reached the wall looking stripped."""
    n = 0
    out, n1 = BANNER_RE.subn("", _page_or_raise(text, "strip_quote_banner"))
    out, n2 = SHELL_LEAK_RE.subn("", out)
    n = n1 + n2
    return out, n


# A PRICE IS NOT ONLY A DOLLAR SIGN, AND THIS CHECK USED TO THINK IT WAS.
#
# Leg A, WM pair, finding C-10: `assert_clean` was a `$`-detector and nothing more. On
# `estimate-history` and `price-summary` -- pages the registry reads PRE-LOCK -- it sailed
# past a FIVE-YEAR MONTHLY P/E SERIES, the full WM-vs-S&P return table, the 52-week range
# and the dividend yield. Every one of those is price-derived and every one anchors. It
# meanwhile FALSE-POSITIVED on `$26.275 billion` in a transcript, which is a magnitude in
# prose, not a quote.
#
# So the check now asks two questions instead of one:
#   1. is there a QUOTE -- currency with cents, NOT followed by a magnitude word?
#   2. is there a PRICE-DERIVED QUANTITY -- a multiple, a 52-week range, a dividend yield,
#      a market cap, a total-return table? None of these carry a `$` and all of them let a
#      reader back out the price.
_MAGNITUDE = r"(?!\s*(?:billion|million|trillion|bn|mm?|k)\b)"
# v60: `\s?` WAS A REGRESSION OF THE VERY BUG THIS FILE'S OWN COMMENT (line 385)
# RECORDS. FactSet emits `$\xa0 1,306.30` (nbsp + space) and `$  1,306.30`; both sailed
# past `\s?`. `QUOTE_RE` was left defined but unreferenced, and test_sources still
# asserted the whitespace property AGAINST THE DEAD DETECTOR — which is why 140/140
# passed over a live hole. One character, twice.
# v64 · P8.49. AN EXACTLY-TWO-DIGIT DECIMAL HARD-REQUIRED CENTS, and a quote does not always
# print them: this detector — the live one, called by `assert_clean` on every pre-lock read
# — returned False on
# `$180.5`. The amount is now the shared `_PRICE_AMOUNT`, one or two decimals, and `_MAGNITUDE`
# still refuses `$10.5bn` and `$26.275 billion` in prose. Measured over the real package's
# runtime text: 43 matches before, 43 after.
QUOTE_STRICT = _re.compile(r"\$\s*" + _PRICE_AMOUNT + _MAGNITUDE, _re.I)
DERIVED_PRICE = [
    (_re.compile(r"\bP\s*/\s*E\s*\(x\)|\bP/E\b\s*[:\t ]*\d", _re.I), "a P/E multiple"),
    (_re.compile(r"\bPEG\s*\(x\)", _re.I), "a PEG multiple"),
    (_re.compile(r"52[- ]?W(?:ee)?k\s*Range", _re.I), "the 52-week range"),
    (_re.compile(r"Dividend\s+Yield", _re.I), "the dividend yield"),
    (_re.compile(r"\bM(?:ar)?k?t\.?\s*Cap\b", _re.I), "market capitalisation"),
    (_re.compile(r"EV\s*/\s*(?:EBITDA|Sales)", _re.I), "an EV multiple"),
    (_re.compile(r"%\s*of\s*52\s*Week\s*High", _re.I), "the 52-week-high ratio"),
    # v78 · P11.134. THE DETECTOR HALF OF THE SAME PAIR: this read `\s*\(%\)` and therefore
    # required the parenthesised rendering, so on the one header the corpus records from a
    # certified live read — the GWW guidance-history frame, whose column list ends with a BARE
    # `Price Impact %` — the strip passed, the cleanliness assertion PASSED, and the
    # price-impact column stood in pre-lock text on a page the registry pins pre_lock and holds
    # by MASKING rather than by deferral, which makes the masking the whole wall there. It
    # failed OPEN on the one rendering there is evidence for. WHICH TRANSCRIPTION IS TRUE IS
    # NOT DECIDED HERE, and it is worth saying plainly: either the workstation prints the bare
    # form and this pattern was wrong, or it prints the parenthesised form and the recorded
    # column list is mis-transcribed — the two disagree and both are in the corpus. Making the
    # parentheses optional is the fail-closed reading and is right under either transcription,
    # so it decides nothing it is not entitled to decide. The percent sign is still REQUIRED:
    # a run's prose about "the price impact of the guidance" is not a rendered column.
    (_re.compile(r"Price\s+(?:Imp(?:act)?|Movement|Performance)\s*\(?\s*%\s*\)?", _re.I),
     "a price-impact/performance column"),
    # v60. The strip/detect PAIR failed open together: `strip_quote_banner` removed the LABEL
    # `Mkt Cap (M)` -- the only token `DERIVED_PRICE` could match -- and left `USD 63,410.2`
    # standing. Reproduced on a real `price-summary` shell: five blocks removed, and the
    # market cap, the target price, the 52-week high and the dividend yield all survived
    # `assert_clean`. These four are what leg A actually saw.
    (_re.compile(r"(?:Target\s+Price|Price\s+Target)", _re.I), "the sell-side target price"),
    (_re.compile(r"Div(?:idend)?\s*Yield", _re.I), "the dividend yield"),
    (_re.compile(r"52[- ]?W(?:ee)?k\s*(?:Range|High|Low)", _re.I), "a 52-week extreme"),
    (_re.compile(r"Enterprise\s+Value|\bEV\s*\(M\)", _re.I), "enterprise value"),
    # A bare currency-coded amount with decimals is a quote wearing a different hat.
    # v64 · P8.49: this said "with CENTS" and meant it, two digits exactly — so the
    # workstation's own `USD 1,306.3` rendering was not a price to it, on the page that made
    # `Mkt Cap (M)` the leak leg A read. Same shared amount pattern as `$` and the stripper.
    (_re.compile(r"\b(?:USD|CAD|EUR|GBP)\s*" + _PRICE_AMOUNT + _MAGNITUDE),
     "a currency-coded amount with decimals"),
]


def assert_clean(text, where="", derived=True):
    """Gate limb: raise if a quote OR a price-derived quantity survives into pre-lock state.

    Mirrors `envelope.assert_no_level` — caught at the boundary, not audited later, AND
    including its shape check: an absent or blank page RAISES `no_page` rather than passing.
    `derived=False` checks quotes only, for a post-lock context that legitimately holds
    multiples but must still not be handed a raw quote it did not ask for."""
    # v66 · P9.49. `s = text or ""` meant `assert_clean(None)` searched an empty string, found
    # no quote, and returned True — an absent page PASSED THE PRICE-BLIND WALL. The check is on
    # the argument's SHAPE first now, because "there is no price in this text" is only an
    # answer when there is text.
    s = _page_or_raise(text, where)
    m = QUOTE_STRICT.search(s)
    if m:
        raise Raise("price_leak",
                    f"a quote ({m.group(0).strip()}) survived into pre-lock text"
                    f"{' from ' + where if where else ''}. Run strip_quote_banner() first.")
    if derived:
        for rx, what in DERIVED_PRICE:
            m2 = rx.search(s)
            if m2:
                raise Raise("derived_price_leak",
                            f"{what} survived into pre-lock text"
                            f"{' from ' + where if where else ''} ({m2.group(0).strip()!r}). "
                            f"It carries no `$` and it still anchors — the price is "
                            f"recoverable from it.")
    return True


# Slugs certified 2026-08-30 on GWW through the Playwright route: read as structured text,
# one call each, via same-origin iframe innerText.



def pin_for_route(field, route="c"):
    """The provider for a field ON A NAMED ROUTE. Deterministic given the route.

    THE ROUTE ROW IS THE PINNED ROW WITH THREE THINGS CHANGED, and it used to be a different,
    SHORTER row built from scratch.

    v61 · P5.11. The route-(a) branch returned `{endpoint, field, overrides, provider,
    rationale, route}` -- NO `phase` and NO `alpha_vantage_cost` -- against the route-(c)
    branch's fuller set. Two consequences, and the second is the serious one:

      * any caller reading `pin_for_route(f, "a")["phase"]` got a KeyError rather than an
        answer, so the phase question could not even be ASKED on an attended route; and
      * `plan()` -- the thing that actually enforces the pre-lock wall -- only ever calls
        `pin()`, so NOTHING ON ROUTE (a) WAS PHASE-CHECKED AT ALL. The wall was route (c)'s
        alone, on a project whose routes (a)/(b) are the attended ones.

    So the row is now built from `pin()` and only provider, endpoint and rationale are
    overridden -- because those are the only three things a route override actually decides.
    `basis` follows the OVERRIDING provider (it is a property of who serves the field, not of
    who used to), and the Alpha Vantage cost follows it too: every override moves the field
    OFF Alpha Vantage and says so in its own rationale ("RETIRES an Alpha Vantage call"), so a
    route-(a) row carrying an AV cost would state the opposite of its own pin.
    """
    if route not in ("a", "b", "c"):
        raise Raise("bad_route", route)
    if route in ("a", "b") and field in ROUTE_A_OVERRIDES:
        prov, endpoint, why = ROUTE_A_OVERRIDES[field]
        base = REGISTRY.get(field)
        if base is not None:
            row = pin(field)
        elif field in TERMINAL_ONLY_PHASE:
            # The terminal-only field has no REGISTRY row to inherit from; its phase is
            # declared beside `ROUTE_A_OVERRIDES` rather than invented here.
            ph, cost = TERMINAL_ONLY_PHASE[field]
            row = dict(field=field, phase=ph, alpha_vantage_cost=cost)
        else:
            raise Raise("unphased_override",
                        f"{field} is overridden on route ({route}) but is neither pinned nor "
                        f"given a phase in TERMINAL_ONLY_PHASE. A route row with no phase is a "
                        f"row nothing can phase-check, which is how route (a) went unchecked.")
        row = dict(row)
        row.update(field=field, provider=prov, endpoint=endpoint, route=route, rationale=why,
                   basis=PROVIDERS[prov]["basis"],
                   alpha_vantage_cost=(row["alpha_vantage_cost"]
                                       if prov == "alpha_vantage" else 0),
                   overrides=(base[0] if base else None))
        return row
    row = pin(field)
    row["route"] = route
    return row





# ---------------------------------------------------------------- assessed and rejected
# Recorded so that a later session does not re-litigate a connector that has already been
# judged against the seven gaps. "Interesting" is not the bar; CLOSES A NAMED GAP is the bar.
REJECTED = {
  "stock_lake": ("free 200/day; get_stock, history, news, screener, movers, earnings calendar",
      "CLOSES NO GAP. Its history duplicates a feed we already have at ten years, and its Pro "
      "tier is `get_stock_research` — 'AI analysis with stance views'. **A pre-formed stance is "
      "the exact thing the price-blind wall exists to keep out**, so the paid half is not "
      "merely useless here, it is contaminating. Its batch-25 and screener could serve the "
      "SEPARATE stock-screen skill's candidate selection; they have no place in a valuation."),
  "clear_street": ("prime-brokerage: account balances/positions, plus instrument statements",
      "CLOSES NO GAP and needs a Clear Street brokerage account. The fundamentals it does carry "
      "(balance sheet, cash flow) we take as-filed from EDGAR, which is strictly better."),
  "stocktwits": ("retail message-board sentiment",
      "CLOSES NO GAP and is not named by any rule. Rule 200's `c` axis takes estimate revisions, "
      "short interest and the multiple percentile — all three closed in v44. Retail sentiment is "
      "PRICE-CORRELATED, so it is a post-lock contaminant, and at a six-month fundamental horizon "
      "it is noise. Adding it would also create an unpinned field, which rule 220 forbids."),
  "wisesheets": ("Excel / Google Sheets ADD-IN, $60/yr; 30y financials, estimates, dividends",
      "NOT AN API. There is no MCP server and no endpoint for this skill to call — it runs inside "
      "the owner's spreadsheet. Genuinely good value for the owner's own manual work; simply not "
      "reachable from here."),
  "fmp": ("free 250/day", "gap-closing features are Ultimate-only at $149; see entry #20"),
}


def rejected(name):
    """Why a candidate connector was not adopted. Raises if it was never assessed."""
    if name not in REJECTED:
        raise Raise("not_assessed", f"{name} has not been assessed against the gap list")
    what, why = REJECTED[name]
    return dict(candidate=name, provides=what, verdict="REJECTED", reason=why)


def is_search_sourced(field):
    """True where the field's provider ranks results rather than returning a fixed row."""
    return field in REGISTRY and REGISTRY[field][0] in SEARCH_PROVIDERS


def cite(field, document_id, chunk=None, url=None, retrieved=None):
    """Build the citation a search-sourced number MUST carry into `inputs.json`.

    Raises where the field is not search-sourced (a structured pin needs no document id) and
    where the document id is missing -- an uncitable search result is not evidence."""
    if not is_search_sourced(field):
        raise Raise("not_search_sourced",
                    f"{field} is pinned to {pin(field)['provider']}, which returns fixed rows. "
                    f"A document citation here would imply a search that did not happen.")
    if not document_id or not str(document_id).strip():
        raise Raise("uncitable",
                    f"{field}: a search hit with no document id cannot be re-verified and is "
                    f"therefore not evidence. Record the id or drop the number.")
    return dict(field=field, provider=REGISTRY[field][0], document_id=str(document_id),
                chunk=chunk, url=url, retrieved=retrieved,
                reverify="bigdata_fetch_document(document_id)")


# v66 · P9.44. THE GATE LIMB RETURNED "COMPLIANT" FOR A PAYLOAD IT HAD NEVER LOOKED AT.
# `(inputs or {}).get("fields", {})` swallowed every way an inputs.json can be wrong — None, {},
# no `fields` key, a differently-named field container — and the docstring says an empty return
# IS compliance, so all four read as a clean rule-221 audit. Six fields ride on this limb,
# `guidance_history` (the year-1 anchor's evidence) among them, and no passage in SKILL.md or
# references/ states the key, so a leg building its own inputs.json under doctrine 217 had
# nothing to conform to. THE SCHEMA IS NOW STATED HERE, IN CODE, AND ENFORCED: the two
# containers must be present and of the right shape or the audit REFUSES, with a code.
#
# THE DENOMINATOR SHIPS WITH THE VERDICT, for the same reason C0 exists — a check that examined
# nothing may not print PASS. The result is a `list` SUBCLASS rather than a new dict on purpose:
# `audit_citations` is on C5's 217b mandate list and its callers read the return as a list of
# problems (`== []`, `len(...)`, truthiness), so changing the return TYPE would have broken them
# and read to C11 as a signature change. Every existing use keeps working; the count is an
# attribute beside it.
class CitationAudit(list):
    """The rule-221 problems, carrying the number of things examined to produce them.

    A bare `[]` cannot distinguish "audited six fields and eight citations, all compliant" from
    "audited nothing". `.examined` is what makes the difference readable."""

    def __init__(self, problems, fields_examined, citations_examined):
        super().__init__(problems)
        self.fields_examined = fields_examined
        self.citations_examined = citations_examined
        self.examined = fields_examined + citations_examined


def audit_citations(inputs):
    """Rule 221's gate limb, run against a leg's own `inputs.json`.

    Every search-sourced field present in the inputs must carry a citation; every citation
    must name a document id. Returns a `CitationAudit` — the problems, empty when the leg is
    compliant, WITH `.fields_examined` / `.citations_examined` / `.examined` beside them, so an
    empty result can be told apart from an audit that looked at nothing.

    THE PAYLOAD SCHEMA IS MANDATORY, not defaulted: `inputs` is a mapping carrying a `fields`
    container and a `citations` list. Anything else RAISES — an audit cannot certify a payload
    it could not read."""
    if not isinstance(inputs, dict):
        raise Raise("inputs_unauditable",
                    f"audit_citations got {type(inputs).__name__} {str(inputs)[:40]!r}, not a "
                    f"mapping. Pass the leg's own parsed inputs.json; a missing one is a run "
                    f"that recorded no inputs, which rule 221 cannot certify.")
    if "fields" not in inputs or not isinstance(inputs["fields"], (dict, list, tuple, set)):
        raise Raise("inputs_no_fields",
                    f"inputs.json carries no `fields` container (keys: "
                    f"{sorted(map(str, inputs))[:8]}). The audit iterates `fields` to find the "
                    f"search-sourced ones, so a payload without it is audited against NOTHING "
                    f"and would report compliant. Name the container `fields`.")
    if "citations" not in inputs or not isinstance(inputs["citations"], (list, tuple)):
        raise Raise("inputs_no_citations",
                    f"inputs.json carries no `citations` list (keys: "
                    f"{sorted(map(str, inputs))[:8]}). A leg that cited nothing writes "
                    f"`\"citations\": []` and says so; an absent container is not a way to say "
                    f"it, and it made the second limb of this audit examine zero rows.")
    fields, citations = inputs["fields"], inputs["citations"]
    cites = {c.get("field") for c in citations if isinstance(c, dict)}
    problems = []
    for f in fields:
        if is_search_sourced(f) and f not in cites:
            problems.append(f"{f} is search-sourced and carries no document citation")
    for c in citations:
        if not isinstance(c, dict) or not c.get("document_id"):
            problems.append(f"citation without a document id: {c}")
        elif not is_search_sourced(c.get("field")):
            problems.append(f"{c.get('field')} is not search-sourced but carries a citation")
    return CitationAudit(problems, len(fields), len(citations))


# ---------------------------------------------------------------- beta provider state (§5.4)
SECOND_TERMINAL = "capital_iq"


def beta_providers(second_terminal_connected=False):
    """What the beta construction actually has, and what that costs.

    `valuation.md` §5.4 wants BOTH providers averaged. This returns the honest state so a run
    prints it rather than quietly taking the single-provider branch."""
    if second_terminal_connected:
        return dict(providers=["factset_pw", SECOND_TERMINAL], mode="CROSS-PROVIDER AVERAGE",
                    band="±0.15, WIDENED to the measured provider spread where it exceeds that",
                    degraded=False,
                    note="§5.4 satisfied: own-regression and industry legs from both, averaged, "
                         "both named.")
    return dict(providers=["factset_pw"], mode="SINGLE PROVIDER",
                band="±0.15 ASSUMED — no second provider, so the band is not a measured spread",
                degraded=True,
                note="§5.4's declared fallback: 'one provider -> use it alone and SAY SO.' "
                     "Permitted, and it must be stated in the memo. Capital IQ is not "
                     "redundant here — it is the second leg of the average AND the thing that "
                     "sizes the band.")


# ---------------------------------------------------------------- C10 · rulebook composites
#
# TWICE NOW THE REGISTRY HAS SILENTLY NARROWED A BETA RULE TO A SINGLE SOURCE -- `beta_own` in
# v50 (dropping Capital IQ, valuation.md §5.4) and `beta_industry` in v45 (dropping Kenneth
# French, valuation.md §5 + v37/C9). Both had the same cause, and it is not carelessness:
#
#     THE REGISTRY WAS BUILT FROM THE SOURCING LAYER'S POINT OF VIEW AND VALIDATED ONLY
#     AGAINST ITSELF. `audit()` checks that every pin is internally well-formed. It has never
#     checked that the pins ADD UP TO WHAT THE RULEBOOK SAYS THE FIELD IS MADE OF.
#
# A field whose rule names TWO sources and whose registry names one is not a malformed pin --
# it is a well-formed pin of the wrong thing, and no self-consistency check can see it.
# COMPOSITES declares the rulebook's own view, and C10 reconciles the two.
COMPOSITES = {
    "beta_industry": dict(
        rule="valuation.md §5 + v37/C9",
        legs=["beta_industry", "beta_industry_ff"],
        combine="mean of the Damodaran RELEVERED leg and the French AS-PUBLISHED leg; the run "
                "must state that the composite mixes one relevered and one as-published figure",
        basis_pin="218z row 12 — value-weighted at or above $10bn, equal-weighted below"),
    "beta_own": dict(
        rule="valuation.md §5.4",
        legs=["beta_own"],
        second_provider="capital_iq",
        combine="where a SECOND TERMINAL is connected, average the own-regression and industry "
                "legs across both providers and name both; one provider is permitted but must "
                "be stated, and the provider spread is what sizes the +/-0.15 band",
        basis_pin="valuation.md §5, the sensitivity band"),
}


def composite_legs(field):
    """Every leg the RULEBOOK says a field is built from — not what the registry happens to
    hold. `pin()` answers 'who serves this'; this answers 'what is this made of'."""
    c = COMPOSITES.get(field)
    if not c:
        return [field]
    return list(c["legs"])


def audit_composites():
    """C10. Reconcile the registry against the rulebook's own composition of each field."""
    problems = []
    for field, c in COMPOSITES.items():
        if field not in REGISTRY:
            problems.append(f"{field}: composite declared for a field that is not pinned")
            continue
        for leg in c["legs"]:
            if leg not in REGISTRY:
                problems.append(f"{field}: rule {c['rule']} names leg {leg!r} and the REGISTRY "
                                f"DOES NOT PIN IT — the field is sourced more narrowly than "
                                f"its own rule requires")
        provs = {REGISTRY[l][0] for l in c["legs"] if l in REGISTRY}
        if len(c["legs"]) > 1 and len(provs) < 2:
            problems.append(f"{field}: {len(c['legs'])} legs but only {len(provs)} provider — "
                            f"a composite drawn from one source is not a composite")
        if not c.get("combine"):
            problems.append(f"{field}: no stated combination rule")
    return problems


# ---------------------------------------------------------------- workstation field reader
#
# THE WORKSTATION RENDERS A LABEL AND ITS VALUE ON SEPARATE LINES, AND NOT CONSISTENTLY.
# Two live observations of the SAME field on the SAME report, one hour apart:
#
#   GWW  `Short Interest   3.0 Days/2.13% of Float`    mixed case · SAME line · "of Float"
#   WM   `SHORT INTEREST` \n `3.1 DAYS / 1.5% FLOAT`   UPPERCASE  · NEXT line · "FLOAT"
#
# A case-sensitive reader silently reports "unavailable" on every uppercase page; a
# rest-of-line reader captures the label and drops the number. I hit BOTH against WM after
# both had already worked against GWW -- which is the whole argument for testing a SECOND
# name rather than declaring victory on the first. It is also the third time this session a
# FactSet label/value split has bitten: `strip_quote_banner` had exactly this bug.

def read_labelled(text, label, lines=2):
    """The value for `label`, whether it sits on the same line or the next.

    Case-insensitive by necessity, not by taste."""
    pat = _re.escape(label).replace(r"\ ", r"\s+") + r"[ \t:]*([^\n]*)"
    m = _re.search(pat, text or "", _re.I)
    if not m:
        return None
    same = (m.group(1) or "").strip()
    if same:
        return same
    tail = (text or "")[m.end():].lstrip("\n")
    return "\n".join(tail.split("\n")[:lines]).strip() or None


_SI_DAYS = _re.compile(r"([\d.]+)\s*DAYS?", _re.I)
_SI_PCT = _re.compile(r"([\d.]+)\s*%\s*(?:OF\s+)?FLOAT", _re.I)


def read_short_interest_page(text):
    """Short interest from `ownership-summary`, in EITHER observed rendering.

    Returns days-to-cover and percent-of-float, or RAISES. It never returns a partial
    silently: a page carrying the label but no parsable number is a PARSER FAILURE, not a
    name without short interest, and the two must not look alike."""
    raw = read_labelled(text, "SHORT INTEREST")
    if raw is None:
        raise Raise("no_short_interest", "ownership-summary carries no SHORT INTEREST label")
    d, p = _SI_DAYS.search(raw), _SI_PCT.search(raw)
    # v66 · P9.45. THE RAISE WAS AN `and` WHERE THE DOCSTRING ABOVE REQUIRES AN `or`, so the
    # function only refused when BOTH numbers were unparsed and a half-rendered page came back
    # as a complete-looking dict with a None in it: `{'days_to_cover': 3.0, 'pct_of_float':
    # None, ...}`, or worse the mirror case, days_to_cover=None — which is HALF OF STRUCK INPUT
    # #2 and the reading rule 200 actually asks for. The sibling reader `receptivity.
    # read_short_interest` raises `no_days_to_cover` on that same absence and its comment CITES
    # THIS FUNCTION as the contract it was keeping ("a None inside a complete-looking dict is
    # not a way to say so", v61/P5.12) — the contract this function had never kept. It keeps it
    # now, and the refusal NAMES WHICH HALF is absent so the caller need not re-parse to find
    # out. Both-absent keeps the original `short_interest_unparsed` code; one-absent gets its
    # own `short_interest_partial`, because a page that rendered half is a different fault from
    # a page whose numbers are all unreadable and the two route differently.
    if not d or not p:
        absent = [nm for nm, m in (("days_to_cover", d), ("pct_of_float", p)) if not m]
        raise Raise("short_interest_unparsed" if len(absent) == 2 else "short_interest_partial",
                    "%s unparsed from %r -- a PARSER FAILURE, NOT a name without short "
                    "interest, and never a None inside an otherwise complete dict. Re-read the "
                    "page or report the code." % (" and ".join(absent), raw[:60]))
    return dict(days_to_cover=float(d.group(1)),
                pct_of_float=float(p.group(1)),
                raw=raw, provenance="FactSet ownership-summary")


# ---------------------------------------------------------------- phase vs page (v59)
#
# TWO OF THE THREE DEFECTS THE WM PAIR FOUND WERE ONE CONFLATION OF MINE:
#
#     I tagged a field POST-LOCK because the PAGE it is read from carries a price.
#
# Those are different things and collapsing them broke the rulebook in both directions.
#
#   * A field is POST-LOCK when the QUANTITY ITSELF is price-derived — `current_close`,
#     `multiple_percentile`. Using it before the lock is anchoring.
#   * A field is PRE-LOCK when the quantity is not price-derived, even if the page that
#     carries it prints a quote. Beta is not a price. A dividend ex-date is not a price.
#     Such a page needs MASKING (`strip_quote_banner`), not deferral.
#
# The damage: the WHOLE DISCOUNT-RATE STACK -- `beta_own`, `beta_industry`,
# `beta_industry_ff`, `erp`, `risk_free` -- was tagged post-lock, so `plan(..., "pre_lock")`
# RAISED on it, while the rulebook builds the discount rate at PHASE 1 to discount the DCF
# that produces the lock. **The specification told a leg to do something the registry
# forbade.** Leg B hit it (C-1) and worked around it by hand.
#
# `page_masked` now carries what `phase` was wrongly carrying.
PAGE_MASKED = {"price-summary", "estimate-history", "guidance-history", "surprise-history",
               "segments", "cash-flow", "ownership-summary", "snapshot", "price-history"}


# v66 · P9.50. The anchor was read by SLICING — `int(last[:4])`, `int(last[5:7])` — which is a
# parse that cannot fail politely: on anything shorter or differently shaped it raised
# ValueError with no `.code`. The shape is asserted first now, and the month range with it, so
# `2026-13-01` cannot silently become month 12 of the year before.
_ANCHOR_RE = _re.compile(r"^\d{4}-(?:0[1-9]|1[0-2])(?:-\d{2})?(?:\b|$)")


def truncate_series(dates, values, at=None):
    """PRE-LOCK reads of a price series stop at the PRIOR MONTH-END. Returns (dates, values,
    held_tail), where `held_tail` is the withheld trailing partial month -- BOUNDED BELOW by
    the cut and ABOVE by `at`, so it ends at the as-of bar and never at the fetch's own tip.

    A 10-year daily close series is not like a beta: its last bar IS the quote. `phase` cannot
    express "you may have this, minus its tip", so v59's page-masking doctrine is applied to a
    SERIES instead of a page -- strip the tip, hold it aside, and let the lock line release it.

    `at` is the anchor date (the as-of date on a backtest, and it is REQUIRED there: defaulting
    to the wall clock is how a backtest reads its own future). With `at=None` the cut is taken
    from the series' own last observation, which is correct for a live run and deterministic.
    """
    # v66 · P9.50. A C5-MANDATED CALL ESCAPED AS A BARE EXCEPTION WITH NO `.code`. `values=None`
    # died on `len(values)` INSIDE the guard that exists to name a misaligned pair — a TypeError,
    # unclassified — and a malformed anchor (`at='2026'`, or the int 2026) died on
    # `int(last[5:7])` with "invalid literal for int()". `interventions.Handler` reads
    # `getattr(exc, "code", "unclassified")`, so both arrived at the log as unclassified and
    # (per P9.46) defaulted to the promotable class: an instrument that holds the pre-lock TIP OF
    # THE PRICE SERIES aside was failing in a way nothing could route. Both are coded refusals
    # now, and the shape is checked BEFORE the length so the guard can reach its own message.
    if not isinstance(dates, (list, tuple)) or not isinstance(values, (list, tuple)):
        raise Raise("series_absent",
                    f"truncate_series got dates={type(dates).__name__} and "
                    f"values={type(values).__name__}; both must be sequences. A None series is "
                    f"a FETCH that did not happen, not an empty one — the length guard below "
                    f"died on it with a bare TypeError and could not name it.")
    if not dates or len(dates) != len(values):
        raise Raise("series_misaligned",
                    f"truncate_series got {len(dates)} dates and "
                    f"{len(values)} values — a zip of two independently parsed lists "
                    f"misaligns silently and is never admissible.")
    if at is not None:
        last = str(at)
        if not _ANCHOR_RE.match(last):
            raise Raise("bad_anchor_date",
                        f"at={at!r} is not an ISO date. The anchor is sliced as YYYY-MM, so "
                        f"'2026' and the int 2026 both reached int('') and raised an "
                        f"UNCLASSIFIED ValueError. Pass the as-of date as 'YYYY-MM-DD' — on a "
                        f"backtest it is required, because defaulting to the wall clock is how "
                        f"a backtest reads its own future.")
    else:
        last = str(dates[-1])
        if not _ANCHOR_RE.match(last):
            raise Raise("series_undated",
                        f"the series' last observation is {dates[-1]!r}, which is not an ISO "
                        f"date, so the cut month cannot be read from it. With at=None the cut "
                        f"comes from the series itself; supply `at` or fix the parse.")
    y, m = int(last[:4]), int(last[5:7])
    y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    cut = f"{y:04d}-{m:02d}-32"          # sorts after every day in the prior month
    # v67 · P10.5. THIS FUNCTION TOOK THE AS-OF DATE AND FILTERED ONLY THE LOWER HALF OF THE
    # SPLIT. The head was bounded below by the cut and the tail was bounded by NOTHING: it ran
    # to the end of the FETCHED series. On a live run the two are the same object, so it read
    # correctly for four releases; on a BACKTEST the "withheld trailing partial month" was every
    # bar from the cut to today. Measured on a 10-year daily series at at='2024-06-15': the head
    # ended 2024-05-31 correctly and the tail was 822 bars running to 2026-08-31, so
    # `REGISTRY['envelope_close']` -- pinned to "THE HELD-ASIDE TRAILING BAR from
    # `sources.truncate_series`" and released into `envelope.envelope_test`, the one consumer
    # allowed to see a pre-lock close -- read TODAY'S close and `envelope_test` stamped its
    # verdict with the as-of date the caller supplied. A 200m-share name at 60.00 on the as-of
    # date, drifting to 40.52 by 2026, came back FAIL / certifiable False / ladder_eligible
    # False stamped 2024-06-15, where the truth at that date is PASS: an in-envelope name
    # de-certified out of the acceptance ladder by a number from two years after its own
    # verdict. That is P4.3's failure shape arriving through the INPUT rather than the clock, in
    # the module that exists because the MUSA pair mis-certified an envelope. The tail is
    # bounded ABOVE by `at` now, on the same string comparison the cut already used.
    #
    # SECOND LIMB, same line: the split was `k = keep[-1] + 1`, a POSITIONAL slice taken off a
    # DATE predicate, so one out-of-order bar dragged post-as-of data into the PRE-LOCK half --
    # the class P9.24 recorded for `edgar.latest_results_8k` ("a function named `latest` now
    # TAKES A MAX over its own candidates instead of trusting an undocumented vendor guarantee
    # about ordering"). Both halves are selected by DATE now, and the held tail is ordered by
    # date so its last element is the trailing bar it is pinned to be, not the last row the
    # vendor happened to send.
    #
    # `at=None` IS UNCHANGED AND MUST STAY SO: the anchor is then the series' own last
    # observation, every bar sorts at or before it, and a live run is bounded above by the
    # fetch itself. There is no upper bound to impose there and imposing one would be inventing
    # a cutoff nobody supplied.
    if at is None:
        hi = None
    elif len(last) >= 10:
        hi = last[:10]
    else:
        hi = f"{last[:7]}-32"            # a 'YYYY-MM' anchor admits the whole anchor month
    pairs = list(zip(dates, values))
    head = [(d, v) for d, v in pairs if str(d) < cut]
    if not head:
        raise Raise("series_all_withheld",
                    f"truncating at {cut[:7]} leaves no observations — the series is shorter "
                    f"than one month and no pre-lock statistic can be built from it.")
    held = sorted((dv for dv in pairs
                   if str(dv[0]) >= cut and (hi is None or str(dv[0])[:10] <= hi)),
                  key=lambda dv: str(dv[0]))
    # v67 · P10.5, the other end of the same window. With `at` supplied the tail can now be
    # EMPTY -- a fetch that stopped before the as-of month -- where before it silently contained
    # whatever the fetch did reach. An empty tail is not a tail: `envelope_close` is pinned to
    # its last bar, so the caller's next move is `held[-1]`, an IndexError with no `.code` on
    # it, or a `close=None` handed to `envelope_test`. The window is named instead.
    if at is not None and not held:
        raise Raise("series_tail_absent",
                    f"no observation falls between {cut[:7]} month-end and the as-of date {hi} "
                    f"— the series' last bar is {str(dates[-1])!r}. The held tail IS "
                    f"`REGISTRY['envelope_close']`, so there is no Phase-0 envelope close at "
                    f"that date; report this rather than reaching for the fetch's own last bar.")
    return [d for d, _ in head], [v for _, v in head], held


def page_masked(slug):
    """True where the SOURCE PAGE prints a quote and must be stripped before a pre-lock read.

    Every workstation page qualifies (v49), so this is really an assertion that the caller
    thought about it. It is NOT the same question as whether the FIELD is post-lock."""
    # v60. This was an ALLOWLIST -- membership in PAGE_MASKED or CERTIFIED_SLUGS -- which is
    # the exact shape v49 destroyed by counter-example one function down ("a wall check that
    # fails OPEN is worse than no check"). `page_masked('transcripts-events')` returned False
    # on a pre_lock field pinned to the workstation, and `page_masked('ownership')` returned
    # False although SLUG_TRAPS maps it to `ownership-summary`. Now: resolve the alias first,
    # and DEFAULT TO MASKED. Only a host known not to be the workstation is exempt, and the
    # exemption must be written down here.
    s = str(slug)
    segs = {x.lower() for x in s.strip("/").split("/")}
    segs |= {resolve_slug(x) for x in segs}
    if bool(segs & PAGE_MASKED) or price_bearing(s):
        return True
    return not (segs & UNMASKED_HOSTS)


# Pages that are NOT the workstation and carry no quote. Anything absent from this set is
# masked by default. Adding to it is a decision, not a convenience.
UNMASKED_HOSTS = {"sec.gov", "www.sec.gov", "data.sec.gov", "home.treasury.gov",
                  "mba.tuck.dartmouth.edu", "pages.stern.nyu.edu", "companyfacts",
                  "submissions", "archives"}
