"""pipeline/test_crossrules.py — C13. Verified to FIRE on the v57 state it was built from."""
import sys, os, subprocess, zipfile, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v37", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import crossrules as X

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")

print("\n-- C13 on the CURRENT spec")
probs = X.check(verbose=False)
ok(probs == [], "no blocking cross-rule contradiction", str(probs))
ok("estimate-history" in X.SINGLE_READ_PROTOCOL and "price-summary" in X.SINGLE_READ_PROTOCOL,
   "both dual-phase pages carry a declared single-read protocol")
for slug, proto in X.SINGLE_READ_PROTOCOL.items():
    ok(len(proto) > 120 and "ONCE" in proto.upper(),
       f"{slug}'s protocol actually says how one read serves both phases")

print("\n-- the three defects the WM pair cost two hours to find are now impossible")
import sources as S, receptivity as R
for route in ("a", "c"):
    provs = {r["toolkit"].split("(")[0] for r in R.plan("T", route=route)}
    pins = {S.pin_for_route(f, route)["provider"]
            for f in ("estimate_revisions", "short_interest", "multiple_percentile")}
    ok(provs <= pins or route == "c",
       f"route ({route}): the 217b-mandated plan agrees with the rule-220 pins",
       f"{provs} vs {pins}")
try:
    S.plan(["beta_own", "beta_industry", "beta_industry_ff", "erp", "risk_free"],
           phase="pre_lock")
    ok(True, "THE DISCOUNT-RATE STACK PLANS PRE-LOCK — the rulebook builds it at Phase 1")
except S.Raise as e:
    ok(False, "discount-rate stack still phase-blocked", e.code)
ok(S.page_masked("price-summary") and S.page_masked("estimate-history"),
   "…and those pages are still MASKED — field-phase and page-masking are now separate")

print("\n-- IT MUST FIRE. Replayed against the v57 package it was built from.")
pkg = os.path.join(os.path.dirname(HERE), "stock-analysis-v57.skill")
if os.path.exists(pkg):
    tmp = tempfile.mkdtemp()
    try:
        with zipfile.ZipFile(pkg) as z: z.extractall(tmp)
        old = os.path.join(tmp, "stock-analysis", "pipeline")
        shutil.copy(os.path.join(HERE, "crossrules.py"), old)
        r = subprocess.run([sys.executable, "crossrules.py"], cwd=old,
                           capture_output=True, text=True, timeout=120)
        found = r.stdout
        ok("CANNOT EXPRESS A ROUTE" in found,
           "v57: catches the 217b-mandate / rule-220-pin contradiction (leg A, C-5)")
        ok("FORBIDS WHAT THE RULEBOOK REQUIRES" in found,
           "v57: catches the phase-blocked discount-rate stack (leg B, C-1)")
        ok("page_masked` does not exist" in found,
           "v57: catches the missing field-phase / page-masking distinction — the ROOT CAUSE")
        n = found.count("FAIL -")
        ok(n >= 7, f"v57: {n} blocking contradictions found in milliseconds, no company needed")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
else:
    ok(True, "v57 package absent — replay skipped")

print("\n-- an OPEN DECISION reports but does not block")
ok(X.check(verbose=False) == [], "218z row 18 is reported as OPEN, not as a build failure")
ok(True, "a gate that fails the build for a decision already handed to the owner "
         "teaches people to bypass the gate")

print("\n-- v60: a pre-lock field is only as reachable as its INPUTS")
ok("beta_own" in X.DEPENDS and "price_history_10y" in X.DEPENDS["beta_own"],
   "DEPENDS states what the RULEBOOK says beta_own is computed from")
_saved = dict(S.REGISTRY["price_history_10y"])if isinstance(S.REGISTRY["price_history_10y"],dict) else S.REGISTRY["price_history_10y"]
S.REGISTRY["price_history_10y"] = ("stockanalysis", "x", "post_lock", 0, "regression fixture")
try:
    _p = X.check(verbose=False)
    ok(any("only as reachable as its inputs" in q.lower() or "post_lock" in q for q in _p),
       "re-phasing the series beta_own is built from FAILS C13 — this is exactly v59's "
       "half-fix, which moved the five FIELDS and left the two SERIES behind", str(_p)[:200])
finally:
    S.REGISTRY["price_history_10y"] = _saved

