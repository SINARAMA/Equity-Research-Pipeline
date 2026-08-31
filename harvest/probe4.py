"""
Fixture harvest — the deterministic sourcing probe (no LLM anywhere in this file).

PURPOSE. Enumerate every point where a code-only sourcing layer RAISES, across a
sample of names, and classify each raise. The output is not a coverage percentage;
it is a ranked exception taxonomy, and the taxonomy is the build order.

CLASSES, decided at the raise site (this is the design decision that keeps the
ratchet from corroding):
  STRUCTURAL — a finite, promotable gap: an untagged concept, an odd fiscal
               calendar, Q4 needing YTD subtraction, an exhibit naming convention.
               Code it once and the exception never recurs.
  JUDGMENT   — not a lookup: is this charge one-time, does this print resolve the
               thesis variable, is this corridor step licensed. Every new company
               is a fresh instance. NEVER promoted to code; always escalates.
  ENV        — network, rate limit, permission. Neither promotable nor judgment.

A probe check returns PASS with the value it resolved, or RAISE with a reason and
a class. Nothing here is allowed to crash the batch.
"""
import json, os, sys, statistics, datetime as dt
from datetime import date

_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # v63 / P7.11
sys.path.insert(0, os.path.join(_R, "scripts"))
import edgar, xbrl, public_px, drawdowns as dd
sys.path.insert(0, os.path.join(_R, "pipeline"))
import primitives as P
# ---------------------------------------------------------------- v61: the as-of date
# The primitives no longer read a wall clock (v61 / P4.3): `latest_reported_period`,
# `year1_anchor`, `bias_and_resolution`, `treasury_10y`, `form4s` and friends all REQUIRE an
# as-of date, because a default of `today()` is how a backtest reads its own future.
# A harvest run is a live run, so the clock is read ONCE, HERE, AT THE ENTRY POINT, and
# STATED -- which is the whole discipline. `HARVEST_AS_OF` replays a past harvest.
import os as _os, datetime as _dt
AS_OF = _os.environ.get("HARVEST_AS_OF") or _dt.date.today().isoformat()
for _c, _extra in P.EXTRA_CANDIDATES.items():          # RC3a: extend the candidate table
    for _t in _extra:
        if _t not in xbrl.CONCEPTS[_c]:
            xbrl.CONCEPTS[_c].append(_t)

UA = os.environ.get("SEC_USER_AGENT", "stock-analysis audit contact@example.com")  # SEC asks for a real contact: set SEC_USER_AGENT="Your Name you@example.com"
edgar.set_ua(UA); xbrl.set_ua(UA)

STRUCTURAL, JUDGMENT, ENV = "STRUCTURAL", "JUDGMENT", "ENV"


class Raise(Exception):
    def __init__(self, reason, klass=STRUCTURAL):
        super().__init__(reason); self.reason = reason; self.klass = klass


# ---------------------------------------------------------------- helpers

def _fy_periods(f, tag, lo=350, hi=380):
    """Annual facts for a tag, keyed by period end. Unit-agnostic: share counts are
    tagged in 'shares', money in 'USD' — the probe must not assume one."""
    out = {}
    units = f[tag]["units"]
    pts = units.get("USD") or units.get("shares") or next(iter(units.values()))
    for x in pts:
        if not (x.get("start") and x.get("end")):
            continue
        s = date.fromisoformat(x["start"]); e = date.fromisoformat(x["end"])
        if lo <= (e - s).days <= hi:
            out[x["end"]] = x["val"]
    return dict(sorted(out.items()))


def _q_periods(f, tag):
    """Discrete quarterly facts for a tag, keyed by period end."""
    out = {}
    for x in f[tag]["units"]["USD"]:
        if not (x.get("start") and x.get("end")):
            continue
        s = date.fromisoformat(x["start"]); e = date.fromisoformat(x["end"])
        if 80 <= (e - s).days <= 100:
            out[x["end"]] = x["val"]
    return dict(sorted(out.items()))


# ---------------------------------------------------------------- checks

def c_identity(ctx):
    cik = edgar.cik_for(ctx["ticker"])
    p = edgar._get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", f"probe_sub_{cik}.json")
    d = json.load(open(p))
    ctx["cik"] = cik; ctx["sub"] = d
    forms = set(d["filings"]["recent"]["form"])
    if "10-K" not in forms:
        raise Raise(f"no 10-K in recent filings (forms: {sorted(forms)[:6]}) — foreign private issuer or non-filer", STRUCTURAL)
    return f"CIK {cik} · {d.get('name')} · FYend {d.get('fiscalYearEnd')} · {d.get('stateOfIncorporation')}"


