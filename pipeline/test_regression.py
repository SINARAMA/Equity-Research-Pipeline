"""pipeline/test_regression.py — C11. Verified to FIRE, not merely to pass."""
import os, sys, os, zipfile, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regression as R

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def pkg(v): return os.path.join(HERE, f"stock-analysis-{v}.skill")

print("\n-- C11 on a real release pair")
if os.path.exists(pkg("v53")) and os.path.exists(pkg("v45")):
    probs, counts = R.compare(pkg("v53"), pkg("v45"), verbose=False)
    ok(probs == [], "v53 against v45: no silent loss", str(probs))
    ok(counts["numbered rule"][0] > 30, "and it examined a real corpus, not an empty one",
       str(counts))
    ok(counts["python function"][0] > 100, "python functions counted", str(counts))
else:
    ok(True, "release pair not present in this tree — skipped")

print("\n-- IT MUST FIRE. A silent loss, with and without its deletion marker.")
def build(tmp, name, extra_md="", drop_fn=False):
    root = os.path.join(tmp, name, "stock-analysis")
    os.makedirs(os.path.join(root, "references"), exist_ok=True)
    open(os.path.join(root, "SKILL.md"), "w").write(
        "**197.** anchor rule\n**202d** beta rule\nC21 clause\n"
        "`macro.ff_industry_beta(` and `macro.damodaran_erp(`\n"
        "sources: damodaran.com and treasury.gov\n" + extra_md)
    body = "def keeper():\n    return 1\n"
    if not drop_fn:
        body += "\n\ndef doomed():\n    return 2\n"
    os.makedirs(os.path.join(root, "scripts"), exist_ok=True)
    open(os.path.join(root, "scripts", "macro.py"), "w").write(body)
    z = os.path.join(tmp, name + ".skill")
    with zipfile.ZipFile(z, "w") as zf:
        for r, _, fs in os.walk(os.path.join(tmp, name)):
            for f in fs:
                p = os.path.join(r, f)
                zf.write(p, os.path.relpath(p, os.path.join(tmp, name)))
    return z

tmp = tempfile.mkdtemp()
try:
    prev = build(tmp, "prev")
    # (a) function removed, NO marker -> must FAIL
    silent = build(tmp, "silent", drop_fn=True)
    probs, _ = R.compare(silent, prev, verbose=False)
    ok(any("doomed" in p for p in probs),
       "a function removed with NO marker is CAUGHT", str(probs))
    # (b) same removal, WITH a marker -> must PASS
    marked = build(tmp, "marked", extra_md="\n`doomed` was REMOVED: it measured the wrong thing.\n",
                   drop_fn=True)
    probs2, _ = R.compare(marked, prev, verbose=False)
    ok(not any("doomed" in p for p in probs2),
       "the SAME removal, explained at the site, is ALLOWED", str(probs2))
    # (c) a rule silently deleted
    gone_rule = build(tmp, "gone", extra_md="")
    import re
    # strip 202d from the new package's SKILL.md
    root = os.path.join(tmp, "gone", "stock-analysis", "SKILL.md")
    # READ FIRST. `open(path,"w")` truncates before the inner read() runs, so the nested form
    # empties the file and every token "vanishes" — which is a real bug that made this fixture
    # pass for the wrong reason on its first run.
    _txt = open(root).read()
    open(root, "w").write(_txt.replace("**202d** beta rule\n", ""))
    z = os.path.join(tmp, "gone2.skill")
    with zipfile.ZipFile(z, "w") as zf:
        for r, _, fs in os.walk(os.path.join(tmp, "gone")):
            for f in fs:
                p = os.path.join(r, f); zf.write(p, os.path.relpath(p, os.path.join(tmp, "gone")))
    probs3, _ = R.compare(z, prev, verbose=False)
    ok(any("202d" in p for p in probs3) and not any("197" in p for p in probs3),
       "a silently deleted RULE is caught, AND the surviving rules are not false-flagged",
       str(probs3))
    # (d) a data source silently dropped
    nodom = build(tmp, "nodom")
    rootm = os.path.join(tmp, "nodom", "stock-analysis", "SKILL.md")
    _t2 = open(rootm).read()
    open(rootm, "w").write(_t2.replace("damodaran.com and ", ""))
    z2 = os.path.join(tmp, "nodom2.skill")
    with zipfile.ZipFile(z2, "w") as zf:
        for r, _, fs in os.walk(os.path.join(tmp, "nodom")):
            for f in fs:
                p = os.path.join(r, f); zf.write(p, os.path.relpath(p, os.path.join(tmp, "nodom")))
    probs4, _ = R.compare(z2, prev, verbose=False)
    ok(any("damodaran.com" in p for p in probs4),
       "A SILENTLY DROPPED DATA SOURCE IS CAUGHT — the Kenneth French case", str(probs4))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n-- v60: a PROVIDER dropped from sources.py is a dict key, not a def and not markdown")
