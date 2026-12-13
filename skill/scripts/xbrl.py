"""
stock-analysis v34.2 — taxonomy-aware XBRL concept resolver.

WHY. edgar.py and the route-(c) rules read `facts['us-gaap']` only. That is a CODE
limit, not a data limit, and it silently excluded every foreign private issuer:

    BSX / WDC / MSFT  -> us-gaap    9/9 primitives, history from FY2009-2010
    SPOT / NVO        -> ifrs-full  the data is present under DIFFERENT tag names

Measured 2026-08-29: NVO's debt is `Borrowings`, not `LongTermDebt`; both NVO and SPOT
carry SBC as `ExpenseFromSharebasedPaymentTransactionsWithEmployees`, not
`ShareBasedCompensation`. A resolver that knows one taxonomy reports "not found" and the
run then states an omission that isn't real.

XBRL itself is close to universal: every SEC domestic filer has filed it since the
2009-2011 phase-in, and foreign private issuers reporting under IFRS have filed the
IFRS taxonomy since periods ending on/after ~Dec-2021. Coverage is not the constraint.
KNOWING WHICH TAXONOMY TO READ is.
"""
import json, urllib.request, datetime as _dt

_UA = {"User-Agent": "stock-analysis research (set via set_ua)"}

# Candidate tags per concept, best first, ACROSS BOTH TAXONOMIES.
CONCEPTS = {
 "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues",
             "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet", "Revenue"],
 "cfo":     ["NetCashProvidedByUsedInOperatingActivities",
             "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
             "CashFlowsFromUsedInOperatingActivities"],
 "capex":   ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets",
             "PurchaseOfPropertyPlantAndEquipment",
             "AdditionsOtherThanThroughBusinessCombinationsPropertyPlantAndEquipment",
             "AcquisitionsOfPropertyPlantAndEquipment"],
 "cash":    ["CashAndCashEquivalentsAtCarryingValue",
             "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "CashAndCashEquivalents"],
 "debt":    ["LongTermDebtAndCapitalLeaseObligations", "LongTermDebtNoncurrent", "LongTermDebt",
             "Borrowings", "NoncurrentPortionOfNoncurrentBorrowings", "CurrentPortionOfLongtermBorrowings"],
 "sbc":     ["ShareBasedCompensation", "AllocatedShareBasedCompensationExpense",
             "ExpenseFromSharebasedPaymentTransactionsWithEmployees", "AdjustmentsForSharebasedPayments"],
 "shares":  ["WeightedAverageNumberOfDilutedSharesOutstanding",
             "WeightedAverageNumberOfSharesOutstandingBasic", "AdjustedWeightedAverageShares"],
 "ebit":    ["OperatingIncomeLoss", "ProfitLossFromOperatingActivities", "OperatingIncome"],
 "equity":  ["StockholdersEquity",
             "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
             "EquityAttributableToOwnersOfParent", "Equity"],
 "leases":  ["OperatingLeaseLiabilityNoncurrent", "NoncurrentLeaseLiabilities", "LeaseLiabilities"],
}

# WHICH OF THESE TEN CONCEPTS IS ONE OF THE RULEBOOK'S NINE PRIMITIVES, term by term
# (v69 / P11.47). SKILL.md:956's nine are: revenue, CFO, capex, SBC, cash, total debt, diluted
# share count, latest guidance, share price. `coverage()` used to call its table "all
# primitives" over these ten, so one name covered two lists of two different lengths with a
# 7-of-9 hard scoring gate hanging on the shorter one. `None` means the concept is a MODELLING
# input this resolver carries and the rulebook does not count as a primitive; the two
# primitives with no row here are named beneath, because a mapping that only records what it
# HAS is how a list silently goes short (P9.47).
PRIMITIVE_OF = {
 "revenue": "revenue", "cfo": "CFO", "capex": "capex", "cash": "cash",
 "debt": "total debt", "sbc": "SBC", "shares": "diluted share count",
 "ebit": None, "equity": None, "leases": None,
}

# The two primitives that CANNOT come out of this table and must be counted elsewhere: guidance
# is `guidance_history` (rule 197, pinned pre-lock) and the share price is `current_close`
# (post-lock, behind the price wall). Neither is an XBRL concept, which is precisely why a
# resolver's denominator may not be read as the rulebook's.
PRIMITIVES_NOT_IN_THIS_TABLE = ("latest guidance", "share price")


