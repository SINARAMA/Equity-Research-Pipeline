"""
stock-analysis v16 — drawdown-episode engine (research.md "Drawdown-episode machinery"), certified on the RKT run.

Reads FactSet Price History exports (the 'Price History' sheet: header row contains 'Date' and 'Price') for
the stock and its matched benchmark (SPY or QQQ), both exported from the workstation. No API connector.

    from drawdowns import *
    d, p = load_factset_px('rkt_px.xlsx'); bd, bp = load_factset_px('spy_px.xlsx')
    eps = episodes(d, p, bd, bp)           # trailing-2-yr-high episodes with sigma bar, benchmark move, recovery days
    print(episode_table(eps))
    print(return_windows(d, p, bd, bp))    # 1m/3m/6m/1y/2y/3y stock vs benchmark
    print(reaction_cycles(d, p, ['2026-08-07', ...]))   # pre-5 / day / post-5 around prints

Qualification (company leg): depth >= max(20%, 0.75 x trailing-3-yr annualized sigma at the peak).
Market leg: benchmark drawdown inside the window >= 5% (SPY) or 8% (QQQ). Recovery = days from trough to the
first close at or above the rolling trailing-2-year high (i.e. the episode's end), None if not yet recovered.
Depth never feeds a score — the table is recovery evidence and stress context.
"""
import bisect, math, statistics, datetime as dt
from openpyxl import load_workbook

def load_factset_px(path):
    wb = load_workbook(path, read_only=True, data_only=True); ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    hdr = next(i for i, r in enumerate(rows[:30]) if r and any(isinstance(x, str) and x.strip().lower() == 'date' for x in r))
    cols = [str(c).strip() if c is not None else '' for c in rows[hdr]]
    di, pi = cols.index('Date'), cols.index('Price')
    data = [(r[di].date() if hasattr(r[di], 'date') else r[di], float(r[pi])) for r in rows[hdr + 1:] if r and r[di] is not None and r[pi] is not None]
    data.sort()
    # v61 / P4.25. This receipt was an `assert`, which -O STRIPS: under `python -O` a
    # 12-row export loaded clean and every episode, sigma and analogue downstream was built
    # on it. public_px.py:47 raises RuntimeError for the identical check on the identical
    # object; the two must not disagree about whether a short export is fatal.
    if len(data) <= 200:
        raise RuntimeError(f"{path}: only {len(data)} rows — verify the export (row-count receipt check). "
                           f"Re-export the full Price History sheet; do NOT build episodes on this.")
    return [d for d, _ in data], [p for _, p in data]

def _sigma3(dates, px, at):
    lo = at - dt.timedelta(days=1095); j = bisect.bisect_left(dates, lo); k = bisect.bisect_right(dates, at)
    rets = [math.log(px[m] / px[m - 1]) for m in range(max(j + 1, 1), k)]
    return statistics.pstdev(rets) * math.sqrt(252) if len(rets) > 60 else float('nan')

def _bench_move(bd, bp, a, b):
    S = dict(zip(bd, bp)); w = [(d, S[d]) for d in bd if a <= d <= b]
    if not w: return float('nan'), float('nan')
    hi = w[0][1]; mdd = 0.0
    for d, p in w:
        hi = max(hi, p); mdd = min(mdd, p / hi - 1)
    return w[-1][1] / w[0][1] - 1, mdd

def episodes(dates, px, bd=None, bp=None, min_depth=0.20, bench_bar=0.05):
    eps = []; cur = None
    for i, (d, p) in enumerate(zip(dates, px)):
        j = bisect.bisect_left(dates, d - dt.timedelta(days=730))
        hi = max(px[j:i + 1]); dd = p / hi - 1
        if dd < 0 and cur is None:
            cur = dict(peak_date=dates[px.index(hi, j, i + 1)], peak=hi, trough_date=d, trough=p, depth=dd, end=None)
        elif cur is not None:
            if dd < cur['depth']: cur.update(trough_date=d, trough=p, depth=dd)
            if dd >= 0: cur['end'] = d; eps.append(cur); cur = None
    if cur: eps.append(cur)
    out = []
    for e in eps:
        s = _sigma3(dates, px, e['peak_date']); bar = max(0.20, 0.75 * s) if s == s else 0.20
        bm, bmdd = _bench_move(bd, bp, e['peak_date'], e['trough_date']) if bd else (float('nan'), float('nan'))
        company_leg = e['depth'] <= -bar; market_leg = (bmdd <= -bench_bar) if bmdd == bmdd else False
        if e['depth'] > -min_depth and not market_leg: continue
        # v61 / P4.17. rel_depth was `e['depth'] - (bm if bm == bm else 0.0)`, which SUBSTITUTES
        # a flat benchmark when the benchmark move is unavailable (no bd/bp passed, or no
        # benchmark bar inside the window) and reports the ABSOLUTE depth in the RELATIVE
        # column: -44.1% either way, and nothing in the row says which one it is. rel_depth
        # feeds the bear-value drawdown analogue, so an unmeasured benchmark became a
        # measured "the market did nothing". It is None when bm is NaN, and episode_table
        # prints `n/a (no benchmark)` rather than a number.
        e.update(sigma3=s, bar=bar, bench_move=bm, bench_mdd=bmdd,
                 rel_depth=(e['depth'] - bm) if bm == bm else None,
                 company_leg=company_leg, market_leg=market_leg,
                 recovery_days=(e['end'] - e['trough_date']).days if e['end'] else None)
        out.append(e)
    return out

