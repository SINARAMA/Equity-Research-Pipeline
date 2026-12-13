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
# ---------------------------------------------------------------- v61: the as-of date
# The primitives no longer read a wall clock (v61 / P4.3): `latest_reported_period`,
# `year1_anchor`, `bias_and_resolution`, `treasury_10y`, `form4s` and friends all REQUIRE an
# as-of date, because a default of `today()` is how a backtest reads its own future.
# A harvest run is a live run, so the clock is read ONCE, HERE, AT THE ENTRY POINT, and
# STATED -- which is the whole discipline. `HARVEST_AS_OF` replays a past harvest.
import os as _os, datetime as _dt
AS_OF = _os.environ.get("HARVEST_AS_OF") or _dt.date.today().isoformat()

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
    fye = ctx["sub"].get("fiscalYearEnd")
    if not fye:
        raise Raise("no fiscalYearEnd in submissions", STRUCTURAL)
    ctx["fye"] = fye
    if fye != "1231":
        raise Raise(f"non-calendar fiscal year end {fye} — every 'trailing year', straddle and "
                    f"10-yr-mean construction needs a calendar map", STRUCTURAL)
    return f"FY end {fye}"


def c_taxonomy(ctx):
    facts = xbrl.companyfacts(ctx["cik"]); ctx["facts"] = facts
    t = xbrl.taxonomy_of(facts)
    ctx["tax"] = t
    if t != "us-gaap":
        raise Raise(f"taxonomy is {t} — rule 215 path, every concept maps differently", STRUCTURAL)
    return t


def c_coverage(ctx):
    cov = xbrl.coverage(ctx["facts"]); ctx["cov"] = cov
    bad = list(cov["missing"]) + list(cov.get("stale", []))
    if bad:
        det = {k: (cov["detail"][k] or {}).get("tag") for k in bad}
        raise Raise(f"coverage {cov['resolved']}/{cov['of']} — missing {cov['missing']}, "
                    f"stale {cov.get('stale')} ({det})", STRUCTURAL)
    return f"{cov['resolved']}/{cov['of']} clean · latest {cov['latest_reported_period']}"


def c_quarterly_ebit(ctx):
    """8 clean discrete quarters of EBIT — the rule-211 EPV window."""
    f = ctx["facts"]["facts"].get(ctx.get("tax", "us-gaap"), {})
    tag = (ctx["cov"]["detail"].get("ebit") or {}).get("tag")
    if not tag:
        raise Raise("no ebit tag resolved", STRUCTURAL)
    q = _q_periods(f, tag)
    ctx["q_ebit"] = q
    if len(q) < 8:
        raise Raise(f"only {len(q)} discrete quarters tagged for {tag} — Q4 (and any untagged "
                    f"quarter) must be DERIVED by YTD subtraction", STRUCTURAL)
    ends = list(q)[-8:]
    yrs = {e[:4] for e in ends}
    if len(ends) >= 2:
        gaps = [(date.fromisoformat(ends[i + 1]) - date.fromisoformat(ends[i])).days for i in range(len(ends) - 1)]
        if max(gaps) > 130:
            raise Raise(f"the last 8 tagged quarters are not contiguous (max gap {max(gaps)}d) — "
                        f"missing quarters must be derived before the EPV window is 8 clean quarters", STRUCTURAL)
    return f"{len(q)} discrete quarters · last 8 {ends[0]}..{ends[-1]}"


def c_quarterly_rev(ctx):
    """8 clean quarters of revenue — rule 206 acceleration + dispersion needs 12 for YoY."""
    f = ctx["facts"]["facts"].get(ctx.get("tax", "us-gaap"), {})
    tag = (ctx["cov"]["detail"].get("revenue") or {}).get("tag")
    if not tag:
        raise Raise("no revenue tag resolved", STRUCTURAL)
    q = _q_periods(f, tag)
    ctx["q_rev"] = q
    if len(q) < 12:
        raise Raise(f"only {len(q)} discrete revenue quarters for {tag} — rule 206 needs 12 "
                    f"(8 YoY growth rates); the rest must be derived", STRUCTURAL)
    return f"{len(q)} discrete revenue quarters"


