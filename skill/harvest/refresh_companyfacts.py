#!/usr/bin/env python3
"""Re-record harvest/companyfacts/ from data.sec.gov. THE ONLY THING HERE THAT USES NETWORK.

    python3 harvest/refresh_companyfacts.py            # refresh all seven
    python3 harvest/refresh_companyfacts.py FAST POOL  # or just these

v65 / P8.1. `pipeline/test_identity.py` used to fetch seven companyfacts documents INLINE,
with no cache and no fixture in git, so one denied CONNECT killed the suite at its first
statement and took the sixteen offline checks below it — the attestation for P5.1, P5.3, P5.4,
P5.5, P5.14, P4.3 and P7.9 — with it. `scripts/release.sh` runs that suite, so no offline
operator could build or verify the package at all.

The fixtures close it. THE NETWORK PATH LIVES HERE AND NOWHERE ELSE: the suite reads the
committed files and never reaches for a socket, so refreshing is a deliberate act with a
command behind it rather than a thing that happens silently when someone runs the tests.
That is the P4.22 lesson — a fetch layer that quietly served whatever it last got is the
defect, so the preference is explicit and one-directional.

WHAT IS WRITTEN. Each file is the SEC document TRIMMED to the concepts `primitives` actually
reads (derived from its own constants, never re-typed here), with superseded restatements
dropped — only the point each reader wins with can affect an answer. Every value is verbatim.
Nothing is synthesised: the expected verdicts are facts about real filings, and a fabricated
fixture would make the suite tautological.

AFTER REFRESHING, RUN THE SUITE. A refresh that changes a verdict has found something — either
a filer restated a prior period, which is the very thing this suite exists to detect, or the
trim is wrong. Both need a human, and neither may be committed unlooked-at.
"""
import sys, os, json, time, datetime, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "companyfacts")
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import primitives as P                                          # noqa: E402

# THE CONCEPT SET IS DERIVED, NEVER RE-TYPED. A hand-maintained list is the artefact that let
# four rate entry points go unguarded for three releases (P8.6) and that let C11's unit filter
# go stale on the very next release (P8.55). Add a tag to primitives and it lands here; the
# suite's own coverage check fails if a fixture predates the addition.
SPLIT_TAGS = set(P.SPLIT_TAGS)
CONCEPTS = SPLIT_TAGS | set(P._SHARES_D) | set(P._NETINC) | {"EarningsPerShareDiluted"}
KEEP = ("start", "end", "val", "filed", "accn", "form")   # first four are read; accn/form trace it

CASES = [("FAST", "0000815556"), ("AOS", "0000091142"), ("POOL", "0000945841"),
         ("ODFL", "0000878927"), ("ORLY", "0000898173"), ("CAT", "0000018230"),
         ("LIN", "0001707925")]

UA = os.environ.get("SEC_USER_AGENT", "stock-analysis audit contact@example.com")


def _dedupe(tag, pts):
    """Only the point each reader would WIN with. `split_events` takes the EARLIEST `filed`
    per (end, factor); `per_share` and `_series` take the LATEST per (start, end). Every
    other point is a superseded restatement that cannot reach an answer."""
    best = {}
    for p in pts:
        if tag in SPLIT_TAGS:
            if not (p.get("end") and p.get("val") and float(p["val"]) not in (0, 1)):
                continue
            k, better = (p["end"], round(float(p["val"]), 4)), (lambda a, b: a < b)
        else:
            if not (p.get("start") and p.get("end")):
                continue
            k, better = (p["start"], p["end"]), (lambda a, b: a > b)
        f = p.get("filed", "")
        if k not in best or better(f, best[k].get("filed", "")):
            best[k] = p
    return [{k: p[k] for k in KEEP if k in p} for _, p in sorted(best.items())]


def refresh(ticker, cik):
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(cik):010d}.json"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        raw = urllib.request.urlopen(req, timeout=60).read()
    except urllib.error.URLError as e:
        raise SystemExit(
            f"{ticker}: cannot reach data.sec.gov ({e}). This script is the ONLY thing in the "
            f"repository that needs the network; the suite itself does not. Nothing was written, "
            f"so the committed fixtures are untouched.")
    full = json.loads(raw)

    kept, npts, dropped = {}, 0, 0
    for tax, tags in full["facts"].items():
        for tag, v in tags.items():
            if tag not in CONCEPTS:
                continue
            units = {}
            for u, pts in v["units"].items():
                rows = _dedupe(tag, pts)
                dropped += len(pts) - len(rows)
                if rows:
                    units[u] = rows
                    npts += len(rows)
            if units:
                kept.setdefault(tax, {})[tag] = {"units": units}

    doc = {
        "_provenance": {
            "what": "A TRIMMED SEC companyfacts document, committed as EVIDENCE for "
                    "pipeline/test_identity.py.",
            "ticker": ticker, "cik": f"CIK{int(cik):010d}",
            "source_url": url,
            "fetched_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
            "source_bytes": len(raw),
            "concepts_kept": sorted({t for tags in kept.values() for t in tags}),
            "point_fields_kept": list(KEEP),
            "point_fields_dropped": ["fy", "fp", "frame"],
            "points_kept": npts, "points_dropped_as_superseded": dropped,
            "period_rule":
                "ALL periods of the kept concepts are retained — test_identity calls "
                "per_share_identity(window_years=None) on AOS and POOL, which reads the whole "
                "history, and the out-of-window counts it asserts come from periods outside the "
                "default ten-year window. What is dropped is SUPERSEDED RESTATEMENTS: the "
                "readers keep the latest `filed` per (start,end), and split_events the earliest "
                "`filed` per (end,factor), so only the winning point can affect an answer.",
            "every_value_verbatim":
                "Nothing here was computed, rounded or invented; this file is a SUBSET of the "
                "document at source_url, never a substitute for it. The expected verdicts — "
                "FAST's 0.4955 ratio against a tagged 2.0, POOL's 2009 share counts in "
                "thousands — are facts about real filings, and a synthesised fixture would make "
                "the suite tautological: a fix without a test, wearing a test's clothes.",
            "refresh": "python3 harvest/refresh_companyfacts.py",
            "staleness":
                "Compare fetched_utc with today. These are filed historical facts and do not "
                "drift on their own; a refresh matters only when a filer RESTATES a prior "
                "period — which is the very thing this suite exists to detect. If a refresh "
                "moves a verdict, that is a finding, not a fixture to commit unlooked-at.",
        },
        "cik": full.get("cik"), "entityName": full.get("entityName"), "facts": kept,
    }
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, f"CIK{int(cik):010d}.json")
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, separators=(",", ":"), sort_keys=False))
    print(f"  {ticker:5s} {len(raw):>10,} -> {os.path.getsize(dst):>7,} bytes  "
          f"({npts} points kept, {dropped} superseded dropped)")


if __name__ == "__main__":
    want = {a.upper() for a in sys.argv[1:]}
    todo = [c for c in CASES if not want or c[0] in want]
    if not todo:
        raise SystemExit(f"no such ticker. Known: {', '.join(t for t, _ in CASES)}")
    print(f"refreshing {len(todo)} fixture(s) from data.sec.gov into {OUT}")
    for i, (tk, cik) in enumerate(todo):
        refresh(tk, cik)
        if i + 1 < len(todo):
            time.sleep(0.4)                      # SEC asks for <= 10 req/s; this is far under
    print("\n  NOW RUN THE SUITE: cd pipeline && python3 test_identity.py")
    print("  A refresh that moves a verdict is a FINDING (a filer restated), not a commit.")