def c_calendar(ctx):
    """RC5: derive the fiscal calendar from reported period ends. A non-calendar year
    is no longer a blocker — only ONE object needed it (207b's NTM straddle) and it is
    now computed, including for 52/53-week filers whose year-end drifts."""
    # `P.next_fy_end(ctx["facts"], "2026-08-30")` STOOD HERE, WITH THE DATE TYPED IN
    # (P10.9's tell). This module already carries AS_OF -- stated, overridable by
    # HARVEST_AS_OF, and used by c_coverage two screens down -- so a replay of a past
    # harvest moved every other check's wall and left this one on a fixed day in 2026.
    # fiscal_calendar took no as-of at all and read the calendar off the whole payload.
    try:
        cal = P.fiscal_calendar(ctx["facts"], as_of=AS_OF)
        nxt = P.next_fy_end(ctx["facts"], AS_OF)
    except P.SourcingRaise as e:
        raise Raise(e.reason, e.klass)
    ctx["cal"], ctx["next_fy_end"] = cal, nxt
    kind = "52/53-week" if cal["weeks_52_53"] else ("calendar" if cal["calendar_year_end"] else "fixed non-calendar")
    return f"{kind} · last {cal['last']} · next FY end {nxt} (207b straddle arg)"


def c_taxonomy(ctx):
    facts = xbrl.companyfacts(ctx["cik"]); ctx["facts"] = facts
    t = xbrl.taxonomy_of(facts)
    ctx["tax"] = t
    if t != "us-gaap":
        raise Raise(f"taxonomy is {t} — rule 215 path, every concept maps differently", STRUCTURAL)
    return t


def c_price_series(ctx):
    d, p = public_px.load_public_px(ctx["ticker"], years=10, field="c")
    ctx["px"] = (d, p)
    return f"{len(d)} closes {d[0]}..{d[-1]} · last {p[-1]:.2f}"


def c_corporate_action(ctx):
    """The boring-name gap test AND rule 216's severance trigger."""
    d, p = ctx["px"]
    gaps = [(str(d[i]), round(p[i] / p[i - 1] - 1, 4)) for i in range(1, len(d))
            if abs(p[i] / p[i - 1] - 1) > 0.10]
    ctx["gaps"] = gaps
    # The share-count-step test is GONE: it measured the wrong thing. A merger or a
    # secondary moves the share count with no price discontinuity, and the certified
    # feed is already split-adjusted (ORLY split 15:1 and the biggest move that week
    # was -2.2%). What survives is the unexplained-gap test, which is rule 216's.
    if len(gaps) > 12:
        raise Raise(f"{len(gaps)} single-day moves beyond +/-10% — high-volatility name; each must be "
                    f"attributed before the boring-name test can pass", JUDGMENT)
    return f"{len(gaps)} >10% days, no share-count step — severance not triggered"


def c_episodes(ctx):
    """Rule 210's analogue + rule 40c's qualifying episode."""
    d, p = ctx["px"]
    bd, bp = public_px.load_public_px("SPY", years=10, field="c")
    try:
        # v61 / P4.2: the return value was DISCARDED, so a 10-25% distribution -- the
        # band rule 216 severs at and the raise does not reach -- was invisible here.
        _sev = public_px.split_guard(ctx["ticker"], d, p)
        if _sev:
            ctx.setdefault("severances", []).extend(_sev)
    except RuntimeError as e:
        # NOT an environment failure: this is rule 216's severance trigger firing, which is
        # exactly the kind of exception the taxonomy exists to count.
        raise Raise(f"split_guard RAISED — a corporate action inside the window requires rule-216 "
                    f"severance before ANY episode object is built: {str(e)[:130]}", STRUCTURAL)
    eps = dd.episodes(d, p, bd, bp, bench_bar=0.05)
    ctx["episodes"] = eps
    completed = [e for e in eps if e.get("recovery_days") is not None]
    if not completed:
        raise Raise(f"{len(eps)} episodes, NONE completed — rule 210's analogue has no worst "
                    f"COMPLETED episode to apply", STRUCTURAL)
    return f"{len(eps)} episodes, {len(completed)} completed"


def c_results_8k(ctx):
    """Can the guidance document be LOCATED deterministically? (extraction is not this layer's job)"""
    subs = edgar.submissions(ctx["cik"], since=None)
    r = [s for s in subs if s["form"].startswith("8-K") and "2.02" in (s["items"] or "")]
    ctx["results8k"] = r
    if len(r) < 4:
        raise Raise(f"only {len(r)} results 8-Ks (item 2.02) in the recent index — the guide record "
                    f"window cannot be assembled from the recent feed alone", STRUCTURAL)
    return f"{len(r)} results 8-Ks, latest {r[0]['date']}"


def c_exhibit_fetch(ctx):
    """RC2: select by DECLARED document type, verify by content."""
    acc = ctx["results8k"][0]["acc"]
    try:
        r = P.results_exhibit(ctx["cik"], acc)
    except P.SourcingRaise as e:
        raise Raise(e.reason, e.klass)
    ctx["release"] = r
    return f"{r['type']} {r['filename']} · {len(r['text'])} chars · verified"


