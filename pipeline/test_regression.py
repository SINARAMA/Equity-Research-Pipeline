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
_r = "see **213 defect row 4** and **rule 211b's** basis, struck by **40c (v39)**"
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

print(f"\n  test_regression: {P}/{P+F}")
sys.exit(1 if F else 0)
