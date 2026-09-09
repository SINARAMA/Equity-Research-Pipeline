"""
pipeline/primitives.py — RC1 and RC3 from the fixture harvest (2026-08-30).

NO LLM IN THIS FILE. Everything here is a deterministic function of SEC companyfacts.

RC1 · QUARTER DERIVATION. Issuers do not tag a discrete Q4. The annual figure is
tagged, Q1-Q3 are tagged, and Q4 exists only as FY minus the nine-month YTD point.
This was true of 33 of 33 names in the harvest and produced 41% of every raise in it.
Both POOL acceptance legs performed this subtraction by hand, silently, and no rule
ever named it (run-log entry #13).

RC3 · TAG STITCHING. `xbrl.resolve()` returns the FIRST candidate tag that exists and
stops, so a filer whose series spans a tag generation change reports only the newer
half. Seven harvest names looked like they had under ten years of history; all had
twelve or more, split at the ASC 606 boundary:

    GWW  RevenueFromContractWithCustomerExcludingAssessedTax  FY 2017-2025
         SalesRevenueNet                                      FY 2007-2018

The same behaviour produced `no ebit tag resolved` (CASY, ADP) and `no revenue tag
resolved` (RKT) — three failure modes, one cause. Where two generations both report a
period, they must AGREE; that overlap check is a free correctness gate and it is run.

Both functions RAISE rather than returning something plausible. A silent partial series
is the failure mode this whole layer exists to eliminate.
"""
import os
import sys, datetime as _dt
from collections import defaultdict

# --- PATHS. Resolved from this file's own location, with an env override, so the
# --- package runs wherever it is unzipped. v37's C1 was exactly this defect one layer
# --- down: edgar.py hardcoded /home/claude/_edgar and the conformance gate printed
# --- "*** FAIL — STOP THE RUN ***" for a filesystem permission on the owner's own VM.
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.environ.get("STOCK_ANALYSIS_ROOT") or os.path.dirname(_HERE)
_SCRIPTS = os.environ.get("STOCK_ANALYSIS_SCRIPTS") or os.path.join(_ROOT, "scripts")
sys.path.insert(0, _SCRIPTS)
if not os.path.isdir(_SCRIPTS):
    # v63 / P7.9. THIS USED TO FALL BACK TO "/home/claude/v37/scripts" -- an absolute path
    # inside a cloud session that was reclaimed months ago. On any other machine the fallback
    # resolves to nothing, so `import xbrl, edgar` fails with a bare ImportError naming a
    # directory the operator has never heard of, instead of naming the real problem. Same
    # class as P4.14 (macro.py's "/home/claude/_edgar"), in a RUNTIME module rather than a
    # dev tool. A missing input raises, and it says what is missing.
    raise ImportError(
        f"stock-analysis: cannot find the `scripts/` directory. Looked in {_SCRIPTS!r}. "
        f"Set STOCK_ANALYSIS_SCRIPTS, or run from a checkout where `scripts/` sits beside "
        f"`pipeline/`.")
import xbrl, edgar

# 52/53-week filers print 91- and 98-day quarters; calendar filers 90-92.
QTR_MIN, QTR_MAX = 80, 105
FY_MIN, FY_MAX = 340, 380
OVERLAP_TOL = 0.005          # generations must agree to 0.5% on a shared period
STALE_DAYS = 400             # a candidate quieter than this never anchors a series (P2)


class SourcingRaise(Exception):
    """A deterministic sourcing gap.

    Three fields, and each exists for a reason learned the hard way:

      klass — STRUCTURAL or JUDGMENT, decided AT THE RAISE SITE. Only STRUCTURAL is
              ever promotable; a judgment heuristic promoted into code is a rule
              nobody re-reads, which is how a ratchet corrodes.
      code  — a STABLE IDENTIFIER for the KIND of gap, also assigned at the raise
              site. Without it the handler must infer a signature from the message
              text, and every raise looks unique because it carries a ticker and a
              date — so nothing would ever reach a promotion threshold. The author
              of the raise knows what class of thing it is; the parser does not.
      reason— the human-readable, instance-specific text. Never used for grouping.
    """
    def __init__(self, reason, klass="STRUCTURAL", concept=None, code=None):
        super().__init__(reason)
        self.reason, self.klass, self.concept = reason, klass, concept
        self.code = code or "unclassified"


def _d(s):
    return _dt.date.fromisoformat(s)


# --- AS-OF IS AN ARGUMENT, NEVER THE WALL CLOCK (P4.3). Every date cutoff in this layer
# --- reached for `_dt.date.today()` where the ANALYSIS date belongs, and as-of backtesting
# --- is this skill's stated feature — so a run dated 2021-03-01 was still shown every fact
# --- filed since, and the staleness gate, the stitched series and the quarter tail all
# --- read five years of hindsight without saying so. The clock is not a defensible default
# --- for any of them. It is now REQUIRED at every call site, and a None arriving where a
# --- date belongs raises WITH A CODE rather than quietly becoming today: an unclassified
# --- exception is one interventions.Handler cannot group, so it never reaches a promotion
# --- threshold and the gap recurs forever.
def require_as_of(as_of, where):
    """Reject a missing or unparseable as-of date. Returns the value unchanged."""
    if as_of is None or as_of == "":
        raise SourcingRaise(
            f"{where} was called with no as-of date. This skill analyses AS OF a stated "
            f"date and defaulting to the wall clock admits facts filed after it — pass the "
            f"analysis date explicitly ('YYYY-MM-DD' or a datetime.date)",
            "STRUCTURAL", None, code="asof.required")
    try:
        _d(str(as_of)[:10])
    except ValueError:
        raise SourcingRaise(
            f"{where} was handed an as-of date it cannot parse ({as_of!r}) — pass "
            f"'YYYY-MM-DD' or a datetime.date",
            "STRUCTURAL", None, code="asof.unparseable") from None
    return as_of


def as_of_str(as_of, where):
    """The as-of date as 'YYYY-MM-DD', for comparison against XBRL fact `end`s."""
    return str(require_as_of(as_of, where))[:10]


# --- AND THE WALL IS THE FILED DATE, NOT THE PERIOD END (P10.11, P10.21). P4.3 gave two
# --- functions an as-of date and both of them compared it against a fact's `end` — the
# --- period the filer was reporting ON, never the date the filer actually FILED. Those are
# --- different walls and only one of them is the one a backtest stands behind: a February-
# --- filed 10-K exists in March, not in January (references/backtesting.md:14). Measured on
# --- the shipped CAT payload, latest_reported_period(as_of='2024-04-15') returned 2024-03-31
# --- when the EARLIEST filing of any fact for that period was 2025-05-07 — thirteen months of
# --- hindsight reported as "the filer's most recent REPORTED period". The eleven walks in
# --- this module that took no as-of at all were worse: they took the whole payload.
# ---
# --- The second half is the VALUE. `pts[(start, end)] = x["val"]` over an unordered fact list
# --- is last-write-wins, so the number that survived was whichever restatement the SEC
# --- happened to serialise last — measured, a FY2022 revenue of 1200.0 restated in 2024
# --- replacing the 1000.0 an analyst standing at T0 2023-02-10 could actually have read. The
# --- fact that stands is the LATEST FILING ON OR BEFORE the as-of date, which is the as-filed
# --- original until the restatement itself lands.
def _as_filed(pts, cutoff, tag, code="asof.fact_undated"):
    """{(start, end): (filed, value)} — the filer's facts AS THEY STOOD ON `cutoff`.

    An UNDATED fact raises rather than being skipped: a fact carrying no `filed` cannot be
    placed on the wall at all, and dropping it quietly understates the series by exactly the
    facts the wall cannot see. All 2599 facts across the seven shipped fixtures carry one,
    so this fires only where the payload really cannot support an as-of read (P9.38's note
    on `_filed_or_raise` records the same reasoning for the split lattice).
    """
    # THE SAME-DAY AMBIGUITY WAS TESTED AGAINST WHATEVER WAS CURRENTLY THE BEST FACT, SO THE
    # ORDER THE SEC SERIALISED THE ARRAY DECIDED THE VERDICT (v78 / P11.128). The raise stood
    # inside the walk, on `fl == out[k][0] and x["val"] != out[k][1]`, and `out[k]` is only
    # ever "the latest filing SEEN SO FAR": on three facts for one period — two disagreeing
    # values filed on one day and a third filed three years later — the order presenting the
    # ambiguous pair first RAISED asof.restatement_ambiguous, and the order presenting the
    # later restatement in between RETURNED the superseding value cleanly. Identical payload
    # content, opposite verdicts, and this walk sits behind stitch, quarterly, annual,
    # per_share and both series readers, so one of the two orders refused an entire filer's
    # series for nothing present in the data. The answer was never in doubt: the fact that
    # stands is the latest filing at or before the cutoff, which is the same value under both
    # orders. Candidates are collected per (period, filing date) and the ambiguity is decided
    # AFTER the walk, on the MAXIMUM filed date alone — a same-day disagreement a later filing
    # supersedes is superseded, and one that stands at the top of the lattice still refuses.
    cands, undated = {}, []
    for x in pts:
        if not x.get("end"):
            continue
        fl = x.get("filed")
        if not fl:
            undated.append((x.get("start"), x["end"]))
            continue
        if fl > cutoff or x["end"] > cutoff:
            continue
        k = (x.get("start"), x["end"])
        cands.setdefault(k, {}).setdefault(fl, []).append(x["val"])
    out = {}
    for k, by_filed in cands.items():
        top = max(by_filed)
        distinct = []
        for v in by_filed[top]:
            if v not in distinct:
                distinct.append(v)
        if len(distinct) > 1:
            # Two facts for one period, filed the SAME DAY, disagreeing, AND NOTHING FILED
            # LATER. The filed-date lattice is the only instrument this module has for
            # choosing between them and it cannot separate these, so nothing here may pick —
            # the serialisation order used to.
            raise SourcingRaise(
                f"tag {tag} reports period {k[0]}..{k[1]} twice, both filed {top}, with "
                f"different values ({distinct[0]} and {distinct[1]}), and no later filing "
                f"supersedes them. The filed-date lattice cannot order two facts filed the "
                f"same day, and the last one serialised used to win silently. Name the "
                f"accession this run reads, or source the period elsewhere",
                "STRUCTURAL", tag, code="asof.restatement_ambiguous")
        out[k] = (top, distinct[0])
    if undated:
        raise SourcingRaise(
            f"{len(undated)} fact(s) on tag {tag} carry no `filed` date (e.g. "
            f"{undated[:2]}), so they cannot be placed on the as-of wall and this series "
            f"cannot be read as of {cutoff}. A fact skipped for want of a filing date is a "
            f"hole in the series that reads exactly like a period the filer never reported. "
            f"Re-fetch companyfacts, which carries `filed` on every fact",
            "STRUCTURAL", tag, code=code)
    return out


def _dated_ends(facts, cutoff):
    """Every period end in the payload the filer had actually FILED by `cutoff`.

    The payload-wide half of the same wall. `end <= cutoff` is kept BESIDE `filed <= cutoff`
    rather than replaced by it: ORCL's single 2199-12-31 fact (see latest_reported_period)
    was filed years ago and is forward-looking, so the filing date alone does not exclude it.
    """
    ends, undated = [], []
    for tax, tags in facts.get("facts", facts).items():
        for tag, t in tags.items():
            for pts in t["units"].values():
                for x in pts:
                    if not x.get("end"):
                        continue
                    fl = x.get("filed")
                    if not fl:
                        undated.append(tag)
                        continue
                    if fl <= cutoff and x["end"] <= cutoff:
                        ends.append(x["end"])
    if undated:
        raise SourcingRaise(
            f"{len(undated)} fact(s) in this payload carry no `filed` date (tags "
            f"{sorted(set(undated))[:4]}), so the filer's latest REPORTED period cannot be "
            f"read as of {cutoff} — an undated fact is invisible to the wall and its period "
            f"would be reported as filed on any date at all. Re-fetch companyfacts",
            "STRUCTURAL", None, code="asof.fact_undated")
    return ends


def latest_reported_period(facts, as_of):
    """The filer's most recent reported period end AS OF `as_of` — ROBUST.

    Out-of-sample defect: this was a plain max() over every fact end, and ORCL carries
    exactly ONE fact dated 2199-12-31 (`RestructuringAndRelatedCostExpectedCost`, a
    forward-looking figure from a 10-Q/A). That single value made every ORCL series
    look 170 years stale and tripped the staleness gate on the whole filer. An extremum
    was the wrong statistic; future-dated facts are excluded.

    P4.3: the cutoff that did the excluding was `_dt.date.today()` and the function took
    no `as_of` at all, so "future-dated" meant future relative to the WALL CLOCK and never
    relative to the analysis date. A backtest dated 2021-03-01 was handed the 2026 filings
    as its latest reported period, and every staleness verdict (C13) downstream of it was
    computed against five years of hindsight. The cutoff is the caller's analysis date now
    and it is REQUIRED.

    P10.11: AND THE CUTOFF WAS COMPARED AGAINST `x['end']`, THE PERIOD END, NEVER THE FILED
    DATE — in the function whose own docstring says "most recent REPORTED period end as of
    as_of". A period end on or before the as-of date says nothing about whether the filer
    had filed it: the 10-Q deadline alone is 40-45 days, so the error is at least one quarter
    on any payload. Measured on the shipped CAT companyfacts, as_of 2024-04-15 returned
    2024-03-31 while the earliest filing of ANY fact for that period was 2025-05-07 — not one
    fact for it existed on the as-of date; the latest end the filer had actually FILED by then
    is 2022-09-30. (That gap is exaggerated by the fixture's trimming, which drops superseded
    restatements, but the direction is not.) Its opposite number in the other module,
    consensus.year1_anchor, has filtered its actuals on `reportedDate <= as_of` since v61.
    Both dates are tested now, and the filed date is the one that carries the wall.
    """
    cutoff = as_of_str(as_of, "primitives.latest_reported_period")
    ends = _dated_ends(facts, cutoff)
    if not ends:
        raise SourcingRaise(
            f"no fact was FILED on or before the as-of date {cutoff} (the payload may well "
            f"carry periods ENDING before it — that is not the same thing and is what this "
            f"function used to answer). Move the as-of date past the filer's first filing, "
            f"or source the period elsewhere",
            "STRUCTURAL", None, code="filer.no_dated_facts")
    return max(ends)