def c_fy_margins(ctx):
    """10 fiscal years of revenue AND ebit — the 218(ii) corridor's 10-yr mean."""
    f = ctx["facts"]["facts"].get(ctx.get("tax", "us-gaap"), {})
    rt = (ctx["cov"]["detail"].get("revenue") or {}).get("tag")
    et = (ctx["cov"]["detail"].get("ebit") or {}).get("tag")
    if not rt or not et:
        raise Raise(f"cannot build FY margins: revenue tag={rt}, ebit tag={et} — cascades from the "
                    f"coverage raise, counted once at its origin", STRUCTURAL)
    rev, ebit = _fy_periods(f, rt), _fy_periods(f, et)
    yrs = sorted(set(rev) & set(ebit))
    ctx["fy_years"] = yrs
    if len(yrs) < 10:
        raise Raise(f"only {len(yrs)} fiscal years with BOTH revenue and ebit "
                    f"({yrs[0][:4] if yrs else '-'}..{yrs[-1][:4] if yrs else '-'}) — the 10-yr mean "
                    f"margin is the corridor's top and cannot be built from companyfacts alone", STRUCTURAL)
    m = [ebit[y] / rev[y] for y in yrs[-10:]]
    ctx["mean10"] = sum(m) / len(m)
    return f"{len(yrs)} FYs · 10-yr mean margin {ctx['mean10']*100:.3f}%"


def c_ttm_margin(ctx):
    """C6: 'trailing-year' is TTM. Needs 4 contiguous quarters of BOTH series."""
    qe, qr = ctx.get("q_ebit") or {}, ctx.get("q_rev") or {}
    common = sorted(set(qe) & set(qr))
    if len(common) < 4:
        raise Raise(f"only {len(common)} quarters with both revenue and ebit — TTM margin "
                    f"(the corridor FLOOR, i.e. the bear terminal margin) not buildable", STRUCTURAL)
    last4 = common[-4:]
    gaps = [(date.fromisoformat(last4[i + 1]) - date.fromisoformat(last4[i])).days for i in range(3)]
    if max(gaps) > 130:
        raise Raise(f"last 4 common quarters not contiguous (max gap {max(gaps)}d)", STRUCTURAL)
    ttm = sum(qe[k] for k in last4) / sum(qr[k] for k in last4)
    ctx["ttm"] = ttm
    return f"TTM margin {ttm*100:.3f}% ({last4[0]}..{last4[-1]})"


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
    f = ctx["facts"]["facts"].get(ctx.get("tax", "us-gaap"), {})
    st = (ctx["cov"]["detail"].get("shares") or {}).get("tag")
    sh = _fy_periods(f, st) if st and st in f else {}
    steps = []
    ks = list(sh)
    for i in range(1, len(ks)):
        r = sh[ks[i]] / sh[ks[i - 1]]
        if r > 1.4 or r < 0.72:
            steps.append((ks[i], round(r, 3)))
    if steps:
        raise Raise(f"diluted share count STEPS at {steps} — a split or a share-count event; the raw "
                    f"close series and every episode object need rule-216 handling", STRUCTURAL)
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
    """C14: does the release exhibit resolve under the v37 default pattern?"""
    acc = ctx["results8k"][0]["acc"]
    try:
        t = edgar.exhibit_text(ctx["cik"], acc)
    except RuntimeError as e:
        raise Raise(f"exhibit_text raised on the latest results 8-K: {str(e)[:150]}", STRUCTURAL)
    if not t or len(t) < 1500:
        raise Raise(f"exhibit resolved but returned {len(t or '')} chars — too short to be a release", STRUCTURAL)
    ctx["exhibit_len"] = len(t)
    return f"{len(t)} chars from {acc}"


def c_guidance_present(ctx):
    """Is there a forward EPS/guidance sentence at all? Presence is code; the NUMBER is not."""
    import re
    acc = ctx["results8k"][0]["acc"]
    t = edgar.exhibit_text(ctx["cik"], acc) or ""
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


CHECKS = [
    ("identity", c_identity), ("calendar", c_calendar), ("taxonomy", c_taxonomy),
    ("coverage", c_coverage), ("quarterly_ebit", c_quarterly_ebit), ("quarterly_rev", c_quarterly_rev),
    ("fy_margins_10y", c_fy_margins), ("ttm_margin", c_ttm_margin),
    ("price_series", c_price_series), ("corporate_action", c_corporate_action),
    ("episodes", c_episodes), ("results_8k", c_results_8k),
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
