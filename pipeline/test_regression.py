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
ok('[ -s "$STAGED" ]' in _rs,
   "P7.8  and it asserts the package EXISTS after zip — `zip` returned 0 having written to the "
   "wrong directory, so `|| fail` never fired and the build claimed success "
   "(the target is $STAGED since v64 / P8.35; the assertion is the same one)")
ok(_rs.index("fail()") < _rs.index("OUT="),
   "P7.8  and `fail` is defined before its first use, or the outdir guard would be a "
   "'command not found' instead of an abort")

print("\n-- v64 / P8.35: a FAILED build may not delete a package it did not create")
# The whole `fail()` LINE. Splitting on "}" truncates inside "${STAGEDIR:-}", and the old body
# wrote "${PKG:-}" rather than "$PKG", so both naive extractions read clean on the defect.
_FAILBODY = [l for l in _rs.split("\n") if l.startswith("fail()")][0]
ok("PKG" not in _FAILBODY,
   "P8.35 `fail` does not remove $PKG — it used to `rm -f \"${PKG:-}\"` unconditionally, and $PKG "
   "is a DESTINATION, not a thing the run made. Since P7.8 put the outdir inside the repo, "
   "`release.sh v63 .` on a tree already shipping v63 destroyed the 666,776-byte package at "
   "suite 2/11, before a byte was built")
ok('rm -rf "${STAGEDIR:-}"' in _FAILBODY,
   "P8.35 and it removes the STAGING DIR instead, so an abort cleans up only its own work")
_body = "\n".join(l for l in _rs.split("\n") if l.strip() and not l.lstrip().startswith("#"))
def _before(a, b):
    """a appears before b in the stripped script. False if either is absent — a missing
    token is a failed assertion, never a raise that aborts the suite mid-file."""
    ia, ib = _body.find(a), _body.find(b)
    return ia != -1 and ib != -1 and ia < ib

_MV = 'mv -f "$STAGED" "$PKG"'
ok(_before('zip -qr "$STAGED"', _MV),
   "P8.35 the build writes to $STAGED and only MOVES it onto $PKG at the end — the destination "
   "may not change until every check has passed")
ok(all(_before(g, _MV)
       for g in ('consistency.py" "$STAGED"', 'R.compare(\'$STAGED\'')),
   "P8.35 and the gate and C11 judge $STAGED, so what is moved into place is what was gated "
   "(rule 219 — the package, never a tree)")
_staged_decl = ([l for l in _rs.split("\n") if l.startswith("STAGED=")] or [""])[0]
ok('stock-analysis-$VER.skill' in _staged_decl,
   "P8.35 the staged file keeps the REAL package basename — C7 parses the version out of the "
   "filename and has failed CLOSED on an unreadable name since v60 (P1.5), so a .tmp suffix "
   "would have gated a package C7 could not name")

print("\n-- v64 / P8.2: the suite receipt is PARSED from the summary line, not grepped out of prose")
import re as _re
_STRIPPED = "\n".join(l for l in _rs.split("\n") if not l.lstrip().startswith("#"))
_fn = _re.search(r"# --- BEGIN suite_count.*?# --- END suite_count ---", _rs, _re.S)
ok(_fn is not None,
   "P8.2  release.sh carries an extractable suite_count() — the receipt used to be "
   "`grep -oE '[0-9]+/[0-9]+' | tail -1` over the whole stdout, which is prose-matching")

def _count(out):
    """Run release.sh's OWN parser over a captured suite stdout. -> (rc, token)."""
    if _fn is None:
        return (1, "")
    fh = tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False)
    fh.write(_fn.group(0) + '\nif c=$(suite_count "$1"); then printf %s "$c"; else exit 1; fi\n')
    fh.close()
    try:
        r = _sp.run(["bash", fh.name, out], capture_output=True, text=True)
        return r.returncode, r.stdout
    finally:
        os.unlink(fh.name)

# test_consensus's real shape: the last n/m-SHAPED substring in its stdout is P5.10's probe
# text, and the release printed it as the pass count.
_consensus = ("  PASS  P5.10 a 52/53-week filer keeps its own fiscal calendar\n"
              "\n" + "=" * 58 + "\n  48 passed, 0 failed\n" + "=" * 58 + "\n")
ok(_count(_consensus) == (0, "48/48"),
   "P8.2  a suite that ends '48 passed, 0 failed' reads 48/48 — the release printed 52/53, "
   "the string 'the 52/53-week filer' lifted out of prose and shown as a pass count",
   str(_count(_consensus)))
_envelope = "  PASS  a check with no fraction anywhere\n\n  23 passed, 0 failed\n"
ok(_count(_envelope) == (0, "23/23"),
   "P8.2  and test_envelope's 23 checks read 23/23 — they printed an EMPTY count, and a blank "
   "receipt read as success", str(_count(_envelope)))