_keys = R._registry_keys(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ok(len(_keys) > 40, f"{len(_keys)} registry keys extracted by ast — PROVIDERS, REGISTRY, "
                    f"COMPOSITES, the route overrides and the slug tables")
ok(any(k.startswith("PROVIDERS.") for k in _keys) and
   any(k.startswith("REGISTRY.") for k in _keys),
   "including both the provider list and the pins — the Kenneth French drop touched both, "
   "and it passed C11 CLEAN until v60 because PATTERNS only ever read .md files")

print("\n-- v61 / P7.7: a bolded QUANTITY is not a rule citation")
_q = "the gate compared **38 of 67 files** and the legs were **52.8pp** apart"
# v64 / P8.55 CHANGED THIS FIXTURE, and it is worth saying why. It was one sentence, and
# `**213 defect row 4**` cites 213 only as a possessive with no rule form anywhere. That was
# enough while the discriminator was per-occurrence; P8.55 made it CORPUS-SCOPED — a token
# survives if the corpus cites it as a rule SOMEWHERE — so the fixture has to be a corpus
# rather than a sentence. The second line is the citation the real rulebook carries for 213
# in a dozen places. P7.7's own assertions below are unchanged and still test what they tested.
_r = ("see **213 defect row 4** and **rule 211b's** basis, struck by **40c (v39)**\n"
      "**213 (v37). GROUP WEIGHTING.** one defect, one increment, capped at 60/40\n")
ok(R._rule_tokens(_q) == set(),
   "P7.7  a bolded QUANTITY is not a rule citation — '**38 of 67 files**' and '**52.8pp**' "
   "were reported as LOST RULES and blocked the v61 build", str(R._rule_tokens(_q)))
ok({"213", "211b", "40c"} <= R._rule_tokens(_r),
   "P7.7  and every real citation form still registers — the fix may not buy silence with recall",
   str(sorted(R._rule_tokens(_r))))

print("\n-- v62 / P7.8: release.sh must not silently build into a temp dir")
import subprocess as _sp
_rs = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "release.sh"),
           encoding="utf-8").read()
ok("&& pwd" in _rs.split("PKG=")[0].split("OUT=")[-1],
   "P7.8  release.sh resolves its outdir to an ABSOLUTE path — the zip runs inside `cd $STAGE`, "
   "so a relative outdir wrote the package where the EXIT trap deleted it")
ok('[ -s "$PKG" ]' in _rs,
   "P7.8  and it asserts the package EXISTS after zip — `zip` returned 0 having written to the "
   "wrong directory, so `|| fail` never fired and the build claimed success")
ok(_rs.index("fail()") < _rs.index("OUT="),
   "P7.8  and `fail` is defined before its first use, or the outdir guard would be a "
   "'command not found' instead of an abort")

print("\n-- v64 / P8.1: test_identity must survive an unreachable data.sec.gov")
import re as _re
_PIPE = os.path.dirname(os.path.abspath(__file__))
_TI = os.path.join(_PIPE, "test_identity.py")

# HERMETIC BY CONSTRUCTION. The injected sitecustomize.py loads the REAL scripts/xbrl.py from
# disk, replaces ONLY companyfacts, and parks it in sys.modules under the name "xbrl" before
# the suite runs a line. So the substitution does not depend on this machine's network policy:
# it fires identically on a host with full data.sec.gov access, which is the whole point — the
# first attempt to test P8.1 "by just running it here" proved nothing about a networked box.
# sitecustomize is used rather than a PYTHONPATH-shadowed xbrl.py because test_identity does
# `sys.path.insert(0, scripts)` and would import the real module straight past any PYTHONPATH
# stub; sys.modules wins over sys.path unconditionally. os.environ[...] is indexed, not .get(),
# so a mis-wired harness raises KeyError here instead of quietly testing the live network.
_SITE = '''
import os, sys, urllib.error, importlib.util
_real = os.environ["SA_P81_XBRL_PATH"]
_mode = os.environ["SA_P81_XBRL_MODE"]
_spec = importlib.util.spec_from_file_location("xbrl", _real)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
def _companyfacts(cik):
    if _mode == "urlerror":
        raise urllib.error.URLError("Tunnel connection failed: 403 Forbidden [P8.1 injected]")
    raise ValueError("P8.1 injected NON-transport failure")
_mod.companyfacts = _companyfacts
sys.modules["xbrl"] = _mod
'''