def primitive_map():
    """`PRIMITIVE_OF`, verified against `CONCEPTS` rather than trusted to have kept up.

    A hand map beside a table it describes goes stale the first time the table grows — which is
    the whole finding of P11.48 one module over, and of P8.55 and P8.83 before it. A concept
    with no row RAISES rather than being skipped: a resolver that cannot say whether a concept
    is a primitive must not be quoted at a primitive count at all."""
    missing = sorted(set(CONCEPTS) - set(PRIMITIVE_OF))
    extra = sorted(set(PRIMITIVE_OF) - set(CONCEPTS))
    if missing or extra:
        raise XbrlError(
            "xbrl.primitive_map_stale",
            f"PRIMITIVE_OF and CONCEPTS have drifted apart: {missing} carry no row and {extra} "
            f"name concepts this resolver no longer has. Add the row in the same edit that "
            f"adds the concept — coverage() is printed as a rule-214 receipt and the rulebook "
            f"counts nine primitives against this table's ten concepts (P11.47).")
    return dict(PRIMITIVE_OF)


class XbrlError(RuntimeError):
    """A resolver failure this module can NAME, carrying a `.code`.

    v69 / P11.47: an unclassified RuntimeError cannot be routed by `interventions.Handler`,
    which routes on `.code`, so a caller could not tell a stale concept map from a payload with
    no recognisable taxonomy in it."""

    def __init__(self, code, msg):
        super().__init__(f"{code}: {msg}")
        self.code = code


# Concepts the IFRS taxonomy tags inconsistently. Named so a run states a REAL omission.
IFRS_WEAK = {
 "capex": "IFRS cash-flow statements tag capex variably. Fallback, in order: the R-file "
          "render of the cash-flow statement (edgar.rfiles/rfile_rows), then the PP&E note's "
          "additions line. Name the route used.",
}


def set_ua(ua):
    _UA["User-Agent"] = ua


def companyfacts(cik):
    u = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(cik):010d}.json"
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=_UA), timeout=90))


def taxonomy_of(facts):
    """'us-gaap' | 'ifrs-full' — which reporting taxonomy this filer uses."""
    t = facts.get("facts", facts)
    if "us-gaap" in t:
        return "us-gaap"
    if "ifrs-full" in t:
        return "ifrs-full"
    raise RuntimeError("neither us-gaap nor ifrs-full present — inspect facts keys before proceeding")


def resolve(facts, concept):
    """-> (taxonomy, tag, points) for the first candidate that CARRIES DATA, else None.

    NEVER report a concept absent without running this: a us-gaap-only lookup reports
    'not found' for an IFRS filer that has the data under another name.

    v66 / P9.14. This returned the first candidate tag merely PRESENT in the payload, without
    looking at whether it had any points, so a tag the filer declares and never populates shadowed
    the populated fallback that follows it in CONCEPTS — the fallback was unreachable. Measured on
    a payload where RevenueFromContractWithCustomerExcludingAssessedTax exists with 0 points and
    Revenues carries 9,000,000: resolve() returned the EMPTY tag and coverage() printed
    'resolved 10/10, missing [], stale []'. That is the P-C13/POOL defect verbatim — "a resolver
    that finds the TAG but not the DATA" — which the coverage() docstring below says v37 closed.
    A tag with no points is not a resolution; it is an absence wearing a tag name.
    """
    t = facts.get("facts", facts)
    for cand in CONCEPTS[concept]:
        for tax, tags in t.items():
            if cand in tags:
                pts = []
                for unit in tags[cand]["units"].values():
                    pts += unit
                if not pts:
                    continue          # declared but never populated: keep looking, do not resolve
                return tax, cand, pts
    return None


STALE_DAYS = 400          # ~one reporting year; a concept quieter than this is not "resolved"


def _latest_end(points):
    return max((p.get("end") for p in points if p.get("end")), default=None)