_named = "  PASS  the 52/53-week filer and 3/4 of the guides\n\n  test_regression: 12/12\n"
ok(_count(_named) == (0, "12/12"),
   "P8.2  the other convention, '  <name>: n/n', still reads — and prose fractions ABOVE the "
   "summary line no longer win because the parser is anchored to the line", str(_count(_named)))
ok(_count("  PASS  one\n  PASS  two\n  all good\n")[0] != 0,
   "P8.2  a suite that emits NO parsable summary count is a LOUD FAILURE — the caller aborts "
   "the release rather than printing an empty receipt")
ok(_count("\n  0 passed, 0 failed\n")[0] != 0,
   "P8.2  and a suite that ran nothing is refused too: a receipt of 0/0 proves nothing")
ok("grep -oE '[0-9]+/[0-9]+' | tail -1" not in _STRIPPED,
   "P8.2  the tail-grep is GONE from live code (comments stripped before this check, since they "
   "quote it)")
ok('suite_count "$out"' in _STRIPPED and 'fail "$t' in _STRIPPED,
   "P8.2  and the loop calls the parser and routes an unparsable receipt through `fail`, which "
   "deletes the package")

print("\n-- v64 / P8.23: C11's shrink guard is ABSOLUTE as well as relative")
_FILL = "the prose of a reference file that names no rule and no callable and no domain.\n"

def _shrinkpkg(tmp, name, body, extra_md=""):
    root = os.path.join(tmp, name, "stock-analysis")
    os.makedirs(os.path.join(root, "references"), exist_ok=True)
    open(os.path.join(root, "SKILL.md"), "w").write("**197.** anchor rule\nC21 clause\n" + extra_md)
    open(os.path.join(root, "references", "research.md"), "w").write(body)
    z = os.path.join(tmp, name + ".skill")
    with zipfile.ZipFile(z, "w") as zf:
        for r, _, fs in os.walk(os.path.join(tmp, name)):
            for f in fs:
                p = os.path.join(r, f)
                zf.write(p, os.path.relpath(p, os.path.join(tmp, name)))
    return z

def _shrank(probs):
    return [p for p in probs if "SHRANK" in p]

tmp = tempfile.mkdtemp()
try:
    big = _FILL * (555_000 // len(_FILL))                  # today's rulebook, near enough
    prev_big = _shrinkpkg(tmp, "big_prev", big)
    # (a) 2,500 contiguous chars deleted from a 555k rulebook: 0.45%, inside the old 2% deadband
    cut = _shrinkpkg(tmp, "big_cut", big[:-2500])
    pa, _ = R.compare(cut, prev_big, verbose=False)
    ok(_shrank(pa),
       "P8.23  2,500 chars deleted from a 555k rulebook is CAUGHT — the trigger was a bare 0.98 "
       "ratio, so 11,110 chars (a third of references/research.md) could vanish with PROBLEMS: [] "
       "and print as an unflagged receipt line", str(pa))
    # (b) the SAME deletion, DECLARED -> must still ship. The excuse path is load-bearing.
    dec = _shrinkpkg(tmp, "big_dec", big[:-2500],
                     extra_md="\nDECLARED SHRINK OF THE LIVE RULEBOOK: the appendix moved.\n")
    pb, _ = R.compare(dec, prev_big, verbose=False)
    ok(not _shrank(pb),
       "P8.23  and the SAME deletion, DECLARED, still ships — a principled reduction must not "
       "need the gate ignored to land", str(pb))
    # (c) the relative limb still binds where it is tighter: 1,000 chars off a 100k rulebook is
    #     1.0%, which the old 2% ratio also waved through.
    small = _FILL * (100_000 // len(_FILL))
    prev_small = _shrinkpkg(tmp, "sm_prev", small)
    cut_small = _shrinkpkg(tmp, "sm_cut", small[:-1000])
    pc, _ = R.compare(cut_small, prev_small, verbose=False)
    ok(_shrank(pc),
       "P8.23  0.5% off a SMALL rulebook is caught too — whichever limb binds first, so the "
       "tolerance stops growing with the corpus", str(pc))
    # (d) it must not cry wolf: an editorial 50-char trim is not a loss event.
    pd, _ = R.compare(_shrinkpkg(tmp, "noise", big[:-50]), prev_big, verbose=False)
    ok(not _shrank(pd),
       "P8.23  and a 50-char trim is NOT flagged — a guard that fires on every typo fix is a "
       "guard people learn to bypass", str(pd))
    # (e) an EMPTY predecessor is a missing input, not a clean comparison.
    empty_root = os.path.join(tmp, "empty", "stock-analysis", "scripts")
    os.makedirs(empty_root, exist_ok=True)
    open(os.path.join(empty_root, "macro.py"), "w").write("def keeper():\n    return 1\n")
    zempty = os.path.join(tmp, "empty.skill")
    with zipfile.ZipFile(zempty, "w") as zf:
        for r, _, fs in os.walk(os.path.join(tmp, "empty")):
            for f in fs:
                p = os.path.join(r, f)
                zf.write(p, os.path.relpath(p, os.path.join(tmp, "empty")))
    try:
        R.compare(prev_big, zempty, verbose=False)
        _raised = ""
    except ValueError as e:
        _raised = str(e)
    ok("0 chars of live rulebook" in _raised,
       "P8.23  a PREVIOUS package with no live rulebook RAISES and names what was missing — the "
       "shrink limbs divide by that size, and the ratio test used to report no shrink at all "
       "against nothing", repr(_raised))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n-- v64 / P8.25: ONE price pattern, shared by C12 and C12b")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import consistency as _C
_CSRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "consistency.py"),
             encoding="utf-8").read()