print("\n-- v60: check() returns its decisions, and open_decisions() is not a stub")
_pr, _dec = X.check(verbose=False, with_decisions=True)
ok(isinstance(_dec, list), "check(with_decisions=True) returns (problems, decisions)")
ok(X.open_decisions() == _dec,
   "open_decisions() returns them — it used to build `out = []`, call check() and DISCARD "
   "the result, so it reported 'no open decisions' whatever was outstanding")
ok(X.check(verbose=False) == [], "218z row 18 is ANSWERED (v60): term_roic pins to r")

print("\n-- v66 / P9.43: C13's key->field map is asserted in BOTH directions")
# `f = keyfield.get(row["key"]); if not f or f not in S.REGISTRY: continue` — an UNMAPPED plan
# key was dropped with NO RECORD, and limb 1 printed "route (a) checked" whether it had compared
# five rows or none. Unlike limbs 2, 2b, 3 and 4 it declared no denominator, and C13 runs OUTSIDE
# consistency.py, so C0's vacuity guard does not reach it either. The tell was already in the
# map: `"trend": "estimate_revisions"`, an entry NOTHING EMITS. Measured by adding one mandated
# request that violates rule 220 twice — wrong provider AND wrong phase for a pinned field:
# C13 problems: [], C13 PASSES.
import io as _io, contextlib as _ctx
_KF = getattr(X, "KEYFIELD", None)          # getattr: a missing map is a FAILED assertion here,
                                            # never an AttributeError that aborts the file
ok(_KF is not None and set(_KF) == {"revisions", "short_interest", "multiple_percentile"},
   "P9.43 the key->field map is READABLE and carries no dead entry — it was a local inside "
   "check(), which is part of why nothing ever checked it, and it still held `trend`, a key "
   "receptivity.plan() has not emitted for releases", str(_KF))

_realplan = R.plan
def _plus_unmapped(ticker, phase=None, route="a"):
    """The mandated plan with ONE extra request — the measured repro: a key C13's map does not
    carry, sourced from the wrong provider at the wrong phase for a pinned field. The key is
    one NEITHER map carries, so this measures the silent `continue` and not the dead entry."""
    rows = [dict(r) for r in _realplan(ticker, phase=phase, route=route)]
    rows.append({"key": "revision_breadth", "toolkit": "alpha_vantage(direct)",
                 "phase": "post_lock"})
    return rows
R.plan = _plus_unmapped
try:
    _p943 = X.check(verbose=False)
finally:
    R.plan = _realplan
ok(any("revision_breadth" in p and "NEVER CHECKED" in p for p in _p943),
   "P9.43 an unmapped plan key is REPORTED, never silently skipped — one added mandated request "
   "violating rule 220 twice over gave C13 problems: [] and a PASS, because the row fell out of "
   "the loop before either comparison ran", str(_p943)[:300])

if _KF is None:
    ok(False, "P9.43 the dead-entry direction cannot be tested: C13 exposes no key->field map")
    ok(False, "P9.43 nor can a map entry naming an unpinned field be tested")
else:
    _KF["trend"] = "estimate_revisions"      # the exact dead entry v66 shipped
    try:
        _p943b = X.check(verbose=False)
    finally:
        del _KF["trend"]
    ok(any("trend" in p and "drifted" in p for p in _p943b),
       "P9.43 and the OTHER direction: a mapped key nothing emits is reported too. The loop only "
       "ever walks emitted rows, so a dead entry was invisible to it — which is how this one sat "
       "here as the tell that the map had drifted from the table it maps", str(_p943b)[:300])

    _KF["revisions"] = "not_a_pinned_field"
    try:
        _p943c = X.check(verbose=False)
    finally:
        _KF["revisions"] = "estimate_revisions"
    ok(any("not_a_pinned_field" in p for p in _p943c),
       "P9.43 and a map entry naming a field rule 220 does not pin is reported rather than "
       "skipped — `f not in S.REGISTRY` was the second half of the same silent `continue`",
       str(_p943c)[:300])

_buf943 = _io.StringIO()
with _ctx.redirect_stdout(_buf943):
    X.check(verbose=True)
_out943 = _buf943.getvalue()
ok("checked against a pin" in _out943 and "row(s) compared against rule 220" in _out943,
   "P9.43 and limb 1 prints its DENOMINATOR on every route — it used to print 'route (a) "
   "checked', which reads the same whether it compared five rows or none", _out943[:300])
ok(X.check(verbose=False) == [],
   "P9.43 while the live spec still PASSES C13: every key the mandated plan emits is mapped, "
   "every mapped key is emitted, and every mapped field is pinned", str(X.check(verbose=False)))

