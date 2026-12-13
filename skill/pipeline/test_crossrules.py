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
# v76 / P11.87: the second assertion here was `ok(True, "a gate that fails the build for a
# decision already handed to the owner teaches people to bypass the gate")` — an argument for the
# design rather than a test of it, unable to fail, counted as evidence on every release. The
# reasoning is kept in the message of the assertion that actually tests it.
#
# v77 / P11.110: AND THE ASSERTION IT WAS FOLDED ONTO WAS `X.check(verbose=False) == []`, WHICH
# CANNOT SEE 218z ROW 18 AT ALL. Measured: delete C13's entire 218z row-18 block from
# crossrules.py — the blocking limb and the decision limb together — and this suite returned
# 115/115, the mutant alive. Line 94 below asserts the same predicate under the opposite message,
# and row 18 is not among the decisions this corpus actually carries either
# (`check(with_decisions=True)` returns only years-since-high-structural-impairment, P11.15), so
# the sentence had been attached to a number with nothing to do with it. It is attached to the
# property the sentence describes now, and that property needs an ENGINE the limb has something
# to say about: C13's limb 5 reads `inspect.getsource(VM.dcf)`, so the three fixtures below are
# real one-function modules swapped into `sys.modules` — the same construction P9.43 uses to
# replace `receptivity.plan` further down, one layer over.
import importlib.util as _iu110, inspect as _insp110
import valuation_model as _VM110
_XT110 = tempfile.mkdtemp(prefix="p11110_")

def _engine110(tag, body):
    """(problems, decisions) from C13 with `valuation_model` replaced by an engine whose SOURCE
    is `body`. Swapped in sys.modules, never on the path, and restored whatever happens: a
    fixture that leaked would judge every later check in this file against a toy engine."""
    p = os.path.join(_XT110, tag + ".py")
    open(p, "w", encoding="utf-8").write(body)
    spec = _iu110.spec_from_file_location("valuation_model", p)
    mod = _iu110.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # Membership, never a defaulted lookup: C13 cannot run at all without this module, so its
    # absence is a defect to be seen and not a None to be restored.
    keep = sys.modules["valuation_model"] if "valuation_model" in sys.modules else None
    sys.modules["valuation_model"] = mod
    try:
        return X.check(verbose=False, with_decisions=True)
    finally:
        if keep is None:
            sys.modules.pop("valuation_model", None)
        else:
            sys.modules["valuation_model"] = keep

try:
    _pD110, _dD110 = _engine110("drifted", "def dcf(s, r):\n"
                                           "    reinv_charge = s.g / s.term_roic\n"
                                           "    return reinv_charge\n")
    ok(any("218z row 18" in d for d in _dD110)
       and not any("218z row 18" in p for p in _pD110),
       "218z row 18 is reported as OPEN, not as a build failure — an engine whose reinvestment "
       "charge has drifted off the discount rate lands in check()'s DECISIONS and in none of its "
       "problems, because a gate that fails the build for a decision already handed to the owner "
       "teaches people to bypass the gate",
       f"problems={[x[:60] for x in _pD110]} decisions={[x[:60] for x in _dD110]}")
    _pZ110, _dZ110 = _engine110("zerobranch", "def dcf(s, r):\n"
                                              "    reinv = s.g / s.term_roic if s.term_roic "
                                              "else 0.0\n    return reinv\n")
    ok(any("growth is free forever" in p for p in _pZ110),
       "P11.110 …and the OTHER half of the same limb BLOCKS: the zero branch the owner's "
       "2026-08-31 answer forbids — a terminal capitalising pre-capex NOPAT with no reinvestment "
       "at all, measured by leg B on WM at +14.4% of base — is a PROBLEM and not a decision, so "
       "'reports rather than blocks' is a distinction this pair of checks can actually draw",
       f"{[x[:70] for x in _pZ110]}")
    _pP110, _dP110 = _engine110("pinned", "def dcf(s, r):\n"
                                          "    reinv = s.g / (s.term_roic or r)\n"
                                          "    return reinv\n")
    ok(not any("218z row 18" in x for x in _pP110 + _dP110),
       "P11.110 …and an engine that pins term_roic to the discount rate is SILENT on both — a "
       "limb that spoke about every engine would be a limb nobody reads, and these three "
       "fixtures are what a deletion of the whole row-18 block now fails",
       f"problems={[x[:60] for x in _pP110]} decisions={[x[:60] for x in _dP110]}")