_CSTRIP = "\n".join(l for l in _CSRC.split("\n") if not l.lstrip().startswith("#"))
ok(_C._PRICE.findall("GWW $ 1,306.3 / USD 1,306.3 / $219.66") ==
   ["$ 1,306.3", "USD 1,306.3", "$219.66"],
   "P8.25  one-decimal amounts read the same whether they wear a $ or a currency code — the $ "
   "branch demanded two decimals while the currency branch allowed one, so `$ 1,306.3` was "
   "invisible and `USD 1,306.3` failed the build", str(_C._PRICE.findall(
       "GWW $ 1,306.3 / USD 1,306.3 / $219.66")))
ok(_C._PRICE.findall("a $10bn floor, $50/month, 1.5x and rule 219") == [],
   "P8.25  and a THRESHOLD is still not a price — the wider decimal class may not buy detection "
   "with false positives", str(_C._PRICE.findall("a $10bn floor, $50/month, 1.5x and rule 219")))
ok("prices = _PRICE.findall(hdr_txt)" in _CSTRIP and _CSTRIP.count("re.compile(r\"(?:\\$") == 1,
   "P8.25  C12 reads the SHARED object — three regexes in one gate implemented two readings of "
   "'a PRICE is a currency amount WITH CENTS'")
ok("\\d{2}\\b" not in _CSTRIP,
   "P8.25  and no two-decimals-only price class survives in live code (comments stripped first: "
   "they quote the old pattern)")

# END TO END, against the SHIPPED package: a one-decimal dollar amount in the Phase-0 version
# header must FAIL the build, and the corpus as shipped must still PASS. Widening the class
# without checking the second half would trade one silent gate for a broken one.
_v63 = pkg("v63")
if os.path.exists(_v63):
    def _c12(fails):
        return [f for f in fails if f[0] in ("C12", "C12b")]
    _clean = _C.check(package=_v63, verbose=False)
    ok(not _c12(_clean),
       "P8.25  the shipped v63 package still passes C12 and C12b under the wider class — the "
       "widening flags nothing that was already in the corpus", str(_c12(_clean)))
    tmp = tempfile.mkdtemp()
    try:
        ex = os.path.join(tmp, "x")
        with zipfile.ZipFile(_v63) as z:
            z.extractall(ex)
        sk = os.path.join(ex, "stock-analysis", "SKILL.md")
        _t = open(sk, encoding="utf-8").read().split("\n")
        for _i, _l in enumerate(_t):
            if _l.startswith("> **Version"):
                _t[_i] = _l + " — certified on GWW at $ 1,306.3"
                break
        open(sk, "w", encoding="utf-8").write("\n".join(_t))
        # named for its version on purpose: C7 parses the version out of the FILENAME, and a
        # fixture called `contaminated.skill` would fail C7 and muddy what this asserts.
        z2 = os.path.join(tmp, "stock-analysis-v63.skill")
        with zipfile.ZipFile(z2, "w") as zf:
            for r, _, fs in os.walk(ex):
                for f in fs:
                    p = os.path.join(r, f)
                    zf.write(p, os.path.relpath(p, ex))
        _dirty = _C.check(package=z2, verbose=False)
        ok(any(f[0] == "C12" for f in _dirty),
           "P8.25  a ONE-DECIMAL dollar price written into the Phase-0 version header FAILS the "
           "build — it used to pass the wall while the identical USD amount failed it, and the "
           "header is a Phase-0 mandated read, so every price-blind run of that name was "
           "contaminated before Phase 1", str([f[0] for f in _dirty]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
else:
    ok(True, "v63 package not present in this tree — end-to-end C12 check skipped")

print(f"\n  test_regression: {P}/{P+F}")
sys.exit(1 if F else 0)