def check_entity(cik, subs):
    """FIX A — is this CIK the operating company, or a successor shell?

    Out-of-sample defect: `XOM` resolves to CIK 2115436, "ExxonMobil Holdings Corp" —
    first filing 2026-07-01, form 8-K12B (the successor-registrant form), 94 us-gaap
    tags, no operating history. The pipeline would have valued Exxon from two months of
    data with nothing saying it had the wrong entity. Any reorganisation produces this.

    Detects and RAISES rather than auto-following: resolving the predecessor CIK is a
    lookup, and a lookup done once and promoted is exactly what the handler is for.
    """
    # `subs["filings"]["recent"]["form"]` STOOD HERE WITH NOTHING ASKING WHETHER `subs` WAS A
    # SUBMISSIONS PAYLOAD AT ALL (v78 / P11.131). Measured on four payloads: the normal one
    # returned its record, the successor case raised filer.successor_registrant, the empty
    # case raised filer.no_annual_report — and a vendor rate-limit note, a small object
    # carrying a courtesy sentence and nothing else, came out as a bare KeyError with a `.code`
    # of None, which interventions.Handler can only log as unclassified and which per P9.46
    # then routes to the class that PERMITS promotion. This is P4.22's class, and the
    # shape-check pattern is written out in the module this one is read beside
    # (scripts/edgar.py's `_sub_rows`, which refuses a submissions block missing a column
    # rather than defaulting it). One shape check, one coded refusal, naming what was missing.
    filings = subs.get("filings") if isinstance(subs, dict) else None
    recent = filings.get("recent") if isinstance(filings, dict) else None
    if not isinstance(recent, dict) or not isinstance(recent.get("form"), (list, tuple)) \
            or not isinstance(recent.get("filingDate"), (list, tuple)):
        raise SourcingRaise(
            f"CIK {cik}: this is not a readable submissions payload — it carries no "
            f"filings.recent.form / filings.recent.filingDate arrays (top level "
            f"{sorted(subs)[:6] if isinstance(subs, dict) else type(subs).__name__}). A "
            f"vendor error page or a rate-limit note reaches this line looking exactly like "
            f"this and used to escape as a bare KeyError with no code, which cannot be "
            f"routed. Re-fetch this filer's submissions JSON before any entity check is read "
            f"off it",
            "STRUCTURAL", None, code="filer.submissions_unreadable")
    forms = set(recent["form"])
    dates = recent["filingDate"]
    first = min(dates) if dates else None
    if "8-K12B" in forms:
        raise SourcingRaise(
            f"CIK {cik} ('{subs.get('name')}') filed an 8-K12B — this is a SUCCESSOR "
            f"REGISTRANT, not the operating history. Earliest filing {first}. Resolve the "
            f"predecessor CIK before sourcing anything.",
            "STRUCTURAL", None, code="filer.successor_registrant")
    if "10-K" not in forms and "20-F" not in forms and "40-F" not in forms:
        raise SourcingRaise(
            f"CIK {cik} ('{subs.get('name')}') has no annual report in the recent feed "
            f"(forms {sorted(forms)[:8]}, earliest {first})",
            "STRUCTURAL", None, code="filer.no_annual_report")
    return dict(cik=cik, name=subs.get("name"), first_filing=first)


# --------------------------------------------------------------------- RC3

def stitch(facts, concept, prefer_unit=None, *, as_of=None):
    """Walk EVERY candidate tag for a concept and stitch the generations into one
    series. Returns dict(series, tags_used, overlaps, conflicts, latest_end, unit).

    series: {(start, end): value}. Newer generations win on a contested period;
    older ones fill periods the newer generation does not reach.

    `as_of` IS REQUIRED AND IT IS THE FILED-DATE WALL (P10.21, code limb). 217b makes
    primitives.quarterly() and primitives.stitched_or_raise() the only admissible route to a
    quarterly or annual series, and their sole as-of control was `latest_period` — a PERIOD-END
    bound, which is exactly the basis references/backtesting.md:14 forbids. Two consequences,
    both measured on a fixture with T0 2023-02-10: a FY2022 10-K FILED 2023-02-20 was handed
    to a backtest standing ten days before it, and the same period's 2024 restatement (1200.0)
    was returned in place of the as-filed 1000.0 the analyst could actually have read, because
    `pts[(start, end)] = x["val"]` is last-write-wins over the SEC's serialisation order. A
    backtest anchored days before a 10-K lands took that 10-K's whole year — the year-1 anchor
    base, the EPV 8-quarter window, the ROIC series. Facts are cut on `filed` now, and the fact
    that stands for a period is the latest one filed ON OR BEFORE the as-of date.
    """
    cutoff = as_of_str(as_of, "primitives.stitch")
    t = facts.get("facts", facts)
    cands = list(xbrl.CONCEPTS[concept]) + [c for c in EXTRA_CANDIDATES.get(concept, [])
                                            if c not in xbrl.CONCEPTS[concept]]
    gens = []
    for cand in cands:
        for tax, tags in t.items():
            if cand not in tags:
                continue
            units = tags[cand]["units"]
            # THE UNIT WAS PICKED BY DICT ORDER (P9.32). `prefer_unit if prefer_unit in units
            # else next(iter(units))` took whatever key the SEC happened to serialise first
            # whenever the caller named no unit -- and every caller in the package names none.
            # On the shipped ORLY companyfacts EarningsPerShareDiluted genuinely carries
            # {'pure': 2, 'USD/shares': 121}, so the walk kept 2 facts of 123, reported
            # rejected=[] and would have been misdiagnosed downstream as
            # quarters.insufficient. Two units on one tag is not a fact about the series; it
            # is a question only the caller can answer, so it is REFUSED with the counts in
            # the message rather than decided by serialisation order.
            if prefer_unit in units:
                unit = prefer_unit
            elif len(units) == 1:
                unit = next(iter(units))
            else:
                raise SourcingRaise(
                    f"'{concept}': tag {cand} in {tax} carries facts in more than one unit "
                    f"({ {u: len(v) for u, v in units.items()} }) and no prefer_unit was "
                    f"supplied, so which series is meant is not implied by the data — the "
                    f"first-serialised key used to win silently (ORLY kept 2 of 123 EPS "
                    f"facts that way). Pass prefer_unit= naming the unit this concept is "
                    f"measured in",
                    "STRUCTURAL", concept, code="tag.unit_ambiguous")
            # `pts[(x["start"], x["end"])] = x["val"]` STOOD HERE, OVER EVERY FACT, WITH NO
            # FILED FILTER AND NO AS-OF, LAST WRITE WINNING (P10.21). Both halves are the
            # wall: `_as_filed` drops what the filer had not yet FILED on the as-of date and
            # keeps the latest filing on or before it, so a restatement lands only once it
            # has actually landed. Instant facts (balance sheet) carry start=None and are
            # keyed (None, end) exactly as before.
            pts = {k: v for k, (_fl, v) in _as_filed(units[unit], cutoff, cand).items()}
            if pts:
                gens.append(dict(tag=cand, tax=tax, unit=unit, pts=pts,
                                 latest=max(e for _, e in pts)))
    if not gens:
        # The as-of date is NAMED in this message because it is now one of the two ways to
        # reach it (P10.21): a tag can exist in the payload and carry no fact the filer had
        # FILED by the as-of date, and a reader told only "no candidate tag" would go looking
        # for a tag-name problem that is not there.
        raise SourcingRaise(
            f"no candidate tag for '{concept}' carries a fact FILED on or before {cutoff} "
            f"in any taxonomy (tried {cands})",
            "STRUCTURAL", concept, code="tag.none_found")

    # ---- GENERATIONS vs VARIANTS (v2, found by building this and running it) -----
    # The first cut of this function stitched every candidate tag together and raised
    # whenever they disagreed. It raised on almost every name, and the reason was not
    # that the data is bad: the candidate list conflates two different things.
    #
    #   GENERATION — the same measurement renamed over time (SalesRevenueNet ->
    #                RevenueFromContractWithCustomerExcludingAssessedTax). Disjoint in
    #                time, or identical where they overlap. STITCH THESE.
    #   VARIANT     — a different measurement that coexists (…IncludingAssessedTax vs
    #                …Excluding, which differ by excise tax; LongTermDebtNoncurrent vs
    #                LongTermDebtAndCapitalLeaseObligations, which differ by leases).
    #                Overlapping AND disagreeing. NEVER stitch these — choose one.
    #
    # The overlap check is the discriminator, and it is mechanical: generations agree
    # where they meet, variants do not. LMT disagreed on 131 of 141 shared revenue
    # periods, MUSA on 37 of 59, TSCO on 23 of 23 debt periods. Candidate ORDER is the
    # priority, so a rejected variant is recorded rather than silently blended.
    latest_overall = max(g["latest"] for g in gens)
    for g in gens:                       # a candidate quieter than STALE_DAYS never anchors
        g["stale"] = (_d(latest_overall) - _d(g["latest"])).days > STALE_DAYS
    gens.sort(key=lambda g: (g["stale"], cands.index(g["tag"]), g["latest"]))
    series, owner, rejected, stitched = {}, {}, [], []
    overlaps = agreed = 0
    conflict_periods = []
    for g in gens:
        # THE VARIANT TEST IS AN EXACT (start, end) KEY MATCH, AND THAT IS ITS LIMIT
        # (P5.1). Two generations that restate a period's START by one day — a filer
        # moving a 52/53-week boundary, or a recast that re-cuts the period — produce keys
        # that are never "shared", so `dis` is empty, nothing is rejected, `rejected` comes
        # back [] and BOTH rows land in `series` describing the same quarter. Loosening the
        # key match HERE was the wrong repair: this comparison is the generation/variant
        # discriminator, and a fuzzy key would start condemning real generations as
        # variants over a one-day boundary move — LMT already disagrees on 131 of 141
        # shared revenue periods and the margin between the two verdicts is not wide. The
        # residual is caught where it does harm instead: quarterly() collapses the quarter
        # set to ONE ENTRY PER END DATE before it slices the tail, and raises on a
        # duplicate it cannot resolve.
        shared = [k for k in g["pts"] if k in series]
        dis = [k for k in shared
               if abs(series[k] - g["pts"][k]) > OVERLAP_TOL * max(abs(series[k]), abs(g["pts"][k]), 1.0)]
        if shared and len(dis) > 0.20 * len(shared):
            rejected.append(dict(tag=g["tag"], shared=len(shared), disagreed=len(dis),
                                 verdict="VARIANT, not a generation — not stitched"))
            continue
        overlaps += len(shared); agreed += len(shared) - len(dis)
        # `conflicts=0` WAS HARD-WIRED INTO THE RECEIPT BELOW (P9.37). The variant test three
        # lines up admits a generation that disagrees on up to 20% of the periods it shares
        # with an earlier one, and on every one of those the earlier generation's value
        # silently wins -- 10 shared, 9 agreed, one period overwritten, and the receipt still
        # published conflicts: 0. That is the C10 shape (a field that always reads clean) one
        # level down, and the module docstring says generations "must AGREE" where they meet,
        # so a reader taking conflicts: 0 as evidence of that was reading a constant. The
        # periods that actually disagreed are counted and named now.
        conflict_periods += [(g["tag"], k, series[k], g["pts"][k]) for k in dis]
        stitched.append(g)
        for k, v in g["pts"].items():
            if k not in series:
                series[k] = v; owner[k] = g["tag"]
    if not stitched:
        # Reached when every candidate was rejected as a variant. stitched_or_raise() has
        # carried the coded raise for this since it was written, but it could never run:
        # `max(e for _, e in series)` below is evaluated first and dies on the empty series
        # with a bare ValueError carrying no `.code`, which interventions.Handler can only
        # log as unclassified. The raise happens here, where the condition is known.
        raise SourcingRaise(
            f"'{concept}': every candidate tag was rejected as a variant "
            f"({[r['tag'] for r in rejected]}) — no generation left to stitch",
            "STRUCTURAL", concept, code="tag.all_variants_rejected")
    # AND THE GENERATIONS COULD BE IN DIFFERENT UNITS WITHOUT ANYTHING SAYING SO (P9.32).
    # Generations that are disjoint in time -- the ordinary case this function exists for --
    # share no period, so the variant test above never compares them and a unit change from
    # one generation to the next was invisible; the merged series then came back labelled
    # with gens[0]'s unit alone, and a 10-year mean margin or a TTM denominator could be
    # summed across two currencies. Units are compared across the generations that were
    # actually stitched, and a blend is refused rather than relabelled.
    units_used = {g["unit"] for g in stitched}
    if len(units_used) > 1:
        raise SourcingRaise(
            f"'{concept}': the stitched generations are not in one unit — "
            f"{sorted((g['tag'], g['unit']) for g in stitched)}. Generations disjoint in time "
            f"never share a period, so the variant check cannot see a unit change and the "
            f"merged series used to be returned under the first generation's label. Pass "
            f"prefer_unit= to select one, or source the concept from a single generation",
            "STRUCTURAL", concept, code="tag.unit_conflict")
    return dict(series=series, tags_used=[g["tag"] for g in stitched],
                rejected=rejected, unit=stitched[0]["unit"], tax=stitched[0]["tax"],
                overlaps=overlaps, agreed=agreed, conflicts=len(conflict_periods),
                conflict_periods=conflict_periods[:8],
                latest_end=max(e for _, e in series), owner=owner)


def filer_latest_period(facts, as_of):
    """The filer's own latest reported period end, derived from the facts themselves.

    WHY THIS EXISTS (P9.31). stitched_or_raise()'s staleness gate was guarded on
    `if latest_period and ...` against a parameter DEFAULTING TO None, so the C13 gate its
    own docstring promises was OPT-IN: fiscal_calendar() -> annual() has no parameter to
    pass one through at all, and a revenue series stopping in 2016 for a filer reporting
    through 2026 came back clean, with next_fy_end() then projecting a fiscal year off that
    dead calendar. The caller could not be made to supply the date -- harvest/probe4.py:224
    and harvest/probe6.py builds it with `default=None` -- so the value is DERIVED here
    instead of demanded, and the gate always runs.

    IT IS NOT A PLAIN max(). latest_reported_period() records why: ORCL carries exactly one
    fact dated 2199-12-31 (a forward-looking figure in a 10-Q/A) and an extremum made every
    ORCL series look 170 years stale. That function excludes future-dated facts against the
    caller's AS-OF date; the discriminator kept here is the filer's own calendar — an end
    standing more than STALE_DAYS beyond every other recorded end is not a period the filer
    has reported.

    P10.11/P10.21: "THERE IS NO AS-OF DATE ON THIS PATH" IS WHAT THIS DOCSTRING USED TO SAY,
    AND IT WAS THE DEFECT. The path is stitched_or_raise() -> quarterly()/annual(), which is
    217b's whole admissible route, so the C13 staleness gate that hangs off this value was
    computed against the payload's NEWEST filing on every backtest — a series stale as of the
    analysis date was measured against a period the filer reported years later, and passed.
    The as-of date is REQUIRED here now and the walk is cut on `filed`; the STALE_DAYS trim
    stays as the second line of defence for a forward-looking fact filed long ago.
    """
    cutoff = as_of_str(as_of, "primitives.filer_latest_period")
    ends = sorted(set(_dated_ends(facts, cutoff)))
    if not ends:
        raise SourcingRaise(
            f"no fact in this payload was FILED on or before {cutoff}, so the filer's latest "
            f"reported period cannot be derived and the C13 staleness gate has nothing to "
            f"test the series against. Pass latest_period= explicitly, or move the as-of "
            f"date past the filer's first filing",
            "STRUCTURAL", None, code="filer.no_dated_facts")
    while len(ends) > 1 and (_d(ends[-1]) - _d(ends[-2])).days > STALE_DAYS:
        ends.pop()
    return ends[-1]