finally:
    shutil.rmtree(_XT110, ignore_errors=True)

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
# v77 / P11.110: this was `X.check(verbose=False) == []` alone — the same predicate as the
# assertion 20 lines above under the OPPOSITE message, and true of any tree in which the row-18
# block does not exist. The verdict is kept and the SHIPPED ENGINE is read beside it, so the
# sentence "term_roic pins to r" is now a statement about the engine that has to hold.
_SRC110 = "\n".join(l.split("#")[0] for l in _insp110.getsource(_VM110.dcf).splitlines())
ok(X.check(verbose=False) == [] and "if s.term_roic else 0.0" not in _SRC110
   and "term_roic" in _SRC110,
   "218z row 18 is ANSWERED (v60): term_roic pins to r — read off valuation_model.dcf's own "
   "source, not inferred from an empty problem list",
   f"zero-branch={'if s.term_roic else 0.0' in _SRC110}")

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

print("\n-- v69 / L4: THE RULEBOOK AGAINST ITSELF (P11.34-P11.46)")
# Pass 8 read the corpus for rule-against-rule contradiction. Eleven of the findings live in
# SKILL.md and the three valuation/scoring reference files, and every one of them is a property
# of the SHIPPED TEXT — a band that does not tile, a count stated three ways, a destination that
# was dissolved five releases ago. So they are asserted the way the prose limbs above are: by
# parsing the corpus. THE ROOT IS OVERRIDABLE for one reason only — each of these limbs was run
# against the stashed pre-fix copies to prove it FIRES, which is the discipline `consistency.py`
# already expresses with STOCK_ANALYSIS_TREE. An override that does not resolve to a corpus is a
# RAISE and never a silent fall back to the live tree, because a limb that quietly re-pointed
# itself at the fixed corpus would report PASS on the defect it was aimed at.
_L4ROOT = os.environ.get("STOCK_ANALYSIS_L4_ROOT") or _ROOT
if not os.path.exists(os.path.join(_L4ROOT, "SKILL.md")):
    raise FileNotFoundError(
        f"STOCK_ANALYSIS_L4_ROOT={_L4ROOT!r} carries no SKILL.md. Point it at a corpus root "
        f"(a directory holding SKILL.md and references/), or unset it to read the live tree.")


def _l4_docs(root):
    out = {"SKILL.md": open(os.path.join(root, "SKILL.md"), encoding="utf-8").read()}
    for f in ("scoring.md", "valuation.md", "valuation-industry.md"):
        out["references/" + f] = open(os.path.join(root, "references", f), encoding="utf-8").read()
    return out


# LIVE TEXT = the corpus with `~~struck~~` spans removed. This rulebook's authoring style puts
# the correction note INSIDE the corrected paragraph and quotes the old wording there, so a
# checker that cannot tell an instruction from a description of one would fire on every fix in
# this release — the same mistake C13 made on its own comment in v60.
def _live(text):
    return _re3.sub(r"~~.*?~~", "", text)


_L4 = {k: _live(v) for k, v in _l4_docs(_L4ROOT).items()}
_SK, _SC, _VA, _VI = (_L4["SKILL.md"], _L4["references/scoring.md"],
                      _L4["references/valuation.md"], _L4["references/valuation-industry.md"])


def _absent(doc, phrase, id_, why):
    ok(phrase not in _L4[doc], f"{id_} {doc} no longer carries `{phrase}` as live instruction — {why}",
       "STILL LIVE")


def _present(doc, phrase, id_, why):
    ok(phrase in _L4[doc], f"{id_} {doc} states it: `{phrase}` — {why}", "ABSENT")


# ---- P11.34 · rule 205's expectation bar classified 60 of 100 percentile points -------------
_bar = [l for l in _SK.split("\n") if "**Expectation bar**" in l]
ok(len(_bar) == 1, "P11.34 rule 205 read 1 is locatable in SKILL.md", str(len(_bar)))
_bands = _re3.findall(r"`\[(\d+),\s*(\d+)([\)\]])`\s*(receptive|neutral|hostile)",
                      _bar[0] if _bar else "")
_owners = {}
for _lo, _hi, _close, _lbl in _bands:
    for _p in range(0, 101):
        if int(_lo) <= _p < int(_hi) or (_close == "]" and _p == int(_hi)):
            _owners.setdefault(_p, []).append(_lbl)
_unowned = [p for p in range(101) if len(_owners.get(p, [])) != 1]
ok(len(_bands) == 3 and not _unowned,
   f"P11.34 the expectation bar's three bands PARTITION the percentile line — all 101 integer "
   f"percentiles land in exactly one of {[b[3] for b in _bands]}. It read '<20th receptive, "
   f"40-60th neutral, >80th hostile': 41 points carried no label, and this is one of the three "
   f"votes that move `c` a rung, 0.14 of the Investment Opportunity Score",
   f"bands={_bands} unowned={_unowned[:8]}")