def _run_identity(mode, stubdir):
    env = dict(os.environ)
    env["PYTHONPATH"] = stubdir + os.pathsep + env.get("PYTHONPATH", "")
    env["SA_P81_XBRL_PATH"] = os.path.join(HERE, "scripts", "xbrl.py")
    env["SA_P81_XBRL_MODE"] = mode
    return _sp.run([sys.executable, _TI], cwd=_PIPE, env=env,
                   capture_output=True, text=True, timeout=300)

_stub = tempfile.mkdtemp()
try:
    open(os.path.join(_stub, "sitecustomize.py"), "w").write(_SITE)
    _r = _run_identity("urlerror", _stub)
    _out = _r.stdout + _r.stderr
    _lines = _out.split("\n")
    _sum = [l for l in _lines if "passed," in l and "failed" in l]
    _m = _re.search(r"(\d+) passed, (\d+) failed, (\d+) skipped", _sum[-1] if _sum else "")
    _npass, _nfail, _nskip = (int(_m.group(1)), int(_m.group(2)), int(_m.group(3))) if _m else (-1, -1, -1)

    ok(_r.returncode == 0,
       "P8.1  test_identity EXITS 0 with data.sec.gov unreachable — seven bare "
       "xbrl.companyfacts() calls opened the file and the first URLError was unhandled, so the "
       "suite died at line 41 and release.sh step 1 could not run off-network",
       f"rc={_r.returncode} tail={_out.strip().splitlines()[-3:]}")
    ok("PASS  P7.9" in _out,
       "P8.1  and the SYNTHETIC half beneath the live fetches actually ran — the P7.9 sweep's "
       "result line is the proof; it sits at the very foot of the file, past every fetch, and "
       "it was the last thing lost when line 41 threw",
       _out[-400:])
    ok("PASS  P5.14 annual_tag_discontinued" in _out and "PASS  P5.5" in _out,
       "P8.1  including the P5.14 and P5.5 fixtures, which need no network at all")
    ok(_m is not None and _nskip > 0,
       "P8.1  the summary reports a NON-ZERO skip count in its own column — 'N passed, N failed' "
       "had no third column, so a run that lost 26 live checks looked like one that made them",
       _sum[-1] if _sum else "no summary line")
    _skip_lines = [l for l in _lines if "  SKIP  " in l]
    ok(len(_skip_lines) == _nskip and _nskip > 1,
       "P8.1  and every skipped check is printed individually, not hidden behind one blanket "
       "'network down' banner — a banner would conceal HOW MANY checks vanished, which is the "
       "same invisibility the unhandled URLError had",
       f"{len(_skip_lines)} SKIP lines vs skip count {_nskip}")
    # `all()` over an EMPTY list is True, so this asserted nothing at all against the original
    # file — which prints zero SKIP lines because it dies at the first fetch. The non-emptiness
    # is now the first conjunct: a vacuous pass is the failure mode this whole register exists
    # to stop, and it showed up in this very check on its first run.
    ok(_skip_lines and all("CIK" in l and "URLError" in l for l in _skip_lines),
       "P8.1  each SKIP names the CIK and the transport error, so it cannot be read as a pass",
       str(_skip_lines[:1]))
    _sn = {l.split("SKIP  ", 1)[1].split("   ")[0] for l in _skip_lines}
    _pn = {l.split("PASS  ", 1)[1].split("   ")[0] for l in _lines if "  PASS  " in l}
    ok(_sn and not (_sn & _pn) and _npass == len(_pn),
       "P8.1  a SKIPPED case is NEVER counted as a pass — the skip counter is separate from ok, "
       "and no skipped check name appears on a PASS line",
       f"overlap={sorted(_sn & _pn)} npass={_npass} PASS lines={len(_pn)}")

    # THE NEGATIVE DIRECTION, done hermetically rather than argued. Same injection, but
    # companyfacts raises a ValueError — not a transport error. If the handler were widened to
    # `except Exception` the suite would print SKIPs and exit 0, which is exactly the failure
    # mode a degrade-to-skip fix invites: it would hide a real SourcingRaise or a wrong verdict
    # as "network trouble". It must still abort.
    _n = _run_identity("valueerror", _stub)
    ok(_n.returncode != 0,
       "P8.1  a NON-transport failure still FAILS the suite — an injected ValueError out of "
       "companyfacts must not degrade to a SKIP; only URLError/OSError may",
       f"rc={_n.returncode}")
    ok("SKIP" not in _n.stdout.split("instrument soundness")[0],
       "P8.1  and it is not reported as a skip on the way past", _n.stdout[:300])
finally:
    shutil.rmtree(_stub, ignore_errors=True)