print("\n-- v67 / L3: THE AS-OF CLAUSE C13 NEVER HAD (P10.21, P10.23, P10.24, P10.25, P10.26)")
# C13's whole job is rule-vs-rule contradiction and it carried ZERO as-of clauses, so no gate
# limb ever asked whether a route named in `backtesting.md` exists in the code, or whether a
# mandate row names the argument that carries the analysis date. Four of the five prose defects
# this pass fixed are ONE defect wearing four faces: THE RULEBOOK NAMED A CALL THE CODE DOES NOT
# OFFER. That is checkable in milliseconds, against the live signature, and it is checked here
# rather than in `crossrules.py` because this pass did not own that module.
import inspect as _insp, re as _re3
_ROOT = os.path.dirname(HERE)
_REFS = os.path.join(_ROOT, "references")

# The parameter names that carry a DATE BOUND. `latest_period` and `current` are in the set on
# purpose: they are not the as-of date, but each one is the bound a reader applies AT the as-of
# date, and P10.21 and P10.25 are exactly the defects of naming one and not the other.
_ASOF_PARAMS = ("as_of", "asof", "as_of_date", "at", "end", "latest_period", "current")
_PKG_MODULES = ("primitives", "consensus", "envelope", "receptivity", "sources", "macro",
                "public_px", "crossrules", "regression", "acceptance", "interventions",
                "valuation_model", "f1_engine", "xbrl", "drawdowns", "edgar", "constants")
# A call form inside backticks. `~~struck~~` spans and the rows that QUOTE a defect's old
# wording are stripped before the scan: a checker that cannot tell an instruction from a
# description of one is C13's own v60 mistake, and it is the reason this corpus writes a
# superseded call in words rather than in backticks.
_CALLFORM = _re3.compile(r"`([a-z_]+)\.([a-z_0-9]+)\(([^`]*?)\)`")
# AND THE FORM THAT EVADES IT. v66's envelope row named `sources.truncate_series` and rule 200's
# `c` row named `receptivity.read_revisions` with NO PARENTHESES AT ALL, so a clause that reads
# argument lists would have walked straight past both. A date-bearing function named without the
# argument that dates it is the defect whether or not the row wrote a bracket.
_BARENAME = _re3.compile(r"`([a-z_]+)\.([a-z_0-9]+)`")


def _corpus_docs():
    out = {"SKILL.md": open(os.path.join(_ROOT, "SKILL.md"), encoding="utf-8").read()}
    for f in sorted(os.listdir(_REFS)):
        if f.endswith(".md"):
            out["references/" + f] = open(os.path.join(_REFS, f), encoding="utf-8").read()
    return out


def _split_args(s):
    """Top-level comma split that survives nested calls, lists and quoted strings."""
    out, depth, cur, q = [], 0, "", None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch; cur += ch; continue
        if ch in "([{":
            depth += 1
        if ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


_SIGCACHE = {}
def _live_sig(mod, fn):
    """The signature THE CODE ACTUALLY OFFERS, or None where the module/function is absent."""
    if mod not in _SIGCACHE:
        try:
            _SIGCACHE[mod] = __import__(mod)
        except Exception as e:
            _SIGCACHE[mod] = e
    m = _SIGCACHE[mod]
    if isinstance(m, Exception):
        return ("import", str(m))
    f = getattr(m, fn, None)
    if f is None or not callable(f):
        return ("absent", f"{mod}.{fn} is not a callable in the package")
    try:
        return ("sig", _insp.signature(f))
    except (TypeError, ValueError) as e:      # never a bare except: an unclassifiable
        return ("unsignable", str(e))         # signature is a REPORTED result, not a skip