def c_guidance_present(ctx):
    """Is there a forward EPS/guidance sentence at all? Presence is code; the NUMBER is not."""
    import re
    t = (ctx.get("release") or {}).get("text", "")
    if not re.search(r"guidance|we expect|full[- ]year|outlook", t, re.I):
        raise Raise("no guidance/outlook language in the latest release — non-guider, so rule 197's "
                    "anchor has no guided metric and the TTM fallback governs", JUDGMENT)
    return "guidance language present (the VALUE is a JUDGMENT/extraction ask, not this layer)"


def c_dividends(ctx):
    """C16: the in-window dividend enumeration needs dated declarations."""
    import re
    subs = ctx["results8k"] and edgar.submissions(ctx["cik"], since=None)
    decl = [s for s in subs if s["form"].startswith("8-K") and "7.01" in (s["items"] or "")][:6]
    f = ctx["facts"]["facts"].get(ctx.get("tax", "us-gaap"), {})
    paid = any(k in f for k in ("CommonStockDividendsPerShareCashPaid",
                                "CommonStockDividendsPerShareDeclared"))
    if not paid:
        return "no dividend concept tagged — non-payer, dividend column is zero (not an exception)"
    if not decl:
        raise Raise("pays a dividend but no item-7.01 8-K in the recent index — record dates must be "
                    "found elsewhere, and C16 requires them ENUMERATED not assumed", STRUCTURAL)
    return f"dividend payer · {len(decl)} item-7.01 8-Ks to enumerate ex-dates from"


def _flow(ctx, concept, need=8):
    lp = ctx.get("latest")
    if concept == "ebit":
        r = P.ebit_series(ctx["facts"], lp, as_of=AS_OF)
        ctx["ebit_basis"] = r["basis"]
        q = P.derive_quarters(r["series"])
        return r["series"], q
    r = P.stitched_or_raise(ctx["facts"], concept, lp, as_of=AS_OF)
    return r["series"], P.derive_quarters(r["series"])


def c_coverage(ctx):
    """RC3: stitched resolution, not first-hit. Staleness still gates (C13)."""
    lat = max((x["end"] for tax in ctx["facts"]["facts"].values()
               for t in tax.values() for x in t["units"].get("USD", []) if x.get("end")), default=None)
    ctx["latest"] = lat
    bad = []
    for c in xbrl.CONCEPTS:
        try:
            P.stitched_or_raise(ctx["facts"], c, lat, as_of=AS_OF)
        except P.SourcingRaise as e:
            if c == "ebit":
                try:
                    P.ebit_series(ctx["facts"], lat, as_of=AS_OF); continue
                except P.SourcingRaise as e2:
                    e = e2
            bad.append((c, e.reason[:60], e.klass))
    ctx["cov_bad"] = bad; ctx["cov"] = {"detail": {}}
    if bad:
        worst = "JUDGMENT" if any(k == "JUDGMENT" for _, _, k in bad) else STRUCTURAL
        raise Raise(f"{len(bad)}/{len(xbrl.CONCEPTS)} concepts unresolved after stitching: "
                    f"{[(c, r) for c, r, _ in bad]}", worst)
    return f"{len(xbrl.CONCEPTS)}/{len(xbrl.CONCEPTS)} stitched clean · latest {lat}"


def c_quarterly_ebit(ctx):
    """RC1: quarters DERIVED where untagged, cross-checked where both exist."""
    ser, q = _flow(ctx, "ebit")
    ctx["q_ebit"] = {k[1]: v for k, v in q["quarters"].items()}
    ks = list(q["quarters"])
    if len(ks) < 8:
        raise Raise(f"only {len(ks)} quarters after derivation", STRUCTURAL)
    tail = ks[-8:]
    gaps = [(date.fromisoformat(tail[i+1][1]) - date.fromisoformat(tail[i][1])).days for i in range(7)]
    if max(gaps) > 130:
        raise Raise(f"last 8 not contiguous after derivation (max gap {max(gaps)}d)", STRUCTURAL)
    return (f"{len(ks)}q ({q['direct']} tagged, {q['derived']} derived, {q['checked']} cross-checked, "
            f"{len(q['mismatches'])} restated) · {ctx.get('ebit_basis','REPORTED')[:20]}")


def c_quarterly_rev(ctx):
    ser, q = _flow(ctx, "revenue")
    ctx["q_rev"] = {k[1]: v for k, v in q["quarters"].items()}
    if len(q["quarters"]) < 12:
        raise Raise(f"only {len(q['quarters'])} revenue quarters after derivation", STRUCTURAL)
    return f"{len(q['quarters'])} revenue quarters ({q['derived']} derived)"


