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
from constants import SEVERANCE_GAP, SPLIT_GUARD_TOL, TRADING_DAYS_PER_YEAR, DENSITY_LO, DENSITY_HI

_UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/124 Safari/537.36", "Accept": "application/json"}
_SRC = "https://stockanalysis.com/api/symbol/s/{sym}/history?range={y}Y&period=Daily"


RECEIPTS = {}      # (SYMBOL, years, field) -> the density/span stamp of the last load. See px_receipt().


def px_receipt(symbol, years=10, field="c"):
    """The stamp load_public_px() left for that exact (symbol, years, field).

    v64 / P8.13. A series that is SHORT (the issuer listed inside the window) is sound and must
    not raise; a series that is GAPPY is not. The two used to be the same failure, so this
    accessor exists to let the caller say which one it has. RAISES when that load never
    happened — an absent receipt is not a clean one.
    """
    k = (symbol.upper(), int(years), field)
    if k not in RECEIPTS:
        raise RuntimeError(f"{symbol}: no price receipt for {k} — call load_public_px({symbol!r}, "
                           f"years={years}, field={field!r}) first. A missing receipt is not a clean one.")
    return RECEIPTS[k]


def load_public_px(symbol, years=10, field="c"):
    """Daily series for a stock, ADR or ETF. field='c' RAW CLOSE (certified); 'a' adjusted (never for episodes).

    Returns (dates, px) — ascending, same contract as drawdowns.load_factset_px. The completeness
    stamp for the load is left in RECEIPTS and read back with px_receipt(symbol, years, field);
    when the span is short of the request, `span_short` is True and `label` says so.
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
    # v64 / P8.13. the expected row count was the REQUESTED years times 251 trading days, with a
    # 0.90 lower bound — a LISTING-AGE test wearing a completeness test's name. It demanded
    # nine full years of daily closes for the default 10-year request, so ANY issuer listed
    # less than nine years ago raised "receipt check FAILED"
    # on a COMPLETE series and rule 10 rerouted a sound route on a false failure. The shipped
    # fixture harvest/out/probe_PEG_BSX_CTAS_PAYX_ADP_DE_SPOT_NVO_LIN_RKT.json records exactly
    # that — "SPOT: 2113 rows against ~2510 expected for 10Y" — and SPOT listed 2018-04, so
    # 2113 rows IS its complete history; data-sources.md:86 row 12 asks for "from listing date
    # or 10 years, whichever is shorter". What is receipted now is the DENSITY of the span that
    # actually came back, which is the completeness test; the SPAN is measured separately and
    # STAMPED, so a short history (sound, and named) is distinguishable from a gappy one
    # (fatal), and both from a complete one.
    if len(data) < 2:
        raise RuntimeError(f"{symbol}: {len(data)} usable row(s) on field '{field}' — a series needs at "
                           f"least two dated closes before a density receipt can be computed at all.")
    span_days = (data[-1][0] - data[0][0]).days
    span_years = span_days / 365.25
    # v66 / P9.13: 251 / 0.90 / 1.06 were literals here and would have had to be re-typed into
    # drawdowns.load_factset_px when that loader was given the same receipt. They come from
    # constants.py now, so the two loaders cannot drift apart on the band itself.
    exp = span_years * TRADING_DAYS_PER_YEAR
    if not (DENSITY_LO * exp <= len(data) <= DENSITY_HI * exp):
        raise RuntimeError(f"{symbol}: {len(data)} rows across {span_years:.2f}y ({data[0][0]}..{data[-1][0]}), "
                           f"~{exp:.0f} expected at {TRADING_DAYS_PER_YEAR} trading days/yr — DENSITY receipt check FAILED. The "
                           f"series is gappy or double-counted, not merely short; re-request it or take the "
                           f"documented fallback. A short-but-dense history does NOT land here.")
    # The 7 days of slack is the feed's range endpoint landing on a weekend/holiday, not a
    # tolerance on missing history: anything more than a week short of the request is SHORT.
    span_short = span_days + 7 < int(years) * 365.25
    RECEIPTS[(symbol.upper(), int(years), field)] = dict(
        symbol=symbol.upper(), years_requested=int(years), field=field, rows=len(data),
        first=data[0][0], last=data[-1][0], span_years=round(span_years, 2),
        expected_rows=round(exp), density=round(len(data) / exp, 4), span_short=span_short,
        label=(f"SHORT WINDOW: {span_years:.1f}y of the {int(years)}Y requested, dense across what it "
               f"covers. The series starts {data[0][0]} — the listing date or the feed's limit; name "
               f"which in the memo, and never call this high an all-time high (drawdowns.ath)."
               if span_short else f"full {int(years)}Y window, {span_years:.1f}y covered, dense"))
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
    # v66 / P9.16. A declared split date was a BLANKET AMNESTY: `unexplained` dropped any flag
    # within plus-or-minus 2 days of a known split date and the FACTOR the caller passed was never
    # compared against the observed gap. Measured with splits=[(2026-01-10, 2.0)]: a 2:1 on
    # 2026-01-10 plus an unexplained -35% collapse on 2026-01-12 returned [], and a -95% move ON
    # the declared 2:1 date returned [] — both of them "the clean series" this docstring defines,
    # neither raising at SPLIT_GUARD_TOL, in the check that is MANDATORY before episodes(). A
    # declared 2:1 explains a -50% print and NOTHING ELSE; what it must explain is now checked by
    # arithmetic. The residual is the day's move with the declared factor divided out, and it is
    # held to this module's own flag threshold (`gap`), so no new tolerance is invented here: a
    # split that explains its day leaves a residual indistinguishable from an ordinary session.
    # The plus-or-minus 2 days stays — an ex-date can be stamped a day either side by the feed —
    # but it is now a tolerance on the DATE only, never on the magnitude.
    known = []
    for s in (splits or []):
        if not isinstance(s, (tuple, list)) or len(s) < 2 or s[1] in (None, ''):
            raise RuntimeError(
                f"{symbol}: split_guard was passed the declared split {s!r} with no factor. A bare "
                f"date is a blanket amnesty — it excuses a -95% move on the ex-date as readily as "
                f"the 2:1 it names. Pass [(date, factor)] from Alpha Vantage SPLITS (factor 2.0 for "
                f"a 2:1), or pass splits=None and attribute every flag by hand.")
        try:
            factor = float(s[1])
        except (TypeError, ValueError) as e:
            raise RuntimeError(f"{symbol}: split factor {s[1]!r} for {s[0]!r} is not a number — the "
                               f"guard compares it against the observed gap and will not guess it.") from e
        if factor <= 0:
            raise RuntimeError(f"{symbol}: split factor {factor!r} for {s[0]!r} is not positive; a split "
                               f"factor is the ratio of new shares to old (2.0 for a 2:1).")
        known.append((dt.date.fromisoformat(str(s[0])), factor))

    def _explained(day, move):
        """Does a DECLARED split account for this move, in magnitude as well as in date?"""
        for kd, factor in known:
            if abs((day - kd).days) <= 2 and abs((1.0 + move) * factor - 1.0) <= gap:
                return True
        return False

    unexplained = [f for f in flags if not _explained(f[0], f[1])]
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