# The source check, on top of the behavioural pair above: read the handler and confirm it names
# ONLY transport types. Comment lines are stripped FIRST — this file and test_identity both
# DESCRIBE the defect in prose, and a checker that cannot tell an instruction from a description
# of one is the mistake C13 made on its first run (v60).
_ti_code = "\n".join(l for l in open(_TI, encoding="utf-8").read().split("\n")
                     if not l.lstrip().startswith("#"))
_body = _ti_code.split("def _live_fetch(", 1)[-1].split("\ndef ", 1)[0]
_named = set()
for _clause in _re.findall(r"except\s+([^:]+):", _body):
    _named |= {t.strip() for t in _clause.split(" as ")[0].strip().strip("()").split(",") if t.strip()}
ok(_named and _named <= {"urllib.error.URLError", "OSError", "urllib.error.HTTPError"},
   "P8.1  the transport handler's except clause names ONLY transport exception types — no bare "
   "except, no `except Exception`, which would swallow a SourcingRaise as network trouble",
   str(sorted(_named)))
ok("per_share" not in _body and _body.count("try:") == 1,
   "P8.1  and the FETCH is the only statement inside the try — per_share_or_raise and "
   "per_share_identity are called outside it, so an assertion failure cannot be caught",
   f"per_share in handler={'per_share' in _body} try count={_body.count('try:')}")

import io, contextlib
import consistency as C

