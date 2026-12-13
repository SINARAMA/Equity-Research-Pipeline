"""pipeline/test_sources.py — v45. The registry's guarantee is run-to-run identity."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources as S

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")

def raises(fn, code, name):
    try:
        fn(); ok(False, name, "no raise")
    except S.Raise as e:
        ok(e.code == code, name, f"got {e.code} want {code}")

print("\n-- the registry is internally coherent")
ok(S.audit() == [], "audit finds no problems", str(S.audit()))
ok(all(len(v) == 5 for v in S.REGISTRY.values()), "every row is fully specified")
ok(len({f for f in S.REGISTRY}) == len(S.REGISTRY), "no duplicate field names")
ok(not (S.TERMINAL_ONLY & set(S.REGISTRY)),
   "no field is both pinned and terminal-only — that ambiguity IS the failover risk")

print("\n-- ONE provider per field, and no fallback")
ok(isinstance(S.pin("shares_outstanding")["provider"], str), "pin returns a single provider")
ok(S.pin("shares_outstanding")["provider"] == "edgar",
   "shares come from EDGAR as-filed, not COMPANY_OVERVIEW")
ok(S.pin("current_close")["provider"] == "polygon", "current close moved off GLOBAL_QUOTE")
ok(S.pin("price_history_10y")["provider"] == "stockanalysis",
   "10y history stays on the only free feed that serves it")
raises(lambda: S.failed("consensus_estimates", "rate limited"),
       "sources.provider_failed",
       "A FAILED PROVIDER RAISES — it never returns an alternative")
raises(lambda: S.pin("some_new_field"), "sources.unpinned_field",
       "an unpinned field raises rather than defaulting")
# v46: guidance_history was the example here until Bigdata gave it a route. `surprise_history_vendor`
# is now the ONLY field with no public route, which is the whole point of the v46 entry.
raises(lambda: S.pin("surprise_history_vendor"), "sources.terminal_only",
       "the one remaining terminal-only field is named as absent, not silently substituted")

print("\n-- twelve_data is pinned to NOTHING, on purpose")
pinned_providers = {v[0] for v in S.REGISTRY.values()}
ok("twelve_data" not in pinned_providers,
   "twelve_data serves no field — its free tier 403s on every endpoint we need")
ok("twelve_data" in S.PROVIDERS, "but it stays documented, so the gate is recorded")

print("\n-- the price-blind wall is enforced by the plan")
raises(lambda: S.plan(["shares_outstanding", "current_close"], phase="pre_lock"),
       "sources.phase_violation",
       "a POST-LOCK field requested pre-lock RAISES — it is not silently dropped")
pre = S.plan(["shares_outstanding", "fiscal_calendar", "consensus_estimates"], phase="pre_lock")
ok(pre["alpha_vantage_calls"] == 1, "pre-lock AV cost counted", str(pre["alpha_vantage_calls"]))
ok(set(pre["by_provider"]) == {"edgar", "alpha_vantage"}, "grouped by provider")
raises(lambda: S.plan(["shares_outstanding"], phase="whenever"), "sources.bad_phase",
       "an unknown phase raises")

print("\n-- the Alpha Vantage budget, which is the only binding quota")
b = S.route_c_budget()
ok(b["alpha_vantage_calls"] == 3, "a route-(c) F1 run costs 3 AV calls",
   str(b["alpha_vantage_calls"]))
ok(b["names_per_day"] == 8, "8 names/day at 25/day — was 5 before v45's relocation",
   str(b["names_per_day"]))
ok(S.PROVIDERS["alpha_vantage"]["cap"] == 25, "the cap is stated, not assumed")
ok(S.PROVIDERS["polygon"]["unit"] == "minute",
   "polygon's cap is per MINUTE — a different shape of constraint, not a smaller daily one")
ok(S.PROVIDERS["edgar"]["cap"] is None and S.PROVIDERS["stockanalysis"]["cap"] is None,
   "the two providers carrying the most fields have NO quota — that is the design")

print("\n-- every pin carries a reason a reviewer can check")
ok(all(v[4] and len(v[4]) > 20 for v in S.REGISTRY.values()),
   "no pin is unexplained — a pin without a reason cannot be reviewed")
ok("CHOICE" in S.REGISTRY["beta_own"][4] or "not a relocation" in S.REGISTRY["beta_own"][4],
   "the beta move is declared a CHOICE, not passed off as a relocation")


print("\n-- rule 221: the search seam (Bigdata)")
ok(S.is_search_sourced("guidance_history"), "guidance_history is search-sourced")
ok(not S.is_search_sourced("shares_outstanding"), "an EDGAR pin is NOT search-sourced")
c = S.cite("guidance_history", "739A7F5577F0C571F4C70A401EAF2288", chunk=16,
           url="https://app.bigdata.com/documents/739A7F5577F0C571F4C70A401EAF2288")
ok(c["document_id"] == "739A7F5577F0C571F4C70A401EAF2288", "citation carries the document id")
ok(c["reverify"].startswith("bigdata_fetch_document"), "citation names its re-verification route")
raises(lambda: S.cite("guidance_history", ""), "sources.uncitable",
       "AN UNCITABLE SEARCH HIT IS NOT EVIDENCE")
raises(lambda: S.cite("shares_outstanding", "abc"), "sources.not_search_sourced",
       "a structured pin cannot carry a document citation")

good = {"fields": {"guidance_history": 1, "shares_outstanding": 2},
        "citations": [dict(field="guidance_history", document_id="X1")]}
ok(S.audit_citations(good) == [], "a compliant leg audits clean", str(S.audit_citations(good)))
bad = {"fields": {"guidance_history": 1}, "citations": []}
ok(len(S.audit_citations(bad)) == 1,
   "a search-sourced field with NO citation is caught", str(S.audit_citations(bad)))
ok(S.audit_citations({"fields": {}, "citations": [dict(field="guidance_history")]}),
   "a citation with no document id is caught")
ok(S.audit_citations({"fields": {}, "citations": [dict(field="shares_outstanding", document_id="X")]}),
   "a citation on a structured pin is caught")

print("\n-- v46: six of the seven terminal-only gaps are closed")
ok(S.TERMINAL_ONLY == {"surprise_history_vendor"},
   "only ONE field still has no public route", str(S.TERMINAL_ONLY))
for f in ("guidance_history", "transcript", "segment_history", "public_ownership",
          "governance_comp", "activism"):
    ok(S.pin(f)["provider"] == "bigdata", f"{f} now has a route")
ok(S.PROVIDERS["bigdata"]["unit"] == "pay-as-you-go",
   "bigdata is METERED, not flat-rate — the cost model differs from every other provider")


print("\n-- assessed-and-rejected candidates are RECORDED, not re-litigated")
for n in ("stock_lake", "clear_street", "stocktwits", "wisesheets", "fmp"):
    r = S.rejected(n)
    ok(r["verdict"] == "REJECTED" and len(r["reason"]) > 40, f"{n}: recorded with a reason")
    ok(n not in {v[0] for v in S.REGISTRY.values()}, f"{n} is pinned to no field")
raises(lambda: S.rejected("some_new_vendor"), "sources.not_assessed",
       "an unassessed candidate raises rather than being silently treated as rejected")
ok("contaminating" in S.rejected("stock_lake")["reason"],
   "stock_lake's AI-stance tier is recorded as CONTAMINATING, not merely useless")
ok("PRICE-CORRELATED" in S.rejected("stocktwits")["reason"],
   "stocktwits is recorded as a post-lock contaminant")
ok("NOT AN API" in S.rejected("wisesheets")["reason"], "wisesheets is not reachable from here")
ok("REDUNDANT" in S.PROVIDERS["twelve_data"]["note"],
   "the Twelve Data MCP connector is recorded as the SAME account, not a second entitlement")


print("\n-- v48: the Playwright FactSet route, and route-conditioned pins")
ok(S.pin_for_route("guidance_history", "c")["provider"] == "bigdata",
   "route (c) still takes guidance from bigdata")
ok(S.pin_for_route("guidance_history", "a")["provider"] == "factset_pw",
   "route (a) takes it from FactSet — BETTER, and declared before the run, not at failure")
ok(S.pin_for_route("shares_outstanding", "a")["provider"] == "edgar",
   "a field with no override is identical on every route")
raises(lambda: S.pin_for_route("guidance_history", "z"), "sources.bad_route",
       "an unknown route raises")
ok(S.pin_for_route("surprise_history_vendor", "a")["provider"] == "factset_pw",
   "THE LAST FIELD WITH NO ROUTE now has one on attended runs")
raises(lambda: S.pin("surprise_history_vendor"), "sources.terminal_only",
       "and route (c) still cannot reach it — the override does not leak across routes")

print("\n-- v61 · P5.11: A ROUTE ROW IS A PINNED ROW, NOT A SHORTER ONE")
_c = S.pin_for_route("short_interest", "c")
_a = S.pin_for_route("short_interest", "a")
ok(set(_c) - {"route"} <= set(_a),
   "P5.11: the route-(a) row carries every field the route-(c) row does — it used to return "
   "{endpoint, field, overrides, provider, rationale, route} and NOTHING ELSE",
   str(sorted(set(_c) - set(_a))))
ok("phase" in _a and _a["phase"] == S.REGISTRY["short_interest"][2] == "pre_lock",
   "P5.11: pin_for_route(f,'a')['phase'] ANSWERS instead of raising KeyError — with no phase "
   "on the row, nothing on route (a) could be phase-checked at all", str(_a.get("phase")))
ok(all("phase" in S.pin_for_route(f, "a") and
       "alpha_vantage_cost" in S.pin_for_route(f, "a") for f in S.REGISTRY),
   "P5.11: and EVERY route-(a) row does, not just the un-overridden ones")
ok(S.pin_for_route("activism", "a")["endpoint"] == "SC 13D/G via `edgar.sched13`",
   "P5.11: the endpoint is stored, not sliced out of prose at the first dot — that slice "
   "returned 'SC 13D/G via `edgar', and THAT is the endpoint every route-(a) consumer got",
   S.pin_for_route("activism", "a")["endpoint"])
ok(all(str(S.pin_for_route(f, "a")["endpoint"]).count("`") % 2 == 0
       for f in S.ROUTE_A_OVERRIDES if f in S.REGISTRY),
   "P5.11: no route endpoint is truncated mid-token — the old slice cut `edgar.sched13` in "
   "half and left the backquote open",
   str({f: S.pin_for_route(f, "a")["endpoint"] for f in S.ROUTE_A_OVERRIDES
        if f in S.REGISTRY and str(S.pin_for_route(f, "a")["endpoint"]).count("`") % 2}))
_ca = S.pin_for_route("consensus_estimates", "a")
ok("alpha_vantage_cost" in _ca and _ca["alpha_vantage_cost"] == 0
   and S.REGISTRY["consensus_estimates"][3] == 1,
   "P5.11: the AV cost follows the OVERRIDING provider — the pin's own rationale says it "
   "RETIRES an Alpha Vantage call, so a factset_pw row may not carry one")
ok("basis" in _ca and _ca["basis"] == S.PROVIDERS["factset_pw"]["basis"],
   "P5.11: and so does the basis — it describes who serves the field, not who used to")
_sh = S.pin_for_route("surprise_history_vendor", "a")
ok("phase" in _sh and _sh["phase"] == "pre_lock",
   "P5.11: the terminal-only field has a DECLARED phase (TERMINAL_ONLY_PHASE), because it has "
   "no REGISTRY row to inherit one from and a route row with no phase is the defect")

# The distinction that keeps rule 220 intact.
a1 = S.pin_for_route("guidance_history", "a")["provider"]
a2 = S.pin_for_route("guidance_history", "a")["provider"]
ok(a1 == a2, "TWO RUNS ON THE SAME ROUTE ALWAYS AGREE — a route override is not a failover")

print("\n-- the price-bearing page list (the wall, on the terminal)")
ok(S.price_bearing("guidance-history"),
   "guidance-history PRINTS THE LIVE QUOTE in its header — found on the certification run")
ok(S.price_bearing("navigator/company-security/price-summary/GWW-US"),
   "a full slug path resolves to its last segment")
# v48 asserted these carried NO quote. The v49 certification run FALSIFIED both: the banner
# is in the workstation shell, so every page carries it. The assertions are inverted here
# rather than deleted, so the old belief stays visible at the place it was wrong.
ok(S.price_bearing("segments"), "segments DOES carry the quote (v48 said otherwise)")
ok(S.price_bearing("cash-flow"), "cash-flow DOES carry the quote — the counter-example")
ok(S.PROVIDERS["factset_pw"]["basis"].startswith("FactSet"), "factset_pw basis recorded")
ok("NO screenshots" in S.PROVIDERS["factset_pw"]["note"],
   "the route's defining property — structured text, not pixels — is recorded")


print("\n-- v49: the quote banner is GLOBAL, and the stripper must run in code")
ok(S.price_bearing("cash-flow"),
   "cash-flow IS price-bearing — proven by counter-example, a pure fundamentals page")
ok(S.price_bearing("segments"), "so is segments — there is no safe allowlist")
ok(S.price_bearing("https://my.apps.factset.com/workstation/navigator/"
                   "company-security/cash-flow/GWW-US"), "a full URL resolves")
ok(not S.price_bearing("https://www.sec.gov/Archives/edgar/data/277135/x.htm"),
   "EDGAR is not workstation chrome — the rule does not over-fire")

BANNER = ("Fiscal Years\nW.W. Grainger, Inc. (GWW) $ 1,306.30 Next Rpt Date: 04 Nov '26\n"
          "PE\n33.16\nShares Out (M)\n47.10\nMkt Cap (M)\n61,527.96\n"
          "Net cash provided by operating activities\n2,000")
clean, n = S.strip_quote_banner(BANNER)
ok(n >= 4, f"stripper removed {n} blocks", str(n))
ok("1,306.30" not in clean, "the quote is gone")
ok("47.10" not in clean, "SHARES OUT is gone — `\\b` after `(M)` never matched, so an "
                         "earlier draft left it")
ok("61,527.96" not in clean, "MARKET CAP is gone — same bug")
ok("33.16" not in clean, "the PE VALUE is gone — the label and value are on separate lines, "
                         "and stripping the label alone leaves an unlabelled figure")
ok("2,000" in clean and "Net cash" in clean, "the actual fundamentals survive")
ok(S.assert_clean(clean), "assert_clean passes on stripped text")
raises(lambda: S.assert_clean(BANNER, "cash-flow"), "sources.price_leak",
       "assert_clean RAISES on unstripped text — the boundary catches it, like envelope's")
# v60. THIS BLOCK USED TO ASSERT AGAINST `S.QUOTE_RE`, WHICH `assert_clean` STOPPED CALLING
# IN v59. The live detector had meanwhile regressed `\s*` to `\s?` — the very bug this test
# is named for — and 140/140 went on passing over the hole, because the test was pointing at
# a detector no longer in the path. A test must exercise THE CALLED FUNCTION.
for _s in ("$1,306.30", "$ 1,306.30", "$  1,306.30", "$\xa0 1,306.30", "$\t1,306.30"):
    raises(lambda s=_s: S.assert_clean("Latest Price " + s), "sources.price_leak",
           f"assert_clean catches {_s!r} — FactSet emits nbsp and double spaces, and it was "
           f"ONE CHARACTER (`\\s?` for `\\s*`) that let two of these through v59")
ok(S.assert_clean("the company reported revenue of $26.275 billion in the quarter"),
   "and it still does NOT false-positive on a magnitude in prose")
ok(not hasattr(S, "QUOTE_RE"),
   "QUOTE_RE is GONE — a dead detector with a passing test is worse than no test")

print("\n-- v60: the strip/detect PAIR, on the shell leg A actually read")
SHELL = ("Grainger W W Inc (GWW-US) $ 1,306.30  -4.55 (-0.35%)\nLatest Price\nUSD  1,306.30\n"
         "Mkt Cap (M)\nUSD 63,410.2\nShares Out (M)\n48.5\nPE\n33.16\nTarget Price\n"
         "1,425.00\n52 Week High\n1,350.00\nDiv Yield\n0.81\nBeta (5Y Monthly)\n1.06\n")
_c, _n = S.strip_quote_banner(SHELL)
ok("1,306.30" not in _c, "the close is gone — the value line may START WITH A LETTER (`USD`), "
                         "and the v59 continuation required a non-letter, so the label went "
                         "and the price stayed")
ok("63,410.2" not in _c, "and the market cap with it — v59 stripped the LABEL `Mkt Cap (M)`, "
                         "which was the only token assert_clean could have matched, so the "
                         "strip made the leak INVISIBLE rather than removing it")
ok("1.06" in _c and "Beta" in _c, "and beta survives — a beta is not a price (v59's own rule)")
raises(lambda: S.assert_clean("Target Price\n1,425.00"), "sources.derived_price_leak",
       "an unstripped target price is caught by the detector as well as the stripper")
raises(lambda: S.assert_clean("Latest Price\nUSD 1,306.30"), "sources.derived_price_leak",
       "a currency-coded amount with cents is a quote wearing a different hat")

print("\n-- v60: page_masked DEFAULTS TO MASKED (v49's lesson, re-made one function later)")
ok(S.page_masked("transcripts-events"),
   "a pre_lock workstation page absent from CERTIFIED_SLUGS is masked — it returned False")
ok(S.page_masked("ownership"), "and a SLUG_TRAP alias resolves first — it returned False")
ok(not S.page_masked("https://data.sec.gov/api/companyfacts"),
   "and the exemption is a WRITTEN list of non-workstation hosts, not an omission")

print("\n-- v60: the discount-rate stack's INPUTS, not just its outputs")
for _f in ("beta_own", "price_history_10y", "benchmark_history_10y", "short_interest"):
    ok(S.REGISTRY[_f][2] == "pre_lock",
       f"{_f} plans pre-lock — v59 moved beta_own and left the two series it is COMPUTED "
       f"FROM at post_lock, so plan(pre_lock) still raised on its own inputs")
for _f in ("current_close", "multiple_percentile"):
    ok(S.REGISTRY[_f][2] == "post_lock",
       f"{_f} is still post-lock — it is a PRICE-DERIVED QUANTITY, which is the real test")
_d = ["2026-06-28", "2026-06-29", "2026-07-31", "2026-08-03", "2026-08-28"]
_dd, _vv, _held = S.truncate_series(_d, [10, 11, 12, 13, 14])
ok(_dd[-1] == "2026-07-31" and len(_held) == 2,
   "truncate_series cuts a pre-lock price series at the PRIOR MONTH-END and HOLDS the tail "
   "aside — a 10-year close series' last bar IS the quote, so it may not simply be re-phased")
raises(lambda: S.truncate_series(["2026-08-01"], [1, 2]), "sources.series_misaligned",
       "and a zip of two independently parsed lists is refused, never silently truncated")

print("\n-- certified slugs")
ok(len(S.CERTIFIED_SLUGS) >= 5, f"{len(S.CERTIFIED_SLUGS)} slugs certified on GWW")
for sl in ("guidance-history", "surprise-history", "segments", "price-summary", "cash-flow"):
    ok(sl in S.CERTIFIED_SLUGS and len(S.CERTIFIED_SLUGS[sl]) > 25,
       f"{sl} certified with a description of what it returns")
ok("R-squared" in S.CERTIFIED_SLUGS["price-summary"],
   "price-summary records that it carries beta AND R-squared — the whole discount-rate input")


print("\n-- v50: route (a) is off every metered and quota-limited provider")
METERED = {"alpha_vantage", "bigdata", "polygon", "twelve_data", "composio_search"}
a = {f: S.pin_for_route(f, "a")["provider"] for f in S.REGISTRY}
c = {f: S.pin_for_route(f, "c")["provider"] for f in S.REGISTRY}
left = sorted(f for f, p in a.items() if p in METERED)
# v50 asserted exactly one metered field remained (`short_interest`). v51 closed it on
# FactSet's `ownership-summary`. Updated in place rather than deleted, so the step is visible.
ok(left == [], f"ZERO metered fields left on route (a) — v50 had one: {left}", str(left))
ok("alpha_vantage" not in a.values(),
   "ALPHA VANTAGE IS GONE FROM ROUTE (a) — the 25/day cap does not bind an attended run")
ok("bigdata" not in a.values(), "BIGDATA IS GONE FROM ROUTE (a) — no metered spend")
ok(a["estimate_revisions"] == "factset_pw" and c["estimate_revisions"] == "alpha_vantage",
   "revisions: FactSet on (a), Alpha Vantage on (c) — five years monthly vs one 30-day count")
ok(a["activism"] == "edgar" and a["governance_comp"] == "edgar",
   "activism and governance move to EDGAR — Bigdata's own hits linked to sec.gov anyway")
ok(a["multiple_percentile"] == "factset_pw",
   "the multiple percentile is the REAL one on (a) — estimate-history carries monthly P/E, "
   "where route (c) must substitute a PRICE percentile and label it")

print("\n-- and route (c) is untouched, because FactSet cannot serve it")
ok(c["guidance_history"] == "bigdata" and c["consensus_estimates"] == "alpha_vantage",
   "route (c) keeps its public stack — an UNATTENDED run has no terminal by definition")
ok(S.route_c_budget()["names_per_day"] == 8,
   "route (c) is still 8 names/day, Alpha-Vantage-capped", str(S.route_c_budget()))
ok(a != c, "THE TWO ROUTES DIFFER ON PURPOSE — that is the route override, not a failover")


print("\n-- v51: route (a) reaches ZERO third-party providers")
a = {f: S.pin_for_route(f, "a")["provider"] for f in S.REGISTRY}
METERED2 = {"alpha_vantage", "bigdata", "polygon", "twelve_data", "composio_search"}
ok(not (set(a.values()) & METERED2),
   "NO metered or quota-limited provider on route (a)", str(sorted(set(a.values()))))
ok(a["short_interest"] == "factset_pw",
   "short interest closes on ownership-summary — `3.0 Days/2.13% of Float`")
ok("3.03" in S.ROUTE_A_OVERRIDES["short_interest"][2],          # [2] is the WHY since v61
   "and the pin RECORDS the cross-check against Polygon's 3.03 days-to-cover")
# v51 listed five providers. v53 adds `ken_french` — restored, not new: valuation.md §5 has
# always named it as the second industry-beta leg; the registry had simply dropped it.
ok(set(a.values()) == {"factset_pw", "edgar", "damodaran", "ken_french", "treasury",
                       "stockanalysis"},
   "route (a) = FactSet + EDGAR + Damodaran + KEN FRENCH + Treasury + the public price feed",
   str(sorted(set(a.values()))))

print("\n-- the silent slug trap")
ok(S.resolve_slug("ownership") == "ownership-summary", "`ownership` maps to the real slug")
ok(S.resolve_slug("short-interest") == "ownership-summary", "so does `short-interest`")
ok(S.resolve_slug("cash-flow") == "cash-flow", "a correct slug passes through untouched")
raises(lambda: S.assert_right_report("Company/Security - Snapshot - FactSet", "ownership"),
       "sources.slug_trap",
       "A WRONG SLUG DOES NOT 404 — it renders `snapshot` fully. The guard catches it")
raises(lambda: S.assert_right_report("Google", "cash-flow"), "sources.not_a_report",
       "a non-workstation page raises")
ok(S.assert_right_report("Company/Security - Company Summary - FactSet", "ownership-summary"),
   "the right report passes")
ok(S.assert_right_report("Company/Security - Snapshot - FactSet", "snapshot"),
   "and snapshot itself is still reachable when it IS what was asked for")
ok("estimate-history" in S.CERTIFIED_SLUGS and "ownership-summary" in S.CERTIFIED_SLUGS,
   "seven slugs now certified")


print("\n-- v52: Capital IQ is NOT redundant — valuation.md §5.4")
one, two = S.beta_providers(False), S.beta_providers(True)
ok(one["degraded"] is True, "single-provider beta is a DECLARED DEGRADATION, not a clean win")
ok(two["degraded"] is False, "two providers satisfies §5.4's cross-provider average")
ok("ASSUMED" in one["band"], "with one provider the ±0.15 band is an ASSUMPTION")
ok("measured provider spread" in two["band"], "with two it is a MEASURED spread")
ok(S.SECOND_TERMINAL == "capital_iq", "the second terminal is named")
ok("not\n                     \"redundant" in one["note"] or "not " in one["note"],
   "and the note says plainly that Capital IQ is not redundant")
ok("SINGLE-PROVIDER" in S.ROUTE_A_OVERRIDES["beta_own"][2],     # [2] is the WHY since v61
   "the beta pin itself records that it is single-provider by default — v50 did not")


print("\n-- v53: Kenneth French restored, and C10 reconciles registry against RULEBOOK")
ok("beta_industry_ff" in S.REGISTRY, "the Ken French industry leg is PINNED — v45 dropped it")
ok(S.pin("beta_industry_ff")["provider"] == "ken_french", "to its own provider")
ok(S.pin("beta_industry")["provider"] == "damodaran", "Damodaran remains the other leg")
ok(S.composite_legs("beta_industry") == ["beta_industry", "beta_industry_ff"],
   "the industry leg is a COMPOSITE OF TWO public sources, per valuation.md §5")
ok("AS PUBLISHED" in S.REGISTRY["beta_industry_ff"][1],
   "and French is taken AS PUBLISHED, never relevered — v37/C9, it has no industry D/E")
ok("RELEVERED" in S.REGISTRY["beta_industry"][1], "while Damodaran IS relevered per 202b")
ok(S.PROVIDERS["ken_french"]["cap"] is None, "free, cached, no quota")
ok(S.audit_composites() == [], "C10 clean", str(S.audit_composites()))

# C10 must actually FIRE when a leg goes missing — the check that would have caught v45.
import copy
saved = S.REGISTRY.pop("beta_industry_ff")
probs = S.audit_composites()
S.REGISTRY["beta_industry_ff"] = saved
ok(len(probs) >= 1 and "DOES NOT PIN IT" in probs[0],
   "C10 FIRES on a dropped leg — this is the check that would have caught v45", str(probs))
ok(S.audit_composites() == [], "and is clean again once restored")
ok(S.composite_legs("shares_outstanding") == ["shares_outstanding"],
   "a non-composite field returns itself")
ok(S.COMPOSITES["beta_own"].get("second_provider") == "capital_iq",
   "beta_own's composite records Capital IQ as the second provider (v52)")


print("\n-- v57: the workstation label/value reader, pinned by TWO LIVE renderings")
WM_SI  = "SHORT INTEREST\n3.1 DAYS / 1.5% FLOAT\t\nFLOAT\n99.8%"
GWW_SI = "Float (%)93.77Short Interest   3.0 Days/2.13% of FloatCurrent Valuation"
w = S.read_short_interest_page(WM_SI)
g = S.read_short_interest_page(GWW_SI)
ok(w["days_to_cover"] == 3.1 and w["pct_of_float"] == 1.5,
   "WM: UPPERCASE label, value on the NEXT line, `/ 1.5% FLOAT`", str(w))
# v76 / P11.87: the line below used to be followed by `ok(True, "…the same field, two
# renderings, one hour apart on the same report")` — a rhetorical continuation that restated in
# prose what these two assertions already prove, and that added one to the PASS count on every
# release while examining nothing. C0's own doctrine, one layer down: a check that examined
# nothing must not print PASS. The observation is kept where it belongs, in the message.
ok(g["days_to_cover"] == 3.0 and g["pct_of_float"] == 2.13,
   "GWW: mixed case, SAME line, `/2.13% of Float` — the same field in two renderings, an hour "
   "apart on the same report, and both parse", str(g))
raises(lambda: S.read_short_interest_page("nothing here"), "sources.no_short_interest",
       "an absent label raises")
raises(lambda: S.read_short_interest_page("SHORT INTEREST\nn/a"),
       "sources.short_interest_unparsed",
       "A LABEL WITH NO PARSABLE NUMBER IS A PARSER FAILURE, not a name without short "
       "interest — the two must not look alike")
ok(S.read_labelled("SHARES OS\n399,715,184", "SHARES OS") == "399,715,184",
   "read_labelled takes the NEXT line when the label line is bare")
ok(S.read_labelled("Latest Price 1,306.30", "Latest Price") == "1,306.30",
   "and the same line when it is not")
ok(S.read_labelled("short interest\n3.1 DAYS", "SHORT INTEREST") is not None,
   "matching is case-insensitive BY NECESSITY — a case-sensitive reader silently reports "
   "'unavailable' on every uppercase page")
ok(S.read_labelled("nope", "SHORT INTEREST") is None, "and returns None when truly absent")

print("\n-- v61 · P5.12 / P4.3: the two short-interest readers, checked AGAINST EACH OTHER")
# WHY THESE LIVE IN test_sources.py. The claim is a CROSS-MODULE one: `sources` documents the
# contract ("It never returns a partial silently") and `receptivity` broke it, so the test that
# holds them together belongs where both are in scope — the same argument crossrules.py makes
# for running two halves of the spec against each other rather than each against itself.
import receptivity as R
_si_rows = [{"settlement_date": "2026-07-31", "short_interest": 1_200_000}]   # no days_to_cover
try:
    _got = R.read_short_interest({"data": {"results": _si_rows}}, as_of="2026-08-30")
    ok(False, "P5.12: a Polygon row with no days_to_cover and no adv_shares RAISES instead of "
              "returning days_to_cover=None inside an otherwise complete dict", str(_got))
except R.Raise as _e:
    ok(_e.code == "receptivity.no_days_to_cover",
       "P5.12: a Polygon row with no days_to_cover and no adv_shares RAISES instead of "
       "returning days_to_cover=None inside an otherwise complete dict", _e.code)
ok(R.read_short_interest({"data": {"results": _si_rows}},
                         adv_shares=400_000, as_of="2026-08-30")["days_to_cover"] == 3.0,
   "P5.12: and it still derives days-to-cover when adv_shares IS supplied — the raise is "
   "about absence, not about the arithmetic")
# v66 · P9.45. THIS LINE USED TO ASSERT THAT THE SENTENCE "never returns a partial silently"
# WAS PRESENT IN THE DOCSTRING — a test of the prose standing in for a test of the behaviour,
# and the behaviour was the opposite of the prose: the raise was `if not d and not p`, an AND,
# so a half-rendered page came back with a None in a complete-looking dict. It is the
# BEHAVIOUR that is asserted now, on the same reader receptivity's own P5.12 comment cites as
# its contract; the prose is checked below only as a claim that must match what it describes.
raises(lambda: S.read_short_interest_page("SHORT INTEREST\n3.1 DAYS"),
       "sources.short_interest_partial",
       "P9.45  a page with DAYS and no percent-of-float RAISES; it returned "
       "{'days_to_cover': 3.0, 'pct_of_float': None} and the docstring said it never returns "
       "a partial silently")
raises(lambda: S.read_short_interest_page("SHORT INTEREST\n2.13% of Float"),
       "sources.short_interest_partial",
       "P9.45  and the mirror case RAISES too — days_to_cover=None is HALF OF STRUCK INPUT #2, "
       "the reading rule 200 actually asks for, and the sibling receptivity reader raises "
       "no_days_to_cover on exactly this absence")
_p45 = None
try:
    S.read_short_interest_page("SHORT INTEREST\n3.1 DAYS")
except S.Raise as _e45:
    _p45 = _e45.detail
ok(_p45 is not None and "pct_of_float" in _p45 and "days_to_cover" not in _p45,
   "P9.45  the refusal NAMES WHICH HALF is absent, so the caller need not re-parse to find out",
   str(_p45)[:80])
ok("never returns a partial silently" in " ".join(S.read_short_interest_page.__doc__.split()),
   "P5.12: sources' sibling reader still documents the contract receptivity now keeps — and "
   "P9.45: the two behavioural cases above are what makes that sentence true")

# v64 · P8.24: the two consensus averages were added to this P4.3 fixture. They are not what
# P4.3 tests — its assertions (fy_end and breadth, below) are untouched — but read_revisions
# now RAISES `no_consensus_average` on a row that carries none, where it used to return a
# silent drift=None, so a fixture with revision counts and no averages is no longer a
# well-formed EARNINGS_ESTIMATES row. Both are positive and 30 days apart, so the drift they
# imply is a plain +1%.
_fy = {"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2024-12-31", "eps_estimate_analyst_count": 20,
     "eps_estimate_revision_up_trailing_30_days": 9,
     "eps_estimate_revision_down_trailing_30_days": 1,
     "eps_estimate_average": 10.10, "eps_estimate_average_30_days_ago": 10.00},
    {"horizon": "fiscal year", "date": "2026-12-31", "eps_estimate_analyst_count": 20,
     "eps_estimate_revision_up_trailing_30_days": 1,
     "eps_estimate_revision_down_trailing_30_days": 9,
     "eps_estimate_average": 12.12, "eps_estimate_average_30_days_ago": 12.00}]}}
try:
    _got = R.read_revisions(_fy)
    ok(False, "P4.3: read_revisions with no as_of RAISES — the wall clock used to SELECT THE "
              "FISCAL-YEAR ROW, so a 2024 backtest read 2026-12-31 and breadth -0.80 where its "
              "own year says +0.80", str(_got.get("fy_end")) + " " + str(_got.get("breadth")))
except R.Raise as _e:
    ok(_e.code == "receptivity.as_of_required",
       "P4.3: read_revisions with no as_of RAISES — the wall clock used to SELECT THE "
       "FISCAL-YEAR ROW, so a 2024 backtest read 2026-12-31 and breadth -0.80 where its own "
       "year says +0.80", _e.code)
_b24 = R.read_revisions(_fy, as_of="2024-06-30")
ok(_b24["fy_end"] == "2024-12-31" and _b24["breadth"] == 0.8,
   "P4.3: with the as-of date supplied the 2024 backtest reads ITS OWN fiscal year, +0.80",
   f"{_b24['fy_end']} {_b24['breadth']}")
ok(R.read_revisions(_fy, as_of="2026-06-30")["breadth"] == -0.8,
   "P4.3: and the 2026 run still reads 2026 — the date is an input now, not the clock")

print("\n-- v64 · P8.61: a per-RUN total is not tested against a per-DAY cap")
_25 = S.plan(["consensus_estimates"] * 25)
ok(_25["alpha_vantage_calls"] == 25 and not _25["within_budget"],
   "P8.61  a single run costing 25 Alpha Vantage calls — FIVE TIMES the hard single-run "
   "ceiling of 5 — is OUT of budget; it reported within_budget=True against the 25/DAY cap",
   str(_25["alpha_vantage_calls"]) + " calls, within_budget=" + str(_25["within_budget"]))
_ceil = S.ALPHA_VANTAGE_RUN_CEILING if hasattr(S, "ALPHA_VANTAGE_RUN_CEILING") else None
ok(_ceil == 5,
   "P8.61  the run ceiling is a NAMED constant, in one place, so whoever closes P7.4 (the "
   "open 5-vs-3 contradiction) changes one number", str(_ceil))
_5 = S.plan(["consensus_estimates"] * 5)
ok(_5["within_budget"] and not S.plan(["consensus_estimates"] * 6)["within_budget"],
   "P8.61  5 is AT the ceiling and passes; 6 does not — the boolean can now bind")
_units = {_25[k] for k in ("alpha_vantage_run_ceiling", "alpha_vantage_daily_cap") if k in _25}
ok(_units == {5, 25} and ("alpha_vantage_cap_unit" in _25)
   and _25["alpha_vantage_cap_unit"] == "day",
   "P8.61  the run ceiling and the DAILY cap are reported as two separate, named, differing "
   "numbers — the confusion was that one figure served for both", str(sorted(_units)))
_b89 = S.route_c_budget()
ok(("run_ceiling" in _b89) and ("within_run_ceiling" in _b89)
   and _b89["run_ceiling"] == 5 and _b89["within_run_ceiling"] and _b89["names_per_day"] == 8,
   "P8.61  route (c) costs 3 of a 5-call run ceiling AND still runs 8 names against the 25/day "
   "cap — two questions, two answers, neither doing the other's job", str(_b89))

print("\n-- v64 · P8.49: the RUNTIME half of the price-blind wall, at one decimal place")
# P8.25 closed this hole in C12/C12b (the GATE). Every detector in sources.py — the half a live
# analysis actually calls — still hard-required two decimals, so `$180.5` and `USD 1,306.3`
# went through `assert_clean` and past `strip_quote_banner` untouched.
raises(lambda: S.assert_clean("Latest Price $180.5"), "sources.price_leak",
       "P8.49  a ONE-DECIMAL quote `$180.5` is a price — the detector hard-required cents and "
       "returned False on it, the same one-decimal hole P8.25 closed on the gate side")
raises(lambda: S.assert_clean("Latest Price\nUSD 1,306.3"), "sources.derived_price_leak",
       "P8.49  and so is the workstation's own `USD 1,306.3` rendering")
raises(lambda: S.assert_clean("$ 180.5"), "sources.price_leak",
       "P8.49  with the whitespace forms too — the v60 `\\s*` fix and the decimal fix are on "
       "the SAME pattern and neither may undo the other")
for _keep in ("market cap >= $10bn", "$10.5bn of revenue", "a seat costs $50/month",
              "the yield was 2.5%", "revenue of $26.275 billion in the quarter"):
    ok(S.assert_clean(_keep) is True,
       f"P8.49  and a MAGNITUDE is still not a quote: {_keep!r} — the widening is one-or-two "
       f"decimals, never one-or-more, so a threshold is refused as before")
# THE STRIP AND THE DETECT MOVE TOGETHER. A widened detector over an unwidened stripper is the
# v60 failure inverted: `assert_clean` would raise on a banner `strip_quote_banner` cannot
# remove, and the run has no way through.
_B49 = ("Grainger W W Inc (GWW-US) $ 1,306.3  -4.55 (-0.35%)\n"
        "Net cash provided by operating activities\n2,000\n")
raises(lambda: S.assert_clean(_B49), "sources.price_leak",
       "P8.49  a one-decimal banner is DETECTED")
_c49, _n49 = S.strip_quote_banner(_B49)
ok(_n49 >= 1 and "1,306.3" not in _c49 and "2,000" in _c49,
   "P8.49  …and STRIPPED by the same amount pattern, so detect and strip move together — "
   "the stripper required cents and would have left it standing", f"{_n49} blocks removed")
ok(S.assert_clean(_c49) is True, "P8.49  and the stripped text passes, so a run gets through")
# The P2.3 guard, made properly: the patterns the two probes above point at must be the ones
# `assert_clean` and `strip_quote_banner` actually call. A test aimed at a dead detector is how
# `\s?` survived v59 with 140/140 green.
ok({"QUOTE_STRICT", "DERIVED_PRICE"} <= set(S.assert_clean.__code__.co_names),
   "P8.49  the detectors this block exercises are the ones assert_clean CALLS",
   str(sorted(S.assert_clean.__code__.co_names)))
ok({"BANNER_RE", "SHELL_LEAK_RE"} <= set(S.strip_quote_banner.__code__.co_names),
   "P8.49  and the strippers are the ones strip_quote_banner CALLS")
_pa49 = S._PRICE_AMOUNT if hasattr(S, "_PRICE_AMOUNT") else "(no shared amount pattern)"
ok(S.QUOTE_STRICT.pattern.count(_pa49) == 1
   and S.BANNER_RE.pattern.count(_pa49) == 1
   and S.DERIVED_PRICE[-1][0].pattern.count(_pa49) == 1,
   "P8.49  all three price detectors are built from ONE amount pattern — two copies that "
   "merely agree today is how P8.25 happened", S.QUOTE_STRICT.pattern)
# ONE PREDICATE ACROSS THE WALL'S TWO HALVES. sources.py cannot import the gate (it ships and
# runs inside an analysis; consistency.py does not), so the equality is asserted here instead.
import re, glob, consistency as _C49
ok(_pa49 == _C49._PRICE_AMOUNT,
   "P8.49  the runtime amount pattern is BYTE-IDENTICAL to the gate's `_PRICE_AMOUNT` — the "
   "gate refusing a price the runtime accepts is what P8.49 records",
   f"{_pa49!r} vs {_C49._PRICE_AMOUNT!r}")
# MEASURED, NOT ARGUED (P1.9/P2.3 are why). The widening must add nothing on the real runtime
# corpus — SKILL.md plus references/*.md, exactly what C12b reads.
_root49 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_paths49 = [os.path.join(_root49, "SKILL.md")] + \
           sorted(glob.glob(os.path.join(_root49, "references", "*.md")))
_paths49 = [p for p in _paths49 if os.path.exists(p)]
ok(len(_paths49) >= 10, "P8.49  the runtime corpus is present to measure against — a "
   "measurement that did not run has not passed", f"{len(_paths49)} files")
_text49 = "\n".join(open(p, encoding="utf-8").read() for p in _paths49)
_old49 = re.compile(r"\$\s*\d[\d,]*\.\d{2}\b" + S._MAGNITUDE, re.I)
_oldc49 = re.compile(r"\b(?:USD|CAD|EUR|GBP)\s*\d[\d,]*\.\d{2}\b" + S._MAGNITUDE)
_extra49 = sorted(set(S.QUOTE_STRICT.findall(_text49)) - set(_old49.findall(_text49))) + \
           sorted(set(S.DERIVED_PRICE[-1][0].findall(_text49)) - set(_oldc49.findall(_text49)))
ok(not _extra49,
   f"P8.49  over the {len(_text49)}-character runtime corpus the widened detectors report "
   f"EXACTLY what the two-decimal form reported — zero additional hits, so this closes a hole "
   f"without widening the wall onto legitimate text",
   f"NEW HITS (say so loudly, do not exempt): {_extra49[:10]}")

print("\n-- v66 · P9.49: assert_clean(None) PASSED THE PRICE-BLIND WALL")
# `s = text or ""` searched an empty string, found no quote, and returned True. This is the
# single most load-bearing "return True" in the package: a fetch that returned None was
# certified price-blind. `envelope.assert_no_level` was given this shape check in v61/P5.9 for
# exactly this failure; `assert_clean`'s own docstring says it MIRRORS that function.
def codeof(fn):
    """The `.code` of whatever comes out, or the unclassified class name. `raises()` above only
    catches `S.Raise`, and both P9.49 and P9.50 are partly ABOUT exceptions that carried no
    code — a bare TypeError would abort the file instead of failing one assertion. A bare
    `except` is forbidden in the module; here what escapes IS the measurement."""
    try:
        fn()
        return "(no raise)"
    except Exception as e:                       # noqa: BLE001 — the point is what it IS
        return getattr(e, "code", None) or f"UNCLASSIFIED {type(e).__name__}"

raises(lambda: S.assert_clean(None), "sources.no_page",
       "P9.49  assert_clean(None) RAISES; an absent page never passes the wall")
raises(lambda: S.assert_clean(""), "sources.no_page",
       "P9.49  and the empty string with it — a page with no text is a fetch failure, not a "
       "clean pre-lock read")
raises(lambda: S.assert_clean("  \n\t "), "sources.no_page",
       "P9.49  and whitespace only, which is what a stripped-to-nothing page looks like")
ok(codeof(lambda: S.assert_clean({"innerText": "Latest Price $1,306.30"})) == "sources.no_page",
   "P9.49  a PAYLOAD OBJECT is refused by code — `text or \"\"` handed the dict itself to the "
   "regex and it came out as an UNCLASSIFIED TypeError from inside the wall",
   codeof(lambda: S.assert_clean({"innerText": "Latest Price $1,306.30"})))
raises(lambda: S.strip_quote_banner(None), "sources.no_page",
       "P9.49  strip_quote_banner(None) RAISES; it returned ('', 0), which reads as a page "
       "that was stripped and had nothing to strip")
# THE MIS-ATTRIBUTION, which is the half of P9.49 that reached a human: the pair handed the
# empty string on to the reader, which then blamed the COMPANY for the FETCH's failure —
# 'ownership-summary carries no SHORT INTEREST label' — the exact confusion between a parser
# failure and a name without short interest that this module's docstring forbids.
_code49 = None
try:
    S.read_short_interest_page(S.strip_quote_banner(None)[0])
except S.Raise as _e49:
    _code49 = _e49.code
ok(_code49 == "sources.no_page",
   "P9.49  a page that never loaded is refused as `no_page` AT THE WALL, not reported "
   "downstream as `no_short_interest` — a parser failure and a name without short interest "
   "must not look alike", str(_code49))
ok(S.assert_clean("Net cash provided by operating activities\n2,000") is True,
   "P9.49  and real stripped text still passes — the shape check refuses absence, not content")

print("\n-- v66 · P9.44: rule 221's gate limb returned 'compliant' for a payload it never read")
# `(inputs or {}).get("fields", {})` swallowed None, {}, a missing `fields` key and a
# differently-named container alike, and the docstring says an empty return IS compliance.
raises(lambda: S.audit_citations(None), "sources.inputs_unauditable",
       "P9.44  audit_citations(None) RAISES; a missing inputs.json is not a compliant leg")
raises(lambda: S.audit_citations({}), "sources.inputs_no_fields",
       "P9.44  and an empty payload RAISES — it returned [] and the caller read compliance")
raises(lambda: S.audit_citations({"inputs": {"guidance_history": 1}, "citations": []}),
       "sources.inputs_no_fields",
       "P9.44  a DIFFERENTLY-KEYED field container RAISES, naming the key the audit needs — "
       "no passage in SKILL.md or references/ states it, so a leg building its own inputs.json "
       "under doctrine 217 had nothing to conform to")
raises(lambda: S.audit_citations({"fields": {"guidance_history": 1}}),
       "sources.inputs_no_citations",
       "P9.44  and an absent `citations` container RAISES — a leg that cited nothing writes "
       "an empty list and says so")
_a44 = S.audit_citations(good)
ok(_a44 == [] and isinstance(_a44, list),
   "P9.44  a compliant leg still audits clean and the return is still a list — every caller "
   "reads `== []`, len() and truthiness, and C5 has this function on 217b's mandate list",
   str(_a44))
_n44 = tuple(getattr(_a44, k, "(no denominator published)")
             for k in ("fields_examined", "citations_examined", "examined"))
ok(_n44 == (2, 1, 3),
   "P9.44  THE DENOMINATOR SHIPS WITH THE VERDICT: zero problems out of three things examined "
   "cannot be read as zero problems out of nothing examined", str(_n44))
_e44 = S.audit_citations({"fields": {}, "citations": []})
ok(_e44 == [] and getattr(_e44, "examined", "(no denominator published)") == 0,
   "P9.44  and an explicitly EMPTY inputs.json is declared as zero examined rather than "
   "certified compliant — the two are the same list and different audits",
   str(getattr(_e44, "examined", "(no denominator published)")))
ok(len(S.audit_citations(bad)) == 1
   and getattr(S.audit_citations(bad), "fields_examined", None) == 1,
   "P9.44  the six search-sourced fields still audit as before, guidance_history — the year-1 "
   "anchor's evidence — among them", str(list(S.audit_citations(bad))))

print("\n-- v66 · P9.50: a C5-MANDATED call escaped as a BARE exception with no .code")
# `interventions.Handler` routes on `getattr(exc, "code", "unclassified")`, so a TypeError out
# of `truncate_series` — the instrument that holds the pre-lock TIP OF THE PRICE SERIES aside —
# arrived at the log unclassified and (per P9.46) defaulted to the promotable class.
_d50 = ["2026-06-28", "2026-06-29", "2026-07-31", "2026-08-03", "2026-08-28"]
_v50 = [10, 11, 12, 13, 14]
ok(codeof(lambda: S.truncate_series(_d50, None)) == "sources.series_absent",
   "P9.50  a None values list is a CODED refusal; it died on len(values) INSIDE the guard that "
   "exists to name a misaligned pair, as an UNCLASSIFIED TypeError",
   codeof(lambda: S.truncate_series(_d50, None)))
ok(codeof(lambda: S.truncate_series(None, _v50)) == "sources.series_absent",
   "P9.50  and so is a None dates list — a series that was never fetched is not an empty one",
   codeof(lambda: S.truncate_series(None, _v50)))
ok(codeof(lambda: S.truncate_series(_d50, _v50, at="2026")) == "sources.bad_anchor_date",
   "P9.50  a malformed anchor `at='2026'` is coded; it raised ValueError 'invalid literal for "
   "int()' from the YYYY-MM slice, with no .code for the handler to route",
   codeof(lambda: S.truncate_series(_d50, _v50, at="2026")))
ok(codeof(lambda: S.truncate_series(_d50, _v50, at=2026)) == "sources.bad_anchor_date",
   "P9.50  and the INT 2026 the same way — `str(at)` made it look like a date and the slice "
   "found nothing to parse", codeof(lambda: S.truncate_series(_d50, _v50, at=2026)))
ok(codeof(lambda: S.truncate_series(_d50, _v50, at="2026-13-01")) == "sources.bad_anchor_date",
   "P9.50  a month outside 1-12 is refused rather than rolled back a year by the m == 1 branch",
   codeof(lambda: S.truncate_series(_d50, _v50, at="2026-13-01")))
ok(codeof(lambda: S.truncate_series(["2026-06-28", "not-a-date"], [1, 2]))
   == "sources.series_undated",
   "P9.50  and with at=None the CUT COMES FROM THE SERIES' OWN LAST BAR, so an unparsed date "
   "there is its own coded refusal rather than the same ValueError wearing the anchor's name",
   codeof(lambda: S.truncate_series(["2026-06-28", "not-a-date"], [1, 2])))
ok(codeof(lambda: S.truncate_series(["2026-08-01"], [1, 2])) == "sources.series_misaligned",
   "P9.50  the misaligned pair still reaches ITS OWN message — the shape check runs before the "
   "length so the guard can name what it caught",
   codeof(lambda: S.truncate_series(["2026-08-01"], [1, 2])))
_t50 = S.truncate_series(_d50, _v50, at="2026-08-15")
# EXPECTATION MOVED, v67 · P10.5, and the move IS the defect. This asserted `len(_t50[2]) == 2`,
# counting the 2026-08-28 bar into a tail held aside AT 2026-08-15 — a bar thirteen days after
# the anchor, inside the value `REGISTRY['envelope_close']` is pinned to. P9.50's own claim is
# unchanged and still asserted: a well-formed anchor cuts at the prior month-end and the
# validation did not change the arithmetic. What changed is the arithmetic P10.5 fixed.
ok(_t50[0][-1] == "2026-07-31" and len(_t50[2]) == 1 and _t50[2][-1][0] == "2026-08-03",
   "P9.50  and a WELL-FORMED anchor still cuts at the prior month-end and holds the tail aside "
   "— the validation refuses malformed input, it does not change the arithmetic (P10.5: the "
   "tail is the ONE bar at or before 2026-08-15, not the two that run past it)",
   f"{_t50[0][-1]} / {len(_t50[2])} held / {_t50[2]}")

print("\n-- v67 · P10.5: the held tail was bounded BELOW by the cut and ABOVE by nothing")
# THE SHAPE NO FIXTURE IN THIS SUITE HAD: a series that RUNS PAST `at`, which is the only shape
# a backtest ever has. Every earlier fixture stopped within one month of its anchor, so "the
# trailing partial month" and "everything after the cut" were the same object and the missing
# upper bound could not show. A 10-year DAILY series, 100.00 rising 0.05 a day to 282.55.
import datetime as _dt105
_D105, _V105 = [], []
_d0 = _dt105.date(2016, 9, 1)
while _d0 <= _dt105.date(2026, 8, 31):
    _D105.append(_d0.isoformat())
    _V105.append(round(100.0 + 0.05 * len(_V105), 2))
    _d0 += _dt105.timedelta(days=1)
ok(len(_D105) == 3652 and _V105[-1] == 282.55,
   "P10.5  the fixture is a 10-year daily series ending 2026-08-31 at 282.55",
   f"{len(_D105)} bars / {_V105[-1]}")
_h105, _hv105, _held105 = S.truncate_series(_D105, _V105, at="2024-06-15")
ok(_h105[-1] == "2024-05-31",
   "P10.5  the KEPT head still ends at the prior month-end — that half was always right and "
   "must not move", _h105[-1])
ok(len(_held105) == 15 and _held105[0][0] == "2024-06-01" and _held105[-1][0] == "2024-06-15",
   "P10.5  and the held tail is the 15 bars from the cut TO THE AS-OF DATE. It was 822 bars "
   "running 2024-06-01 to 2026-08-31 — everything after the cut, to the end of the FETCHED "
   "series, with no upper bound at `at` at all",
   f"{len(_held105)} held / {_held105[0][0]}..{_held105[-1][0]}")
_asofbar = (_D105[_D105.index("2024-06-15")], _V105[_D105.index("2024-06-15")])
ok(_held105[-1] == _asofbar and _held105[-1][1] == 242.2,
   "P10.5  so `REGISTRY['envelope_close']` — THE HELD-ASIDE TRAILING BAR, released only into "
   "envelope.envelope_test — is the AS-OF CLOSE. It read ('2026-08-31', 282.55): today's "
   "close, handed to a verdict envelope_test then stamped with the as-of date the caller "
   "supplied", str(_held105[-1]))
ok(all(d <= "2024-06-15" for d, _ in _held105) and all(d < "2024-06-01" for d in _h105),
   "P10.5  and NOTHING on either side of the split is dated after the as-of date — the pre-lock "
   "half and the held tail are one window between them")
# THE SECOND LIMB: `k = keep[-1] + 1` was a POSITIONAL slice off a DATE predicate — the class
# P9.24 recorded for `edgar.latest_results_8k`. One out-of-order bar dragged post-as-of data
# into the PRE-LOCK half, which is the half the wall exists to protect.
_Doo = ["2024-05-29", "2024-05-30", "2026-08-31", "2024-05-31", "2024-06-14"]
_Voo = [10.0, 11.0, 999.0, 12.0, 13.0]
_hoo, _hvoo, _heldoo = S.truncate_series(_Doo, _Voo, at="2024-06-15")
ok(999.0 not in _hvoo and _hoo == ["2024-05-29", "2024-05-30", "2024-05-31"],
   "P10.5  ONE OUT-OF-ORDER BAR no longer drags 2026 data into the PRE-LOCK half: the split is "
   "taken off the DATE predicate, not off the position of its last match",
   f"{_hoo} / {_hvoo}")
ok(_heldoo == [("2024-06-14", 13.0)],
   "P10.5  and the held tail is ordered by DATE, so its last element is the trailing bar it is "
   "pinned to be and not the last row the vendor happened to send", str(_heldoo))
_liv = S.truncate_series(_D105, _V105)
ok(_liv[0][-1] == "2026-07-31" and _liv[2][0][0] == "2026-08-01"
   and _liv[2][-1] == ("2026-08-31", 282.55),
   "P10.5  and a LIVE run (at=None) is UNCHANGED — the anchor is the series' own last bar, "
   "every observation sorts at or before it, and there is no upper bound to impose",
   f"{_liv[0][-1]} / {len(_liv[2])} held / {_liv[2][-1]}")
raises(lambda: S.truncate_series(["2026-06-28", "2026-06-29", "2026-07-31"], [1, 2, 3],
                                 at="2026-09-15"),
       "sources.series_tail_absent",
       "P10.5  a fetch that stopped before the as-of month RAISES rather than returning an "
       "empty tail — the tail IS `envelope_close`, so `held[-1]` would be an IndexError with no "
       "code on it and `close=None` would be the alternative")

print("\n-- v69 · P11.26: a MANDATORY printed row of the Ke build-up with no pin on any route")
# `valuation.md`'s cost-of-equity table prints "+ Country risk premium" in every memo carrying a
# forecast; `data-sources.md` row 11 names the page; `backtesting.md` requires the figure at the
# provider's vintage nearest before T0. The registry had `erp` and `beta_industry` on that
# provider AND NO COUNTRY PREMIUM, so both `failed('crp')` and `failed('country_risk_premium')`
# came back `unpinned_field`: a discount-rate addend with no provider, no phase, no failure
# disposition and nothing for C9 to look at.


def value_or_code(fn):
    """The value, or the raise code that stood in for it. `raises()` above measures a refusal
    that is WANTED; this measures one that is not, without aborting the file — the original
    raised where these rows now answer, and a traceback measures one defect and hides the rest."""
    try:
        return fn()
    except Exception as e:                       # noqa: BLE001 — what escapes IS the measurement
        return f"RAISED {getattr(e, 'code', type(e).__name__)}"


_crp = value_or_code(lambda: S.pin("country_risk_premium"))
ok(isinstance(_crp, dict) and _crp["provider"] == "damodaran",
   "P11.26  the country risk premium is PINNED, to the provider the corpus already names — it "
   "had no registry row at all and `pin()` refused the field outright", str(_crp)[:90])
ok(isinstance(_crp, dict) and "ctryprem.html" in _crp["endpoint"],
   "P11.26  and to the exact page data-sources.md row 11 names, cited with its vintage line",
   str(_crp)[:90])
ok(isinstance(_crp, dict) and _crp["phase"] == "pre_lock"
   and _crp["phase"] == S.REGISTRY["erp"][2] == S.REGISTRY["beta_industry"][2],
   "P11.26  with the phase its two siblings on that provider carry — the discount rate is built "
   "at Phase 1 and a country premium is no more price-derived than an ERP is",
   str(_crp)[:90])
ok(isinstance(_crp, dict) and "segment_history" in _crp["endpoint"]
   and "segment_history" in S.REGISTRY,
   "P11.26  and the REVENUE WEIGHT is named, and named as a pinned field rather than as prose — "
   "a revenue-weighted premium whose weights come from nowhere is the same hole one level down",
   str(_crp)[:120])
ok(value_or_code(lambda: S.failed("country_risk_premium")) == "RAISED sources.provider_failed",
   "P11.26  so a failed fetch now tells the operator THE PROVIDER FAILED. It said "
   "`unpinned_field` — the field does not exist — which is a different instruction to a "
   "different person", value_or_code(lambda: S.failed("country_risk_premium")))
_kepre = value_or_code(lambda: S.plan(["erp", "beta_industry", "country_risk_premium"],
                                      phase="pre_lock"))
ok(isinstance(_kepre, dict) and _kepre["alpha_vantage_calls"] == 0,
   "P11.26  and the three provider-sourced addends of one build-up plan together PRE-LOCK, at "
   "no Alpha Vantage cost", str(_kepre)[:90])

# C9 COVERAGE, and it is the point of the row rather than a side effect of it: the audit's
# denominator now comes from the rulebook's table, so a Ke row whose field is unpinned FAILS.
_kerows = value_or_code(lambda: S.ke_inputs())
ok(isinstance(_kerows, list) and len(_kerows) >= 5,
   "P11.26  the Ke build-up's own rows are declared, so the check has a denominator drawn from "
   "the RULEBOOK and not from the pins that happen to exist (C0's argument, at C9's seam)",
   str(_kerows)[:90])
ok(isinstance(_kerows, list)
   and any(r["row"].endswith("Country risk premium") and r["pinned"] for r in _kerows),
   "P11.26  the country row is one of them and reports itself pinned", str(_kerows)[:120])
_saved_crp = S.REGISTRY.pop("country_risk_premium", None)
_audit_without = S.audit()
if _saved_crp is not None:
    S.REGISTRY["country_risk_premium"] = _saved_crp
ok(any("country_risk_premium" in p and "Ke row" in p for p in _audit_without),
   "P11.26  and DELETING the pin makes C9 FAIL — the audit iterated the registry only, so a "
   "field the registry never had could not be missing from it and audit() returned PASS while a "
   "discount-rate addend had no provider", str(_audit_without))
ok(S.audit() == [], "P11.26  …and the registry is restored clean after the mutation",
   str(S.audit()))
_unp = [r for r in (_kerows if isinstance(_kerows, list) else []) if not r["pinned"]]
ok(all(r.get("reason") and len(r["reason"]) > 40 for r in _unp) and len(_unp) == 1,
   "P11.26  the ONE Ke row this corpus cannot pin today — the illiquidity trigger's volume and "
   "float inputs — is DECLARED with its reason rather than left out of the table, because "
   "omitting it is the exact concealment this row exists to end", str(_unp)[:120])
_whymap = value_or_code(lambda: S.KE_UNPINNED_WHY)
_savedwhy = _whymap.pop("+ Illiquidity premium") if isinstance(_whymap, dict) else None
ok(value_or_code(lambda: S.ke_inputs()) == "RAISED sources.ke_row_unexplained",
   "P11.26  and an unpinned marker with NO reason beside it RAISES with a code — a marker "
   "nobody has to justify is how a gap stops being a finding",
   value_or_code(lambda: S.ke_inputs()))
if isinstance(_whymap, dict):
    _whymap["+ Illiquidity premium"] = _savedwhy

print("\n-- v69 · P11.25: the D/E field had no pin, and the catalogue rerouted it at runtime")
# `data-sources.md` still instructs a mid-run switch to a second terminal where the first
# returns nothing — the act P9.55 corrected in `memo.md` in v67, standing at its source. The
# instrument's half of that: `failed('capital_structure')` said `unpinned_field`, so the
# operator was told the field does not exist rather than that its provider had failed.
_cs = value_or_code(lambda: S.pin("capital_structure"))
ok(isinstance(_cs, dict) and _cs["provider"] == "edgar" and _cs["phase"] == "pre_lock",
   "P11.25  capital_structure is PINNED on route (c) to the as-filed source the prose names, "
   "pre-lock, because rule 202b relevers the industry beta at its D/E while the rate is built",
   str(_cs)[:90])
ok(isinstance(_cs, dict) and _cs["alpha_vantage_cost"] == 0,
   "P11.25  at no cost against the one binding quota", str(_cs)[:90])
_csfail = value_or_code(lambda: S.failed("capital_structure"))
ok(_csfail == "RAISED sources.provider_failed",
   "P11.25  and `sources.failed('capital_structure')` — the call the catalogue's disposition "
   "cell now makes — resolves to a REAL PIN WITH A REAL RAISE CODE, routable by "
   "interventions.Handler. It raised `unpinned_field`", _csfail)
_csa = value_or_code(lambda: S.pin_for_route("capital_structure", "a"))
_csc = value_or_code(lambda: S.pin_for_route("capital_structure", "c"))
ok(isinstance(_csa, dict) and _csa["provider"] == "factset_pw" and _csa["overrides"] == "edgar",
   "P11.25  the terminal route is DECLARED BEFORE THE RUN as a route override, which is the "
   "only shape rule 220 admits — the catalogue expressed it as a switch made after a failure",
   str(_csa)[:110])
ok(isinstance(_csc, dict) and _csc["provider"] == "edgar",
   "P11.25  and route (c), which cannot reach a terminal at all, keeps the as-filed pin",
   str(_csc)[:90])
ok(isinstance(_csa, dict) and _csa["provider"] == S.pin_for_route("capital_structure", "a")["provider"],
   "P11.25  two runs of the same name on the same route agree on the provider — the test that "
   "separates a route override from a failover")
ok(S.audit() == [], "P11.25  and the new route row passes C9's override limb (endpoint stored "
   "as its own element, rationale present)", str(S.audit()))

print("\n-- v69 · P11.24: the Alpha Vantage budget table could not be derived, only restated")
# The prose table charged a call to the subject's own company beta (pinned to a zero-cost
# provider since v45) and named an endpoint absent from REGISTRY, while two of the three real
# spenders appeared in no prose budget anywhere. `route_c_budget()` published a TOTAL and
# nothing a table could be built from, so the table was maintained by hand and drifted.
_b24 = S.route_c_budget()
_items = value_or_code(lambda: _b24["alpha_vantage_line_items"])
ok(isinstance(_items, (list, tuple)) and len(_items) == 3,
   "P11.24  the budget publishes PER-FIELD LINE ITEMS, not only a total", str(_items)[:120])
ok(isinstance(_items, (list, tuple))
   and {i["field"] for i in _items} == {"consensus_estimates", "earnings_surprise", "splits"},
   "P11.24  and they are the three fields that ACTUALLY charge — the prose named one of them "
   "and charged a fourth that spends nothing", str(_items)[:160])
ok(isinstance(_items, (list, tuple))
   and all(i["endpoint"] == S.REGISTRY[i["field"]][1]
           and i["alpha_vantage_cost"] == S.REGISTRY[i["field"]][3] for i in _items),
   "P11.24  each line item carries the field, the endpoint and the cost STRAIGHT FROM THE PIN, "
   "so a generated table cannot disagree with the registry it is generated from",
   str(_items)[:160])
ok(isinstance(_items, (list, tuple))
   and sum(i["alpha_vantage_cost"] for i in _items) == _b24["alpha_vantage_calls"] == 3,
   "P11.24  the line items total the published total — one number twice, tied together here "
   "rather than by whoever reads them", str(_b24)[:120])
ok("beta_own" not in {i["field"] for i in (_items if isinstance(_items, (list, tuple)) else [])}
   and S.REGISTRY["beta_own"][3] == 0 and S.REGISTRY["beta_own"][0] != "alpha_vantage",
   "P11.24  the subject's own beta is NOT a line item: it moved off this provider in v45 and "
   "the prose table has charged a call for it ever since")
ok(not any("COMPANY_OVERVIEW" in str(v[1]) for v in S.REGISTRY.values()),
   "P11.24  and the endpoint the prose budget names is in REGISTRY not at all, which is why a "
   "table restating digits could name it for four releases")
_free = value_or_code(lambda: _b24["alpha_vantage_free_riders"])
ok(isinstance(_free, (list, tuple))
   and {f["field"] for f in _free} == {"estimate_revisions", "report_calendar"}
   and all(f["alpha_vantage_cost"] == 0 for f in _free),
   "P11.24  the ZERO-MARGINAL-COST rows are published beside them, so the generated table can "
   "show why two more fields on this provider spend nothing", str(_free)[:140])
ok(_b24["run_ceiling"] == S.ALPHA_VANTAGE_RUN_CEILING == 5
   and _b24["alpha_vantage_calls"] == 3 and _b24["names_per_day"] == 8,
   "P11.24  and NO cost value and NO ceiling moves — P7.4 is the open row on 5 against the "
   "measured 3 and is untouched here", str(_b24)[:120])
# DERIVED, NOT LISTED: add a charging field and the line items must follow it. A hand-kept list
# would pass every assertion above and still be the defect.
S.REGISTRY["_p1124_probe"] = ("alpha_vantage", "PROBE_ENDPOINT", "pre_lock", 1,
                              "a temporary fixture row, removed on the next line")
_b24b = value_or_code(S.route_c_budget)
del S.REGISTRY["_p1124_probe"]
ok(isinstance(_b24b, dict) and _b24b["alpha_vantage_calls"] == 4
   and "alpha_vantage_line_items" in _b24b
   and any(i["field"] == "_p1124_probe" and i["endpoint"] == "PROBE_ENDPOINT"
           for i in _b24b["alpha_vantage_line_items"]),
   "P11.24  the items are DERIVED from the pins: a new charging field appears in them without "
   "anyone editing a table", str(_b24b)[:160])
ok(S.route_c_budget()["alpha_vantage_calls"] == 3,
   "P11.24  …and the fixture row is gone again", str(S.route_c_budget())[:80])
_realplan = S.plan
S.plan = lambda fields, phase="post_lock": dict(_realplan(fields, phase),
                                                alpha_vantage_calls=99)
_disagree = value_or_code(S.route_c_budget)
S.plan = _realplan
ok(_disagree == "RAISED sources.budget_line_items_disagree",
   "P11.24  and a total that does not reconcile with its own line items REFUSES with a code — "
   "a receipt nobody can reconcile is the defect, published twice over", _disagree)

# ================================================================ v78 · audit pass 12
# The four rows below are PROSE defects, and a prose defect is testable exactly one way: read
# the shipped `references/` file and compare the published figure against what the named call
# returns on the construction the row itself describes. No suite has ever executed a worked
# example in this corpus, which is how a bounded reading nobody could reproduce stood in the
# backtest rules for eleven releases (P11.133). The corpus text is read the same way C12b
# reads it — from the tree's own files — and every number asserted below is produced HERE by
# calling the code, never transcribed.
import re as _re78

_ROOT78 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT78, "scripts"))


def _doc78(rel):
    """A shipped corpus document, or a coded refusal naming it.

    An absent file must never read as a document with the defect absent from it: that is the
    fail-open shape P9.49 records one wall over, and here it would certify a prose fix by
    finding nothing to contradict."""
    p = os.path.join(_ROOT78, rel)
    if not os.path.exists(p):
        raise S.Raise("no_corpus_doc",
                      f"{rel} is not in the tree at {p} — this suite's prose limbs assert "
                      f"against the SHIPPED file and cannot be satisfied by its absence.")
    return open(p, encoding="utf-8").read()


print("\n-- v78 · P11.133: backtesting.md published a bounded reading the bounded call cannot return")
# The row stated 260 weekly closes flat to T0 at bar 150 and then re-rating, and published
# "bounded at T0 57.7th, neutral" against "unbounded 99.6th, hostile". Built exactly so, 151
# closes stand at or before the wall — under the 200-close floor the same cell states — so the
# bounded call RAISES, and 57.7 comes back only from the UNBOUNDED window with `current`
# overridden to the wall bar, which is the wall-clock route the row exists to refuse.
import receptivity as _R78
import datetime as _dt78


def _weekly78(prices, start="2021-01-04"):
    """The COMPOSIO_SEARCH_FINANCE 5Y weekly shape: dated bars, oldest first."""
    d0 = _dt78.date.fromisoformat(start)
    return {"data": {"results": {"graph": [
        {"date": (d0 + _dt78.timedelta(weeks=i)).isoformat(), "price": p}
        for i, p in enumerate(prices)]}}}


# (a) the construction the row USED to publish, rebuilt from the row's own words
_old78 = _weekly78([100.0] * 150 + [100.0 + 2.0 * (i + 1) for i in range(110)])
_odates78 = [r["date"] for r in _old78["data"]["results"]["graph"]]
_owall78, _otoday78 = _odates78[150], _odates78[-1]
ok(sum(1 for d in _odates78 if d <= _owall78) == 151,
   "P11.133  the row's own construction leaves 151 closes at or before the wall — under the "
   "200-close floor the same cell states three sentences later",
   str(sum(1 for d in _odates78 if d <= _owall78)))
# `raises()` above matches a `sources.Raise`; this refusal is `receptivity.Raise`, a different
# class carrying the same `.code` contract, so the code is read off whatever escapes.
ok(value_or_code(lambda: _R78.read_multiple_percentile(_old78, as_of=_owall78))
   == "RAISED receptivity.thin_series",
   "P11.133  so the BOUNDED call raises on it: `bounded at T₀ 57.7th` named a reading that "
   "call cannot return, and the row published it as the backtest's own reading",
   str(value_or_code(lambda: _R78.read_multiple_percentile(_old78, as_of=_owall78)))[:120])
_ovr78 = _R78.read_multiple_percentile(_old78, current=100.0 + 2.0, as_of=_otoday78)
ok(_ovr78["percentile"] == 57.7 and _ovr78["n"] == 260,
   "P11.133  57.7 reproduces on ONE construction — the unbounded window with `current` "
   "overridden to the wall bar, P10.25's own measurement and the wall-clock route this row "
   "refuses", str(_ovr78)[:120])

# (b) the construction the row publishes NOW, re-measured with the wall where >=200 closes stand
_new78 = _weekly78([100.0] * 105 + [200.0] * 106 + [300.0] * 49)
_ndates78 = [r["date"] for r in _new78["data"]["results"]["graph"]]
_nwall78, _ntoday78 = _ndates78[210], _ndates78[-1]
_b78 = _R78.read_multiple_percentile(_new78, as_of=_nwall78)
_u78 = _R78.read_multiple_percentile(_new78, as_of=_ntoday78)
_bt78 = _doc78("references/backtesting.md")
_row78 = [l for l in _bt78.split("\n") if l.startswith("| Forward-multiple percentile (F6)")]
ok(len(_row78) == 1, "P11.133  §1's F6 row is present to assert against", str(len(_row78)))
_row78 = _row78[0] if _row78 else ""
_MARK78 = "**What this row published until v78 was a pair the bounded call cannot return**"
ok(_MARK78 in _row78,
   "P11.133  the retired pair is quoted inside a PAST-TENSE record of the defect, so the live "
   "half of the row and the defect record can be told apart by machine — a checker that greps "
   "the row whole would match the very string the stamp exists to retire")
_live78 = _row78.split(_MARK78)[0]
_rec78 = _row78.split(_MARK78)[-1]
ok(f"{_b78['percentile']}th percentile on n = {_b78['n']}" in _live78,
   f"P11.133  the LIVE half publishes the bounded reading the bounded call actually returns — "
   f"{_b78['percentile']}th on n = {_b78['n']}, computed here and not transcribed",
   f"call says {_b78['percentile']}/{_b78['n']}; row half: {_live78[-200:]}")
ok(str(_u78["percentile"]) in _live78 and f"n = {_u78['n']}" in _live78,
   f"P11.133  …beside the unbounded reading on the same payload, {_u78['percentile']} on "
   f"n = {_u78['n']} — the flip is what the row is for and both ends of it now reproduce",
   f"call says {_u78['percentile']}/{_u78['n']}")
ok("57.7" not in _live78,
   "P11.133  and the unreachable figure appears NOWHERE in the live half — it stands only in "
   "the defect record, attributed to the construction that returns it",
   _live78[-200:])
ok("overridden" in _rec78 and "receptivity.thin_series" in _row78,
   "P11.133  the record names both the override that produces 57.7 and the raise the bounded "
   "call answers with, so a leg meeting `thin_series` is not handed the inadmissible route as "
   "its one working alternative", _rec78[:200])

print("\n-- v78 · P11.134: the wall fails OPEN on the one header rendering the corpus records")
# `references/data-sources.md` records the column list returned on the certified GWW run, and it
# ends in a price-impact column written with a BARE percent sign. Both the stripper and the
# detector required the parenthesised form, so on the corpus's own recorded evidence the strip
# passed, `assert_clean` PASSED, and the price-derived column was still standing pre-lock — on a
# page pinned pre_lock and held by masking rather than deferral, where the masking is the whole
# wall. The frame below is BUILT FROM THE CORPUS LINE, not from the pattern.
_ds78 = _doc78("references/data-sources.md")
_cols78 = [l for l in _ds78.split("\n")
           if "Date Issued" in l and "Price Impact" in l and "Mean Surp" in l]
ok(len(_cols78) == 1,
   "P11.134  the recorded certified-run column list is present and unique — the evidence this "
   "limb is measured against, rather than the pattern it was written from", str(len(_cols78)))
_colline78 = _cols78[0] if _cols78 else ""
_seg78 = _colline78.split("Date Issued", 1)[-1].split(" — ")[0]
_cells78 = ["Date Issued"] + [_re78.sub(r"[`*]", "", c).strip() for c in _seg78.split("·")
                              if _re78.sub(r"[`*]", "", c).strip()]
ok(any(_re78.fullmatch(r"Price Impact\s*%", c) for c in _cells78),
   "P11.134  and the column it records is the BARE-percent rendering — which is the whole "
   "finding: the pattern demanded parentheses the recorded evidence does not carry",
   str(_cells78[-3:]))
_frame78 = ("GRAINGER W W INC (GWW-US) $ 1,306.30   Next Rpt Date 10/30/2026\n"
            "Guidance History\n" + "\t".join(_cells78) + "\n")
_paren78 = _frame78.replace("Price Impact %", "Price Impact (%)")


def _masked78(text):
    """The mandated pre-lock recipe on this page, end to end: strip, then assert."""
    clean, n = S.strip_quote_banner(text)
    S.assert_clean(clean, where="guidance-history")
    return n


raises(lambda: _masked78(_frame78), "sources.derived_price_leak",
       "P11.134  the recipe REFUSES the recorded bare-percent header — it stripped one line, "
       "passed the cleanliness assertion and left the price-impact column standing pre-lock")
raises(lambda: _masked78(_paren78), "sources.derived_price_leak",
       "P11.134  …and still refuses the parenthesised rendering, which it always caught: the "
       "parentheses are optional now, so the wall holds whichever transcription is the true one")
ok(S.page_masked("guidance-history"),
   "P11.134  on a page the registry masks rather than defers, which is why the masking is the "
   "whole wall here and a fail-open in it is not backed up by anything")
_pi78 = [rx for rx, what in S.DERIVED_PRICE if what == "a price-impact/performance column"]
ok(len(_pi78) == 1 and _pi78[0].search("Price Impact %") and _pi78[0].search("Price Impact (%)")
   and _pi78[0].search("Price Imp %") and not _pi78[0].search("price impact of the guidance"),
   "P11.134  the detector takes both renderings and still requires the percent sign — prose "
   "about a price impact is not a rendered column, and widening past that would trade a "
   "fail-open for a false positive", _pi78[0].pattern if _pi78 else "ABSENT")
ok(S.SHELL_LEAK_RE.search("Price Impact %\n+2.4\n")
   and S.SHELL_LEAK_RE.search("Price Impact (%)\n+2.4\n"),
   "P11.134  and the STRIP half moves with the DETECT half, as P8.49 established for the "
   "amount pattern — a column the detector catches and the stripper cannot take is a run with "
   "no way through")

print("\n-- v78 · P11.135: a raise code quoted in prose that the registry has stopped producing")
# §3's reservation said `capital_structure` and `key_developments` raise `unpinned_field` and,
# on that footing, told a backtest to pick no provider — withholding a field rule 220 requires
# a leg to take from its pin. The field was pinned in the same release.
_FIELDS78 = ("capital_structure", "public_ownership", "short_interest", "key_developments")
_res78 = [l for l in _bt78.split("\n") if "OPEN, REGISTERED, AND NOT DECIDED HERE" in l]
ok(len(_res78) == 1, "P11.135  §3's reservation paragraph is present and unique", str(len(_res78)))
_para78 = _res78[0] if _res78 else ""
_livep78 = _para78.split("*(v78 / P11.135:")[0]
_codes78 = {f: value_or_code(lambda f=f: S.failed(f)) for f in _FIELDS78}
_sent78 = [s for s in _livep78.split(". ") if "`sources.unpinned_field`" in s]
ok(len(_sent78) == 1,
   "P11.135  the live half of the paragraph quotes the unpinned-field code once", str(_sent78)[:120])
# THE CLAUSE, NOT THE SENTENCE. The sentence opens by naming all four fields as the ones the
# registry handles; what the defect was about is the clause that PREDICATES the raise, so the
# comparison is made against the text between the last `, and ` and the code itself.
_clause78 = (_sent78[0].split("`sources.unpinned_field`")[0].split(", and ")[-1]
             if _sent78 else "")
_named78 = {f for f in _FIELDS78 if f"`{f}`" in _clause78}
_reallyunpinned78 = {f for f in _FIELDS78 if _codes78[f] == "RAISED sources.unpinned_field"}
ok(_named78 == _reallyunpinned78 == {"key_developments"},
   "P11.135  and every field it names as raising that code ACTUALLY raises it — the sentence "
   "named capital_structure, which raises `provider_failed` and whose route pins resolve",
   f"prose names {sorted(_named78)}; the registry raises it for {sorted(_reallyunpinned78)}")
ok(_codes78["capital_structure"] == "RAISED sources.provider_failed",
   "P11.135  `sources.failed('capital_structure')` raises the PINNED-provider code, measured "
   "here rather than quoted", str(_codes78["capital_structure"]))
_cs78 = {r: value_or_code(lambda r=r: S.pin_for_route("capital_structure", r)) for r in "abc"}
ok(all(isinstance(v, dict) for v in _cs78.values())
   and _cs78["c"]["provider"] == "edgar" and _cs78["a"]["provider"] == "factset_pw",
   "P11.135  its per-route pins resolve on all three routes — and the route-(c) pin IS the "
   "reroute this section prescribes, the last balance sheet filed at or before T₀",
   str({k: (v["provider"] if isinstance(v, dict) else v) for k, v in _cs78.items()}))
ok(_cs78["c"]["provider"].upper() in _livep78
   and _cs78["a"]["endpoint"].split()[0] in _livep78
   and all(f"`{f}`" in _livep78 for f in _FIELDS78),
   "P11.135  and the paragraph states those per-route pins instead of withholding the field, "
   "while still naming all four fields the reservation covers", _livep78[:200])
for _need78 in ("OPEN, REGISTERED, AND NOT DECIDED HERE", "RESERVED TO THE OWNER",
                "reports the position and picks no provider"):
    ok(_need78 in _para78,
       f"P11.135  P11.30's reservation is UNTOUCHED — C3b's required passage `{_need78[:34]}…` "
       f"still stands, and the no-backtest-route finding covers all four fields", "ABSENT")

print("\n-- v78 · P11.136: the route-(c) coverage receipt enumerated one of three failure buckets")
# The mandated line said "any missing concept" and the function it names returns four disjoint
# buckets, so a concept that went stale or undated left the count with nothing naming it. On the
# corpus's own worked case that concept is `cash` — one of the nine primitives behind the hard
# scoring gate — and it appeared nowhere in the receipt.
import xbrl as _X78
_fx78 = {"facts": {"us-gaap": {
    _X78.CONCEPTS["cash"][0]: {"units": {"USD": [{"end": "2019-09-30", "val": 1.0, "fy": 2019}]}},
    _X78.CONCEPTS["ebit"][0]: {"units": {"USD": [{"end": "2026-03-31", "val": 2.0, "fy": 2026}]}}}}}
_cov78 = _X78.coverage(_fx78)
_buckets78 = ("missing", "stale", "undated")
_mand78 = [l for l in _ds78.split("\n") if "resolution table in the topology block" in l]
ok(len(_mand78) == 1, "P11.136  §13's mandated receipt line is present and unique",
   str(len(_mand78)))
_mline78 = _mand78[0] if _mand78 else ""
_spec78 = _mline78.split("*(v78 / P11.136:")[0]
ok(_cov78["resolved"] == 1 and _cov78["stale"] == ["cash"] and len(_cov78["missing"]) == 8,
   "P11.136  the worked case reproduces: resolved 1 of 10, eight concepts missing, `cash` "
   "stale because the issuer abandoned the tag", str(_cov78)[:140])
_unres78 = {c: b for b in _buckets78 for c in _cov78[b]}
ok(all(f"`{b}`" in _spec78 for b in _buckets78),
   "P11.136  the live specification enumerates EVERY bucket the function it names returns, so "
   "a stale or undated concept cannot fall out of the count unnamed",
   f"named: {[b for b in _buckets78 if b in _spec78]}")
ok(all(f"`{_unres78[c]}`" in _spec78 for c in _unres78) and "cash" in _unres78,
   "P11.136  …including the bucket the worked case's tenth concept actually lands in — `cash` "
   "is stale, it is one of the nine primitives behind the 7-of-9 gate, and the receipt the "
   "run prints was silent about it", f"cash is in `{_unres78.get('cash')}`")
ok("staleness_tested" in _spec78,
   "P11.136  and the receipt says whether the staleness test RAN — an empty bucket because "
   "nothing was stale and an empty bucket because nothing was tested are different receipts")
ok("resolved n/10" in _spec78 and _cov78["of"] == 10,
   "P11.136  while the printed label the function's own docstring is paired to is unchanged: "
   "this row specifies WHAT IS ENUMERATED, not what the count is called", str(_cov78["of"]))

print("\n-- v78 · P11.137: a percentage attached to the wrong operand")
# research.md attached "56% of the pair's headline tolerance" to ONE RUNG, where one rung is
# 0.14 of score against HEADLINE_TOL 0.5 — 28%. The 56% belongs to the axis's RANGE, the 0.28
# P11.8 carries. Both figures are recomputed here from the shipped fixture and the shipped
# tolerance; nothing below is transcribed and no tolerance is touched.
import f1_engine as _E78
import acceptance as _A78
import constants as _K78


def _fixture78(c):
    """test_engine.INPUTS() at a stated `c` — the fixture research.md's sentence cites."""
    return dict(price=100.0, divs_window=2.50,
                g1_cells=dict(bear=80.0, base=125.0, bull=170.0),
                g2_cells=dict(bear=76.0, base=115.0, bull=150.0),
                weight_steps=[], probs=dict(bear=0.25, base=0.50, bull=0.25),
                ntm_today=dict(bear=6.00, base=8.00, bull=9.50),
                ntm_horizon=dict(bear=6.10, base=8.30, bull=9.90),
                current_mult=12.50, own_trough=8.00, pct75=16.00,
                eps_cut=0.25, full_scale=0.40, c=c,
                references=dict(floor=70.0, analogue=82.0, mib=88.0),
                cap_bound=False, recognition_share=0.70, with_sensitivities=False)