ok(_owners.get(30) == ["neutral"] and _owners.get(70) == ["neutral"]
   and _owners.get(10) == ["receptive"] and _owners.get(90) == ["hostile"],
   "P11.34 …and the two gaps land in NEUTRAL, moving no percentile that already had a label — "
   "the 30th and 70th are neutral, the 10th still receptive, the 90th still hostile",
   str({k: _owners.get(k) for k in (10, 30, 70, 90)}))
_absent("SKILL.md", "40–60th neutral", "P11.34", "the three-anchor form was not a partition")

# ---- P11.35 · rule 219 stated three different suite counts in one paragraph -----------------
_219 = _SK.split("**219 (v44). THE RELEASE GATE", 1)
ok(len(_219) == 2, "P11.35 rule 219 is locatable in SKILL.md")
_219body = _219[1].split("**Quarterly-only guiders", 1)[0] if len(_219) == 2 else ""
_counts = _re3.findall(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
                       r"thirteen|\d+)\s+suites\b", _219body)
ok(not _counts,
   "P11.35 rule 219 states NO suite count of its own — it said `the three suites` and, three "
   "lines later, `the eight suites`, while release.sh ran eleven and the header said eleven. "
   "Both digits are struck rather than corrected: a count restated in the rulebook goes stale "
   "the next time a suite is added, which is rule 214's discipline applied to a count",
   str(_counts))
ok("`scripts/release.sh` enumerates" in _219body and "that list is the count" in _219body,
   "P11.35 …and it names WHERE the count is derived from instead of restating it",
   _219body[:200])
for _suite in ("pipeline/test_identity.py", "pipeline/test_engine.py",
               "pipeline/test_datalayer.py", "pipeline/test_interventions.py"):
    ok(_suite in _219body,
       f"P11.35 rule 219 names `{_suite}` — the three carrying the P4.x and P5.x regressions "
       f"were named NOWHERE in the rulebook while the rule claimed a count of eight", "ABSENT")

# ---- P11.36 · 218(iii-b)'s evidence recomputed against the terminal dcf() actually uses -----
import valuation_model as _V


def _tv(g, troic, r=0.072):
    """THE TERMINAL THE ENGINE ACTUALLY COMPUTES, measured by running `dcf()` — not the
    rulebook's description of it re-typed here, which is the mistake being corrected. Both
    legs share one revenue, margin, capex and D&A path, so the ratio of the two terminals
    isolates the (g, terminal ROIC) pair. `pv_tv` is un-discounted back to the terminal
    year so the comparison is on the terminal itself."""
    inp = _V.Inputs(r=r, g=g, shares=1.0, tax=0.21)
    s = _V.Scenario(rev0=1000.0, growth=[0.03] * 5, opm=[0.15] * 5, capex=[0.05] * 5,
                    da=[0.04] * 5, capex_pct=True, da_pct=True, term_opm=0.15, term_roic=troic)
    return _V.dcf(inp, s)["pv_tv"] * (1 + r) ** 5


_eng = _tv(0.030, 0.14) / _tv(0.025, 0.15) - 1
_gordon = ((1 + 0.030) / (0.072 - 0.030)) / ((1 + 0.025) / (0.072 - 0.025)) - 1
ok(abs(_V.dcf(_V.Inputs(r=0.072, g=0.03, shares=1.0, tax=0.21),
               _V.Scenario(rev0=1000.0, growth=[0.03] * 5, opm=[0.15] * 5, capex=[0.05] * 5,
                           da=[0.04] * 5, capex_pct=True, da_pct=True, term_opm=0.15,
                           term_roic=0.14))["reinv"] - 0.03 / 0.14) < 1e-12,
   "P11.36 the engine's terminal really does carry the reinvestment charge `g / terminal ROIC` "
   "(218z row 18) — the recomputation below runs through `dcf()`, so it measures the code and "
   "not the rulebook's account of it")
ok(abs(_eng - 0.0602) < 0.0002 and abs(_gordon - 0.1245) < 0.0002,
   f"P11.36 the POOL pair's unpinned terminal pair is worth {_eng*100:.2f}% of terminal value "
   f"under the engine's terminal, and {_gordon*100:.2f}% only under a plain Gordon terminal with "
   f"NO reinvestment charge — i.e. only if terminal ROIC has no effect, which is one of the two "
   f"objects 218(iii-b) pins", f"{_eng:.5f}/{_gordon:.5f}")