# One builder for every v64 fixture below. A package is a zip whose single top-level entry is
# `stock-analysis/`, and the NAME matters: `_previous_package` finds the prior release by
# globbing `stock-analysis-v*.skill` beside the package under test, exactly as release.sh's
# C11 step does, so two fixtures in one directory ARE a release pair.
def _mkpkg(tmp, name, files):
    stage = os.path.join(tmp, name)
    for rel, body in files.items():
        p = os.path.join(stage, "stock-analysis", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(body)
    z = os.path.join(tmp, name + ".skill")
    with zipfile.ZipFile(z, "w") as zf:
        for r, _, fs in os.walk(stage):
            for f in fs:
                p = os.path.join(r, f)
                zf.write(p, os.path.relpath(p, stage))
    return z


def _register(rows):
    """A shippable pipeline/defects.py carrying exactly `rows`."""
    return ("DEFECTS = [\n" + "".join(f"    {r!r},\n" for r in rows) + "]\n")


def _row(id, status, severity="SERIOUS", test=None, probe=None):
    return dict(id=id, where="fixture", claim="fixture row", severity=severity, status=status,
                fixed_in=None, test=test, probe=probe, note=None)


print("\n-- v64 / P8.57: C14 must see an OPEN ROW DELETED, not merely count rows")
# The v63 repro: delete every OPEN row from pipeline/defects.py, rezip, gate -> PASS. C0's
# floor on the TOTAL count (85 against 98) had thirteen rows of slack and only eight rows were
# OPEN, so the guard could not bind. The fixture is the same shape, hermetic: one row deleted,
# one row that left OPEN LEGITIMATELY by becoming FIXED, and one untouched.
_tmp = tempfile.mkdtemp()
try:
    _prev_rows = [_row("Q1", "OPEN", "BLOCKING"), _row("Q2", "OPEN"), _row("Q3", "SUPERSEDED")]
    _new_rows = [_row("Q2", "FIXED", test="pipeline/test_q2.py", probe="q2 probe"),
                 _row("Q3", "SUPERSEDED")]          # Q1 simply deleted
    _prev = _mkpkg(_tmp, "stock-analysis-v10", {"pipeline/defects.py": _register(_prev_rows)})
    _new = _mkpkg(_tmp, "stock-analysis-v11",
                  {"pipeline/defects.py": _register(_new_rows),
                   "pipeline/test_q2.py": "# q2 probe\n"})
    _buf = io.StringIO()
    with contextlib.redirect_stdout(_buf):
        _f = C.check(package=_new, tree=None, verbose=True)
    _out = _buf.getvalue()
    _c14 = [str(d) for lab, _t, det in _f if lab == "C14" for d in det]
    ok(any("Q1" in d for d in _c14),
       "P8.57  a row that was OPEN in the previous package and is DELETED from this one FAILS "
       "the gate by name — deleting all eight OPEN rows of v63, both BLOCKING ones included, "
       "left 90 rows against a floor of 85 and the gate returned PASS",
       str(_c14))
    ok(not any("Q2" in d for d in _c14),
       "P8.57  and a row that left OPEN by becoming FIXED is NOT reported — a row leaves OPEN by "
       "changing status, which keeps it in the register, so the ID SET still sees it")
    ok("C14 prior OPEN rows" in _out and "floor 1" in _out,
       "P8.57  C0 declares the new limb's own denominator, so a comparison that examined nothing "
       "cannot print PASS", _out[-400:])

    # THE STANDALONE CASE. No previous package beside this one: the limb cannot run, and the one
    # thing it may never do is pass in silence.
    _alone = tempfile.mkdtemp()
    _solo = _mkpkg(_alone, "stock-analysis-v11",
                   {"pipeline/defects.py": _register(_new_rows),
                    "pipeline/test_q2.py": "# q2 probe\n"})
    _buf2 = io.StringIO()
    with contextlib.redirect_stdout(_buf2):
        _f2 = C.check(package=_solo, tree=None, verbose=True)
    _out2 = _buf2.getvalue()
    shutil.rmtree(_alone, ignore_errors=True)
    ok("SKIP" in _out2 and "previous-release OPEN-row comparison DID NOT RUN" in _out2
       and "SKIPPED, NOT VERIFIED" in _out2,
       "P8.57  with no previous package the limb SKIPS LOUDLY — at its own site, again in C0, and "
       "again in the verdict banner — instead of passing silently",
       _out2[-500:])
    ok(not any(lab == "C14" for lab, _t, _d in _f2),
       "P8.57  and a skip is not a failure either: the gate still runs, it just says what it "
       "could not verify")

    # A NAMED previous package that is not there RAISES, coded. It does not fall back to
    # discovery — a silent fallback here is the exact defect: a comparison against nothing.
    # getattr, not a bare attribute: a gate with no previous-package resolver at all must be
    # reported as a FAILED CHECK, not as an AttributeError that aborts the file and leaves the
    # remaining fixtures unrun — a crash is not a verdict.
    _err = None
    _envname = getattr(C, "PREV_PACKAGE_ENV", None)
    _resolve = getattr(C, "_previous_package", None)
    if _envname is None or _resolve is None:
        _err = None
    else:
        os.environ[_envname] = os.path.join(_tmp, "no-such-package-v9.skill")
        try:
            _resolve(_new)
        except Exception as e:
            _err = e
        finally:
            del os.environ[_envname]
    ok(_err is not None and getattr(_err, "code", None) == "C14-PREV-NOT-FOUND",
       "P8.57  and STOCK_ANALYSIS_PREV_PACKAGE naming a file that is not there raises a CODED "
       "GateError — interventions.Handler routes on .code, and an unclassified RuntimeError "
       "cannot be routed",
       f"{type(_err).__name__}: {_err}")
finally:
    shutil.rmtree(_tmp, ignore_errors=True)

print("\n-- v64 / P8.59: C11's two halves must judge ONE corpus")
_tmp = tempfile.mkdtemp()
try:
    _SK = ("**rule 917.** the doomed rule\n**rule 918.** the surviving rule\n"
           "`macro.ff_industry_beta(` and damodaran.com\n")
    _PY = "def keeper():\n    return 1\n\n\ndef doomed():\n    return 2\n"
    _p = _mkpkg(_tmp, "prev", {"SKILL.md": _SK, "CHANGELOG.md": "v1 notes\n",
                               "scripts/macro.py": _PY})
    # (a) 917 gone from the LIVE rulebook, still narrated in the changelog — which is what
    # every real deletion does, and which used to make the loss invisible.
    _n1 = _mkpkg(_tmp, "narrated",
                 {"SKILL.md": _SK.replace("**rule 917.** the doomed rule\n", ""),
                  "CHANGELOG.md": "v2: **rule 917.** was folded into 918.\n",
                  "scripts/macro.py": _PY})
    _pr1, _ = R.compare(_n1, _p, verbose=False)
    ok(any("917" in x for x in _pr1),
       "P8.59  a rule deleted from the LIVE rulebook is CAUGHT even when that release's own "
       "CHANGELOG line still names it — the token limb read _all_text(), which carried the "
       "310kB changelog, while the shrink limb beside it read _docs(), which drops it",
       str(_pr1))
    ok(not any("918" in x for x in _pr1),
       "P8.59  and the surviving rule is not false-flagged")
    # (b) THE NON-REGRESSION. v60 widened this limb to _all_text precisely so C11 could see
    # pipeline/sources.py (P1.2, the Kenneth French loss). Dropping the changelog must not
    # drop the .py files with it.
    _n2 = _mkpkg(_tmp, "pydrop", {"SKILL.md": _SK, "CHANGELOG.md": "v2 notes\n",
                                  "scripts/macro.py": "def keeper():\n    return 1\n"})
    _pr2, _ = R.compare(_n2, _p, verbose=False)
    ok(any("doomed" in x for x in _pr2),
       "P8.59  a function dropped from a .py file is STILL caught — the CHANGELOG exclusion may "
       "not undo v60's reason for reading source at all", str(_pr2))
    _root = os.path.join(_tmp, "prev", "stock-analysis")
    _txt = R._all_text(_root)
    ok("def keeper" in _txt and "v1 notes" not in _txt,
       "P8.59  _all_text keeps the .py files and drops CHANGELOG.md — both properties in one "
       "corpus, which is the whole of this fix",
       f"py={'def keeper' in _txt} changelog={'v1 notes' in _txt}")
finally:
    shutil.rmtree(_tmp, ignore_errors=True)

print("\n-- v64 / P8.25: ONE price predicate, shared by C12's header limb and C12b's runtime limb")
ok(C._PRICE.findall("GWW last traded at USD 1,306.3 on the certification run") != [],
   "P8.25  'USD 1,306.3' is a price to the RUNTIME limb — the 555k-char limb that matters "
   "required two decimals, so it PASSED a string the header limb FAILED",
   str(C._PRICE.findall("GWW last traded at USD 1,306.3")))
ok(C._PRICE.findall("the close was $180.5 that day") != [],
   "P8.25  and so is '$180.5', which was invisible to all three detectors",
   str(C._PRICE.findall("the close was $180.5 that day")))
_tmp = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(_tmp, "references"))
    open(os.path.join(_tmp, "SKILL.md"), "w").write(
        "GWW last traded at USD 1,306.3 before the lock.\n")
    _found = C.contaminated_names(_tmp)
    ok("GWW" in _found,
       "P8.25  and the CONTAMINATION MANIFEST rule 224 consults sees it — a one-decimal level in "
       "a Phase-0 read is a price-blind breach exactly as a two-decimal one is",
       str(_found))