def episode_table(eps):
    lines = ["| Peak → trough | Depth | Benchmark same window (max dd) | Relative depth | σ3y@peak / bar | Leg | Recovery days |", "|---|---:|---:|---:|---|---|---:|"]
    for e in eps:
        # v61 / P4.17: an unmeasurable relative depth is NAMED here. It used to print the
        # absolute depth in this column, which a reader cannot tell from a flat benchmark.
        rel = f"{e['rel_depth']*100:.0f}%" if e['rel_depth'] is not None else 'n/a (no benchmark)'
        bmv = f"{e['bench_move']*100:+.1f}% ({e['bench_mdd']*100:.1f}%)" if e['bench_move'] == e['bench_move'] else 'n/a (no benchmark)'
        lines.append(f"| {e['peak_date']} {e['peak']:.2f} → {e['trough_date']} {e['trough']:.2f} | {e['depth']*100:.0f}% | {bmv} | {rel} | {e['sigma3']*100:.0f}% / {e['bar']*100:.0f}% | {'company' if e['company_leg'] else ''}{'+market' if e['market_leg'] else ''} | {e['recovery_days'] if e['recovery_days'] is not None else 'not recovered'} |")
    return '\n'.join(lines)

def return_windows(dates, px, bd=None, bp=None):
    """{label: (stock %, benchmark %)} — or None for a label whose window the series cannot cover.

    v61 / P4.21. `bisect_left` CLAMPS j to 0 when the window starts before the series does,
    so a 14-month history returned px[-1]/px[0]-1 under the labels `2y` AND `3y` — identical
    cells, both wrong, both printed under their full label with nothing marking them short.
    A window that does not fit is not a short window; it is an unmeasured one, and it now
    returns None. The benchmark leg is unchanged: it was already None when the dates miss.
    """
    S = dict(zip(bd, bp)) if bd else {}
    out = {}
    for lab, days in (('1m', 30), ('3m', 91), ('6m', 182), ('1y', 365), ('2y', 730), ('3y', 1095)):
        start = dates[-1] - dt.timedelta(days=days)
        if dates[0] > start:
            out[lab] = None                      # the series begins INSIDE the window — not measurable
            continue
        j = bisect.bisect_left(dates, start)
        r = px[-1] / px[j] - 1
        b = (S[dates[-1]] / S[dates[j]] - 1) if dates[-1] in S and dates[j] in S else float('nan')
        out[lab] = (round(r * 100, 1), round(b * 100, 1) if b == b else None)
    return out

def reaction_cycles(dates, px, print_dates, k=5):
    """Full conversion cycle around each print date (YYYY-MM-DD = first trading day after the release).

    `post` is None where the k-day window runs off the end of the series; `post_days` always
    states how many trading days the cell actually spans.

    v61 / P4.21. `post` was `px[min(i + k, len(dates) - 1)] / px[i] - 1`, which CLAMPS to the
    last available close and reports, say, a 2-day move in the 5-day column under the 5-day
    label. It fires precisely on the MOST RECENT print — the one the memo leads with, and the
    only one whose post window is still open — so the truncation is not a tail case, it is the
    headline cell. A window that does not fit is now None, never a shorter number wearing the
    full label.
    """
    out = []
    for s in print_dates:
        d = dt.date.fromisoformat(s); i = bisect.bisect_left(dates, d)
        if i >= len(dates) or i < k + 1: continue
        fits = i + k < len(dates)
        pre = px[i - 1] / px[i - 1 - k] - 1; day = px[i] / px[i - 1] - 1
        post = (px[i + k] / px[i] - 1) if fits else None
        out.append(dict(date=dates[i], pre=round(pre * 100, 1), day=round(day * 100, 1),
                        post=round(post * 100, 1) if fits else None,
                        post_days=k if fits else len(dates) - 1 - i))
    return out

def ath(dates, px):
    m = max(px); return dates[px.index(m)], m, px[-1] / m - 1

if __name__ == '__main__':
    import sys
    d, p = load_factset_px(sys.argv[1]); bd, bp = load_factset_px(sys.argv[2]) if len(sys.argv) > 2 else (None, None)
    print('rows', len(d), d[0], d[-1], 'ATH', ath(d, p)); print(episode_table(episodes(d, p, bd, bp))); print(return_windows(d, p, bd, bp))


# ---------------------------------------------------------------------------
# v30 — the move base-rate engine (move_base_rate / move_profile / scored_bar /
# entry_threshold / drawdown_series, v29-v29.2) was REMOVED. It measured the wrong
# thing twice over: sigma-floored it collapsed to a constant 73% for every name
# above ~40% sigma by construction (2*(1-Phi(0.35))), un-floored it was a pure
# volatility readout -- unbiased or informative, never both -- and at conditioned
# effective_n ~7 its 95% CI was +/-37pp against 10-15pp anchor bands, so it could
# not place a stock in a band either way. It also duplicated, worse, the 10-year
# chart work the owner does himself before handing over a ticker.
# Full reasoning: CHANGELOG rules 189-192. Recover from stock-analysis-v29.2.skill
# if ever wanted -- but read rule 189 first.
#
# episodes() / episode_table() below are UNAFFECTED and still required: they feed
# the bear-value reconciliation's drawdown analogue and the Risk Class sigma test.
# As of v30 the episode table is built in working state and NOT delivered (owner-set).