def coverage(facts):
    """Resolution table for the TEN XBRL CONCEPTS above — NOT for "the primitives".

    v69 / P11.47. This line read "Resolution table for all primitives", and the rulebook's
    primitives are a DIFFERENT LIST OF A DIFFERENT LENGTH with a hard scoring gate hanging on
    it: SKILL.md:956 prints "Primitives sourced: n / 9 — revenue, CFO, capex, SBC, cash, total
    debt, diluted share count, latest guidance, share price" and :959 makes fewer than 7 of
    those 9 a refusal to publish any numeric score at all. The two lists share SEVEN of twelve
    distinct names. Measured on a synthetic filer resolving 7 of the ten with capex, sbc and
    shares absent: this receipt reads 7/10 while the rulebook's own count on the same filer is
    6/9 — so a leg reading this table against "fewer than 7" PUBLISHES A SCORE and a leg
    counting the rulebook's nine REFUSES. What was at stake is whether an Investment
    Opportunity Score exists.
    `PRIMITIVE_OF` above records the mapping term by term and is the thing to read before
    quoting this table at a primitive count. The printed label is NOT changed here:
    `references/data-sources.md:510` mandates "resolved n/10" and the two halves of that pair
    move together or not at all.

    Print it in the topology block on route (c).

    v37 / P-C13 (entry #13). This used to report `resolved 10/10` for a concept whose tag the
    issuer ABANDONED years ago -- POOL's `cash` resolved to CashAndCashEquivalentsAtCarrying-
    Value whose last fact is 2019-09-30, the table printed `fy 2010-2019` beside it, and the
    concept still scored resolved. One POOL leg caught it and re-sourced from the balance-
    sheet R-file; the other printed the same span and did not flag it. A resolver that finds
    a tag but not the DATA is the silent-failure class rule 214 exists for.

    A concept is now `stale` when its most recent fact predates the filer's own latest
    reported period by more than STALE_DAYS, and stale concepts are counted OUT of
    `resolved`, listed in `stale`, and marked in the detail rows.
    """
    primitive_map()      # v69 / P11.47: a stale map RAISES before a receipt is printed from it
    tax = taxonomy_of(facts)
    out, missing, stale, undated = {}, [], [], []
    resolved_pts = {}
    for c in CONCEPTS:
        r = resolve(facts, c)
        if r is None:
            out[c] = None
            missing.append(c)
            continue
        resolved_pts[c] = r
        out[c] = {"taxonomy": r[0], "tag": r[1], "n": len(r[2]),
                  "fy": sorted({p.get("fy") for p in r[2] if p.get("fy")}),
                  "latest_end": _latest_end(r[2])}
    latest = max((v["latest_end"] for v in out.values() if v and v["latest_end"]), default=None)
    # v66 / P9.14, second limb. The staleness loop was guarded by `if v and v['latest_end']`, and a
    # concept whose points carry no `end` at all can never satisfy it — so it could be neither
    # stale nor missing, and `resolved = len(CONCEPTS) - len(missing) - len(stale)` COUNTED IT. On a
    # payload where every point lacks `end`, coverage() reported 'resolved 10/10, stale [],
    # latest_reported_period None': the whole staleness test silently did not run, and the receipt
    # was indistinguishable from "nothing is stale". A concept whose recency cannot be tested is
    # neither fresh nor stale — it is UNDATED, it is named, and it is counted OUT of `resolved`,
    # exactly as P-C13 counted the abandoned tag out. `staleness_tested` says whether the test ran
    # at all, because this table is printed as a rule-214 receipt on route (c).
    for c, v in out.items():
        if v and not v["latest_end"]:
            v["undated"] = True
            v["note"] = (f"tag {v['tag']} carries {v['n']} point(s), none with an `end` date, so its "
                         f"recency CANNOT BE TESTED. Not resolved: read the filing or source it "
                         f"elsewhere; do not read this as fresh.")
            undated.append(c)
    if latest:
        cut = _dt.date.fromisoformat(latest) - _dt.timedelta(days=STALE_DAYS)
        for c, v in out.items():
            if v and v["latest_end"] and _dt.date.fromisoformat(v["latest_end"]) < cut:
                v["stale"] = True
                v["note"] = (f"tag {v['tag']} stops at {v['latest_end']} against a latest reported "
                             f"period of {latest} — the issuer changed tags. SOURCE IT ELSEWHERE.")
                stale.append(c)
    return {"taxonomy": tax,
            "resolved": len(CONCEPTS) - len(missing) - len(stale) - len(undated), "of": len(CONCEPTS),
            "missing": missing, "stale": stale, "undated": undated,
            "staleness_tested": latest is not None,
            "latest_reported_period": latest,
            "notes": {m: IFRS_WEAK[m] for m in missing if tax == "ifrs-full" and m in IFRS_WEAK},
            "detail": out}
