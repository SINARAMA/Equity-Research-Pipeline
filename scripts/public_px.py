"""
stock-analysis v32 — public daily price loader for ROUTE (c).

Same (dates, px) contract as drawdowns.load_factset_px, so the whole episode engine is unchanged:

    import drawdowns as dd
    from public_px import load_public_px, split_guard
    d, p   = load_public_px('TMUS'); bd, bp = load_public_px('QQQ')
    sev = split_guard('TMUS', d, p)                # MANDATORY before episodes(); raises >SPLIT_GUARD_TOL
    if sev: raise SystemExit(sev)                  # v61: the 10-25% band comes back as WORK, not a receipt
    print(dd.episode_table(dd.episodes(d, p, bd, bp, bench_bar=0.08)))

CERTIFIED 2026-08-27 against two delivered route-(a) memos built from FactSet Price History exports:

  TMUS  ATH 2025-03-03 · current depth -39% · QQQ +48.2% same window · relative -87%
        2021-22 episode -32% / rel -30% / recovered 280d · 2020 episode -26% / rel -1% / 61d
  PEG   ATH 2024-11-26 peak 94.51 · 2019-10-31 -> 2020-03-23 -42% recovered 389d
        2022-04-20 -> 2022-10-12 -28% recovered 567d · current -23%

Every dated figure reproduced EXACTLY on field='c'. field='a' reproduced none of them.
FactSet Price History's 'Price' column is therefore the RAW CLOSE, unadjusted for dividends.
'c' is the certified field; 'a' is never used for episode work.
"""
import urllib.request, json, datetime as dt
from constants import SEVERANCE_GAP, SPLIT_GUARD_TOL

_UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/124 Safari/537.36", "Accept": "application/json"}
_SRC = "https://stockanalysis.com/api/symbol/s/{sym}/history?range={y}Y&period=Daily"


def load_public_px(symbol, years=10, field="c"):
    """Daily series for a stock, ADR or ETF. field='c' RAW CLOSE (certified); 'a' adjusted (never for episodes).

    Returns (dates, px) — ascending, same contract as drawdowns.load_factset_px.
    """
    if field not in ("c", "a"):
        raise ValueError("field must be 'c' (certified) or 'a'")
    url = _SRC.format(sym=symbol.upper(), y=int(years))
    with urllib.request.urlopen(urllib.request.Request(url, headers=_UA), timeout=30) as r:
        d = json.load(r)
    if d.get("status") != 200:
        raise RuntimeError(f"{symbol}: source status {d.get('status')} — no retry, take the documented fallback")
    rows = sorted(d["data"], key=lambda x: x["t"])
    data = [(dt.date.fromisoformat(x["t"]), float(x[field])) for x in rows if x.get(field) is not None]
    # Receipt check, same standard as a vendor export (data-sources.md rule 169).
    exp = int(years) * 251
    if not (0.90 * exp <= len(data) <= 1.06 * exp):
        raise RuntimeError(f"{symbol}: {len(data)} rows against ~{exp} expected for {years}Y — receipt check FAILED")
    return [a for a, _ in data], [b for _, b in data]


def split_guard(symbol, dates, px, splits=None, tol=SPLIT_GUARD_TOL, gap=SEVERANCE_GAP):
    """MANDATORY before episodes(). Raw close breaks across a split — a 2:1 prints as a fake -50% drawdown.

    `splits` = [(date, factor)] from Alpha Vantage SPLITS. Pass None to run the tell-only check.
    RAISES on an unexplained single-day move beyond `tol` (SPLIT_GUARD_TOL, 25%).
    RETURNS the SEVERANCE LIST: one dict {date, gap, action} per unexplained single-day move
    beyond `gap` (SEVERANCE_GAP, 10%) that did not raise — i.e. the whole 10-25% band. That
    list is WORK FOR THE CALLER, not a receipt: every entry must be attributed before
    episodes() runs — to a dated corporate action (rule 216 then severs at that ex-date) or
    to ordinary trading (then nothing happens). An empty list is the only clean series.

    v35 / rule 216 — a raise EXPLAINED by a dated corporate action (a spin-off, a
    distribution, an exchange) is resolved by SEVERANCE, never adjustment: cut the series
    at the ex-date and run episodes()/the analogue/troughs on the post-event segment only.
    "Adjust the pre-split leg by the factor" applies to actual SPLITS alone — a spin has no
    factor (the ratio is itself market data), and an "adjusted" pre-spin series prices a
    different business anyway. The gap threshold for severance is constants.SEVERANCE_GAP
    (10%), below split-grade tol: WDC's SanDisk distribution printed -28.7% (entry #11).
    This guard's logic applies on BOTH routes — a FactSet raw-close export carries the
    same gap the public feed does.

    v61 / P4.2. `flags` was built at `tol` (0.25) while rule 216 severs at SEVERANCE_GAP
    (0.10), so this MANDATORY pre-episodes() check reported a CLEAN SERIES for every
    spin-off and distribution in the 10-25% band — which is where most of them sit. WDC's
    SanDisk distribution printed -28.7% and raised; a -15% one was invisible, the series
    was never severed, and episodes()/the analogue/troughs ran straight through it (on the
    WDC pair a missed severance was analogues $376 vs $454). The band is now BUILT at
    SEVERANCE_GAP and RETURNED as the severance list; the raise stays at SPLIT_GUARD_TOL,
    so nothing that used to raise stops raising. Both thresholds are imported from
    constants.py rather than re-typed here — re-typing is the drift constants.py exists
    to stop, and 0.25 was sitting in this signature as a literal.
    """
    if len(dates) != len(px) or len(px) < 2:
        raise RuntimeError(f"{symbol}: split_guard needs aligned dates/px of length >= 2, got "
                           f"{len(dates)}/{len(px)} — load the series before guarding it.")
    flags = [(dates[i], px[i] / px[i - 1] - 1) for i in range(1, len(px))
             if abs(px[i] / px[i - 1] - 1) > gap]
    known = {dt.date.fromisoformat(str(s[0])) for s in (splits or [])}
    unexplained = [f for f in flags if f[0] not in known and
                   not any(abs((f[0] - k).days) <= 2 for k in known)]
    over_tol = [f for f in unexplained if abs(f[1]) > tol]
    if over_tol:
        raise RuntimeError(
            f"{symbol}: unexplained >{tol:.0%} single-day move(s) {over_tol} — a split inside the window "
            f"invalidates the raw-close series. Adjust the pre-split leg by the factor, or state the episode "
            f"table could not be built and why. NEVER run episodes() through this.")
    return [dict(date=d, gap=g,
                 action=f"rule 216: attribute the {g:+.1%} gap on {d}; if it is a dated corporate action, "
                        f"SEVER the series at that ex-date and run episodes()/the analogue/troughs on "
                        f"the post-event segment only")
            for d, g in unexplained]