_iiib = [l for l in _SK.split("\n") if "(iii-b) Terminal `g` and terminal ROIC are PINNED" in l]
ok(len(_iiib) == 1 and f"{_eng*100:.2f}% of terminal value" in _iiib[0],
   f"P11.36 218(iii-b)'s evidence sentence carries the engine's figure, {_eng*100:.2f}% — it "
   f"said ~12%, an overstatement of {_gordon/_eng:.2f}x, and a leg sizing a deviation under its "
   f"one-step allowance calibrated against a number twice too large",
   (_iiib[0][:200] if _iiib else "ABSENT"))
_absent("SKILL.md", "most of a 10.9% gap", "P11.36",
        "6.02% of TV at 70-74% of the group is ~4.2% of group value, under 40% of that gap")
ok(len(_iiib) == 1 and "under 40% of that gap" in _iiib[0] and "PIN is unaffected" in _iiib[0],
   "P11.36 …and the downstream clause is restated with the pin explicitly untouched",
   (_iiib[0][-300:] if _iiib else "ABSENT"))

# ---- P11.37 · one sentence, two opposite dispositions for row 12 ----------------------------
for _ph in ("is optional in an F1-only run", "in F1-only and named as such"):
    _absent("SKILL.md", _ph, "P11.37",
            "data-sources.md row 12 is CORE with `Pause and ask — there is no substitute route`, "
            "and the same sentence already stopped the run without it")
_r12 = [l for l in _SK.split("\n") if "Row **12** (Price History)" in l]
ok(len(_r12) == 1 and "requisitioned in an F1-only run exactly as in a full run" in _r12[0]
   and "the run STOPS at that step" in _r12[0],
   "P11.37 row 12 carries ONE disposition — requisitioned in both scopes, and the run stops "
   "without it. P9.57 rewrote the second half of this sentence in v67 and left the first half "
   "standing, so a leg reading the opening clause met the stop mid-run",
   (_r12[0][:200] if _r12 else "ABSENT"))

# ---- P11.31 / P11.24 / P11.22 · the two SKILL.md sites that went stale in another file ------
# Fixer D's data-sources.md and requisition-manual.md fixes moved two counts SKILL.md restates.
# Neither digit is replaced with a new digit: the enumeration is completed and the count is
# cited to the file that owns it, which is rule 214's contract and the same argument that
# struck rule 219's two suite counts above.
_topo = [l for l in _SK.split("\n") if l.startswith("0a. **Retrieval topology.**")]
ok(len(_topo) == 1 and "in four lines" not in _topo[0]
   and "`Firecrawl: n credits this run`" in _topo[0]
   and "`Alpha Vantage: n/25 used this run`" in _topo[0],
   "P11.31 the topology block enumerates the Firecrawl line as a MEMBER and states no count — "
   "SKILL.md said `four lines` and named four while data-sources.md §12a has mandated the "
   "Firecrawl line in this block since v35, so two legs printed receipts of different length "
   "for one run. This was the row's third site", (_topo[0][-220:] if _topo else "ABSENT"))
_absent("SKILL.md", "beyond the `COMPANY_OVERVIEW` beta leg", "P11.24",
        "retired in v45: `beta_own` pins to `stockanalysis` at av_cost 0 and COMPANY_OVERVIEW "
        "is in no registry endpoint, while the three fields that DO charge quota were unnamed")
_avpaid = sorted(k for k, v in S.REGISTRY.items()
                 if isinstance(v, tuple) and len(v) > 3 and v[0] == "alpha_vantage" and v[3])
ok(_avpaid == ["consensus_estimates", "earnings_surprise", "splits"]
   and all(f"`{f}`" in _topo[0] for f in _avpaid),
   f"P11.24 …and the topology line names the fields that actually spend Alpha Vantage quota, "
   f"{_avpaid} — read from `sources.REGISTRY`, so the prose and the registry agree by string",
   str(_avpaid))
_cfs = [l for l in _SK.split("\n") if "The requisition for a scoped run is every row" in l]
ok(len(_cfs) == 1 and "does not restate either" in _cfs[0]
   and "Five files, against fourteen" not in _SK,
   "P11.22 the scoped-run requisition CITES data-sources.md §3's CORE tags instead of "
   "restating a count — `Five files, against fourteen for a full run` went stale when row 12 "
   "became CORE in every scope, because `f1_engine.adequacy()` raises without the drawdown "
   "analogue and the old preset could not complete", (_cfs[0][:200] if _cfs else "ABSENT"))