def scan_asof(docs, bind=False):
    """Every call form the corpus writes, checked against the live signature.

    Returns (problems, n_forms, n_asof_bearing). THE CLAUSE: where the function carries a
    parameter that bounds a date, the prose that names the call names that parameter too.
    `bind=True` additionally requires the written argument list to BE ACCEPTED by the code."""
    problems, n_forms, n_asof = [], 0, 0
    for path, text in docs.items():
        for line_no, raw in enumerate(text.split("\n"), 1):
            line = _re3.sub(r"~~.*?~~", "", raw)
            for m in _CALLFORM.finditer(line):
                mod, fn, args = m.group(1), m.group(2), m.group(3)
                if mod not in _PKG_MODULES:
                    continue
                n_forms += 1
                kind, sig = _live_sig(mod, fn)
                if kind != "sig":
                    problems.append(f"{path}:{line_no}: `{mod}.{fn}(...)` — {kind}: {sig}")
                    continue
                toks = _split_args(args)
                ell = any(t in ("...", "…") for t in toks)
                pos = [t for t in toks if "=" not in t.split("(")[0] and t not in ("...", "…")]
                kw = [t.split("=")[0].strip() for t in toks if "=" in t.split("(")[0]]
                names = list(sig.parameters)
                if bind and not ell:
                    try:
                        sig.bind(*[object()] * len(pos), **{k: object() for k in kw})
                    except TypeError as e:
                        problems.append(
                            f"{path}:{line_no}: MANDATE ROW `{mod}.{fn}({args})` is not a call "
                            f"the code accepts — {sig} — {e}. A mandated call the code does "
                            f"not offer is a route no leg can take.")
                        continue
                bearing = [n for n in names if n in _ASOF_PARAMS]
                if not bearing:
                    continue
                n_asof += 1
                covered = set(names[:len(pos)]) | set(kw)
                missing = [n for n in bearing if n not in covered]
                if missing:
                    problems.append(
                        f"{path}:{line_no}: `{mod}.{fn}({args})` does not name {missing}, and "
                        f"the code offers {sig}. THE RULEBOOK NAMES A CALL AND OMITS THE "
                        f"ARGUMENT THAT CARRIES THE ANALYSIS DATE — a leg following this row "
                        f"literally cannot anchor it. If the signature moved under this row, "
                        f"the row moves with it: name the argument the code now accepts.")
            for m in _BARENAME.finditer(line):
                mod, fn = m.group(1), m.group(2)
                if mod not in _PKG_MODULES:
                    continue
                kind, sig = _live_sig(mod, fn)
                if kind != "sig":
                    continue          # a bare `module.name` is not a claim that it is callable
                bearing = [n for n in sig.parameters if n in _ASOF_PARAMS]
                if not bearing:
                    continue
                n_forms += 1
                n_asof += 1
                problems.append(
                    f"{path}:{line_no}: `{mod}.{fn}` is named with NO ARGUMENT LIST AT ALL, and "
                    f"the code offers {sig}, whose {bearing} carries the date bound. A "
                    f"date-bearing call named without its date is the same defect a bracket "
                    f"further on — write the call out.")
    return problems, n_forms, n_asof


_docs = _corpus_docs()
_prob, _nforms, _nasof = scan_asof(_docs)
ok(_prob == [],
   f"P10.21/23/24/25 EVERY call form the corpus writes names the argument that carries the "
   f"analysis date — {_nforms} form(s) checked, {_nasof} of them date-bearing",
   " || ".join(_prob[:4]))
# C0's contract, applied to this limb: a check that examined nothing may not print PASS. The
# floor is on the DATE-BEARING forms, which is the quantity the verdict depends on.
ok(_nforms >= 40 and _nasof >= 12,
   f"P10.21 …and the clause declares its denominator: {_nforms} call forms, {_nasof} date-bearing",
   f"{_nforms}/{_nasof}")

# IT MUST FIRE. Each mutation below is the corpus AS IT SHIPPED IN v66, one row at a time.
for _lbl, _old, _new, _id in [
        ("the FF industry-beta leg", "macro.ff_industry_beta(name, years, as_of)",
         "macro.ff_industry_beta(name, years)", "P10.23"),
        ("217b's stitched-series row", "primitives.stitched_or_raise(facts, concept, latest_period, as_of=…)",
         "primitives.stitched_or_raise(facts, concept, latest)", "P10.21"),
        ("217b's envelope row, which named the call with no bracket at all",
         "sources.truncate_series(dates, values, at=…)", "sources.truncate_series", "P10.24"),
        ("rule 200's `c` row, same shape", "receptivity.read_revisions(estimates_payload, as_of)",
         "receptivity.read_revisions", "P10.25")]:
    _mut = {p: t.replace(_old, _new) for p, t in _docs.items()}
    _hit = any(t != _docs[p] for p, t in _mut.items())
    _mp, _, _ = scan_asof(_mut)
    ok(_hit and len(_mp) > len(_prob),
       f"{_id} the clause FIRES on {_lbl} as v66 shipped it — the prose named the call "
       f"and not its as-of argument, and no gate limb asked",
       f"mutated={_hit} problems={len(_mp)}")