def c_fy_margins(ctx):
    """RC3: 10-yr mean margin off the STITCHED annual series."""
    lp = ctx.get("latest")
    rev = P.annual(ctx["facts"], "revenue", lp, as_of=AS_OF)["fy"]
    try:
        eb = P.annual(ctx["facts"], "ebit", lp, as_of=AS_OF)["fy"]
    except P.SourcingRaise:
        r = P.ebit_series(ctx["facts"], lp, as_of=AS_OF)
        eb = {k: v for k, v in r["series"].items()
              if k[0] and P.FY_MIN <= (date.fromisoformat(k[1]) - date.fromisoformat(k[0])).days <= P.FY_MAX}
    yrs = sorted(set(rev) & set(eb), key=lambda k: k[1])
    if len(yrs) < 10:
        raise Raise(f"only {len(yrs)} FYs with both revenue and ebit after stitching", STRUCTURAL)
    m = [eb[y] / rev[y] for y in yrs[-10:]]
    ctx["mean10"] = sum(m) / len(m)
    return f"{len(yrs)} FYs stitched · 10-yr mean margin {ctx['mean10']*100:.3f}%"


def c_ttm_margin(ctx):
    qe, qr = ctx.get("q_ebit") or {}, ctx.get("q_rev") or {}
    common = sorted(set(qe) & set(qr))
    if len(common) < 4:
        raise Raise(f"only {len(common)} quarters with both series", STRUCTURAL)
    last4 = common[-4:]
    gaps = [(date.fromisoformat(last4[i+1]) - date.fromisoformat(last4[i])).days for i in range(3)]
    if max(gaps) > 130:
        raise Raise(f"last 4 common quarters not contiguous ({max(gaps)}d)", STRUCTURAL)
    ttm = sum(qe[k] for k in last4) / sum(qr[k] for k in last4)
    return f"TTM margin {ttm*100:.3f}% ({last4[0]}..{last4[-1]})"


def c_per_share_convention(ctx):
    """RC4-real: companyfacts carries BOTH split conventions for the same period, and
    rule 40c divides a split-ADJUSTED price by this series to set the bear exit floor."""
    # AND THESE TWO TOOK NO AS-OF AT ALL WHILE c_calendar ABOVE PASSED ONE (P10.9). The
    # whole per-share path resolved every period to the payload's newest filing and then
    # rescaled the series through splits first filed after the harvest's own as-of date --
    # FAST FY2022 came back 0.945 against the 1.89 on file. Both walk AS_OF now.
    chk = P.per_share_convention_check(ctx["facts"], as_of=AS_OF)
    try:
        r = P.per_share_or_raise(ctx["facts"], as_of=AS_OF)
    except P.SourcingRaise as e:
        raise Raise(e.reason, e.klass)
    return (f"one convention · {len(chk['mixed'])} mixed periods found, "
            f"{len(r['applied'])} rescaled by filed-date, factors {r['factors'] or 'none'}")


CHECKS = [
    ("identity", c_identity), ("taxonomy", c_taxonomy), ("calendar", c_calendar),
    ("coverage", c_coverage), ("quarterly_ebit", c_quarterly_ebit), ("quarterly_rev", c_quarterly_rev),
    ("fy_margins_10y", c_fy_margins), ("ttm_margin", c_ttm_margin),
    ("price_series", c_price_series), ("corporate_action", c_corporate_action),
    ("per_share_convention", c_per_share_convention), ("episodes", c_episodes), ("results_8k", c_results_8k),
    ("exhibit_fetch", c_exhibit_fetch), ("guidance_present", c_guidance_present),
    ("dividends", c_dividends),
]


def probe(ticker):
    ctx = {"ticker": ticker}
    rows = []
    for name, fn in CHECKS:
        try:
            rows.append({"check": name, "status": "PASS", "detail": fn(ctx)})
        except Raise as r:
            rows.append({"check": name, "status": "RAISE", "class": r.klass, "detail": r.reason})
        except Exception as e:
            rows.append({"check": name, "status": "RAISE", "class": ENV,
                         "detail": f"{type(e).__name__}: {str(e)[:200]}"})
    return {"ticker": ticker, "cik": ctx.get("cik"), "checks": rows}


if __name__ == "__main__":
    out = []
    for t in sys.argv[1:]:
        r = probe(t)
        n_raise = sum(1 for c in r["checks"] if c["status"] == "RAISE")
        print(f"  {t:6s} {len(r['checks']) - n_raise:2d} pass / {n_raise:2d} raise", flush=True)
        out.append(r)
    _OUT = os.environ.get("HARVEST_OUT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(_OUT, exist_ok=True)
    path = f"{_OUT}/probe_{'_'.join(sys.argv[1:])[:60]}.json"
    json.dump(out, open(path, "w"), indent=1)
    print("wrote", path)