# ---- P11.38 · six live sites instructing against the four-factor score v33 dissolved --------
for _ph, _why in [
        ("four factors, full memo", "the standing scope named a factor COUNT that no longer exists"),
        ("Score all four factors", "a step of the non-negotiable Execution Order, unexecutable as written"),
        ("the full four-factor run", "the standing scope again, in Scoped runs"),
        ("the Factor Q and Factor M reads", "the maintenance-capex basis routed to a dissolved factor"),
        ("the Factor Q / Factor M reads", "the same routing, restated on the same line"),
        ("The Four-Factor Investment Opportunity Score", "the score section's own heading, two "
         "lines above `Score = 0.70E + 0.30Q ... two scored factors`"),
        ("Factors M, Q and S are stated judgments", "M and S were dissolved in v33")]:
    _absent("SKILL.md", _ph, "P11.38", _why)
_present("SKILL.md", "# The Two-Factor Investment Opportunity Score", "P11.38",
         "the heading a reader takes the factor count from now agrees with the weight table under it")
_present("SKILL.md", "the scenario growth paths (rule 206, where Factor M's trend read went)",
         "P11.38", "the maintenance basis keeps TWO live consumers, which is what the rule intends")
ok("Score both scored factors" in _SK and "# The Two-Factor" in _SK,
   "P11.38 the Execution Order's step 25 is executable as written and the score section's "
   "heading agrees with the weight table two lines beneath it — six live sites still instructed "
   "against a four-factor score that v33 dissolved, and one of them was a step of the "
   "non-negotiable Execution Order", "STILL FOUR-FACTOR")

# ---- P11.39 · the band convention's scope, and the two tables it did not name ---------------
_conv = [l for l in _SC.split("\n") if "BAND CONVENTION, STATED ONCE" in l]
ok(len(_conv) == 1, "P11.39 scoring.md's band convention is locatable")
_convline = _conv[0] if _conv else ""
for _named in ("survivability ladder", "Risk Class ladder in §8",
               "ROIC − WACC contribution table in §4", "Interpretation ladder in §8"):
    ok(_named in _convline,
       f"P11.39 the convention's enumeration names `{_named}` — it read `EVERY DISCRETE TIER "
       f"TABLE IN THIS FILE` and then enumerated TWO ladders, and the two readings disagree on "
       f"exactly the tables the enumeration omitted", _convline[:160])
ok("not tier lookups and are not governed here" in _convline,
   "P11.39 …and the piecewise-linear ANCHOR tables are excluded explicitly, so the general half "
   "and the enumerated half now describe one scope", _convline[:160])


def _parse_ladder(text, header):
    """Every band of a discrete tier table, as (lo, hi, hi_closed). Half-open [lo, hi) unless
    the row is the top of a bounded scale, written `>=x`."""
    body = text.split(header, 1)[1].split("\n\n", 1)[0]
    out = []
    for line in body.split("\n"):
        cells = [c.strip().strip("*").strip() for c in line.split("|") if c.strip()]
        if len(cells) < 2 or set(cells[0]) <= set("-: "):
            continue
        spec = cells[0].replace("*", "").strip()
        m = _re3.match(r"^≥\s*([\d.]+)$", spec)
        if m:
            out.append((float(m.group(1)), 10.0, True)); continue
        m = _re3.match(r"^<\s*([\d.]+)$", spec)
        if m:
            out.append((0.0, float(m.group(1)), False)); continue
        m = _re3.match(r"^([\d.]+)\s*[–-]\s*([\d.]+)$", spec)
        if m:
            out.append((float(m.group(1)), float(m.group(2)), False)); continue
    return out


_interp = _parse_ladder(_SC, "| Score | Interpretation |")
_vals = [round(x * 0.1, 1) for x in range(0, 101)]          # "One decimal throughout", scoring.md
_own = {v: sum(1 for lo, hi, cl in _interp if lo <= v < hi or (cl and v == hi)) for v in _vals}
_bad = [v for v in _vals if _own[v] != 1]
ok(len(_interp) == 7 and not _bad,
   f"P11.39 the Interpretation ladder TILES 0.0-10.0 under the half-open convention — {len(_interp)} "
   f"bands, every one-decimal score with exactly one owner. It read `9.0-10.0 / 8.0-8.9 / 7.0-7.9 "
   f"...`, so under the convention's general half a legal 10.0 (`10/10 is rare`) landed in NO "
   f"band, and neither did 8.9, 7.9, 6.9, 5.9 or 4.9", f"bands={_interp} unowned/double={_bad[:8]}")
ok(_own.get(10.0) == 1 and _own.get(8.9) == 1,
   "P11.39 …specifically 10.0 and 8.9, the two the register measured", str(_own.get(10.0)))
_roic = [l for l in _SC.split("\n") if "This table is a LOOKUP and is read under the band" in l]
ok(len(_roic) == 1 and "exactly 5.0pp reads 7–8" in _roic[0] and "exactly 0.0pp reads 5–6" in _roic[0],
   "P11.39 the ROIC-WACC table's shared endpoints are settled at the site: 5.0pp is 7-8 and "
   "0.0pp is 5-6. A leg reading 5.0pp as 5-6 gives 2.0 points of Q at mid-band placement, 0.60 "
   "of the Investment Opportunity Score", (_roic[0][:200] if _roic else "ABSENT"))