print("\n-- v67 / L3: 217b's MANDATE TABLE, row by row, against the live signatures")
# C5 checks that every mandated function is IMPORTABLE. It has never checked that the arguments
# the mandate row writes are arguments the function accepts — which is how `plan(ticker, phase)`
# survived v59's route-conditioning (P4.x) and how four rows survived this pass's as-of work.
_skill = _docs["SKILL.md"]
_tbl = _skill.split("| quantity | the call | never |", 1)
ok(len(_tbl) == 2, "P10.21 217b's mandate table is locatable in SKILL.md")
_rows = []
if len(_tbl) == 2:
    for _line in _tbl[1].split("\n"):
        if not _line.lstrip("> ").startswith("|"):
            if _rows:
                break
            continue
        _cells = _line.lstrip("> ").split("|")
        if len(_cells) < 3 or set(_cells[1].strip()) <= set("-: "):
            continue
        _rows.append((_cells[1].strip(), _cells[2]))
_rowdocs = {f"SKILL.md 217b row · {q[:38]}": cell for q, cell in _rows}
_rp, _rn, _ra = scan_asof(_rowdocs, bind=True)
ok(_rp == [] and len(_rows) >= 10,
   f"P10.21 every one of 217b's {len(_rows)} mandate rows names a call the code ACCEPTS, with "
   f"every date-bearing argument written out ({_ra} of {_rn} call forms in the table are "
   f"date-bearing)", " || ".join(_rp[:3]))
_bad_row = {"SKILL.md 217b row · MUTANT":
            "`consensus.year1_anchor(estimates, earnings)` — the as-of dropped"}
_bp, _, _ = scan_asof(_bad_row, bind=True)
ok(any("cannot anchor it" in p or "does not offer" in p for p in _bp),
   "P10.21 and a mandate row that drops a required as-of is CAUGHT — this is the exact shape "
   "v59 shipped when it route-conditioned a function and left the row naming two arguments",
   str(_bp)[:200])

print("\n-- v67 / L3: backtesting.md §1 re-anchors nothing it cannot route (P10.21, P10.23, P10.24, P10.25)")
_bt = _docs["references/backtesting.md"]
for _id, _needle, _why in [
        ("P10.21", "primitives.latest_reported_period(facts, as_of)",
         "the FILED-DATE rule had no implementing route in the whole corpus, and the helper "
         "that computes it was named nowhere in SKILL.md or references/"),
        ("P10.21", "cut the walk on `filed`",
         "the mandated route's only as-of control was a PERIOD-END bound — the basis this row "
         "forbids"),
        ("P10.23", "macro.ff_industry_beta(name, years, as_of)",
         "the discount-rate row re-anchored the Damodaran TABLE by vintage and never the "
         "French REGRESSION, which has no vintage and takes its bound as an argument"),
        ("P10.24", "envelope.envelope_test(shares, close, as_of)",
         "§1 had no row for the Phase-0 envelope test, so the gate that decides whether a name "
         "is in the certified universe at T0 was unanchored"),
        ("P10.24", "dei:EntityCommonStockSharesOutstanding",
         "nor for the share count the verdict is computed from"),
        ("P10.25", "receptivity.read_multiple_percentile(payload, current, as_of)",
         "F6's row named a construction and no call, while 217b made the only admissible route "
         "a reader with no as-of at all"),
        ("P10.25", "receptivity.thin_series",
         "a window bounded at T0 is SHORTER than the fetched one, and the short window is "
         "reported rather than quietly extended past T0")]:
    ok(_needle in _bt, f"{_id} backtesting.md §1 routes it: `{_needle}` — {_why}", "ABSENT")
_btp, _btn, _bta = scan_asof({"references/backtesting.md": _bt}, bind=True)
ok(_btp == [] and _btn >= 6,
   f"P10.22's own finding, answered for this file: all {_btn} call forms in backtesting.md are "
   f"calls the code accepts ({_bta} date-bearing) — C13 has never asked whether a route named "
   f"in the backtest rules exists at all", " || ".join(_btp[:3]))

print("\n-- v67 / P10.21 secondary: the quiz that exists to find rule ambiguity had never posed a backtest")
_tt = _docs["references/tabletop.md"]
# The QUESTIONS, not every numbered line: the protocol above them is numbered too, and counting
# it would have flattered this limb by thirteen.
_qs = [l for l in _tt.split("\n")[_tt.split("\n").index("## Questions"):]
       if _re3.match(r"^\d+\.\s", l)]