def stitched_or_raise(facts, concept, latest_period=None, prefer_unit=None, *, as_of=None):
    """stitch() plus the staleness gate (C13). Raises if the stitched series stops
    more than a reporting year before the filer's own latest reported period.

    `latest_period=None` used to mean "do not run the gate", silently. It now means "derive
    the filer's latest reported period from these facts" (see filer_latest_period), and the
    receipt says which of the two happened in `staleness_basis`.

    P10.21 (code limb): `latest_period` IS A PERIOD-END BOUND AND IT WAS THE ONLY AS-OF
    CONTROL ON 217b's ADMISSIBLE ROUTE. It bounds nothing about what had been FILED, so this
    function returned a series containing filings that post-dated the analysis date. The
    as-of date is a separate, required argument and it cuts on `filed`; the receipt carries
    it in `as_of` so a reader can see which wall the series was read behind.
    """
    cutoff = as_of_str(as_of, "primitives.stitched_or_raise")
    s = stitch(facts, concept, prefer_unit, as_of=cutoff)
    if not s["series"]:
        raise SourcingRaise(f"'{concept}': every candidate rejected as a variant", "STRUCTURAL", concept, code="tag.all_variants_rejected")
    if latest_period is None:
        latest_period, basis = (filer_latest_period(facts, cutoff),
                                "derived from the filer's own facts")
    else:
        basis = "supplied by the caller"
    s["latest_period"] = str(latest_period)
    s["staleness_basis"] = basis
    s["as_of"] = cutoff
    if (_d(str(latest_period)[:10]) - _d(s["latest_end"])).days > 400:
        raise SourcingRaise(
            f"'{concept}' stitched series stops at {s['latest_end']} against a latest "
            f"reported period of {latest_period} ({basis}) — source it elsewhere",
            "STRUCTURAL", concept, code="tag.series_stale")
    return s


# --------------------------------------------------------------------- RC1

def derive_quarters(series):
    """Complete quarterly series from a flow concept's periods.

    Any period P is decomposable as P_long minus P_short where the two share a start
    and P_short ends the day before P begins. That single rule recovers Q4 from
    (FY, 9M-YTD), Q3 from (9M, H1), Q2 from (H1, Q1) — and any quarter an issuer
    happens not to tag.

    Returns dict(quarters, direct, derived, checked, mismatches) where `quarters` maps
    (start, end) -> value and every entry is quarter-length.
    """
    direct = {k: v for k, v in series.items()
              if k[0] and QTR_MIN <= (_d(k[1]) - _d(k[0])).days <= QTR_MAX}

    by_start = defaultdict(list)
    for (s, e), v in series.items():
        if s:
            by_start[s].append((e, v))

    derived, checked, mismatches = {}, 0, []
    # `elif k not in derived: derived[k] = val` STOOD BELOW, SO THE FIRST DERIVATION OF A
    # QUARTER WON AND THE SECOND WAS DROPPED WITHOUT A WORD (P9.30). The "free correctness
    # gate" beside it only ever compares a derived quarter against a TAGGED one, and two
    # generations whose period STARTS differ by a day -- the shape stitch()'s own note at the
    # variant test says survives into `series` -- both reach 9M and FY, so the Q4 residual is
    # derivable twice, from two different pairs, under the IDENTICAL (q_start, e_long) key.
    # Measured: candidates 250.0 and 300.0, 250.0 returned because it was serialised first,
    # mismatches [], stitch rejected [], quarterly() silent, and a TTM 5% below the other
    # derivation's. quarterly()'s P5.1 duplicate-END collapse cannot see it either, because
    # there is only ONE key. Every candidate is kept now and the disagreement is what raises:
    # nothing here can choose between two subtractions of the filer's own tagged periods, and
    # Q4 derivation is 41% of every raise in the harvest.
    candidates = defaultdict(list)
    for s, ends in by_start.items():
        ends.sort()
        for i in range(len(ends)):
            for j in range(i + 1, len(ends)):
                e_short, v_short = ends[i]
                e_long, v_long = ends[j]
                q_start = (_d(e_short) + _dt.timedelta(days=1)).isoformat()
                n = (_d(e_long) - _d(q_start)).days + 1
                if not (QTR_MIN <= n <= QTR_MAX):
                    continue
                k, val = (q_start, e_long), v_long - v_short
                if k in direct:                     # free correctness gate
                    checked += 1
                    a = direct[k]
                    if abs(a - val) > OVERLAP_TOL * max(abs(a), abs(val), 1.0):
                        mismatches.append((k, a, val))
                else:
                    candidates[k].append(((s, e_short, e_long), val))

    ambiguous = []
    for k, cands in candidates.items():
        vals = [v for _, v in cands]
        if max(vals) - min(vals) > OVERLAP_TOL * max(max(map(abs, vals)), 1.0):
            ambiguous.append((k, sorted(cands)))
        derived[k] = vals[0]
    if ambiguous:
        k, cands = ambiguous[0]
        raise SourcingRaise(
            f"{len(ambiguous)} quarter(s) are derivable more than one way and the "
            f"derivations disagree — {k[0]}..{k[1]} comes to "
            f"{[round(v, 4) for _, v in cands]} from the period pairs "
            f"{[p for p, _ in cands]}. The issuer tags no discrete quarter here, so nothing "
            f"in this module may choose between two subtractions of its own reported "
            f"periods; the first one serialised used to win silently and move the TTM "
            f"denominator by the difference. Resolve the overlapping period generations "
            f"(stitch()'s variant test cannot see a one-day start shift) before deriving",
            "STRUCTURAL", None, code="quarters.derivation_ambiguous")

    quarters = dict(derived)
    quarters.update(direct)                          # a tagged quarter always wins
    # `direct_keys` is returned as well as the count because quarterly() has to know
    # WHICH entry is the issuer's own tagged quarter when two rows share an end date
    # (P5.1); a count cannot answer that and the caller had no other way to ask.
    return dict(quarters=dict(sorted(quarters.items(), key=lambda kv: kv[0][1])),
                direct=len(direct), derived=len(derived), direct_keys=set(direct),
                checked=checked, mismatches=mismatches)


ANNUAL_BRIDGE_TOL = 0.02      # a subtotal bridge must reproduce the tagged years this closely


def annual_tag_discontinued(series, concept):
    """`annual.tag_discontinued` — the third over-coarse code, split out (v40, PPG).

    A DISTINCT ROOT CAUSE from `tag.none_found` (the tag is found, richly) and from
    `quarters.insufficient` (there are plenty of quarters). The shape is: an issuer tags a
    flow concept at QUARTERLY and YTD frequency and STOPS TAGGING IT ANNUALLY, so the Q4
    residual — which is FY minus 9M-YTD — has no minuend and cannot be derived at all.

    PPG is the worked case. Its last annual `OperatingIncomeLoss` row is FY2023, filed
    2024-02-15; the FY2024 and FY2025 10-Ks tag no annual operating income, so every Q4
    from 2024 on is unrecoverable and the quarterly series carries 182-day holes.

    THE OBVIOUS REPAIR IS A SUBTOTAL BRIDGE, AND ON PPG IT FAILS ITS OWN CERTIFICATION.
    `EBIT = pre-tax income + interest expense - interest income - other non-operating`
    reproduces the tagged years to between 8.8% and 63.1%, mean 26.4%, across FOURTEEN
    overlapping fiscal years — because the issuer routes restructuring, impairment and
    pension items between the two subtotals without tagging them separately. **A bridge
    that cannot reproduce the years where BOTH sides exist may not be used for the years
    where only one does**, and that is the whole rule: certify on the overlap or refuse.
    Promoted without the overlap check, this bridge would have fed a 26%-wrong EBIT series
    straight into the year-1 anchor and the terminal margin.
    """
    # IT RETURNED THIS SourcingRaise INSTEAD OF RAISING IT (P5.14). A returned exception is
    # an ordinary truthy object: a call site written the way the docstring reads —
    # `annual_tag_discontinued(series, concept)` on the branch it describes — would have
    # constructed the stop, discarded it and CARRIED ON past the very gate this function
    # exists to be, with the Q4 hole still in the series. It was harmless only because
    # nothing calls it yet, which is exactly how a latent defect ships. It raises now, and
    # the raise is what its own docstring has always described.
    raise SourcingRaise(
        f"'{concept}': the issuer tags this concept quarterly and year-to-date but stopped "
        f"tagging it ANNUALLY, so the Q4 residual has no minuend. A subtotal bridge may "
        f"substitute ONLY where it reproduces every overlapping tagged year to within "
        f"{ANNUAL_BRIDGE_TOL:.0%}; otherwise the concept's annual series ends here",
        "STRUCTURAL", concept, code="annual.tag_discontinued")


def certify_annual_bridge(tagged, bridged, tol=ANNUAL_BRIDGE_TOL):
    """Select, then verify. Returns (ok, worst, n) over the years where both exist."""
    common = sorted(set(tagged) & set(bridged))
    if len(common) < 3:
        return False, None, len(common)
    errs = [abs(bridged[k] - tagged[k]) / abs(tagged[k]) for k in common if tagged[k]]
    worst = max(errs) if errs else None
    return (worst is not None and worst <= tol), worst, len(common)


def quarterly(facts, concept, latest_period=None, need=8, *, as_of=None):
    """The pipeline entry point: stitched, derived, contiguity-checked quarters.

    `as_of` is REQUIRED (P10.21). This is 217b's named route to a discrete quarter, and it
    used to take the whole payload: an 8-quarter EPV window anchored days before a 10-K
    landed was handed that 10-K's quarters, and its values were the latest restatement rather
    than the numbers as filed.
    """
    s = stitched_or_raise(facts, concept, latest_period, as_of=as_of)
    q = derive_quarters(s["series"])
    # A derived quarter contradicting a tagged one is a NOTE, not a stop. The tagged
    # value always wins, and the usual cause is a restatement (originally-filed vs
    # recast), which is information, not an error. Raising on it stopped 5 of 10 names
    # in the first run for no good reason.

    # ONE ENTRY PER END DATE, DECIDED HERE (P5.1). `series` can carry TWO rows describing
    # the same quarter whose STARTS differ by a day: stitch()'s variant test compares exact
    # (start, end) keys, so a one-day start shift is never "shared", nothing is rejected and
    # stitch() reports `rejected: []`. Both survived into `quarters`, and the contiguity
    # gate below could not see it either, because that gate measures the gap between
    # consecutive ENDS and a duplicated end is a 0-DAY GAP, which passes. The observed
    # shape was a `tail` of 8 rows carrying only 6 DISTINCT ENDS
    # ([..., 2026-09-30, 2026-12-31, 2026-12-31]), so `sum(tail[-4:])` covered THREE
    # quarters and was published as a full-value TTM — an understated denominator wearing a
    # full year's label, in the series every valuation is built on.
    #
    # The tagged (direct) row wins the collapse because it is the issuer's own quarterly
    # fact; the loser is a derived residual, which is a subtraction of two OTHER periods and
    # is precisely the thing a re-cut boundary moves. Where both survivors are TAGGED the
    # filer's own facts disagree about where the quarter began and nothing here may pick —
    # that RAISES, with the owning tags named, because a silent choice between two tagged
    # generations is the failure this module exists to eliminate.
    by_end = {}
    for k in q["quarters"]:
        by_end.setdefault(k[1], []).append(k)
    dupes = {e: sorted(v) for e, v in by_end.items() if len(v) > 1}
    collapsed, unresolved = {}, []
    for e, keys in sorted(by_end.items()):
        pick = [k for k in keys if k in q["direct_keys"]] or keys
        if len(pick) > 1:
            unresolved.append((e, sorted(pick)))
            continue
        collapsed[pick[0]] = q["quarters"][pick[0]]
    if unresolved:
        e, keys = unresolved[0]
        raise SourcingRaise(
            f"'{concept}': {len(unresolved)} quarter end(s) are reported by more than one "
            f"TAGGED period and the duplicate cannot be resolved — {e} is tagged as both "
            f"{keys} (values {[q['quarters'][k] for k in keys]}, tags "
            f"{sorted({s['owner'].get(k, '?') for k in keys})}). Two tagged quarters ending "
            f"the same day disagree about where the quarter began; choose the generation to "
            f"keep before this series is summed — a TTM over the tail would count one "
            f"quarter twice and drop another",
            "STRUCTURAL", concept, code="quarters.duplicate_end")

    ks = sorted(collapsed, key=lambda k: k[1])
    if len(ks) < need:
        raise SourcingRaise(
            f"'{concept}': only {len(ks)} quarters after derivation, need {need}"
            + (f" ({len(q['quarters'])} rows collapsed to {len(ks)} distinct quarter ends; "
               f"duplicated ends {sorted(dupes)})" if dupes else ""),
            "STRUCTURAL", concept, code="quarters.insufficient")
    tail = ks[-need:]
    gaps = [(_d(tail[i + 1][1]) - _d(tail[i][1])).days for i in range(len(tail) - 1)]
    if gaps and max(gaps) > 130:
        raise SourcingRaise(
            f"'{concept}': the last {need} quarters are not contiguous "
            f"(max gap {max(gaps)}d) even after derivation",
            "STRUCTURAL", concept, code="quarters.not_contiguous")
    # A 0-day gap can no longer occur — the collapse above guarantees distinct ends — but
    # the assertion is cheap and it is the invariant `tail` is sliced and summed under.
    if len({e for _, e in tail}) != len(tail):
        raise SourcingRaise(
            f"'{concept}': the {need}-quarter tail still carries a duplicate end "
            f"{sorted(e for _, e in tail)} after collapse",
            "STRUCTURAL", concept, code="quarters.duplicate_end")
    return dict(quarters=collapsed, tail=tail, meta=q, stitch=s, collapsed_ends=dupes)


def annual(facts, concept, latest_period=None, *, as_of=None):
    """Full-year periods from the stitched series. `as_of` is REQUIRED (P10.21)."""
    s = stitched_or_raise(facts, concept, latest_period, as_of=as_of)
    fy = {k: v for k, v in s["series"].items()
          if k[0] and FY_MIN <= (_d(k[1]) - _d(k[0])).days <= FY_MAX}
    return dict(fy=dict(sorted(fy.items(), key=lambda kv: kv[0][1])), stitch=s)


# --------------------------------------------------------------------- RC3a/RC3b