finally:
    shutil.rmtree(_tmp, ignore_errors=True)
ok(C._PRICE.findall("$10bn floor") == [] and C._PRICE.findall("a $50/month plan") == []
   and C._PRICE.findall("up 2.5% today") == [] and C._PRICE.findall("$10.5bn cap") == [],
   "P8.25  a THRESHOLD is still not a price: the widening is one-or-two decimals, not "
   "one-or-more, and the trailing boundary still refuses a magnitude suffix")
_v63 = pkg("v63")
if os.path.exists(_v63):
    _r63, _t63 = C._extract(_v63)
    try:
        _names = sorted(C.contaminated_names(_r63))
        _undecl = sorted(set(_names) - set(C.DECLARED_WORKED_EXAMPLES))
    finally:
        shutil.rmtree(_t63, ignore_errors=True)
    ok(_names == ["GWW", "MSFT", "PEG", "POOL", "ROL", "TMUS", "WDC"] and _undecl == [],
       "P8.25  and over the REAL v63 package the widened predicate reports EXACTLY the seven "
       "declared names it reported before — measured, not argued, because P1.9 and P2.3 are "
       "both regexes that were argued", f"names={_names} undeclared={_undecl}")
else:
    ok(False, "P8.25  the v63 package is not in this tree, so the no-false-positive receipt "
              "could not be taken — put it back or gate against a package that is here")

print("\n-- v64 / P8.60: C2 must declare the SEGMENTS it examined, not the documents it opened")
_tmp = tempfile.mkdtemp()
try:
    _anch = ("the anchor PRINTS ITS PROVENANCE: GUIDED, CONSENSUS, COMPONENT-BRIDGED, TTM\n")
    _live = _mkpkg(_tmp, "stock-analysis-v20", {"SKILL.md": _anch})
    _dead = _mkpkg(_tmp, "stock-analysis-v21",
                   {"SKILL.md": _anch.replace("PRINTS ITS PROVENANCE", "prints its provenance")})
    _fl = C.check(package=_live, tree=None, verbose=False)
    _fd = C.check(package=_dead, tree=None, verbose=False)
    _c0l = [str(d) for lab, _t, det in _fl if lab == "C0" for d in det]
    _c0d = [str(d) for lab, _t, det in _fd if lab == "C0" for d in det]
    ok(any("C2 enum segments" in d for d in _c0d),
       "P8.60  C2 matching ZERO enumeration segments now FAILS C0 — its declared denominator was "
       "the DOCUMENT count, so lower-casing the anchored sentence left C2 examining nothing "
       "while C0 printed 'C2 docs 12 (floor 5)' and the gate PASSed",
       str(_c0d))
    ok(not any("C2 enum segments" in d for d in _c0l),
       "P8.60  and a corpus where the enumeration IS present clears the floor — the denominator "
       "counts segments matched, so it rises with the ENUMERATIONS table, not with the corpus",
       str(_c0l))
    ok("C2 docs" not in str(C.FLOORS) and C.FLOORS["C2 enum segments"] >= 1,
       "P8.60  and the document count is no longer declared as C2's denominator at all — it was "
       "C1's and C3's, which is whose it always was", str(sorted(C.FLOORS)))