_resv = [l for l in _SC.split("\n") if "RESERVED TO THE OWNER" in l and "10.0pp" in l]
ok(len(_resv) == 1 and "no assigned owner" in _resv[0] and "not this pass's to decide" in _resv[0],
   "P11.39 …and the ONE endpoint reserved to the owner — whether `>10pp` reads as `≥10pp` — is "
   "stated in the open and NOT decided here, with the run required to print both contributions. "
   "Swapping one unverified reading for another is not a fix", str(_resv)[:200])

# ---- P11.40 · the central-estimate minimum was two and four, four lines apart ---------------
for _ph in ("Two is the *minimum*", "typically two to five"):
    _absent("references/valuation.md", _ph, "P11.40",
            "`Minimum four central methods, in two independent groups of two` governs — it is "
            "the site memo.md was rewritten against in v61 under P6.9 and the one the "
            "group-average machinery needs")
_present("references/valuation.md", "**FOUR is the minimum", "P11.40",
         "four methods and two give group averages 17.6% and 30.0% apart on one constructed "
         "set — different gate rows and a locked base 3.60% apart on the same evidence")
_present("references/valuation.md", "Minimum four central methods, in two independent groups of two.",
         "P11.40", "the governing site is untouched")
ok("four central methods in two independent groups of two" in _VI
   and "shortfall clause governs" in _VI,
   "P11.40 valuation-industry.md's profile map is reconciled: its two columns are the two "
   "GROUPS, not the method count, and §4's minimum and shortfall clause apply unchanged — the "
   "file's own opening says every rule in valuation.md applies here while the map delivered "
   "exactly two methods per profile", _VI[:0] or "ABSENT")

# ---- P11.41 · the structural floor routed to a consumer that does not exist -----------------
_absent("references/valuation.md", "Factor Q's survivability ladder", "P11.41",
        "that ladder is four balance-sheet tests taking no per-share value; because class = the "
        "worst tier any test assigns, a fifth floor-based test could only LOWER Q — 2.5 points "
        "of Q, 0.75 of score")
_absent("references/scoring.md", "Substituting the survivability floor", "P11.41",
        "the phrase reinforced the phantom; the same section already says the ladder's object is "
        "`never a survivability or structural floor`")
_present("references/scoring.md", "Substituting the structural floor", "P11.41",
         "the object is the growth-free method's floor, not a ladder output")
for _site in ("rule 209's bear adequacy test", "rule 213's closed defect list"):
    ok(_VA.count(_site) >= 1,
       f"P11.41 valuation.md names the floor's REAL consumer `{_site}` — nothing in the gate "
       f"asks whether a named rule object's consumer exists", "ABSENT")
ok("never a survivability or structural floor" in _SC,
   "P11.41 …and scoring.md's live statement of the same fact is untouched", "ABSENT")

# ---- P11.43 · the anti-double-counting map routed three of six rows to dissolved factors ----
for _doc in ("references/scoring.md", "references/valuation.md"):
    _hits = _re3.findall(r"Factor [456]\b", _L4[_doc])
    ok(not _hits,
       f"P11.43 {_doc} routes nothing to a numbered factor dissolved in v33 — the map's whole "
       f"stated job is that every piece of evidence enters the score through exactly one "
       f"mechanism, and three of its six rows pointed at nothing", str(_hits))
for _ph, _why in [
        ("Long-run competitive relevance → **Factor Q**", "scoring.md §4's own words for Q"),
        ("`c`'s receptivity axis in E", "the expectation bar, worth one rung of `c`"),
        ("the scenario growth paths in E", "current KPI direction, rule 206")]:
    _present("references/scoring.md", _ph, "P11.43", _why)
ok("| Key-person risk | **Factor Q's moat and terminal-risk read**" in _VA,
   "P11.43 key-person risk LANDS somewhere — it was the one row of the idiosyncratic-risk "
   "routing table, whose entire purpose is that every risk removed from the discount rate lands "
   "somewhere, that named no reachable destination", "ABSENT")