_rungs78 = [_E78.run(_fixture78(c)) for c in (1 / 6, 1 / 3, 1 / 2)]
_f1s78 = [r["core"]["f1"] for r in _rungs78]
_hz78 = [round(r["horizon_prices"]["base"], 2) for r in _rungs78]
_rung78 = round(_K78.W_E * (_f1s78[1] - _f1s78[0]), 2)
_range78 = round(_K78.W_E * (_f1s78[2] - _f1s78[0]), 2)
_pct_rung78 = round(100 * _rung78 / _A78.HEADLINE_TOL)
_pct_range78 = round(100 * _range78 / _A78.HEADLINE_TOL)
_rs78 = _doc78("references/research.md")
_sent137 = [l for l in _rs78.split("\n") if "of the pair's headline tolerance" in l]
ok(len(_sent137) == 1, "P11.137  the sentence is present and unique", str(len(_sent137)))
_l137 = _sent137[0] if _sent137 else ""
_live137 = _l137.split("*(v78 / P11.137:")[0]
ok(_f1s78 == [5.8, 6.0, 6.2] and _hz78 == [107.21, 110.67, 114.13],
   "P11.137  the fixture reproduces one rung of `c` as 0.2 of F1 and 3.46 of base horizon "
   "price — the magnitudes the sentence carries, recomputed rather than trusted",
   f"{_f1s78} / {_hz78}")
ok(f"{_pct_rung78}% of the pair's headline tolerance on one rung" in _live137,
   f"P11.137  and the ONE-RUNG figure is published at {_pct_rung78}% — {_rung78} of score "
   f"against a headline tolerance of {_A78.HEADLINE_TOL}, which is what the arithmetic returns",
   _live137[-260:])
ok(f"{_range78} of score across the axis's RANGE" in _live137
   and f"{_pct_range78}%" in _live137 and "RANGE" in _live137,
   f"P11.137  …and the {_pct_range78}% is restored to the operand that earns it, {_range78} "
   f"across the axis's range — the clause P11.8 carries and the prose had omitted",
   _live137[-260:])
ok(_A78.HEADLINE_TOL == 0.5 and _A78.RAW_LEG_TOL == 0.05
   and _K78.W_E == 0.70 and _K78.W_Q == 0.30,
   "P11.137  measured against the tolerances and weights AS THEY STAND — this row moves a "
   "percentage's operand and nothing else",
   f"{_A78.HEADLINE_TOL}/{_A78.RAW_LEG_TOL}/{_K78.W_E}/{_K78.W_Q}")

print(f"\n  test_sources: {P}/{P+F}")
sys.exit(1 if F else 0)