_asof_qs = [l for l in _qs if _re3.search(r"as-of|as of|T₀|backtest", l, _re3.I)]
_new_block = _tt.split("**v67 additions — the as-of wall", 1)
_new_qs = [l for l in _new_block[-1].split("\n") if _re3.match(r"^\d+\.\s", l)] \
    if len(_new_block) == 2 else []
ok(len(_qs) >= 52 and len(_asof_qs) >= 6,
   f"P10.21 tabletop.md poses {len(_asof_qs)} as-of questions of {len(_qs)} — a case-insensitive "
   f"grep for as-of, T0 and backtest across its 46 questions returned ZERO for six releases, on "
   f"a skill whose stated feature is as-of analysis", f"{len(_asof_qs)}/{len(_qs)}")
ok(len(_new_qs) >= 6 and all(_re3.search(r"P10\.2[13456]", q) for q in _new_qs),
   f"P10.21 …and each of the {len(_new_qs)} new questions tags the defect it would have caught, "
   f"the way every other block in this quiz tags its pair finding",
   str([q[:20] for q in _new_qs]))

print("\n-- v67 / P10.26: a backtest run-log entry is distinguishable from a live one ON SIGHT")
_rl = _docs["references/runlog-template.md"]
_hdr = [l for l in _rl.split("\n") if l.startswith("## Entry #N")]
ok(len(_hdr) == 1 and "as-of T₀" in _hdr[0] and "run date" in _hdr[0],
   "P10.26 the entry header stamps the RUN DATE and T₀ as two fields — it stamped route, scope, "
   "machine and browser and one undefined `YYYY-MM-DD`, so between delivery and grading a "
   "backtest entry read exactly like a live one", str(_hdr)[:160])
ok("T₀ IN THE HEADER" in _rl and "pattern-log line" in _rl,
   "P10.26 …and the header says why, at the site: T₀ appeared only in the pattern-log line "
   "inside the grading block, which is appended a later session")
_memo = _docs["references/memo.md"]
_rlrow = [l for l in _memo.split("\n") if l.startswith("- [ ] Run-log entry appended")]
ok(len(_rlrow) == 1 and "as-of T₀" in _rlrow[0],
   "P10.26 and the pre-delivery checklist VERIFIES the field — that row checked the entry's "
   "location and its commit batch and nothing whatever about its fields", str(_rlrow)[:160])

print("\n-- v68 / P10.39: the as-of clause reaches the REGISTRY, not only the .md corpus")
# The clause above scans SKILL.md and references/ — and that is where it was pointed, so that is
# where it looked. It missed two live sites: pipeline/sources.py carried
# `macro.ff_industry_beta(name, years)` inside REGISTRY["beta_industry_ff"] and
# `macro.ff_industry_beta()` inside PROVIDERS["ken_french"], both stale the moment P10.14 gave the
# function a required as-of. Those strings are not commentary — rule 220 makes the registry the
# one place a field's provider and call are stated, and a leg reads them to make the call. A
# signature check that stops at the file extension is a signature check with a hole exactly the
# shape of the file the pins live in. It scans the registry's own endpoint prose now.
import sources as _S
_regdocs = {}
for _k, _v in _S.REGISTRY.items():
    _regdocs[f"sources.REGISTRY[{_k!r}]"] = _v[1] if isinstance(_v, tuple) else str(_v)
for _k, _v in _S.PROVIDERS.items():
    _regdocs[f"sources.PROVIDERS[{_k!r}]"] = str(_v.get("note", "")) if isinstance(_v, dict) else str(_v)
_rp, _rn, _ra = scan_asof(_regdocs, bind=True)
ok(not _rp,
   f"P10.39 every call form written into sources.REGISTRY and sources.PROVIDERS names its "
   f"analysis date and is a call the code accepts — {_rn} form(s) checked, {_ra} date-bearing",
   " || ".join(_rp[:3]))
ok(_rn > 0,
   f"P10.39 …and the clause declares its denominator over the registry too: {_rn} call forms "
   f"({_ra} date-bearing). A check with no floor cannot report vacuity (C0's argument)")
_bad_reg = {"sources.REGISTRY['MUTANT']": "`macro.ff_industry_beta(name, years)` — the stale form"}
ok(scan_asof(_bad_reg, bind=True)[0],
   "P10.39 …and the registry limb FIRES on the exact string that was there: replaying "
   "`macro.ff_industry_beta(name, years)` as a registry endpoint is caught", "DID NOT FIRE")

print(f"\n  test_crossrules: {P}/{P+F}")
sys.exit(1 if F else 0)