# ---- P11.44 · rule 211's heading labelled the base gap as the floor gap ---------------------
_211 = [l for l in _VA.split("\n") if "211. The EPV earnings base — DEFINED" in l]
_ev = [l for l in _VA.split("\n") if "$143.36 and $167.16" in l]
ok(len(_211) == 1 and len(_ev) == 1, "P11.44 rule 211's heading and its evidence are locatable")
_floors = [float(x) for x in _re3.findall(r"\$(\d+\.\d\d)", _ev[0] if _ev else "")]
_bases = [float(x) for x in _re3.findall(r"\$(\d+\.\d)bn", _ev[0] if _ev else "")]
_fgap = (max(_floors) / min(_floors) - 1) * 100 if len(_floors) == 2 else None
_bgap = (max(_bases) / min(_bases) - 1) * 100 if len(_bases) == 2 else None
ok(_fgap is not None and abs(_fgap - 16.60) < 0.02 and abs(_bgap - 7.45) < 0.02,
   f"P11.44 recomputed from the rule's own two pairs: the FLOORS are {_fgap:.2f}% apart and the "
   f"BASES {_bgap:.2f}% apart. The data is right and the label was wrong",
   f"{_floors} {_bases}")
ok(len(_211) == 1 and f"cost {round(_fgap)}% of the floor" in _211[0],
   f"P11.44 the heading names the FLOOR gap, {round(_fgap)}% — it said 7%, which is the gap in "
   f"the earnings BASE, and it sits three paragraphs above 211b's `the floors still landed 8.2% "
   f"apart`, so a reader ranked the pre-211 defect as SMALLER than the pre-211b one when it was "
   f"twice as large", (_211[0] if _211 else "ABSENT"))
_absent("references/valuation.md", "silence cost 7% of the floor", "P11.44", "the label was wrong")
_absent("references/valuation.md", "a prior 7% gap closed to zero", "P11.44",
        "211b's restatement named no object for the 7%")

# ---- P11.46 · Factor Q's two ladders were different partitions of one 0-10 quantity ---------
_tbl = _SC.split("| Sustained ROIC − WACC | Contribution |", 1)
ok(len(_tbl) == 2, "P11.46 Factor Q's numeric ladder is locatable")
_numbands = []
if len(_tbl) == 2:
    for line in _tbl[1].split("\n\n", 1)[0].split("\n"):
        cells = [c.strip() for c in line.split("|") if c.strip()]
        if len(cells) != 2 or set(cells[0]) <= set("-: "):
            continue
        m = _re3.match(r"^\*{0,2}(\d+)\*{0,2}\s*[–-]\s*\*{0,2}(\d+)\*{0,2}$", cells[1])
        if m:
            _numbands.append((int(m.group(1)), int(m.group(2))))
_anchor_line = [l for l in _SC.split("\n") if l.startswith("**Anchors. 9–10**")]
_anchbands = [(int(a), int(b)) for a, b in
              _re3.findall(r"(\d+)–(\d+)\*\*", _anchor_line[0] if _anchor_line else "")]
ok(_numbands and _numbands == _anchbands,
   f"P11.46 the numeric ROIC-WACC ladder and the qualitative anchors are ONE partition — "
   f"{_numbands} against {_anchbands}. The numeric one partitioned {{9-10, 7-8, 5-6, 0-3}} and "
   f"the anchors {{9-10, 7-8, 5-6, 3-4, 0-2}}, and the reconciliation rule makes the NUMERIC one "
   f"govern", f"{_numbands} vs {_anchbands}")
_place = [l for l in _SC.split("\n") if "three-position convention: **bottom (x.0–x.2)**" in l]
ok(_numbands and max(hi - lo for lo, hi in _numbands) <= 2
   and len(_place) == 1 and "`x` is the band's LOWER bound" in _place[0],
   "P11.46 …and the three-position placement convention EXECUTES on every band of it: no band "
   "is more than two points wide and `x` is defined as the band's lower bound. On the old "
   "three-wide bottom band two legs both reading `comfortably fits the band description` gave "
   "Q 0.4-0.6 against 2.4-2.6 — 2.0 points of Q, 0.60 of the Investment Opportunity Score, on "
   "what this section calls the modal company", f"{_numbands} place={bool(_place)}")
_absent("references/scoring.md", "| Negative | 0–3 |", "P11.46",
        "a band three points wide under a placement convention written for a band one wide")

print("\n-- v78 / P11.140: C13's phase-contradiction limb was DEAD CODE on all three routes")
# THE MEASURED REPRO. A plan row carried eight keys and `phase` was not among them, so the
# limb's lookup answered None on every row and the guard could not be entered. The limb's own
# note describes the v60 contradiction it exists for — two mandated calls assigning ONE FIELD
# OPPOSITE PHASES — and that contradiction, planted on the plan table, returned ZERO problems.
# The surviving sibling limb fires only in the mirror direction, where the REGISTRY moves, so
# the direction in which the PLAN TABLE moves was unwatched. And the receipt beside it counts
# rows compared by the PROVIDER limb, so the dead sub-limb was invisible to C13's own vacuity
# guard: a check that cannot fire, standing behind a count that says it ran.
import receptivity as _R140
_rows140 = _R140.plan("T", phase="post_lock", route="c")
ok(all("phase" in _r for _r in _rows140)
   and {_r["key"]: _r["phase"] for _r in _rows140}["multiple_percentile"] == "post_lock",
   "P11.140 every plan row CARRIES the phase its table assigns it — the key C13 reads was not "
   "on the row, which is why its guard was always false",
   str([(x["key"], x.get("phase")) for x in _rows140]))