finally:
    shutil.rmtree(_tmp, ignore_errors=True)

print("\n-- v64 / P8.48: a row may change status; it may not DISAPPEAR")
# P8.57's comparison covered the OPEN rows only, so the other ninety were guarded by the coarse
# total-count floor that could not bind. A FIXED row is the record that a repair has a test —
# delete it and C14 has nothing left to check the repair against.
_tmp = tempfile.mkdtemp()
try:
    _prev30 = [_row("R1", "OPEN", "BLOCKING"),
               _row("R2", "FIXED", test="pipeline/test_r2.py", probe="r2 probe"),
               _row("R3", "SUPERSEDED")]
    _p30 = _mkpkg(_tmp, "stock-analysis-v30", {"pipeline/defects.py": _register(_prev30),
                                               "pipeline/test_r2.py": "# r2 probe\n"})
    # R2 — FIXED, with a named test — simply deleted. R1 and R3 untouched.
    _p31 = _mkpkg(_tmp, "stock-analysis-v31",
                  {"pipeline/defects.py": _register([_row("R1", "OPEN", "BLOCKING"),
                                                     _row("R3", "SUPERSEDED")])})
    _buf3 = io.StringIO()
    with contextlib.redirect_stdout(_buf3):
        _f3 = C.check(package=_p31, tree=None, verbose=True)
    _out3 = _buf3.getvalue()
    _d3 = [str(d) for lab, _t, det in _f3 if lab == "C14" for d in det]
    _r2 = [d for d in _d3 if d.startswith("R2")]
    ok(_r2 != [],
       "P8.48  a FIXED row DELETED from the register fails the gate by name — the OPEN-row set "
       "was the whole of the comparison, so deleting the row that records a repair AND names "
       "its test was invisible to everything but a floor of 85 on a register of 98",
       str(_d3))
    ok(_r2 and "was OPEN in" not in _r2[0] and "may change status" in _r2[0],
       "P8.48  and it says WHICH promise broke: a vanished FIXED row is not reported in the "
       "words of the OPEN-row promise, which is a different sentence in CLAUDE.md",
       str(_r2))
    ok(any(d.startswith("R1") for d in _d3) is False,
       "P8.48  a row that is still there is not reported", str(_d3))
    ok("C14 prior rows compared" in _out3 and "floor 1" in _out3,
       "P8.48  and C0 declares the WHOLE-REGISTER denominator, not just the size of the OPEN "
       "subset — the count that says how much of the register the comparison actually covered",
       _out3[-500:])
    # A status CHANGE is legitimate and must not fire: FIXED -> SUPERSEDED, OPEN -> FIXED.
    _p32 = _mkpkg(_tmp, "stock-analysis-v32",
                  {"pipeline/defects.py": _register(
                      [_row("R1", "FIXED", test="pipeline/test_r1.py", probe="r1 probe"),
                       _row("R2", "SUPERSEDED"), _row("R3", "SUPERSEDED")]),
                   "pipeline/test_r1.py": "# r1 probe\n"})
    os.environ[C.PREV_PACKAGE_ENV] = _p30
    try:
        _f4 = C.check(package=_p32, tree=None, verbose=False)
    finally:
        del os.environ[C.PREV_PACKAGE_ENV]
    ok(not [d for lab, _t, det in _f4 if lab == "C14" for d in det],
       "P8.48  every row present, statuses changed — OPEN to FIXED and FIXED to SUPERSEDED — "
       "is CLEAN. The check is presence, not fixity; a register nobody may edit is a register "
       "nobody will keep",
       str([d for lab, _t, det in _f4 if lab == "C14" for d in det]))
finally:
    shutil.rmtree(_tmp, ignore_errors=True)

print("\n-- v64 / P8.47: the canary must exercise the check the gate just gained")
_NC = os.path.join(HERE, "scripts", "negative_control.sh")
_nc = _sp.run(["bash", _NC], capture_output=True, text=True, timeout=900)
_nco = _nc.stdout + _nc.stderr
ok(_nc.returncode == 0 and "PASS — the gate caught" in _nco,
   "P8.47  the canary still exits 0 on a gate that bites", f"rc={_nc.returncode} {_nco[-300:]}")
ok("predecessor for the C14 comparison is stock-analysis-v" in _nco,
   "P8.47  it copies the tree's newest release in beside the known-bad package — built ALONE in "
   "a temp dir, the package had no predecessor, so C14's prior-register limb (and release.sh's "
   "C11 step, on the same directory rule) SKIPPED and the canary proved nothing about either",
   _nco[:400])