# RC3a — the candidate table was incomplete, which is a SEPARATE defect from the
# stop-at-first-hit bug and was hidden behind it. TSCO and JNJ carry their pre-2018
# revenue under SalesRevenueGoodsNet, which `xbrl.CONCEPTS` never listed, so stitching
# alone changed nothing for them. Found by building the fix, not by the harvest.
EXTRA_CANDIDATES = {
    "revenue": ["SalesRevenueGoodsNet", "SalesRevenueServicesNet",
                "RevenuesNetOfInterestExpense", "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "ebit":    ["OperatingIncomeLossFromContinuingOperations"],
    "capex":   ["PaymentsToAcquireProductiveAssets", "PaymentsToAcquirePropertyPlantAndEquipment"],
    "cash":    ["CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"],
    "debt":    ["LongTermDebtAndCapitalLeaseObligations", "LongTermDebtNoncurrent"],
}

# RC3b — a concept the issuer genuinely does NOT PRESENT. This is not a tag-name
# variation and no candidate list reaches it: CASY and ADP publish no operating-income
# subtotal at all, and RKT (a mortgage originator) has no operating-income concept
# because the presentation does not have one. Deriving EBIT from pretax income plus
# interest is a MODELLING choice, so it is performed only when it can be done from
# tagged facts, and it is stamped DERIVED so a reader never mistakes it for reported.
_PRETAX = ["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
           "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"]
# Widened after the out-of-sample run: CVX tags InterestExpenseDebt, PGR the same, NKE
# InterestIncomeExpenseNonoperatingNet. All three were reported as "the issuer does not
# present an operating result" when in fact the pipeline just did not know the tag name.
# Gross-expense names first, then net names — the basis is stamped by ebit_series().
_INTEREST = ["InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt",
             "InterestAndDebtExpense", "InterestExpenseBorrowings", "InterestCostsIncurred",
             "InterestIncomeExpenseNet", "InterestIncomeExpenseNonoperatingNet"]
_INTEREST_NET = {"InterestIncomeExpenseNet", "InterestIncomeExpenseNonoperatingNet"}


def _raw(facts, tags, cutoff, unit="USD"):
    # SAME WALL AS stitch() (P10.21). This walk built `out[(start, end)] = x["val"]` over
    # every fact with no filed filter and last write winning, and it feeds the DERIVED EBIT
    # branch — the population with no tagged operating result, i.e. the one with nothing to
    # check the answer against. Flow facts only: an instant has no start and EBIT is a flow.
    t = facts.get("facts", facts)
    for tag in tags:
        for tax in t:
            if tag in t[tax] and unit in t[tax][tag]["units"]:
                out = {k: v for k, (_fl, v) in _as_filed(t[tax][tag]["units"][unit],
                                                         cutoff, tag).items() if k[0]}
                if out:
                    return tag, out
    return None, {}


# THE ONLY TWO REPORTED-BRANCH FAILURES THE DERIVATION MAY ANSWER (v78 / P11.129). `except
# SourcingRaise` with no code test stood at the head of ebit_series, so EVERY refusal the
# strict reader made was answered with the pretax-plus-interest bridge — including
# tag.unit_ambiguous, whose own message asks the CALLER to name the unit the concept is
# measured in, and which the derivation answers by discarding the tag. `tag.none_found` is
# RC3b, the issuer that presents no operating-income subtotal at all (CASY, ADP, RKT), and
# `tag.series_stale` is the PPG shape this module documents in annual_tag_discontinued: the
# annual tag was discontinued but the history exists, which is exactly the population the
# overlap certification is defined on. Every other code — a two-unit tag, a cross-unit blend,
# an undated fact, a same-day restatement, a candidate list wholly rejected as variants — is
# a question about which facts to read, and doctrine 217b says a raise is REPORTED, never
# hand-sourced around. Those re-raise unchanged, carrying their own code.
_EBIT_DERIVABLE_FROM = ("tag.none_found", "tag.series_stale")


def ebit_series(facts, latest_period=None, net_interest_sign=None, *, as_of=None):
    """EBIT, reported where the issuer presents it and DERIVED where it does not.

    `net_interest_sign` is the PROMOTION SOCKET for P5.3 (see the net branch below):
    +1 where the issuer's net-interest tag carries a net EXPENSE, -1 where it carries net
    INCOME (the taxonomy's own credit-balance convention). It is never guessed, and it is
    only consulted where the sign cannot be certified against the issuer's own tagged
    operating result.

    v78 / P11.129: the reported branch's handler CAUGHT EVERY SourcingRaise AND ANSWERED IT
    WITH THE BRIDGE, the gross-interest bridge was never certified even where the issuer's own
    tagged operating result sat in the payload, and the derived series ran no staleness gate
    at all. Measured: on a filer whose operating-income tag carries two units the strict
    reader raised tag.unit_ambiguous and this function published 1140.0 against a reported
    1540.0 for the same year — -26.0%, certification not performed, in the series that feeds
    the year-1 anchor and the terminal margin. All three limbs are gated below.
    """
    cutoff = as_of_str(as_of, "primitives.ebit_series")
    try:
        s = stitched_or_raise(facts, "ebit", latest_period, as_of=cutoff)
        return dict(series=s["series"], basis="REPORTED", tags=s["tags_used"], stitch=s)
    except SourcingRaise as first:
        if first.code not in _EBIT_DERIVABLE_FROM:
            raise
        # THE TAGGED OPERATING RESULT, READ ONCE AND USED BY BOTH BRANCHES. `except
        # SourcingRaise: tagged = {}` stood further down and served the net branch alone, so
        # the gross branch returned an uncertified bridge even on the PPG shape, where five
        # tagged years are sitting right there to certify it against. Where the reported
        # branch failed on staleness the stitch itself SUCCEEDED — stitched_or_raise stitches
        # first and tests the staleness of the result — so the tagged series is available and
        # is not swallowed; where it failed on tag.none_found there is no tagged series and
        # the overlap is empty, which certify_annual_bridge already reports as n=0.
        tagged = (stitch(facts, "ebit", as_of=cutoff)["series"]
                  if first.code == "tag.series_stale" else {})
        pt, pre = _raw(facts, _PRETAX, cutoff)
        it, inte = _raw(facts, _INTEREST, cutoff)
        if not pre or not inte:
            raise SourcingRaise(
                f"no operating-income concept and no pretax+interest derivation path "
                f"(pretax={bool(pre)}, interest={bool(inte)}) — the issuer does not present "
                f"an operating result. Original: {first.reason}",
                "JUDGMENT", "ebit", code="ebit.not_presented")       # a presentation this framework may not fit
        common = set(pre) & set(inte)
        if not common:
            raise SourcingRaise(
                f"pretax ({pt}) and interest ({it}) share no period — cannot derive EBIT",
                "STRUCTURAL", "ebit", code="ebit.derivation_no_overlap")

        # THE DERIVED SERIES RAN NO STALENESS GATE AT ALL (v78 / P11.129, limb two). The
        # reported branch is gated by stitched_or_raise on exactly this test, and the
        # derivation — the branch with NOTHING to check its answer against, which is why RC3b
        # stamps it DERIVED — was returned unexamined: measured, a filer whose latest reported
        # period is 2026-12-31 got a derived series stopping at 2018-12-31, eight years short,
        # with no raise, where the strict reader raises tag.series_stale. It is run on every
        # return path below because all three publish the same period keys, and against the
        # same 400-day bound and the same caller-or-derived basis stitched_or_raise uses, so
        # one branch of this function cannot be staler than the other.
        derived_end = max(e for _, e in common)
        stale_against, stale_basis = ((latest_period, "supplied by the caller")
                                      if latest_period is not None else
                                      (filer_latest_period(facts, cutoff),
                                       "derived from the filer's own facts"))
        if (_d(str(stale_against)[:10]) - _d(derived_end)).days > 400:
            raise SourcingRaise(
                f"the DERIVED EBIT series (pretax {pt} + interest {it}) stops at "
                f"{derived_end} against a latest reported period of {stale_against} "
                f"({stale_basis}) — the reported branch is gated on this test and the "
                f"derivation used to be returned without it. Source EBIT elsewhere for the "
                f"missing years, or state that this filer's EBIT ends there. Original: "
                f"{first.reason}",
                "STRUCTURAL", "ebit", code="tag.series_stale")

        if it not in _INTEREST_NET:
            # A gross-expense element is DEBIT-balance and unambiguous: a positive value is
            # an expense and EBIT = pretax + interest expense. The ARITHMETIC is unchanged and
            # deliberately so — the P5.3 defect below is specific to the NET names.
            #
            # WHAT WAS MISSING IS THE CERTIFICATION (v78 / P11.129, limb one). This branch
            # returned the bridge the moment the reported branch failed for any reason, and
            # never once compared it against a tagged operating result even where one was in
            # the payload — measured, 1140.0 published against a reported 1540.0 for the same
            # year, -26.0%, the same order as the 8.8-63.1% PPG errors that
            # annual_tag_discontinued() says disqualify this bridge outright. It states this
            # module's standing rule in full: a bridge that cannot reproduce the years where
            # BOTH sides exist may not be used for the years where only one does — certify on
            # the overlap or refuse. So where the issuer tagged an operating result over three
            # or more of the derived periods the bridge is certified against them and a miss
            # REFUSES; where no such overlap exists (RC3b — CASY, ADP, RKT present no
            # operating subtotal at all) there is nothing to certify against, which is the
            # population this derivation was written for, and the basis says so in as many
            # words instead of leaving a reader to assume it was checked.
            gross = {k: pre[k] + inte[k] for k in common}
            ok_g, worst_g, n_g = certify_annual_bridge(tagged, gross)
            if n_g >= 3 and not ok_g:
                raise SourcingRaise(
                    f"the pretax ({pt}) + gross interest ({it}) bridge does not reproduce "
                    f"this issuer's own tagged operating result: worst error "
                    f"{'n/a' if worst_g is None else format(worst_g, '.1%')} over {n_g} "
                    f"overlapping tagged period(s), against a tolerance of "
                    f"{ANNUAL_BRIDGE_TOL:.0%}. A bridge that cannot reproduce the years where "
                    f"both sides exist may not be used for the years where only one does, and "
                    f"this one used to be published uncertified whenever the reported branch "
                    f"raised for any reason at all. Read the reported series (its raise names "
                    f"what stopped it: {first.reason}), or state that this filer's EBIT may "
                    f"not be bridged",
                    "STRUCTURAL", "ebit", code="ebit.gross_bridge_uncertified")
            return dict(series=gross, sign=1,
                        basis=(f"DERIVED: pretax + gross interest ({it}) — "
                               + (f"CERTIFIED on {n_g} overlapping tagged period(s), worst "
                                  f"{worst_g:.2%}" if ok_g and worst_g is not None else
                                  f"certification NOT PERFORMED: {n_g} overlapping tagged "
                                  f"period(s), fewer than the 3 certify_annual_bridge needs")),
                        tags=[pt, it], stitch=None,
                        certified=dict(overlap=n_g, worst=worst_g, ok=ok_g))

        # THE NET BRANCH ADDED A NET FIGURE AS IF IT WERE A GROSS EXPENSE (P5.3).
        # `_INTEREST_NET` existed for exactly one purpose — to print the word 'NET' into the
        # basis string — while the arithmetic beneath it stayed `pre[k] + inte[k]`. The sign
        # was DETECTED and then never applied. On a filer tagging
        # InterestIncomeExpenseNonoperatingNet (NKE reaches this branch, per the candidate
        # note above) a pretax of 6000 against +300 of net interest returned EBIT 6300 where
        # the answer is 5700: the error is 2x net interest — 10.5% here — and it lands in
        # EBIT, which feeds the year-1 anchor AND the terminal margin.
        #
        # THE REPAIR IS NOT TO FLIP THE SIGN AND MOVE ON, and that decision is the whole
        # point of this block. By the taxonomy these elements are CREDIT-balance, so a
        # positive value is net interest INCOME and the term subtracts. But issuers
        # demonstrably tag a net EXPENSE positive under the same element, and this branch is
        # reached ONLY when the filer presents no operating-income subtotal at all — which
        # is exactly the population where nothing is available to check the assumption
        # against. A guessed sign is wrong by 2x net interest in whichever direction it
        # missed, silently, in a scored input; swapping one unverified convention for
        # another is not a fix. So this module's own standing rule applies, the one
        # annual_tag_discontinued() states in full: CERTIFY ON THE OVERLAP OR REFUSE. Where
        # the issuer tagged an operating result for any three periods the derivation also
        # covers — the PPG shape, where the ANNUAL tag was discontinued but history exists —
        # both candidate signs are run against those tagged years and the one that
        # reproduces them wins, using certify_annual_bridge() unchanged. Where no such
        # overlap exists it RAISES with a code the handler can classify, and
        # `net_interest_sign` is where a human's reading of the income statement is promoted
        # back in. Refusing costs an EBIT series on filers that never had a verifiable one;
        # guessing costs a 2x-net-interest error on every filer in the class, unlabelled.
        plus = {k: pre[k] + inte[k] for k in common}
        minus = {k: pre[k] - inte[k] for k in common}
        if net_interest_sign is not None:
            if net_interest_sign not in (1, -1):
                raise SourcingRaise(
                    f"net_interest_sign must be +1 (the tag carries a net EXPENSE) or -1 "
                    f"(net INCOME), not {net_interest_sign!r}",
                    "STRUCTURAL", "ebit", code="ebit.net_interest_sign_invalid")
            return dict(series=plus if net_interest_sign == 1 else minus,
                        sign=net_interest_sign,
                        basis=f"DERIVED: pretax {'+' if net_interest_sign == 1 else '-'} NET "
                              f"interest ({it}) — sign SUPPLIED by the caller, not certified "
                              f"against a tagged operating result",
                        tags=[pt, it], stitch=None)
        # `try: tagged = stitch(...) except SourcingRaise: tagged = {}` STOOD HERE (v78 /
        # P11.129), and the swallow it carried stood with it. `tagged` is read once at the
        # head of this handler, where the reported branch's own code says whether a tagged
        # series exists, and the gross branch above certifies against that same object rather
        # than against nothing at all.
        ok_p, worst_p, n_ov = certify_annual_bridge(tagged, plus)
        ok_m, worst_m, _ = certify_annual_bridge(tagged, minus)
        if ok_p or ok_m:
            # Both can certify only where 2x the net-interest term is itself inside
            # ANNUAL_BRIDGE_TOL, i.e. the term is immaterial at the tolerance that certified
            # it. The closer fit is taken and BOTH errors are printed, so the choice is
            # auditable from the basis string rather than invisible.
            sign = 1 if (ok_p and (not ok_m or worst_p <= worst_m)) else -1
            worst = worst_p if sign == 1 else worst_m
            other = worst_m if sign == 1 else worst_p
            return dict(series=plus if sign == 1 else minus, sign=sign,
                        basis=(f"DERIVED: pretax {'+' if sign == 1 else '-'} NET interest "
                               f"({it}) — sign CERTIFIED on {n_ov} overlapping tagged "
                               f"period(s), worst {worst:.2%}; the rejected sign was worst "
                               f"{'n/a' if other is None else format(other, '.2%')}"),
                        tags=[pt, it], stitch=None,
                        certified=dict(overlap=n_ov, worst_plus=worst_p, worst_minus=worst_m))
        raise SourcingRaise(
            f"'{it}' is a NET interest element (credit-balance: a positive value is net "
            f"interest INCOME, so the term SUBTRACTS), and its sign cannot be certified "
            f"against this issuer's own tagged operating result — {n_ov} overlapping "
            f"period(s), worst error "
            f"{'n/a' if worst_p is None else format(worst_p, '.1%')} adding it and "
            f"{'n/a' if worst_m is None else format(worst_m, '.1%')} subtracting it, against "
            f"a tolerance of {ANNUAL_BRIDGE_TOL:.0%}. Adding a net figure as a gross expense "
            f"is wrong by 2x net interest and EBIT feeds the year-1 anchor and the terminal "
            f"margin, so it is not guessed here: read the convention off the face of the "
            f"issuer's income statement and pass net_interest_sign=+1 (net EXPENSE) or -1 "
            f"(net INCOME). Original: {first.reason}",
            "STRUCTURAL", "ebit", code="ebit.net_interest_sign_unverified")


# --------------------------------------------------------------------- RC4

# RC4 · SPLITS. The raw close series breaks across a split: a 2:1 prints as a -50%
# single day and `split_guard` raises on it. The harvest counted 11 names here and I
# initially read it as "share-count steps", which was WRONG in an instructive way: a
# merger or a secondary moves the share count without creating any price discontinuity,
# so a share-count step is not by itself a price-series problem. The right question is
# narrower — did the issuer SPLIT? — and the answer is TAGGED:
#
#   ODFL  StockholdersEquityNoteStockSplitConversionRatio1  1.5 (2012, 2020, ...)
#   FAST  ...                                                 2 (2011, 2019, 2025)
#   ORLY  ...                                                15 (2025)
#   LIN / WSO / POOL                                       no tag — they never split
#
# So RC4 is a lookup joined to the price series: the TAG says what the factor was, the
# price gap says when it took effect. Rule 216's severance is then left to handle what
# remains — a gap with no split behind it, which is the spin/distribution case.
SPLIT_TAGS = ["StockholdersEquityNoteStockSplitConversionRatio1",
              "StockholdersEquityNoteStockSplitConversionRatio",
              "StockholdersEquityNoteStockSplit"]


def _filed_or_raise(x, tag, what):
    """The filing date of one XBRL fact. REQUIRED — never `x.get("filed", "")` (P9.38).

    The filed-date lattice is the only instrument per_share_normalized() is allowed to use
    (a ratio between periods cannot separate a split from a real earnings move — the
    CAT/FAST lesson), and an empty string silently disabled it: `if fl and first_filed and
    fl < first_filed` is False for every period the moment either side is missing, so the
    factor stayed 1.0, `applied` came back empty and the record reported normalized: False
    — INDISTINGUISHABLE from a filer that needed no normalisation. Measured on the real FAST
    companyfacts: as shipped, normalized=True and 96 periods rescaled; with `filed` stripped
    from the three tagged 2:1 split facts, normalized=False and 0 rescaled, silently. All
    2599 facts across the seven shipped fixtures carry a filing date, so this raises only
    where the lattice really cannot be built.
    """
    fl = x.get("filed")
    if not fl:
        raise SourcingRaise(
            f"a {tag} fact ({what}) carries no `filed` date, so it cannot be placed on the "
            f"filed-date lattice — and that lattice is the only instrument this module may "
            f"use to tell a restated per-share value from an as-filed one. Without it the "
            f"rescale test is False for every period and the series comes back unnormalized "
            f"and stamped as if it needed no normalisation. Re-fetch companyfacts, which "
            f"carries `filed` on every fact, or state that this filer's EPS series may not "
            f"back rule 40c",
            "STRUCTURAL", tag, code="per_share.fact_undated")
    return fl


def split_events(facts, *, as_of=None):
    """Every tagged split ratio, deduplicated, as [(disclosed_end, factor, first_filed)].

    `as_of` IS REQUIRED, AND IT IS WHY P10.9 IS BLOCKING. A split the filer had not yet
    disclosed on the analysis date is not a split that had happened: the market, the price
    series and every filing are on the pre-split convention until the ex-date. This function
    returned EVERY tagged ratio in the payload, including ones whose first filing post-dated
    the caller's own as-of date by years, and per_share_normalized() then rescaled the whole
    reported history through them. Measured on the shipped FAST payload: the 2:1 whose FIRST
    FILING is 2025-07-17 was applied to an FY2022 EPS fact filed 2025-02-06, returning 0.945
    where the number on file at any as-of before the 2025-05-21 ex-date is 1.89 — exactly
    half. A split whose first filing is after the as-of date is now not in the lattice.
    """
    cutoff = as_of_str(as_of, "primitives.split_events")
    t = facts.get("facts", facts)
    out = {}
    for tax, tags in t.items():
        for tag in SPLIT_TAGS:
            if tag not in tags:
                continue
            for unit, pts in tags[tag]["units"].items():
                for x in pts:
                    if x.get("end") and x.get("val") and float(x["val"]) not in (0, 1):
                        k = (x["end"], round(float(x["val"]), 4))
                        # `fl = x.get("filed", "")` and `if k not in out or (fl and ...)`
                        # stood here (P9.38): an undated split fact was recorded with an
                        # EMPTY first-filing date, which every downstream lattice test then
                        # read as "no constraint" and skipped. It raises now.
                        fl = _filed_or_raise(x, tag, f"split {k[1]}:1 disclosed {k[0]}")
                        if fl > cutoff:
                            continue                 # not yet disclosed on the as-of date
                        if k not in out or fl < out[k]:
                            out[k] = fl              # EARLIEST filing of this split fact
    return [(e, f, out[(e, f)]) for (e, f) in sorted(out)]


def locate_and_adjust_splits(dates, px, facts, window_days=200, *, as_of=None):
    """Split-adjust a RAW close series using tagged ratios.

    `as_of` is REQUIRED and passed straight to split_events (P10.9): a price series that
    stops at the analysis date carries no gap for a split the filer discloses afterwards,
    so an unfiltered lattice raised price.split_gap_not_located on every backtest that ran
    before a split — a refusal in the right direction, but for the wrong reason and on a
    series that needed no adjustment at all.

    For each tagged factor, find the single day whose price gap best matches 1/factor
    within `window_days` of the disclosure, then scale everything before it. Returns
    the adjusted series plus a provenance record. A tagged split whose gap cannot be
    located RAISES — silently skipping it would leave a fake -50% in the series.
    """
    import bisect
    ev = split_events(facts, as_of=as_of)
    if not ev:
        return dates, px, dict(splits=[], adjusted=False)
    adj = list(px)
    applied = []
    for disclosed, factor, _fl in ev:
        target = 1.0 / factor
        d0 = _d(disclosed)
        best, best_err = None, 0.08          # the gap must be within 8% of 1/factor
        for i in range(1, len(dates)):
            if abs((dates[i] - d0).days) > window_days:
                continue
            r = adj[i] / adj[i - 1]
            err = abs(r - target) / target
            if err < best_err:
                best, best_err = i, err
        if best is None:
            raise SourcingRaise(
                f"split {factor}:1 disclosed ~{disclosed} but no matching price gap within "
                f"{window_days}d — the series cannot be safely adjusted", "STRUCTURAL", "price", code="price.split_gap_not_located")
        for i in range(best):
            adj[i] /= factor
        applied.append(dict(factor=factor, ex_date=str(dates[best]),
                            disclosed=disclosed, gap_error=round(best_err, 4)))
    return dates, adj, dict(splits=applied, adjusted=True)


# --------------------------------------------------------------------- RC5

# RC5 · FISCAL CALENDAR. 11 of 33 names are not calendar-year filers, and the probe
# treated that as a blocker. Most of it is not: the 10-year mean margin and the TTM
# margin are computed from PERIODS and never cared what month the year ends. Exactly
# one object needs the calendar — rule 207b's NTM day-count straddle, which needs the
# NEXT fiscal year end after the analysis date. That is derivable from the filer's own
# reported period ends, including for 52/53-week filers whose year-end DRIFTS (TSCO
# 1228, JNJ 0103) and which no MMDD field can describe.
def _modal_gap(gaps, ends):
    """The modal spacing of the filer's annual ends, or a REFUSAL where it is tied.

    `modal = max(set(gaps), key=gaps.count)` STOOD AT THE CALL SITE (P10.12), and max() over
    a SET returns the first element of the iteration order at the maximum, so a tie is broken
    by the set's internal layout and not by anything about the filer. This function admits as
    few as three annual ends — TWO gaps — so any 52/53-week filer whose recorded window
    straddles one 53-week year yields a GUARANTEED tie. Measured on ends 2020-12-26 /
    2021-12-25 / 2022-12-31: gaps are [364, 371], list(set(gaps)) is [371, 364], the modal gap
    came back 371, and next_fy_end(as_of='2023-06-30') returned 2024-01-06 where 364 returns
    2023-12-30 — seven days, in rule 207b's NTM day-count straddle. This is the same
    max-over-a-set reduction as P10.10 in consensus.py; the rulebook states no tie-break for
    it, so a tie is a coded raise and never an invented precedence. Naming the ends in the
    message is what lets the caller widen the window, which is the actual repair.
    """
    counts = {}
    for g in gaps:
        counts[g] = counts.get(g, 0) + 1
    top = max(counts.values())
    modes = sorted(g for g, c in counts.items() if c == top)
    if len(modes) > 1:
        raise SourcingRaise(
            f"the filer's annual period gaps {gaps} have no single mode — {modes} all occur "
            f"{top} time(s), so the modal fiscal year length is decided by nothing in the "
            f"data (it used to be decided by set iteration order). A 52/53-week filer needs "
            f"a recorded window that does not straddle exactly one 53-week year: source more "
            f"annual periods, or state the fiscal convention. Recorded ends {ends}",
            "STRUCTURAL", "calendar", code="calendar.modal_gap_tied")
    return modes[0]


def fiscal_calendar(facts, concept="revenue", *, as_of=None):
    """Derive the filer's fiscal calendar from its actual reported annual periods.

    `as_of` is REQUIRED and threaded to annual() (P10.21): the calendar 207b's straddle is
    built from used to be read off every annual period in the payload, including years the
    filer had not reported on the analysis date.
    """
    a = annual(facts, concept, as_of=as_of)
    ends = sorted(k[1] for k in a["fy"])
    if len(ends) < 3:
        raise SourcingRaise(f"only {len(ends)} annual periods — cannot infer a fiscal calendar",
                            "STRUCTURAL", "calendar", code="calendar.insufficient_periods")
    gaps = [( _d(ends[i + 1]) - _d(ends[i]) ).days for i in range(len(ends) - 1)]
    modal = _modal_gap(gaps, ends)
    drifts = len({e[5:] for e in ends}) > 1          # 52/53-week filers move their MM-DD
    return dict(ends=ends, last=ends[-1], modal_gap=modal, weeks_52_53=drifts,
                calendar_year_end=ends[-1][5:] == "12-31" and not drifts)


NEXT_FY_GAP_DAYS = 400        # a 52/53-week year runs 371d; past ~400 the calendar has a hole


def next_fy_end(facts, as_of, concept="revenue"):
    """The first fiscal year end strictly after `as_of` — 207b's straddle argument.

    IT ONLY EVER PROJECTED FORWARD FROM THE FILER'S LATEST REPORTED YEAR END, AND NEVER
    READ THE ENDS IT ALREADY HAD (P5.4). The whole function was `while e <= a` walking
    forward from `cal["last"]`, so on any as-of date EARLIER than the latest reported year
    end the loop did not run at all and `cal["last"]` was returned unchanged — which is
    every backtest. With ten December fiscal years on file through FY2025,
    next_fy_end(facts, "2021-03-01") returned 2025-12-31 where the answer is 2021-12-31:
    four years of hindsight, in the one object rule 207b's NTM day-count straddle is built
    from. Downstream, f1_engine.ntm_weights rejects a span over 365 days with a bare
    ValueError carrying no `.code`, so interventions.Handler cannot classify it and the
    straddle is simply unbuildable for any backtest date before the latest filing.

    `cal["ends"]` held the right answer the whole time and was never consulted. The
    RECORDED ends are read first now — the filer's own reported fiscal year ends, which is
    also the only thing that is right for a 52/53-week filer whose MM-DD drifts — and
    forward projection is what happens ONLY when no recorded end qualifies, i.e. the as-of
    date sits inside the filer's newest, not-yet-reported year. The span guard is new for
    the same reason: a hole in the recorded calendar used to leave ntm_weights to fail
    unclassifiably, and it now raises here with a code, naming the two ends it sits between.
    """
    require_as_of(as_of, "primitives.next_fy_end")
    # THE AS-OF DATE IS PASSED DOWN NOW (P10.21). This function has had the parameter since
    # P5.4 and used it only to pick among ends the calendar had ALREADY been built from off
    # the whole payload — so a backtest's "recorded ends" included fiscal years the filer had
    # not yet filed, and its projection stepped off them.
    cal = fiscal_calendar(facts, concept, as_of=as_of)
    a = _d(str(as_of)[:10])
    recorded = sorted(e for e in cal["ends"] if _d(e) > a)
    if recorded:
        e, basis = _d(recorded[0]), "recorded"
    else:
        e, basis = _d(cal["last"]), "projected"
        step = _dt.timedelta(days=cal["modal_gap"] if cal["weeks_52_53"] else 365)
        guard = 0
        while e <= a:
            e = e + step
            guard += 1
            if guard > 12:
                raise SourcingRaise(f"could not project a fiscal year end past {as_of}", "STRUCTURAL", "calendar", code="calendar.projection_failed")
        if not cal["weeks_52_53"]:                    # snap a fixed-date filer to its own MM-DD
            mmdd = cal["last"][5:]
            try:
                e = _d(f"{e.year}-{mmdd}")
                if e <= a:
                    e = _d(f"{e.year + 1}-{mmdd}")
            except ValueError:
                pass
    if (e - a).days > NEXT_FY_GAP_DAYS:
        raise SourcingRaise(
            f"the first fiscal year end after {a} is {e} ({basis}), {(e - a).days}d away — "
            f"past {NEXT_FY_GAP_DAYS}d the filer's recorded calendar has a hole and 207b's "
            f"NTM straddle cannot be built from it (reported ends {cal['ends'][-6:]})",
            "STRUCTURAL", "calendar", code="calendar.next_fy_gap")
    return e.isoformat()


# --------------------------------------------------------------------- RC4 (real)

# RC4, as actually found. The framing I started with — "split-adjust the raw close
# series" — describes a problem that does not exist: the certified public feed is
# ALREADY split-adjusted. ORLY split 15:1 in June 2025 and the largest single-day move
# that week is -2.2%. (Note this is not what `public_px`'s docstring claims; it says
# "RAW CLOSE, unadjusted for dividends" and was certified on TMUS and PEG, neither of
# which split in the window, so the certification never tested a split.)
#
# The real defect is the mirror image, and it is dangerous. XBRL companyfacts carries
# BOTH split conventions for the same fiscal year — the as-originally-filed value and
# the restated one — and a naive read picks one arbitrarily:
#
#   ORLY  FY2024 diluted EPS tagged as BOTH 2.71 and 40.66   (factor 15.0)
#   FAST  FY2024                          1.00 and 2.00      (factor  2.0)
#   ODFL  FY2023                          5.63 and 11.26     (factor  1.5)
#
# Rule 40c divides a split-ADJUSTED price by exactly this series to build the realized-
# forward multiple whose trough sets the bear exit floor. A mixed-convention series is
# a 15x error on ORLY, silently, in a scored input. Nothing in the rulebook or the
# engine guards this today.
#
# The fix is deterministic: for each period take the fact from the LATEST FILING AS OF THE
# ANALYSIS DATE — the current convention on that date — and reconcile EPS x diluted shares to
# net income.
#
# "AS OF THE ANALYSIS DATE" IS P10.9, AND IT IS THE WHOLE OF THIS BLOCK'S CORRECTION. The
# entire per-share path took NO as_of at all: `if k not in best or filed > best[k][0]` resolved
# every period to the payload's LATEST FILING, full stop, and per_share_normalized() then
# rescaled the series through every tagged split whose first filing post-dated that period's
# own filing. The lattice was anchored on the newest filing in the payload rather than on the
# analysis date, so a backtest was handed a series expressed in a split convention that did not
# exist on its as-of date. The asymmetry was the tell: harvest/probe6.py called
# next_fy_end(facts, '2026-08-30') and per_share_or_raise(facts) in the same run.
#
#   FAST  FY2022 EPS 1.89 filed 2025-02-06, splits first filed 2012-04-20 / 2019-07-16 /
#         2025-07-17. Unfiltered the 2025 2:1 applies and the series says 0.945; at any as-of
#         before the 2025-05-21 ex-date the answer is 1.89.
#   ORLY  the 15x version. FY2020 23.53 -> 1.5687 and FY2019 17.88 -> 1.1920 on the 15:1 first
#         filed 2025-11-07. A 2021 price of ~560 over 1.5687 is a trailing P/E of 357 against
#         23.8 — the ORLY 15x error this module's header says it exists to eliminate, arrived
#         at from the other side.
# ---- AND ALL FOUR READERS OF THIS SERIES MUST READ THE SAME UNIT (v78 / P11.125) ---------
# `per_share` filtered on ONE unit (`unit not in tags[tag]["units"]: continue`) while
# `per_share_normalized`, `per_share_convention_check` and `per_share_or_raise`'s backstop
# each looped `for unit, pts in tags[tag]["units"].items()` and MERGED every unit into one
# latest-filed-wins dict. So the series that is published and the series the identity gate
# verifies were not the same series: measured on the shipped ORLY payload, which genuinely
# carries diluted EPS in two units (2 points in one, 121 in the other), at an as-of of
# 2011-01-01 per_share returns 2 periods and per_share_normalized returns 3 — the extra
# period was published at 1.4, per_share_or_raise returned without raising, and that period
# could not appear in the eps leg of per_share_identity at all, because the gate reads the
# single-unit view. A period the identity gate structurally cannot see is a period rule 40c's
# denominator carries unverified.
#
# This is the artefact P9.32 made stitch() REFUSE, on the stated ground that which series is
# meant is not implied by the data and is a question only the caller can answer; the per-share
# path never received that fix. It receives it here, in stitch's own shape: the named unit
# wins where the tag carries it, a tag carrying several units and not the named one is
# REFUSED with the counts in the message rather than merged, and a tag carrying one other unit
# contributes nothing — which reaches the caller as per_share.no_facts naming the unit asked
# for, not as a silent substitution of a unit nobody named.
def _per_share_pts(tags, tag, unit, where):
    """The fact list for ONE unit of `tag` in one taxonomy block, or None where there is none."""
    if tag not in tags:
        return None
    units = tags[tag]["units"]
    if unit in units:
        return units[unit]
    if len(units) > 1:
        raise SourcingRaise(
            f"{where}: tag {tag} carries facts in more than one unit "
            f"({ {u: len(v) for u, v in units.items()} }) and none of them is the {unit!r} "
            f"this reader was asked for, so which series is meant is not implied by the data "
            f"— the units used to be merged into one latest-filed-wins dict, which published "
            f"periods the accounting identity could not see. Pass unit= naming the unit this "
            f"per-share concept is measured in",
            "STRUCTURAL", tag, code="tag.unit_ambiguous")
    return None


def per_share(facts, tag="EarningsPerShareDiluted", unit="USD/shares", *, as_of=None):
    """Per-share series on ONE split convention: latest filing AS OF `as_of` wins, per period.

    `as_of` is REQUIRED (P10.9). `filed = x.get("filed", "")` also stood here — a silent
    default on the one field the whole convention argument turns on — and it is `_as_filed`'s
    coded refusal now.

    `unit` is the view the whole per-share path reads (v78 / P11.125): this function had the
    parameter and the three functions that publish and verify the same series did not.
    """
    cutoff = as_of_str(as_of, "primitives.per_share")
    t = facts.get("facts", facts)
    best = {}
    for tax, tags in t.items():
        pts = _per_share_pts(tags, tag, unit, "primitives.per_share")
        if pts is None:
            continue
        for k, fv in _as_filed(pts, cutoff, tag,
                               code="per_share.fact_undated").items():
            if not k[0]:                             # flows only; an EPS instant is meaningless
                continue
            if k not in best or fv[0] > best[k][0]:
                best[k] = fv
    if not best:
        raise SourcingRaise(
            f"no {tag} facts in {unit!r} FILED on or before {cutoff}", "STRUCTURAL", tag,
            code="per_share.no_facts")
    return {k: v for k, (f, v) in best.items()}


def per_share_convention_check(facts, tag="EarningsPerShareDiluted", unit="USD/shares", *,
                               as_of=None):
    """Report periods where companyfacts carries more than one split convention.

    `as_of` is REQUIRED (P10.9): a period looks "mixed" only because the payload carries both
    the as-filed and the restated value, and whether the restated one exists YET is exactly
    what the analysis date decides.

    `unit` is REQUIRED IN THE SAME SENSE (v78 / P11.125). `for unit, pts in
    tags[tag]["units"].items()` stood here, so this report merged every unit on the tag while
    per_share read one — two units that disagree are two conventions by construction, and this
    function's whole subject is periods carrying more than one convention. It reads the same
    single-unit view the published series and the identity gate do, and `unit_read` rides out
    with the receipt so a caller can see which one.
    """
    cutoff = as_of_str(as_of, "primitives.per_share_convention_check")
    t = facts.get("facts", facts)
    seen = {}
    for tax, tags in t.items():
        pts = _per_share_pts(tags, tag, unit, "primitives.per_share_convention_check")
        if pts is None:
            continue
        for x in pts:
            if x.get("start") and x.get("end"):
                fl = _filed_or_raise(x, tag, f"period {x['start']}..{x['end']}")
                if fl > cutoff or x["end"] > cutoff:
                    continue
                seen.setdefault((x["start"], x["end"]), set()).add(round(x["val"], 4))
    mixed = {k: sorted(v) for k, v in seen.items() if len(v) > 1
             and max(map(abs, v)) > 1.15 * min(map(abs, v))}
    return dict(periods_checked=len(seen), mixed=mixed, unit_read=unit,
                factors=sorted({round(max(map(abs, v)) / max(min(map(abs, v)), 1e-9), 2)
                                for v in mixed.values()}))


def per_share_normalized(facts, tag="EarningsPerShareDiluted", unit="USD/shares", *,
                         as_of=None):
    """One split convention across the WHOLE series, using FILED DATES — not ratios.

    First attempt used the ratio between consecutive years and matched it to a tagged
    split factor. That is the wrong instrument and the data said so immediately: it
    false-positived on CAT (a 3.96x EPS collapse in 2009 is a recession, not a split)
    and missed FAST (a real earnings decline superimposed on a 2:1 leaves a 1.87 ratio,
    outside tolerance). Real earnings changes ride on top of the factor, so the ratio
    can never identify it.

    The deterministic signal is the metadata: a fact FILED BEFORE a split is on the old
    convention, a fact filed after is on the new one. Both are in companyfacts. So for
    each period take the latest-filed fact and divide by the product of every split
    effective AFTER that filing date. No inference, no tolerance, no guessing.

    P10.9: AND "EVERY SPLIT" MEANT EVERY SPLIT IN THE PAYLOAD, ON A SERIES RESOLVED TO THE
    PAYLOAD'S NEWEST FILING, WITH NO AS-OF DATE ANYWHERE. Both ends of the lattice are cut on
    the analysis date now — split_events() drops a split the filer had not yet disclosed, and
    the fact taken for each period is the latest one FILED by then. FAST FY2022 comes back
    1.89 at any as-of before 2025-05-21's ex-date, where it used to come back 0.945 on every
    date including 2021.

    v78 / P11.125: AND IT MERGED EVERY UNIT ON THE TAG WHILE per_share() FILTERED ON ONE. This
    is the function that PUBLISHES the series, and the one that VERIFIES it reads the
    single-unit view, so any period reaching here from a second unit was published without the
    identity gate ever being able to see it. It takes the same `unit` parameter now.
    """
    cutoff = as_of_str(as_of, "primitives.per_share_normalized")
    t = facts.get("facts", facts)
    ev = split_events(facts, as_of=cutoff)        # [(context_end, factor, first_filed)]
    best = {}
    for tax, tags in t.items():
        # `fl = x.get("filed", "") if not ev` STOOD INSIDE A `for unit, pts in
        # tags[tag]["units"].items()` LOOP HERE (P9.38's residual, and P11.125's site). An
        # undated per-share fact both won the latest-filing comparison on the wrong evidence
        # and then sat out the rescale test below, which was guarded on the same truthiness —
        # and the `if ev` made the whole guard conditional on the filer having tagged a
        # split, so a filer with none was read on empty strings. The wall is not optional
        # and neither is the date: `_as_filed` refuses an undated fact whatever the
        # lattice looks like, and it cuts on the as-of date (P10.9). The UNIT was not
        # optional either and this loop was where the merge happened: v78 / P11.125.
        pts = _per_share_pts(tags, tag, unit, "primitives.per_share_normalized")
        if pts is None:
            continue
        for k, fv in _as_filed(pts, cutoff, tag,
                               code="per_share.fact_undated").items():
            if not k[0]:
                continue
            if k not in best or fv[0] > best[k][0]:
                best[k] = fv
    if not best:
        raise SourcingRaise(
            f"no {tag} facts in {unit!r} FILED on or before {cutoff}", "STRUCTURAL", tag,
            code="per_share.no_facts")

    series, applied = {}, []
    for k, (fl, v) in best.items():
        F = 1.0
        for _ctx, factor, first_filed in ev:
            # Compare against the split fact's FIRST FILING, not its context end. Both dates
            # are guaranteed non-empty above and in split_events(), so this is a comparison
            # and no longer `if fl and first_filed and ...` — a truthiness guard that turned
            # the whole normalisation into a silent no-op on an undated fact (P9.38).
            if fl < first_filed:
                F *= factor
        series[k] = v / F
        if F != 1.0:
            applied.append((k[1], fl, round(F, 3)))
    ann = {k: v for k, v in series.items()
           if FY_MIN <= (_d(k[1]) - _d(k[0])).days <= FY_MAX}
    return dict(series=series, annual=dict(sorted(ann.items(), key=lambda kv: kv[0][1])),
                applied=applied, factors=sorted({f for _, f, _ in ev}),
                normalized=bool(applied))


def per_share_or_raise(facts, tag="EarningsPerShareDiluted", unit="USD/shares", *, as_of=None):
    """Detect, normalize where the metadata settles it, RAISE where it does not.

    Per the exception-handler design: code detects reliably and hands the LLM a fully
    characterised problem (the tagged factor, the periods, the filing dates). It does
    not guess. A surviving break is exactly the kind of raise the handler exists for,
    and once its resolution is proven it gets promoted back into this function.

    `as_of` is REQUIRED and threaded to every limb below (P10.9). This is the function rule
    40c divides a split-adjusted price by, and it is the one harvest/probe6.py called with no
    date in the same run in which it called next_fy_end(facts, '2026-08-30').

    `unit` is REQUIRED IN EXACTLY THE SAME SENSE AND IS THREADED THE SAME WAY (v78 / P11.125).
    The normalizer, the identity gate and the unresolved-period backstop below were reading
    two different views of one tag — the gate one unit, the other two all of them merged — so
    this function could release a series carrying a period the gate had never tested.
    """
    cutoff = as_of_str(as_of, "primitives.per_share_or_raise")
    r = per_share_normalized(facts, tag, unit, as_of=cutoff)
    # The consecutive-year ratio check that stood here is DELETED. It is the exact
    # instrument this module's docstring bans — real earnings changes ride on top of
    # the factor — and it duly false-positived on AOS (a 0.648 ratio in 2009 tripping
    # the band around 1/1.5). Residual ambiguity is now surfaced by the filed-date
    # coverage itself: a period whose facts predate every split it should have been
    # restated through is reported, not guessed at.
    # The detector must not be the banned ratio instrument, and it must not be absent
    # either: deleting it outright turned ODFL and AOS from false-positive RAISES into
    # SILENT broken series, which is strictly worse. The safe instrument is the same
    # metadata the normalizer runs on. A period is UNRESOLVED when its latest filing
    # predates a split it should have been restated through and the normalizer did not
    # rescale it — no ratios, no tolerances, no inference from values.
    ev = split_events(facts, as_of=cutoff)
    # RUNS ON EVERY FILER, not only splitters: POOL carries a units defect and no split
    # at all, so a split-gated check would never have seen it.
    # PROMOTED 2026-08-30. This stood as an UNCONDITIONAL escalation on any filer with a
    # tagged split -- 5 escalations in 33 names -- because no deterministic test could
    # separate a repaired series from a broken one. per_share_identity() is that test:
    # EPS x diluted shares == net income, three facts about the SAME period, so a real
    # earnings change moves all three together and cannot masquerade as a split. The
    # blanket escalation is now conditional on a VERIFIED residual.
    #
    #   AOS   2 tagged residuals (2015 2:1, EPS restated, shares as filed)  ESCALATE
    #   FAST  1 tagged residual  (2018Q1, ratio 0.4955 vs tagged 2.0)       ESCALATE
    #   ODFL  identity holds across 95 periods                              RELEASE
    #   ORLY / CAT / LIN  identity holds  (CAT and LIN are the gate's zero-event controls)
    #
    # Note AOS: the deleted RATIO instrument false-positived on its 2009 earnings
    # collapse. The identity instrument ignores 2009 entirely and flags the real 2015
    # split. Same name, opposite verdicts, and this one is right.
    if True:
        # THE IDENTITY RAISE WAS SWALLOWED INTO `ident = None` AND THEN DEREFERENCED (P5.5).
        # The guard beneath it read `ident is None and ev` — a filer with a TAGGED SPLIT —
        # and the `not ev` branch fell straight through to `if ident["breaks"]`, which is
        # `TypeError: 'NoneType' object is not subscriptable` on any filer that has EPS
        # facts but no diluted-share tag and no net-income tag and no tagged split. A
        # TypeError carries no `.code`, so interventions.Handler logs it as `unclassified`,
        # it can never group with its own recurrences and it can never reach a promotion
        # threshold — the single failure mode SourcingRaise exists to prevent, reintroduced
        # by an except clause that discarded a perfectly good raise. The split gate was
        # wrong as well as incomplete: the identity is what verifies this series AT ALL, and
        # rule 40c divides a split-ADJUSTED price by it whether or not the filer ever split.
        # So the raise is UNCONDITIONAL now and keeps the code the swallowed one carried.
        try:
            ident = per_share_identity(facts, tag, as_of=cutoff, unit=unit)
        except SourcingRaise as no_inputs:
            raise SourcingRaise(
                f"'{tag}': the accounting identity (EPS x diluted shares == net income) "
                f"cannot be run — {no_inputs.reason}. "
                + (f"The filer has tagged split(s) {sorted({f for _, f, _ in ev})}, so the "
                   f"filed-date normalization cannot be verified either. "
                   if ev else
                   "No split is tagged, but the identity is the only instrument that "
                   "verifies this series and its inputs are absent. ")
                + f"Rule 40c divides a split-ADJUSTED price by this series; an unverifiable "
                  f"one is not shipped. Source the diluted share count and net income, or "
                  f"state that this filer's EPS series may not back rule 40c.",
                # THE CODE IS THE ONE DECIDED AT THE RAISE SITE, not a constant (P9.28).
                # This re-raise hard-wired `per_share.identity_no_inputs`, so the moment
                # per_share_identity() learned to distinguish "the tags are absent" from
                # "the tags exist and their periods do not intersect" the distinction was
                # flattened again one frame up, and interventions.Handler would have counted
                # two different root causes as one code recurring.
                "STRUCTURAL", tag, code=no_inputs.code) from no_inputs
        if ident["breaks"]:
            kinds = sorted({b["kind"] for b in ident["breaks"]})
            raise SourcingRaise(
                f"'{tag}': filed-date normalization rescaled {len(r['applied'])} period(s) but "
                f"the accounting identity (EPS x diluted shares == net income) still fails on "
                f"{len(ident['breaks'])} period(s) {kinds}: "
                f"{[(b['period'], b['ratio'], b['implied_factor']) for b in ident['breaks'][:3]]}. "
                f"Tagged factors {ident['tagged_factors']}. Rule 40c divides a split-ADJUSTED "
                f"price by this series.",
                "STRUCTURAL", tag, code="per_share.convention_break")
        if ident["scale"]:
            raise SourcingRaise(
                f"'{tag}': the identity fails on {len(ident['scale'])} period(s) by a power of "
                f"ten -- an issuer UNITS defect, not a split: "
                f"{[(b['period'], b['ratio']) for b in ident['scale'][:3]]}",
                "STRUCTURAL", tag, code="per_share.units_scale")
    rescaled = {p for p, _, _ in r["applied"]}
    unresolved = []
    if ev:
        t = facts.get("facts", facts)
        filed = {}
        for tax, tags in t.items():
            # `for unit, pts in tags[tag]["units"].items()` STOOD HERE (v78 / P11.125), so the
            # backstop that decides whether a PUBLISHED period was rescaled through every
            # split it was due took its filing dates from units the published series does not
            # contain — a fact in the other unit could supply a later filing date for a period
            # and retire a residual the single-unit series still carries. It reads the unit the
            # series was built from.
            pts = _per_share_pts(tags, tag, unit, "primitives.per_share_or_raise")
            if pts is None:
                continue
            for x in pts:
                if x.get("start") and x.get("end"):
                    k = (x["start"], x["end"])
                    # `x.get("filed", "")` here too, and `due` below was guarded on
                    # `f and d2` (P9.38): the backstop that exists to catch a period
                    # the normalizer did not rescale reported NOTHING on exactly the
                    # input that disables the normalizer. Both dates are required.
                    fl = _filed_or_raise(x, tag, f"period {k[0]}..{k[1]}")
                    # AND IT COMPARED EVERY FILING IN THE PAYLOAD (P10.9). This
                    # backstop took the max filing date over facts the filer had not
                    # made yet, so a period whose only post-as-of filing was a
                    # restatement looked "already restated through" the split and the
                    # residual it exists to find was never reported.
                    if fl > cutoff or x["end"] > cutoff:
                        continue
                    filed[k] = max(filed.get(k, ""), fl)
        for k in r["annual"]:
            if k not in filed:
                raise SourcingRaise(
                    f"'{tag}': period {k[0]}..{k[1]} is in the normalized annual series but "
                    f"no fact carrying it has a filing date, so it cannot be tested against "
                    f"the {len(ev)} tagged split(s) it should have been restated through",
                    "STRUCTURAL", tag, code="per_share.fact_undated")
            f = filed[k]
            due = [d for d, _, d2 in ev if f < d2]
            if due and k[1] not in rescaled:
                unresolved.append((k[1], f, due))
    r["unresolved_periods"] = unresolved
    if unresolved:
        raise SourcingRaise(
            f"'{tag}': {len(unresolved)} period(s) were last filed before a split they should "
            f"have been restated through and were not rescaled — e.g. {unresolved[0]}. "
            f"Rule 40c divides a split-ADJUSTED price by this series.",
            "STRUCTURAL", tag, code="per_share.convention_unresolved")
    return r


# --------------------------------------------------------------------- RC2

# RC2 · THE RESULTS EXHIBIT. `edgar.exhibit_text` selects the press release by matching
# a regex against the FILENAME. That has now failed in three consecutive releases (C14
# in v37, and again here on JNJ, PG, HD, MUSA, AOS, ADP), and it fails for the same
# reason the ratio matcher failed on splits: it infers identity from a surface pattern.
# Issuers name the same document `pool-ex99_1.htm`, `a2026q2exhibit991.htm`,
# `fy2526q4amj.htm`, `hd-20260818.htm`, `exh991_0630.htm`, `adp-20260729.htm`.
#
# The authoritative signal is in the filing index and always has been: SEC filings
# DECLARE a document TYPE. JNJ's `a2026q2exhibit991.htm` is declared `EX-99.1`. Select
# on the declared type, then VERIFY the content is a results release — the same
# select-then-verify shape as the per-share convention fix.
_TR = r'<tr[^>]*>(.*?)</tr>'
_TD = r'<t[dh][^>]*>(.*?)</t[dh]>'


def filing_documents(cik, acc):
    """[(seq, description, filename, type, size)] from the filing's own index."""
    import re as _re
    # THE TRANSPORT BOUNDARY ONE SCREEN BELOW WAS CODED AND THIS ONE WAS NOT (v78 / P11.132).
    # `edgar._get` raises a bare RuntimeError on a refused CONNECT, a 403 or a reset, and
    # results_exhibit() reaches EVERY exhibit through this call — so with the network blocked
    # the FIRST thing that failed produced exactly the unclassifiable raise the handler at
    # :1515 was written to prevent: measured, a RuntimeError with a `.code` of None from the
    # index call, where the exhibit call one screen below codes exhibit.fetch_failed. An
    # unclassified exception cannot be routed by interventions.Handler, and per P9.46 it then
    # routes to the class that PERMITS promotion. Registered at its own resolution: it
    # NEIGHBOURS P10.29, which covers the bare RuntimeErrors raised inside the sourcing module
    # itself, and if the wider repair lands there this stays true anyway — the asymmetry
    # between two adjacent calls in ONE function is a defect here whatever is decided there.
    try:
        p = edgar._get(edgar._accdir(cik, acc) + f"/{acc}-index.htm", f"rc2ix_{acc}.htm")
        html = open(p, encoding="utf-8", errors="ignore").read()
    except SourcingRaise:
        raise
    except Exception as e:
        raise SourcingRaise(
            f"the filing index for {acc} (CIK {cik}) could not be fetched "
            f"({type(e).__name__}: {str(e)[:120]}), so no document in the filing is known and "
            f"results_exhibit() cannot select one — this used to escape as a bare "
            f"{type(e).__name__} carrying no code, which cannot be routed. Restore access to "
            f"the EDGAR filing index, or supply the document list",
            "STRUCTURAL", "exhibit", code="exhibit.index_fetch_failed") from e
    out = []
    for row in _re.findall(_TR, html, _re.S):
        cells = [_re.sub(r"\s+", " ", _re.sub("<[^>]+>", "", c)).replace("&nbsp;", " ").strip()
                 for c in _re.findall(_TD, row, _re.S)]
        if len(cells) >= 5 and cells[0].isdigit():
            fn = cells[2].split(" ")[0]
            out.append(dict(seq=int(cells[0]), desc=cells[1], filename=fn,
                            type=cells[3], size=cells[4]))
    if not out:
        raise SourcingRaise(f"filing index for {acc} declared no documents", "STRUCTURAL", "exhibit", code="exhibit.index_empty")
    return out


def _looks_like_results_release(text):
    """Content verification. A declared EX-99.1 can be slides, a schedule pack or a
    governance notice; the release is the one that reads like one."""
    import re as _re
    if not text or len(text) < 2000:
        return False, f"only {len(text or '')} chars"
    t = text.lower()
    has_ps = bool(_re.search(r"per (?:diluted )?share|earnings per share|\beps\b", t))
    has_period = bool(_re.search(r"(?:first|second|third|fourth|1st|2nd|3rd|4th)[- ]quarter|"
                                 r"quarter(?:ly)? (?:ended|results)|fiscal (?:year|20\d\d)", t))
    has_money = bool(_re.search(r"\$\s?\d", t))
    ok = has_ps and has_period and has_money
    return ok, f"per-share={has_ps} period={has_period} figures={has_money} len={len(text)}"


def results_exhibit(cik, acc, verify=True):
    """The press release for a results 8-K, selected by DECLARED TYPE and verified.

    Returns dict(filename, type, text, why). Raises with the full declared document
    list when nothing passes — never returns None, and never falls through to R1.htm.
    """
    docs = filing_documents(cik, acc)
    def rank(d):
        ty = d["type"].upper()
        return (0 if ty == "EX-99.1" else 1 if ty.startswith("EX-99") else
                2 if ty in ("8-K", "6-K") else 9, d["seq"])
    cands = sorted([d for d in docs if rank(d)[0] < 9 and d["filename"].lower().endswith((".htm", ".html"))],
                   key=rank)
    tried = []
    for d in cands:
        try:
            p = edgar._get(edgar._accdir(cik, acc) + f"/{d['filename']}", f"rc2_{acc}_{d['filename']}")
            text = edgar._html_to_text(open(p, encoding="utf-8", errors="ignore").read())
        except SourcingRaise:
            raise
        except Exception as e:
            # `tried.append(...); continue` STOOD HERE, AND `tried` IS DISCARDED ON THE
            # SUCCESS PATH BELOW (P9.33). A 403, a reset connection or a disk error on the
            # highest-ranked EX-99.1 was recorded in a local list and then thrown away, and
            # the function returned the NEXT document down — measured: filename 'x-8k.htm',
            # declared type '8-K', why 'per-share=True period=True figures=True len=3671',
            # and no 'tried' key in the result at all. The caller could not tell "the EX-99.1
            # did not verify" from "the EX-99.1 could not be FETCHED", and rule 197's year-1
            # guidance anchor is read out of whichever document comes back. Candidates are
            # walked in rank order, so a document that cannot be read is always ranked at or
            # above anything still to come: the selection is not decidable and it refuses,
            # with a code, rather than silently demoting to the 8-K cover body. P4.22's
            # class, which is why it is not swallowed.
            raise SourcingRaise(
                f"{d['type']} {d['filename']} in {acc} could not be fetched "
                f"({type(e).__name__}: {str(e)[:120]}), and it ranks at or above every "
                f"document not yet tried, so which document is the results release is not "
                f"decided by the filing any more — a lower-ranked document used to be "
                f"returned as the press release with the transport failure discarded. "
                f"Already considered: {[(t, f, w) for t, f, w in tried]}. Restore access to "
                f"the exhibit, or name the document explicitly",
                "STRUCTURAL", "exhibit", code="exhibit.fetch_failed") from e
        ok, why = _looks_like_results_release(text)
        tried.append((d["type"], d["filename"], why))
        if ok or not verify:
            # `tried` RIDES OUT WITH THE RESULT NOW. It was built on every path and returned
            # on none of them, so the record of what was rejected, and why, died with the
            # frame (P9.33).
            return dict(filename=d["filename"], type=d["type"], desc=d["desc"],
                        text=text, why=why, considered=len(cands), tried=tried)
    raise SourcingRaise(
        f"no declared document in {acc} verifies as a results release. Considered "
        f"{[(t, f) for t, f, _ in tried]}; declared types present: "
        f"{sorted({d['type'] for d in docs})}", "STRUCTURAL", "exhibit", code="exhibit.no_verified_release")


# ---------------------------------------------------------------------------
# The per-share ACCOUNTING IDENTITY check.
#
# WHY THIS IS NOT THE BANNED RATIO INSTRUMENT, which matters: the banned one compared
# CONSECUTIVE PERIODS' EPS against a tagged factor, and it cannot work, because a real
# earnings change superimposes on the split factor and the two are not separable (CAT's
# 2009 collapse read as a split; FAST's real decline riding a 2:1 hid one). This check
# is a WITHIN-PERIOD identity over three facts about the SAME period:
#
#       diluted EPS  x  diluted weighted-average shares  ==  net income
#
# A real earnings change moves all three together and the identity is untouched. Only a
# CONVENTION MISMATCH breaks it, and the residual reports the factor directly:
#
#       both series restated ......... ratio 1.0      (coherent)
#       EPS restated, shares not ..... ratio 1/f
#       shares restated, EPS not ..... ratio f
#
# It therefore catches a 2:1 exactly as reliably as ORLY's 15:1 -- which the implied-P/E
# cross-check below cannot do, since a 2x error stays inside any honest P/E band.
_SHARES_D = ("WeightedAverageNumberOfDilutedSharesOutstanding",
             "WeightedAverageNumberOfDilutedSharesOutstandingAdjustment",
             "WeightedAverageNumberOfSharesOutstandingBasicAndDiluted")
_NETINC = ("NetIncomeLoss", "ProfitLoss",
           "NetIncomeLossAvailableToCommonStockholdersBasic")
IDENTITY_TOL = 0.05


def _series(facts, names, unit, cutoff):
    # `x.get("filed", "")` TWICE, AND NO AS-OF (P10.9). These are the identity's OTHER TWO
    # legs — the diluted share count and net income — and reading them off the whole payload
    # while the EPS leg is read as of a date would compare a pre-split EPS against a restated
    # share count and report the split as a convention break. All three legs are cut on the
    # same wall now, and an undated fact is refused rather than sorted as an empty string.
    t = facts.get("facts", facts)
    for n in names:
        best = {}
        for tax, tags in t.items():
            if n not in tags or unit not in tags[n]["units"]:
                continue
            for k, fv in _as_filed(tags[n]["units"][unit], cutoff, n).items():
                if not k[0]:
                    continue
                if k not in best or fv[0] > best[k][0]:
                    best[k] = fv
        if best:
            return n, {k: v for k, (f, v) in best.items()}
    return None, {}


IDENTITY_WINDOW_YEARS = 10
EPS_MIN_DECIMALS = 2       # US GAAP per-share amounts are printed to at least cents


def _print_decimals(vals, minimum=EPS_MIN_DECIMALS):
    """The decimal granularity of a PRINTED series, taken across the whole series.

    v64 / P8.62: the rounding guard below used to read this off ONE value with
    `len(str(e).split(".")[1])`, and a float cannot carry a trailing zero -- str(0.20) is
    '0.2'. So $0.20 was read as a one-decimal print and $0.21 as a two-decimal one, in the
    same series, from the same filer, on the same tag. Print precision is a property of
    the TAG, not of a value, so it is derived once from the MAXIMUM decimals observed
    anywhere in the series (a trailing zero is unrecoverable from any single float, but
    the series recovers it) and floored at `minimum`, which is what SKILL.md:610 asserts
    when it says a two-decimal $0.20 print resolves +/-2.5% and is therefore testable.
    Decimal(repr(v)) is used rather than str().split("."), which returns 0 decimals for
    anything Python prints in exponent form.
    """
    from decimal import Decimal
    obs = []
    for v in vals:
        try:
            f = float(v)
        except (TypeError, ValueError) as bad:   # named, never bare: only a non-number
            raise SourcingRaise(
                f"a per-share value {v!r} is not a number, so the series' print precision "
                f"cannot be read and the rounding guard has no floor. Fix the series",
                "STRUCTURAL", "per_share", code="per_share.print_precision_unknown") from bad
        obs.append(max(0, -Decimal(repr(f)).as_tuple().exponent))
    if not obs:
        raise SourcingRaise(
            "cannot derive the print precision of an empty per-share series — the "
            "rounding guard has no granularity to work from. Source the series first",
            "STRUCTURAL", "per_share", code="per_share.print_precision_unknown")
    return max([minimum] + obs)


def per_share_identity(facts, tag="EarningsPerShareDiluted", window_years=IDENTITY_WINDOW_YEARS,
                       *, as_of=None, unit="USD/shares"):
    """Verify EPS x diluted shares == net income, period by period.

    `as_of` is REQUIRED (P10.9). All three legs are read as of that date; a run that read
    them off the whole payload verified a series no analyst standing at the analysis date
    could have assembled.

    `unit` is the EPS unit this gate reads, and it is keyword-only so the window argument
    keeps its position (v78 / P11.125). It exists so a caller cannot verify one view of the
    tag and publish another: per_share() has always filtered on a single unit and the
    functions that publish the same series merged every unit on it, so the published series
    could carry a period this gate structurally could not see.

    Three refinements, each forced by a control name rather than anticipated:

      * ROUNDING GUARD. A period is only testable where the EPS decimal granularity can
        actually resolve IDENTITY_TOL. POOL 2011Q1 prints EPS -0.01 against net income
        -638k: the true figure is about -0.0131, so a two-decimal print carries +/-50%
        resolution and the identity CANNOT be checked there. Without this guard POOL --
        a control that never split -- produced two breaks. Same instrument as
        consensus.bias_and_resolution: never assert what the rounding cannot resolve.
        The granularity is read from the SERIES (`_print_decimals`), never from a single
        value: v64 / P8.62, str(0.20) == '0.2'.

      * SCALE vs CONVENTION. POOL's 2009 rows tag shares in THOUSANDS (48,863) where
        every later row uses units (48,864,000), giving a ratio of 1/1000. That is an
        issuer units defect, not a split, and is classified apart so it cannot be
        promoted into a split rule.

      * TAGGED-FACTOR CORROBORATION. A residual matching a factor the issuer actually
        tagged is a CONFIRMED convention break; one that matches nothing is UNEXPLAINED
        and escalates as such. FAST 2018Q1 reads 0.4955 against a tagged 2.0 -- EPS
        restated through the 2019 split, shares left as filed.
    """
    cutoff = as_of_str(as_of, "primitives.per_share_identity")
    eps = per_share(facts, tag, unit, as_of=cutoff)
    st, sh = _series(facts, _SHARES_D, "shares", cutoff)
    nt, ni = _series(facts, _NETINC, "USD", cutoff)
    if not sh or not ni:
        raise SourcingRaise(
            f"cannot run the per-share identity: shares={bool(sh)} netincome={bool(ni)}",
            "STRUCTURAL", tag, code="per_share.identity_no_inputs")

    tagged = {round(float(f), 3) for _, f, *_ in split_events(facts, as_of=cutoff)} or set()
    tagged |= {round(1 / f, 3) for f in list(tagged) if f}

    # SCOPED TO THE ANALYSIS WINDOW. POOL tags its 2009 share counts in THOUSANDS -- a
    # real issuer defect, but seventeen years back and outside every window the run reads
    # (rule 40c's is five years, the margin history's is ten). Raising on it would cost a
    # clean control for a number nothing consumes. Out-of-window failures are REPORTED in
    # `out_of_window` and never block.
    periods = sorted(set(eps) & set(sh) & set(ni))
    # AN EMPTY INTERSECTION USED TO RETURN CLEAN (P9.28). The raise above fires only when the
    # shares or net-income TAGS are absent; where all three tags exist but their PERIOD KEYS
    # do not meet — the one-day restated period start stitch()'s note documents — the loop
    # below was never entered, so checked=0, breaks=[], scale=[] and worst=max(..., default=
    # 1.0) came back exactly as they do for a filer whose identity holds across 95 periods.
    # per_share_or_raise() asserts nothing about `checked`, so "the identity could not be
    # run" and "the identity passed" were the same answer. Measured on the real ORLY
    # companyfacts with one Q3-2025 fact injected on the pre-split 15:1 convention: with
    # ALIGNED starts it raises per_share.convention_break; with the EPS starts shifted ONE
    # DAY it was RELEASED, publishing 33.75 and 0.85 for the same period end. Rule 40c
    # divides a split-adjusted price by this series and the ORLY 15x error is the error this
    # check exists to catch, so no coverage is a REFUSAL, never a pass.
    if not periods:
        raise SourcingRaise(
            f"the per-share identity has no period to run on: {len(eps)} {tag} period(s), "
            f"{len(sh)} {st} period(s) and {len(ni)} {nt} period(s) are all present but "
            f"their period keys do not intersect (EPS e.g. {sorted(eps)[:2]}, shares e.g. "
            f"{sorted(sh)[:2]}, net income e.g. {sorted(ni)[:2]}). A one-day difference in a "
            f"restated period START is enough to empty the intersection, and an identity "
            f"checked over ZERO periods used to return the same clean receipt as one that "
            f"held. Align the period keys (the filer's restatements are in companyfacts) or "
            f"state that this series may not back rule 40c",
            "STRUCTURAL", tag, code="per_share.identity_no_coverage")
    cutoff = ""
    if periods and window_years:
        newest = max(p[1] for p in periods)
        cutoff = f"{int(newest[:4]) - window_years}{newest[4:]}"

    breaks, scale, unresolvable, checked, out_of_window = [], [], [], 0, []
    reconciliation = []
    # v64 / P8.62: `dec` was computed INSIDE this loop as
    # `len(str(e).split(".")[1]) if "." in str(e) else 0`, per value. A float cannot carry
    # a trailing zero, so a quarter printing $0.20 came back '0.2' -> dec 1 -> res 25% ->
    # floor max(0.05, 0.50) = 0.50, while the same quarter at $0.21 got dec 2 -> floor
    # 0.05. The blocking threshold swung TEN-FOLD on the value's last digit, inside one
    # series, and a TAGGED 15:1 break at EPS $0.10 (ratio 1/15, |ratio-1| = 0.933 against
    # a floor of 1.00) was RELEASED CLEAN -- the ORLY 15x error rule 40c depends on this
    # check to catch. The granularity is a property of the TAG, so it is derived ONCE from
    # the whole series and floored at cents. POOL 2011Q1 (EPS -0.01) is a two-decimal print
    # under both readings and its verdict is unchanged: res 50%, floor 1.00, UNRESOLVABLE.
    dec = _print_decimals(eps.values())
    res_tick = 10 ** -dec / 2
    for k in periods:
        e, s_, n = eps[k], sh[k], ni[k]
        if not n or not s_ or not e:
            continue
        in_window = (not cutoff) or k[1] >= cutoff
        res = res_tick / abs(e)                  # what this print can actually resolve
        checked += 1
        ratio = (e * s_) / n
        # A residual is only assertable when it exceeds BOTH the tolerance and twice the
        # period's own rounding resolution. A fixed guard was wrong in both directions:
        # it let POOL 2011Q1 (EPS -0.01, +/-50% resolution) fire, and it suppressed FAST
        # 2018Q1 (EPS 0.3, +/-17%) where the residual is 50% and unmistakable.
        floor = max(IDENTITY_TOL, 2 * res)
        if abs(ratio - 1.0) <= floor:
            if abs(ratio - 1.0) > IDENTITY_TOL:
                unresolvable.append(dict(period=f"{k[0]}..{k[1]}", eps=e, decimals=dec,
                                         ratio=round(ratio, 4), resolution=round(res, 4)))
            continue
        f = ratio if ratio > 1 else 1 / ratio
        row = dict(period=f"{k[0]}..{k[1]}", ratio=round(ratio, 4),
                   implied_factor=round(f, 3), eps=e, shares=s_, net_income=n)
        # ONLY A RESIDUAL THAT MATCHES A TAGGED SPLIT FACTOR (or a clean power of ten)
        # MAY BLOCK. Everything else is a P&L RECONCILIATION difference, not a
        # convention break, and the distinction is not cosmetic -- running the identity
        # unconditionally surfaced 5-10% residuals on TMUS (1.085), PG (1.073) and WSO
        # (1.088), none of which has ever split. Those are preferred dividends,
        # participating securities and noncontrolling interests: EPS is struck on income
        # available to COMMON, while NetIncomeLoss is not. A split factor is never 1.09,
        # so a residual with no tagged factor behind it is reported and never blocks.
        # TMUS and PEG are rule 203's certified controls; blocking them would have been
        # the regression, not the finding.
        if any(abs(f / p - 1) < 0.02 for p in (10, 100, 1000, 10000)):
            row["kind"] = "SCALE"
        elif any(abs(f / t - 1) < 0.03 for t in tagged if t):
            row["kind"] = "CONVENTION (tagged)"
        else:
            row["kind"] = "RECONCILIATION (no tagged factor — non-blocking)"
        if not in_window:
            out_of_window.append(row)
        elif row["kind"] == "SCALE":
            scale.append(row)
        elif row["kind"] == "CONVENTION (tagged)":
            breaks.append(row)
        else:
            reconciliation.append(row)
    if checked == 0:
        # The other half of P9.28: the intersection is non-empty but every period in it
        # carries a zero (or falsy) EPS, share count or net income and was `continue`d, so
        # the loop ran and tested nothing. Same receipt, same refusal — a check that could
        # not run is not a check that passed.
        raise SourcingRaise(
            f"the per-share identity intersected {len(periods)} period(s) but tested NONE of "
            f"them: every one carries a zero EPS, diluted share count or net income "
            f"(e.g. {[(f'{k[0]}..{k[1]}', eps[k], sh[k], ni[k]) for k in periods[:2]]}). "
            f"checked=0 used to be returned as a clean verdict",
            "STRUCTURAL", tag, code="per_share.identity_no_coverage")
    return dict(checked=checked, breaks=breaks, scale=scale,
                reconciliation=reconciliation,
                out_of_window=out_of_window, window_from=cutoff,
                unresolvable=len(unresolvable), tagged_factors=sorted(tagged),
                worst=max((b["implied_factor"] for b in breaks), default=1.0),
                tags=(tag, st, nt))


def implied_pe_sanity(price, eps_quarters, lo=2.0, hi=200.0):
    """A cheap SECOND source on the same defect, and deliberately weak.

    price / (sum of the last four quarterly EPS). A 15:1 convention error moves ORLY's
    trailing P/E from ~37 to ~2.5; a 2:1 error does not escape any honest band, so this
    is a cross-check on the identity above and never a substitute for it.

    IT RETURNED A BARE None ON TWO DIFFERENT THINGS (P5.14). Fewer than four quarters and a
    loss-maker are not the same event and neither was distinguishable at the call site: a
    caller writing `implied_pe_sanity(...)["plausible"]` got a TypeError with no `.code`,
    and one writing `if not implied_pe_sanity(...)` read "we could not form a TTM" and "the
    company lost money" as the same verdict, both indistinguishable from "implausible". It
    was latent only because nothing calls it yet. Split, and neither half is None now:
    too few quarters is a MISSING INPUT and raises with a code, while a loss-maker is a
    legitimate state the band cannot speak to and comes back as a dict whose `applicable`
    is False. Read `applicable` before `plausible`, which is None there and means nothing.
    """
    if len(eps_quarters) < 4:
        raise SourcingRaise(
            f"implied_pe_sanity needs four quarterly EPS values to form a TTM; "
            f"{len(eps_quarters)} supplied — source the missing quarters (primitives."
            f"quarterly derives an untagged Q4) or do not run this cross-check",
            "STRUCTURAL", "per_share", code="per_share.implied_pe_insufficient_quarters")
    ttm = sum(eps_quarters[-4:])
    if ttm <= 0:
        return dict(pe=None, ttm_eps=round(ttm, 4), applicable=False, plausible=None,
                    band=(lo, hi),
                    why=f"trailing EPS {ttm:.4f} is <= 0 — a P/E band cannot speak to a "
                        f"loss-maker. Read `applicable`, never `plausible`, before using "
                        f"this result")
    pe = price / ttm
    return dict(pe=round(pe, 2), ttm_eps=round(ttm, 4), applicable=True,
                plausible=lo <= pe <= hi, band=(lo, hi),
                why=f"trailing P/E {pe:.2f} against the plausibility band {(lo, hi)}")