_PHASEMSG140 = "ASSIGN ONE FIELD OPPOSITE PHASES"
ok(not any(_PHASEMSG140 in p for p in X.check(verbose=False)),
   "P11.140 and the shipped spec is CLEAN on it — the repair reports a contradiction, it does "
   "not invent one")
# THE PLANT, in the direction the limb was blind to: the plan table declares `short_interest`
# post-lock while rule 220 pins it pre-lock. Route (c) first, then the route-(a)/(b) table.
_save140c = _R140.REQUESTS["short_interest"]["phase"]
try:
    _R140.REQUESTS["short_interest"]["phase"] = "post_lock"
    _pl140c = X.check(verbose=False)
finally:
    _R140.REQUESTS["short_interest"]["phase"] = _save140c
ok(any(_PHASEMSG140 in p and "short_interest" in p and "route (c)" in p for p in _pl140c),
   "P11.140 the exact v60 contradiction planted on ROUTE (c)'s plan table is caught and named — "
   "it returned zero problems", str([p for p in _pl140c if "phase" in p])[:220])
_save140a = _R140.ROUTE_A_REQUESTS["short_interest"]["phase"]
try:
    _R140.ROUTE_A_REQUESTS["short_interest"]["phase"] = "post_lock"
    _pl140a = X.check(verbose=False)
finally:
    _R140.ROUTE_A_REQUESTS["short_interest"]["phase"] = _save140a
ok(any(_PHASEMSG140 in p and "route (a)" in p for p in _pl140a)
   and any(_PHASEMSG140 in p and "route (b)" in p for p in _pl140a),
   "P11.140 and on the OTHER route table too — the same contradiction planted on the second "
   "route also returned zero, so this was not one route's blind spot",
   str([p for p in _pl140a if _PHASEMSG140 in p])[:220])
ok(X.check(verbose=False) == [],
   "P11.140 and the spec is clean again once the plant is withdrawn — the fixture restores the "
   "table it mutated, so no later assertion in this file is judging a planted corpus")

print("\n-- v78 / P11.142: C13's vacuity floors are PINNED, not merely satisfied")
# THE GUARD THAT GUARDS EVERY OTHER GUARD HAD NO REGRESSION TEST OF ITS OWN. Measured over 14
# mutations of gate and floor constants against all five relevant suites: five floors could be
# set to ZERO with every suite still green, three of them C13's, including the pre-lock floor
# P11.54 exists for. C11 tracks dict KEYS and never VALUES, so a floor lowered to zero is
# invisible to the gate as well as to the suites. The suites asserted that the floors HOLD on the
# shipped corpus and none asserted what the floors ARE.
# EACH NUMBER IS TODAY'S MEASURED VALUE and the comparison RATCHETS: a floor may be raised as the
# spec grows and may never be lowered, which is the shape `C14 prose rows named by a C1 entry`
# already uses. Lowering one to zero fails here by name.
_FLOOR142 = {"plan rows compared against a pin": 9,
             "pre-lock fields checked": 20,
             "dependency pairs compared": 2,
             "certified pages checked": 5,
             "certified slugs checked": 5,
             "governed quantities compared": 10,
             "corpus quantity statements compared": 40}
ok(set(X.FLOORS) == set(_FLOOR142),
   "P11.142 C13 declares exactly the seven floors this check pins — a floor added with no line "
   "here, or one taken out, is reported rather than absorbed",
   f"module={sorted(X.FLOORS)} pinned={sorted(_FLOOR142)}")
for _k142 in sorted(_FLOOR142):
    # INDEXED behind the set comparison above, never a defaulted lookup: an absent floor is the
    # defect this check exists for and must read as a failed assertion.
    _got142 = X.FLOORS[_k142] if _k142 in X.FLOORS else None
    ok(_got142 is not None and _got142 >= _FLOOR142[_k142],
       f"P11.142 C13's floor for {_k142!r} is {_FLOOR142[_k142]} and RATCHETS — it could be set "
       f"to 0 with all eleven suites green", f"got {_got142}")

print(f"\n  test_crossrules: {P}/{P+F}")
sys.exit(1 if F else 0)