ok("C14  an OPEN defect row deleted from the register" in _nco,
   "P8.47  and it plants a SECOND loss — an OPEN row deleted, the P8.57 repro — so the canary "
   "tests the limb the gate gained and not only C10's Kenneth French",
   _nco[-400:])
ok("C10  a pinned provider dropped from the registry (Kenneth French)" in _nco,
   "P8.47  with the Kenneth French limb untouched: it is the loss the owner caught by hand, and "
   "each limb is named with what it caught rather than left inside one blanket FAIL",
   _nco[-400:])
_ncsrc = "\n".join(l for l in open(_NC, encoding="utf-8").read().split("\n")
                   if not l.lstrip().startswith("#"))
ok('"ken_french":' in _ncsrc and "beta_industry_ff" in _ncsrc,
   "P8.47  the original registry cut is still in the script, not merely still in its output")
ok("NEGATIVE CONTROL CANNOT RUN" in _ncsrc and "PREV_SRC" in _ncsrc,
   "P8.47  and a missing predecessor is a HARD STOP, not a silent one-limb run — a canary that "
   "quietly tests less than it claims is the defect it exists to catch",
   _ncsrc[:200])

print("\n-- v64 / P8.55: a register COUNT is not a rule citation")
# P7.7 taught this extractor that a bolded number followed by a unit is a quantity. The
# discriminator was NEGATIVE, though — a hand-maintained list of unit words — and a list goes
# stale. It did: the v63 header wrote "**98 tracked · 90 FIXED ... · 8 OPEN**", `tracked` was in
# nobody's list, and C11 blocked the v64 build reporting that RULE 98 had vanished. There is no
# rule 98. The discriminator is positive now, and the two directions below are the whole point:
# the count must be DROPPED and every real rule must SURVIVE.
_p855 = ("**98 tracked · 90 FIXED each naming a test · 8 OPEN**\n"
         "**16 of 16 quarterly metric-hits**\n**45 days** from the analysis date\n"
         "**21 credits against a 3-4 budget**\nHTTP **429** from the container\n"
         "the **563,596 characters of the whole runtime corpus**\n"
         "| Quarters | **25** (max) | 8 for the guidance record\n")
_p855rules = ("**15. Sum-of-the-parts.** Tier 1 only if\n"
              "**222 (v56). THE FLOOR PATHOLOGY** — the score\n"
              "**203a. Episodes in route (c)** are a certification\n"
              "**218z (v40, THE PINNING PASS).** every remaining\n"
              "**200c (v39, MUSA pair).** rule 208's probability\n"
              "**217c (v44)** closed all three inputs\n"
              "and **rule 202d** governs the dropout, per **rule 211b's** own basis\n")
_got = R._rule_tokens(_p855 + _p855rules)
ok("98" not in _got,
   "P8.55  a register count is not a rule citation — '**98 tracked' blocked the v64 build "
   "reporting rule 98 lost, and there is no rule 98",
   str(sorted(_got)))
ok(not ({"16", "45", "21", "563"} & _got),
   "P8.55  nor is a day count, a credit count, a character count or an of-N tally",
   str(sorted({"16", "45", "21", "563"} & _got)))
# STATED RATHER THAN HIDDEN: `**25** (max)` in a table cell and `HTTP **429**` ARE readmitted,
# because they wear the bare `**NNN**` form a rule heading also wears and nothing in the text
# tells them apart. That is the safe direction — C11 watching a token that is not a rule costs
# one false alarm the day it disappears; C11 NOT watching a real rule costs a silent loss, which
# is the whole reason this module exists. Both were kept by the pre-P8.55 extractor too, so this
# is not a regression; it is the limit of the discriminator, written down.
ok({"25", "429"} <= _got,
   "P8.55  and the limit is DECLARED: a bare **NNN** table cell or HTTP status is still kept, because it is indistinguishable from a rule heading and over-watching is the safe error")
ok({"15", "222", "203a", "218z", "200c", "217c", "202d", "211b"} <= _got,
   "P8.55  and EVERY REAL RULE SURVIVES — a first draft of this fix required a bare **NNN** "
   "heading and dropped 222, 200c, 203a, 206b, 217c and 218z, which C11 would then have let "
   "vanish in silence: a worse defect than the one being fixed",
   str(sorted({"15", "222", "203a", "218z", "200c", "217c", "202d", "211b"} - _got)))
ok(R._RULE_QTY.match(".8pp**") is not None and "52" not in R._rule_tokens("**52.8pp** moved"),
   "P8.55  P7.7's own case still holds: the unit filter runs FIRST, so a generous citation set "
   "can only readmit a token the unit filter has already had its chance to drop")

print(f"\n  test_regression: {P}/{P+F}")
sys.exit(1 if F else 0)
