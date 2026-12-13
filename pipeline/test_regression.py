"""pipeline/test_regression.py — C11. Verified to FIRE, not merely to pass."""
import os, sys, os, zipfile, shutil, tempfile
import glob, json, inspect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regression as R

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def pkg(v): return os.path.join(HERE, "releases", f"stock-analysis-{v}.skill")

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
# THIS EXPECTATION MOVED IN v68, and it is worth saying why. It read `zip -qr "$STAGED"`, the
# literal zip line, which v68 / P10.20 folded into build_package so a suite could execute the
# build path twice and compare. The CLAIM is unchanged and is the one P8.35 made: whatever
# builds the package writes to $STAGED, and $PKG is not touched until every check has passed.
ok(_before('build_package "$TREE" "$VER" "$STAGE" "$STAGED"', _MV),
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
# MERGE NOTE: this counted the literal `re.compile(r"(?:\$` as a proxy for "one compiled price
# pattern". The merge replaced that single-literal form with the NAMED `_PRICE_AMOUNT` the second
# leg introduced, because test_sources.py asserts the gate's amount pattern is byte-identical to
# `sources._PRICE_AMOUNT` (P8.49) and a proxy for one predicate should not stop the two halves of
# the wall from BEING one predicate. The claim is asserted structurally now instead of by
# spelling: exactly one compiled price object in the module, both limbs reading it.
ok("prices = _PRICE.findall(hdr_txt)" in _CSTRIP
   and _CSTRIP.count("_PRICE = re.compile(") == 1
   and len([l for l in _CSTRIP.split("\n") if "re.compile(" in l and "_PRICE" in l]) == 1
   and _C._PRICE_AMOUNT in _CSTRIP,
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

# ---------------------------------------------------------------------------
# The SECOND LEG of pass 5, landed from PR #2. Both legs read the same corpus
# under lens L1 without seeing each other, so some checks below re-prove a defect
# the block above also proves, from different evidence. Neither is deleted: two
# independent reproductions of one defect are worth more than one.
# ---------------------------------------------------------------------------
print("\n-- v64 / P8.81: the gate is TOLD which package precedes this one")
# P8.35 staged the build into a hidden dir; P8.57 gave C14 a limb that finds the previous
# register beside the package under test. Together they put both C14 prior limbs to sleep on
# every real build — `PASS [2 limb(s) SKIPPED, NOT VERIFIED]`, on the release that shipped the
# limb. release.sh computes PREV ONCE, before the gate, and hands it over explicitly.
_PREVENV = "STOCK_ANALYSIS_PREV_PACKAGE"
ok(_body.count("PREV=$(ls -1") == 1,
   "P8.81 release.sh computes the predecessor EXACTLY ONCE — two copies of one glob that "
   "merely agree is how C11 and C14 come to judge two different histories",
   f"{_body.count('PREV=$(ls -1')} computations")
ok(_before("PREV=$(ls -1", "consistency.py"),
   "P8.81 and it computes it BEFORE the gate runs, not after — it used to be computed at "
   "step 5, two steps past the gate that needed it")
ok(_PREVENV in _body and _before("PREV=$(ls -1", _PREVENV),
   "P8.81 the gate invocation carries STOCK_ANALYSIS_PREV_PACKAGE, so C14's prior-row limbs "
   "see the predecessor that C11 will compare against, and the two cannot drift",
   [l.strip() for l in _body.split("\n") if _PREVENV in l][:2])
ok(f'{_PREVENV}=""' not in _body and f"{_PREVENV}=''" not in _body,
   "P8.81 and it is NEVER exported empty — an override naming no file RAISES by design, so "
   "the no-predecessor case must not set it at all rather than set it to nothing",
   [l.strip() for l in _body.split("\n") if _PREVENV in l][:2])
# joined on the backslash continuations, so a two-line invocation is ONE statement here
_joined = _body.replace("\\\n", " ")
_gatecalls = [l for l in _joined.split("\n") if "consistency.py" in l and "python3" in l]
ok(len(_gatecalls) == 2 and all("STOCK_ANALYSIS_TREE" in l for l in _gatecalls),
   "P8.81 both gate invocations (with a predecessor and without) still pass "
   "STOCK_ANALYSIS_TREE — the branch may not drop the other thing the gate needs",
   str([" ".join(l.split())[:80] for l in _gatecalls]))

print("\n-- v66 / P8.84: the register's own count is not a rule number")
# THE THIRD TURN OF ONE FAMILY. P7.7: a bolded number is not necessarily a rule. P8.55: a
# bolded 98 followed by `tracked` was read as rule 98, which does not exist, and blocked v64.
# Now the same shape at a number that IS a real cited rule — so P8.55's positive discriminator
# ("does the corpus cite this token as a rule anywhere?") answered YES for the register count,
# and bumping the count by one read as that rule VANISHING. The counts are DERIVED from the
# package's own defects.py now, and a token is dropped only when it is BOTH a count of that
# package AND wearing the register's vocabulary — two independent reasons, this module's own
# stated standard, which keeps a genuine deletion of a same-numbered rule visible.
_reg84 = R._register_counts(HERE)
ok(_reg84 and all(x.isdigit() for x in _reg84) and len(_reg84) == 3,
   "P8.84 the register counts are READ OUT OF pipeline/defects.py, not enumerated — a "
   "hand-maintained list is what P8.55 says defers this failure rather than closing it",
   f"counts={sorted(_reg84)}")
# The exact v66 shape, executed: a corpus citing rule 177 for real, whose header carries the
# register count 177, and a successor whose count is 178. The rule must NOT read as lost.
_prev84 = ("**177. The wall-clock marks are NOT re-based.** See rule 177 for the detail.\n"
           "**177 tracked \u00b7 150 FIXED \u00b7 27 OPEN**\n")
_new84 = ("**177. The wall-clock marks are NOT re-based.** See rule 177 for the detail.\n"
          "**178 tracked \u00b7 151 FIXED \u00b7 27 OPEN**\n")
_a84 = R._rule_tokens(_prev84, {"177", "150", "27"})
_b84 = R._rule_tokens(_new84, {"178", "151", "27"})
ok("177" in _a84 and "177" in _b84,
   "P8.84 rule 177 is a rule on BOTH sides — it is cited as one, and the register count that "
   "happens to share its number does not decide that either way", f"prev={sorted(_a84)} new={sorted(_b84)}")
ok(not (_a84 - _b84),
   "P8.84 so bumping the register 177 -> 178 loses NOTHING — this is the v66 build C11 blocked, "
   "reporting a rule nobody had touched", f"gone={sorted(_a84 - _b84)}")
# And the filter may not hide a REAL deletion of a rule whose number equals a count.
_gone84 = "**178 tracked \u00b7 151 FIXED \u00b7 27 OPEN**\n"
ok("177" in R._rule_tokens(_prev84, {"177", "150", "27"})
   and "177" not in R._rule_tokens(_gone84, {"178", "151", "27"}),
   "P8.84 and a rule that REALLY leaves is still reported, even when its number equals a "
   "register count — the count filter needs the register's vocabulary beside it, so it cannot "
   "swallow a rule heading",
   f"after real deletion: {sorted(R._rule_tokens(_gone84, {'178','151','27'}))}")
ok(R._register_counts(os.path.join(HERE, "does-not-exist")) == set(),
   "P8.84 an unreadable register excludes NOTHING, so C11 gets stricter and never looser — "
   "this filter only removes false positives, and failing open would be C11's own defect")

print("\n-- v66 / P8.83: C5 finds the stdlib through the interpreter, not through /usr")
# THE CI REPRODUCTION. C5 runs each mandated import in a SUBPROCESS with an explicit minimal
# sys.path, so the PACKAGE is provably what answered (v43's C5 imported the developer's working
# copy and passed). The filter that kept the interpreter's own modules was
# `p.startswith('/usr') or 'site-packages' in p` — a machine-specific absolute path standing in
# for "the standard library", which is P7.9's `/home/claude/v37/scripts` and P4.14 again, inside
# the gate. On a GitHub runner with actions/setup-python the stdlib is under
# /opt/hostedtoolcache, so it was dropped and C5 reported
#   primitives: ModuleNotFoundError: No module named 'datetime'
#   consensus:  ModuleNotFoundError: No module named 'calendar'
#   regression: ModuleNotFoundError: No module named 'ast'
# and FAILED the build. pyenv, conda, Homebrew, a venv in $HOME and Windows all break it alike.
import sysconfig as _sc83
_code83 = None
try:
    _src83 = open(os.path.join(HERE, "pipeline", "consistency.py"), encoding="utf-8").read()
    _seg83 = _src83[_src83.index("def _import_from("):_src83.index("subprocess.run([sys.executable")]
    # COMMENTS STRIPPED FIRST: the comment at that site QUOTES the old filter, exactly as the
    # C12 check strips them before looking for the two-decimal price class. A checker that
    # cannot tell an instruction from a description of one is the C13-on-its-own-comment
    # mistake (v60), and this file has made it once already.
    _code83 = "\n".join(l for l in _seg83.split("\n") if not l.lstrip().startswith("#"))
except Exception as _e83:
    _code83 = ""
ok("startswith('/usr')" not in _code83,
   "P8.83 C5's sys.path filter carries no hard-coded '/usr' — an absolute path standing in for "
   "'the interpreter's own modules' is the P7.9 class, and here it is the GATE that stops "
   "working off one machine's layout",
   "still present" if "startswith('/usr')" in _code83 else "gone")
ok("sysconfig" in _code83,
   "P8.83 and it asks the interpreter through sysconfig, which is what the standard library "
   "MEANS and cannot go stale")

# THE FAILURE, EXECUTED. Both filters are run against a sys.path whose stdlib sits under
# /opt/hostedtoolcache — the runner layout, verbatim — and the old one loses it.
_fake83 = ["/opt/hostedtoolcache/Python/3.11.9/x64/lib/python311.zip",
           "/opt/hostedtoolcache/Python/3.11.9/x64/lib/python3.11",
           "/opt/hostedtoolcache/Python/3.11.9/x64/lib/python3.11/lib-dynload",
           "/opt/hostedtoolcache/Python/3.11.9/x64/lib/python3.11/site-packages"]
_stdlib83 = "/opt/hostedtoolcache/Python/3.11.9/x64/lib/python3.11"
_old83 = [p for p in _fake83 if p.startswith("/usr") or "site-packages" in p]
_keep83 = [p for p in (_stdlib83,) if p]
_keep83 += [p for p in _fake83 if p and any(p == k or p.startswith(k.rstrip("/") + "/")
                                            for k in _keep83)]
_keep83 += [p for p in _fake83 if "site-packages" in p or "dist-packages" in p]
_new83 = list(dict.fromkeys(_keep83))
ok(_stdlib83 not in _old83,
   "P8.83 the OLD filter DROPS the stdlib on a runner layout — this is the defect, executed: "
   "it kept only site-packages, so every pure-Python stdlib module (datetime, calendar, ast) "
   "vanished while the C builtins stayed, which is why the error read as a missing 'datetime'",
   f"old filter kept {_old83}")
ok(_stdlib83 in _new83 and any("lib-dynload" in p for p in _new83)
   and any("site-packages" in p for p in _new83),
   "P8.83 and the NEW one keeps the stdlib, lib-dynload and site-packages on that same layout",
   f"new filter kept {_new83}")

# AND IT STILL ANSWERS FROM THE PACKAGE, which is the whole reason C5 rebuilds sys.path at all.
_pkg83 = sorted(glob.glob(os.path.join(HERE, "releases", "stock-analysis-v*.skill")))
if _pkg83:
    _root83, _tmp83 = _C._extract(_pkg83[-1])
    try:
        _d83, _e83 = _C._import_from(_root83, "primitives")
        ok(_e83 is None and _d83 and _d83["file"].startswith(_root83),
           "P8.83 a mandated import still resolves inside the EXTRACTED PACKAGE, never the "
           "working tree — v43's C5 passed by importing the developer's own copy",
           f"{(_d83 or {}).get('file', _e83)}")
    finally:
        shutil.rmtree(_tmp83, ignore_errors=True)
else:
    ok(False, "P8.83 no package present to check the package-resolution half against")

print("\n-- v65 / P8.1: the suite runs with NO NETWORK, and runs EVERYTHING")
# THE THREE-POINT MEASUREMENT, all with outbound sockets blocked and no fixtures present:
#   v63  0 checks emitted — the file died at its first urlopen and took the synthetic half with it
#   v64  23 emitted, 1 failed, ZERO live-filer checks, exit 1 — the build stayed blocked
#   v65  56 emitted, 0 failed, all 26 live-filer checks ran, exit 0
# (The v64 narrative said "16 run and pass now". It does not reproduce: the recovered synthetic
# half is 22 checks in 23 emitted. Corrected on row P8.1 rather than left standing.)
import re as _re81
_TI81 = os.path.join(HERE, "pipeline", "test_identity.py")
_NONET = '\nimport socket, os, urllib.request\nclass Offline(OSError): pass\n_rc = socket.socket.connect\ndef _blk(self, addr, *a, **k):\n    h = addr[0] if isinstance(addr, (tuple, list)) else str(addr)\n    if isinstance(h, str) and (h.startswith("127.") or h in ("::1", "localhost")):\n        return _rc(self, addr, *a, **k)\n    raise Offline(f"[nonet] connect {addr!r} BLOCKED")\nsocket.socket.connect = _blk\nsocket.create_connection = lambda *a, **k: (_ for _ in ()).throw(Offline("[nonet] BLOCKED"))\nsocket.getaddrinfo = lambda *a, **k: (_ for _ in ()).throw(Offline("[nonet] DNS BLOCKED"))\nurllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(Offline("[nonet] urlopen BLOCKED"))\nfor _v in ("HTTP_PROXY","HTTPS_PROXY","http_proxy","https_proxy","ALL_PROXY","all_proxy"):\n    os.environ.pop(_v, None)\n'

_stub81 = tempfile.mkdtemp()
try:
    open(os.path.join(_stub81, "sitecustomize.py"), "w").write(_NONET)
    _env81 = dict(os.environ)
    _env81["PYTHONPATH"] = _stub81 + os.pathsep + _env81.get("PYTHONPATH", "")
    for _v in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
        _env81.pop(_v, None)
    _r81 = _sp.run([sys.executable, _TI81], cwd=os.path.join(HERE, "pipeline"),
                   env=_env81, capture_output=True, text=True, timeout=600)
    _o81 = _r81.stdout + _r81.stderr
    _emitted = _re81.findall(r"^  (PASS|FAIL)  ", _o81, _re81.M)
    _live = len(_re81.findall(r"verdict (?:PASS|RAISE)|in-window failures|out-of-window recorded"
                              r"|AOS flags|AOS does NOT|AOS breaks|POOL's units|POOL has no tagged",
                              _o81))
    ok(_r81.returncode == 0,
       "P8.1  test_identity EXITS 0 with every outbound socket, DNS lookup and urlopen blocked "
       "— it used to die at its first data.sec.gov fetch, so release.sh could not build "
       "off-network at all and the gate's verdict depended on a third party's uptime",
       f"rc={_r81.returncode} tail={_o81.strip().splitlines()[-3:]}")
    ok(_emitted and "FAIL" not in _emitted,
       "P8.1  and every check it emits PASSES offline — no check is lost, none is skipped",
       f"{_emitted.count('PASS')} PASS / {_emitted.count('FAIL')} FAIL")
    ok(_live == 26,
       "P8.1  ALL 26 LIVE-FILER CHECKS RAN offline — 7 filers x (verdict, in-window, "
       "out-of-window) + 5 instrument-soundness. v63 ran 0 of them and v64 ran 0 of them; "
       "they are the evidence the fixtures exist to carry",
       f"{_live} live-filer checks emitted")
    ok("SKIP" not in _o81,
       "P8.1  and the word SKIP appears NOWHERE in the output — a suite that reports green "
       "while standing checks down is the pattern this project has found three times "
       "(P8.1, P8.47, P8.81)")
finally:
    shutil.rmtree(_stub81, ignore_errors=True)

# THE DEFAULT PATH MAY NOT REACH FOR A SOCKET. Static, because the check above proves the
# behaviour on THIS tree and this one proves the shape a future edit has to keep.
_tisrc = open(_TI81, encoding="utf-8").read()
_tibody = "\n".join(l for l in _tisrc.split("\n") if not l.lstrip().startswith("#"))
ok(_tibody.count("xbrl.companyfacts(") == 1,
   "P8.1  exactly ONE call to xbrl.companyfacts survives in the suite",
   f"{_tibody.count('xbrl.companyfacts(')} calls")
ok(_re81.search(r'os\.environ\.get\(REFRESH_ENV\) == "1":\s*\n(?:.*\n)?\s*print\('
                r'(?:.*\n)*?\s*return xbrl\.companyfacts\(cik\)', _tibody) is not None,
   "P8.1  and it sits behind the explicit STOCK_ANALYSIS_REFRESH_FIXTURES opt-in, so the "
   "default path cannot reach the network even by accident",
   _tibody[_tibody.find("REFRESH_ENV) =="):][:120].replace("\n", " "))
_fixdir = os.path.join(HERE, "harvest", "companyfacts")
_fx = sorted(glob.glob(os.path.join(_fixdir, "CIK*.json"))) if os.path.isdir(_fixdir) else []
ok(len(_fx) == 7, "P8.1  all seven fixtures are committed", f"{len(_fx)} files in {_fixdir}")
_prov = []
for _f in _fx:
    _d = json.load(open(_f, encoding="utf-8")).get("_provenance", {})
    _prov.append(bool(_d.get("source_url")) and bool(_d.get("fetched_utc"))
                 and _d.get("source_url", "").startswith("https://data.sec.gov/"))
ok(_fx and all(_prov),
   "P8.1  each fixture records its SOURCE URL and FETCH DATE, so a later run can tell how "
   "stale it is and what to re-fetch", f"{sum(_prov)}/{len(_fx)} carry provenance")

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


print("\n-- v64 / P8.82: a deletion marker must NAME the function, not share a word with it")
# THE v64 REPRO, verbatim: `valuation_model.total()` left the package with P8.28's fix and C11
# excused it on a sentence about Alpha Vantage quotas — "escalating to at most 5 total …~~
# **SUPERSEDED v61 / P6.6**". 96 corpus segments contain "total"; that one carried a marker.
_P882_PY = "def total():\n    return 1\n\n\ndef kept():\n    return 2\n"
_COINCIDENCE = ("# doc\n\nthe peer leg is 1 call by default, escalating to at most 5 total "
                "per run ~~SUPERSEDED v61 / P6.6: source 3 is deleted~~\n")
_NAMED = ("# doc\n\n`valuation_model.total()` is DELETED — the second F1 implementation, "
          "replaced by a re-run of the engine at each candidate price (P8.28).\n")
_tmp882 = tempfile.mkdtemp()
try:
    _prev882 = _mkpkg(_tmp882, "stock-analysis-v1", {
        "valuation_model.py": _P882_PY, "SKILL.md": "# doc\n", "pipeline/defects.py": _register([])})
    def _new(doc):
        import shutil as _sh, os as _os
        d = tempfile.mkdtemp(dir=_tmp882)
        return _mkpkg(d, "stock-analysis-v2", {
            "valuation_model.py": "def kept():\n    return 2\n",
            "SKILL.md": doc, "pipeline/defects.py": _register([])})
    _pc, _ = R.compare(_new(_COINCIDENCE), _prev882)
    ok(any("valuation_model.total" in x for x in _pc),
       "P8.82 a function that vanished is REPORTED when the only marker in range merely uses "
       "its name as an English word — `total` was excused by a call-budget sentence, and the "
       "limb could not have defended `run`, `check`, `plan` or `report` either", str(_pc))
    _pn, _ = R.compare(_new(_NAMED), _prev882)
    ok(not any("valuation_model.total" in x for x in _pn),
       "P8.82 and a marker that NAMES the function still excuses it — the fix is a narrower "
       "match, not a limb that can no longer be satisfied", str(_pn))
    ok(not any("valuation_model.kept" in x for x in _pc + _pn),
       "P8.82 a function that did NOT vanish is not reported either way")
finally:
    shutil.rmtree(_tmp882, ignore_errors=True)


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

ps6 = "\n" + "=" * 70 + "\n  PASS 6 / LENS L2 — the gate's own failure modes\n" + "=" * 70
print(ps6)

_V66 = pkg("v66")


def _has(mod, *names):
    """The named helpers, or None for any that is absent.

    getattr, not a bare attribute: a gate that has LOST one of these must be reported as a
    FAILED ASSERTION, not as an AttributeError that aborts the file and leaves every later
    fixture unrun. A crash is not a verdict — the same rule the P8.57 block states above."""
    got = [getattr(mod, n, None) for n in names]
    return got if len(got) > 1 else got[0]


def _variant(tmp, name, mutate, src=None):
    """The SHIPPED package, extracted, MUTATED IN PLACE, rezipped under `name`.

    A gate check is only tested by a package it should fail (v66 / pass 6). Every fixture in
    this section is the real corpus with one thing done to it, because a synthetic two-rule
    package proves the extractor works and proves nothing about the corpus the gate ships."""
    ex = os.path.join(tmp, name + ".x")
    with zipfile.ZipFile(src or _V66) as z:
        z.extractall(ex)
    mutate(os.path.join(ex, "stock-analysis"))
    z2 = os.path.join(tmp, name + ".skill")
    with zipfile.ZipFile(z2, "w") as zf:
        for r, _, fs in os.walk(ex):
            for f in fs:
                p = os.path.join(r, f)
                zf.write(p, os.path.relpath(p, ex))
    return z2


def _cut_entry(path, head):
    """Delete one paren-balanced dict entry from a shipped module, by its opening line.
    The same cut scripts/negative_control.sh makes for Kenneth French."""
    lines = open(path, encoding="utf-8").read().split("\n")
    s = next(i for i, l in enumerate(lines) if l.strip().startswith(head))
    d = 0
    for j in range(s, len(lines)):
        d += lines[j].count("(") - lines[j].count(")")
        if d <= 0:
            open(path, "w", encoding="utf-8").write("\n".join(lines[:s] + lines[j + 1:]))
            return
    raise AssertionError(f"could not locate {head} to cut")


print("\n-- v66 / P9.39: C11's deletion-marker excuse must NAME the token")
# THE MEASURED REPRO, EXECUTED ON THE SHIPPED PACKAGE. The excuse was a PROXIMITY test: any
# DELETION_MARKER within 200/300 characters of A MENTION of the token, and the registry-key limb
# searched the BARE key, `g.split('.')[-1]`. Deleting the whole `REGISTRY['beta_industry']` pin —
# the Kenneth-French / Capital-IQ loss class C10 and C11 exist for — returned
# "registry key 88 in prior release; 1 gone", PROBLEMS: [], and release.sh printed "nothing
# vanished without an explicit deletion marker". The excusing text was about a struck
# `macro.peer_betas` leg on the same paragraph-length line: a different object entirely.
if os.path.exists(_V66):
    _t939 = tempfile.mkdtemp()
    try:
        _cutpin = _variant(_t939, "stock-analysis-v66",
                           lambda root: _cut_entry(os.path.join(root, "pipeline", "sources.py"),
                                                   '"beta_industry": ('))
        _p939, _c939 = R.compare(_cutpin, _V66, verbose=False)
        ok(any("REGISTRY.beta_industry" in x for x in _p939),
           "P9.39 a marker must NAME the token, not merely sit near a mention of it — deleting "
           "the whole REGISTRY['beta_industry'] pin from the shipped package passed C11 CLEAN, "
           "excused by a sentence about a different object that happened to use the words "
           "`beta_industry` 300 characters away on the same paragraph-long line",
           str([x for x in _p939 if "vanished" in x])[:300])
        # v69 / P11.52 MOVED THIS EXPECTATION, and it is stated as a decomposition rather than
        # re-baselined to a new literal, because a silently updated count is how a coincidence
        # hides (P8.82 is this register's own case of an excuse that was a coincidence). The
        # prior-side denominator went 88 -> 110 on the SAME package: `CONTRADICTIONS` and
        # `DELETIONS` are in REGISTRY_DICTS now, so C1's 21 entries and C3's 1 in the shipped
        # v66 are inside the comparison, which is the whole of P11.52's second half — they were
        # protected by nothing before. Measured on stock-analysis-v66.skill: REGISTRY 28,
        # ROUTE_A_OVERRIDES 16, PROVIDERS 12, PAGE_MASKED 9, CERTIFIED_SLUGS 7, SLUG_TRAPS 6,
        # REJECTED 5, ROUTE_A_REQUESTS 3, COMPOSITES 2 = the 88 that were always counted, plus
        # CONTRADICTIONS 21 + DELETIONS 1. The old denominator is asserted UNCHANGED beside the
        # new one, so a widening can never be mistaken for the extractor counting something it
        # should not: this is not Fixer-registry growth, which lives in the working tree and not
        # in a shipped v66.
        _r66x, _t66x = R._open(_V66)
        try:
            _k66 = R._registry_keys(_r66x)
        finally:
            shutil.rmtree(_t66x, ignore_errors=True)
        # v78 / P11.141 MOVES THIS EXPECTATION A SECOND TIME, and it is stated the same way
        # P11.52 stated it: as a decomposition, never re-baselined to a fresh literal. The
        # prior-side denominator goes 110 -> 111 on the SAME package because
        # `consistency.ENUMERATIONS` and `crossrules.GOVERNED_QUANTITIES` are in REGISTRY_DICTS
        # now — v66 ships one enumeration entry and no governed-quantity table at all, which is
        # why the widening on THIS package is exactly one. The three terms are asserted apart, so
        # a widening can still never be mistaken for the extractor counting something it should
        # not: 88 as it always was, plus P11.52's 22 C1/C3 entries, plus P11.141's gate tables.
        _newtab = sorted(x for x in _k66 if x.startswith(("CONTRADICTIONS.", "DELETIONS.")))
        _gatetab = sorted(x for x in _k66
                          if x.startswith(("ENUMERATIONS.", "GOVERNED_QUANTITIES.")))
        _prev88 = len(_k66) - len(_newtab) - len(_gatetab)
        ok(_c939["registry key"][0] == 111 and _c939["registry key"][1] == 1,
           "P9.39 the receipt reads 111 pins in the prior release with 1 gone — 88 as before, "
           "plus C1's 21 CONTRADICTIONS entries and C3's 1 DELETIONS entry, which P11.52 put "
           "inside the comparison, plus the one C2 ENUMERATIONS entry v66 ships, which P11.141 "
           "put inside it. The count was never wrong; the EXCUSE was",
           str(_c939["registry key"]))
        ok(_prev88 == 88 and len(_newtab) == 22 and len(_gatetab) == 1,
           "P9.39/P11.52/P11.141 and the pre-existing denominator is UNCHANGED at 88 — the two "
           "widenings are exactly the 22 C1/C3 table entries and the 1 C2 enumeration entry that "
           "were named, not the extractor starting to count something else",
           f"old={_prev88} c1c3={len(_newtab)} gate={len(_gatetab)}")

        # THE EXCUSE PATH MUST STILL WORK. A marker that names the pin in the form the pin is
        # written — `REGISTRY['beta_industry']` — still ships the deletion. The fix is a
        # narrower match, not a limb that can no longer be satisfied (P8.82's standard).
        # v77, FOUND WHILE MEASURING P11.88 AND FIXED HERE BECAUSE IT IS IN THIS FILE. The
        # declaration below used to stand in the source AS ONE LITERAL — the qualified pin, a
        # backtick each side, a deletion marker eight characters later — and this suite ships
        # inside the package, where `_all_text` reads every .py. So the fixture that proves a
        # declared deletion still lands was itself a LIVE DECLARATION in the shipped corpus:
        # measured on stock-analysis-v76.skill, REGISTRY.beta_industry — the Kenneth-French pin
        # this whole module exists for — was 1 of 146 keys excusable, on this line and nothing
        # else, while the same measurement on v66 read 0. It is ASSEMBLED now: the runtime string
        # is byte-identical and the source carries no contiguous naming form, which is the same
        # discipline regression.py's own v66/P8.84 comment states for its bold-number form.
        _PIN939 = "sources.REGISTRY[" + "'beta_industry']"
        def _cut_and_declare(root):
            _cut_entry(os.path.join(root, "pipeline", "sources.py"), '"beta_industry": (')
            sk = os.path.join(root, "SKILL.md")
            open(sk, "a", encoding="utf-8").write(
                "\n\n`" + _PIN939 + "` is DELETED — the composite is sourced "
                "from its two legs directly (fixture).\n")
        _declared = _variant(_t939, "stock-analysis-v66", _cut_and_declare)
        _pd939, _ = R.compare(_declared, _V66, verbose=False)
        ok(not any("REGISTRY.beta_industry" in x for x in _pd939),
           "P9.39 and a note that names the pin in its QUALIFIED form still excuses it — a "
           "declared deletion must not need the gate ignored to land", str(_pd939)[:200])

        # THE NON-REGRESSION, ON THE REAL PAIR. A stricter excuse that reported losses in a
        # clean release would block the build, which is how a gate gets bypassed.
        _pp, _ = R.compare(_V66, pkg("v65"), verbose=False)
        ok(_pp == [],
           "P9.39 the shipped v66 against v65 is still CLEAN under the naming test — 0 problems, "
           "the same verdict the proximity test gave, so nothing legitimate lost its excuse",
           str(_pp))
    finally:
        shutil.rmtree(_t939, ignore_errors=True)
else:
    ok(False, "P9.39 the v66 package is not in this tree, so the registry-pin repro could not "
              "be run — put it back or gate against a package that is here")

# THE RESIDUAL, MEASURED ON THE REAL CORPUS RATHER THAN A SYNTHETIC. For each limb: how many
# live tokens WOULD be excused if they vanished. Before this fix: 19/56 numbered rules (202d,
# 209, 217b, 220 among them), 5/22 C-clauses (C1, C8, C14), 13/88 registry keys
# (REGISTRY.beta_industry, PROVIDERS.edgar) and 18/213 python functions AFTER P8.82.
#
# v77 / P11.90: THIS SWEEP DID NOT COVER THE CLASS THAT SHIPPED THE NEXT DEFECT. It is the
# standing measurement of how much of the corpus a coincidental marker could excuse, and pass 15
# added an EIGHTH class — the package file inventory, P11.86 — and added NO TERM HERE. So P11.88
# passed this line green while 4 of v66's 81 paths and 5 of v76's 83 were already excusable on a
# bare mention, SKILL.md among them. The file class is measured here now, held to ZERO like the
# clause and key classes rather than to an allowance, and again on the LATEST shipped package in
# the P11.88 block below — so a ninth class arriving with no namer fails this line rather than
# shipping behind it.
_SPANS, _EXC, _NRULE, _NCL, _NKEY, _NFN = _has(
    R, "_marker_spans", "_excused", "_names_rule", "_names_clause", "_names_registry_key",
    "_names_func")
# INDEXED BEHIND A MEMBERSHIP TEST, never a defaulted lookup: an absent namer is the defect this
# term exists to catch, and it must read as a FAILED ASSERTION rather than as a KeyError that
# aborts the file and leaves every later fixture unrun (_has's rule, one line up).
_NFILE = R.NAMERS["shipped file"] if "shipped file" in R.NAMERS else None
if os.path.exists(_V66) and all(x is not None for x in
                                (_SPANS, _EXC, _NRULE, _NCL, _NKEY, _NFN)):
    _r939, _tt939 = R._open(_V66)
    try:
        _all = R._all_text(_r939)
        _mk = _SPANS(_all)
        def _resid(tokens, namer):
            return sum(1 for g in tokens if _EXC(_all, _mk, namer(g)))
        _rules939 = R._rule_tokens(_all, R._register_counts(_r939))
        _cl939 = set(re.findall(r"\b(C\d{1,2})\b", _all))
        _keys939 = R._registry_keys(_r939)
        _fn939 = R._funcs(_r939)
        _res = (_resid(_rules939, _NRULE), _resid(_cl939, _NCL),
                _resid(_keys939, _NKEY), _resid(_fn939, _NFN))
        ok(_res[1] == 0 and _res[2] == 0,
           f"P9.39 residual on the SHIPPED corpus: no C-clause and no registry key is excusable "
           f"any more — {_res[1]}/{len(_cl939)} and {_res[2]}/{len(_keys939)}, against 5/22 and "
           f"13/88 under the proximity test", str(_res))
        ok(_res[0] <= 8 and _res[3] <= 13,
           f"P9.39 and rules fall to {_res[0]}/{len(_rules939)} from 19/56, functions to "
           f"{_res[3]}/{len(_fn939)} from 18/213. The remainder is REPORTED, not hidden: what "
           f"is left is carried by the marker 'no longer', which is ordinary English standing "
           f"beside a genuine code span, and narrowing the MARKER vocabulary is a different "
           f"change from narrowing the MATCH", str(_res))
        # v77 / P11.90: the eighth term. The shipped-file class was added in v76 and swept by
        # nothing, which is how a limb that handed `_excused` a RAW PATH — a mention, not a
        # naming — passed every measurement this suite makes.
        _inv939 = sorted(R._inventory(_r939))
        if _NFILE is None:
            ok(False,
               "P11.90 C11 has NO NAMER FOR THE SHIPPED-FILE CLASS, so the residual cannot be "
               "measured: the limb passed the bare path to the excuse, and a bare path is a "
               "mention. Give `shipped file` a NAMERS entry like its seven siblings",
               str(sorted(R.NAMERS)))
        else:
            _resf = _resid(_inv939, _NFILE)
            ok(_resf == 0,
               f"P11.90 residual on the SHIPPED file inventory: {_resf}/{len(_inv939)} paths are "
               f"excusable, against 4/81 measured on this same package when the raw path was the "
               f"excuse — the eighth class is held to the same ZERO as the clauses and the pins, "
               f"not to an allowance", str(_resf))
    finally:
        shutil.rmtree(_tt939, ignore_errors=True)
else:
    ok(False, "P9.39 the residual could not be measured: no v66 package, or C11 carries no "
              "naming test to measure — the excuse was a bare proximity match over 500 "
              "characters of a paragraph-length line")
    ok(False, "P9.39 residual on rules and functions unmeasured for the same reason")
    ok(False, "P11.90 residual on the shipped file inventory unmeasured for the same reason")


print("\n-- v66 / P8.84 FOURTH TURN: a register count of EITHER package is not a rule in the other")
# FOUND WHILE VALIDATING THIS PASS, by building the working tree against the shipped v66. The
# register had grown to 254 rows with 98 OPEN; `**98 tracked` was dropped from the NEW side as
# that package's own count and kept on the OLD side as a rule — the corpus cites "rule 98" in
# the very prose explaining that THERE IS NO RULE 98 (P8.55) — and C11 blocked the build
# reporting rule 98 lost. P8.84 gave each side ONLY ITS OWN counts, and the register moves every
# release, so the collision is guaranteed to recur on some number. It is not caused by this
# release's narrowing of the deletion-marker excuse: the stashed pre-P9.39 module reports the
# same problem on the same pair. Both packages' counts are excluded from both sides now.
_t884 = tempfile.mkdtemp()
try:
    _DOC884 = ("`tracked` was in nobody's list and C11 blocked the build reporting that "
               "RULE 98 had vanished. There is no rule 98.\n"
               "**98 tracked · 90 FIXED each naming a test · 8 OPEN**\n"
               "**rule 917.** a real rule, cited as rule 917 elsewhere\n")
    _prev884 = _mkpkg(_t884, "stock-analysis-v80",
                      {"SKILL.md": _DOC884,
                       "pipeline/defects.py": _register([_row("A1", "OPEN"), _row("A2", "OPEN"),
                                                         _row("A3", "OPEN")])})
    _big = _register([_row(f"B{i}", "OPEN") for i in range(98)])
    _new884 = _mkpkg(_t884, "stock-analysis-v81",
                     {"SKILL.md": _DOC884, "pipeline/defects.py": _big})
    _p884, _ = R.compare(_new884, _prev884, verbose=False)
    ok(not any("'98'" in x for x in _p884),
       "P8.84 a number that is one package's REGISTER COUNT is not read as a rule the other "
       "package lost — the register grew to 98 OPEN rows and C11 blocked the build on rule 98, "
       "which does not exist; that is P7.7, P8.55 and P8.84's shared failure a fourth time, in "
       "the cry-wolf direction", str([x for x in _p884 if "numbered rule" in x]))
    # AND THE WIDENING MAY NOT BUY SILENCE WITH RECALL. A real rule deleted is still reported.
    _gone884 = _mkpkg(_t884, "stock-analysis-v82",
                      {"SKILL.md": _DOC884.replace("**rule 917.** a real rule, cited as rule 917 "
                                                   "elsewhere\n", ""),
                       "pipeline/defects.py": _big})
    _pg884, _ = R.compare(_gone884, _prev884, verbose=False)
    ok(any("917" in x for x in _pg884),
       "P8.84 while a rule that REALLY leaves is still caught — two independent reasons are "
       "still required to drop a token, its equality with a count AND the register's own "
       "vocabulary beside it", str(_pg884)[:200])
finally:
    shutil.rmtree(_t884, ignore_errors=True)


print("\n-- v66 / P9.41: C11 fails CLOSED on a package it cannot read, and declares a floor")
# A .py file the gate's interpreter cannot parse was skipped by `except Exception: continue`,
# and in the PREVIOUS package that removed its keys and functions from the comparison's
# DENOMINATOR. Measured: a syntax error in the prior package's pipeline/sources.py, both
# registry dicts renamed away in the new one -> "PASS registry key 3 in prior release; 0 gone /
# PASS python function 191 in prior release; 0 gone", PROBLEMS: []. 85 of 88 keys had left the
# comparison and the whole provider registry was deleted with nothing reported.
if os.path.exists(_V66):
    _t941 = tempfile.mkdtemp()
    try:
        def _break_sources(root):
            p = os.path.join(root, "pipeline", "sources.py")
            open(p, "a", encoding="utf-8").write("\ndef ((( :\n")
        _broken = _variant(_t941, "stock-analysis-v66", _break_sources)
        _err941 = None
        try:
            R.compare(_V66, _broken, verbose=False)
        except Exception as e:
            _err941 = e
        ok(getattr(_err941, "code", None) == "C11-MODULE-UNPARSABLE",
           "P9.41 a prior module the gate cannot parse is a check that did not run, not a clean "
           "one — it used to be skipped in silence, taking 85 of 88 registry keys out of the "
           "denominator with it, and C11 printed PASS on a comparison it could not make",
           f"{type(_err941).__name__}: {_err941}")
        ok(_err941 is not None and "sources.py" in str(_err941)
           and "PREVIOUS package" in str(_err941),
           "P9.41 and the raise NAMES the module and which side of the comparison it is on",
           str(_err941)[:200])
        ok(isinstance(_err941, ValueError),
           "P9.41 the coded raise is still a ValueError, so P8.23's empty-predecessor test — "
           "which catches one — did not have its expectation moved to suit the fix")

        # THE FLOOR. A denominator this thin is not a comparison, and C11 runs outside
        # consistency.py so C0's vacuity guard never covered it.
        _t2 = tempfile.mkdtemp(dir=_t941)
        _thin_prev = _mkpkg(_t2, "stock-analysis-v1",
                            {"SKILL.md": "**197.** anchor rule\nC21 clause\n",
                             "pipeline/sources.py": "REGISTRY = {'a': 1}\n"})
        _thin_new = _mkpkg(_t2, "stock-analysis-v2",
                           {"SKILL.md": "**197.** anchor rule\nC21 clause\n",
                            "pipeline/sources.py": "REGISTRY = {'a': 1}\n"})
        _pf, _cf = R.compare(_thin_new, _thin_prev, verbose=False)
        ok(any("EXAMINED TOO LITTLE" in x for x in _pf),
           "P9.41 a comparison whose prior side carries 1 registry key and 0 functions is "
           "REPORTED as vacuous — nothing gone, and nothing that could have gone", str(_pf)[:300])
        ok(all(any(f"{lab}(s)" in x for x in _pf) for lab in ("registry key", "python function")),
           "P9.41 and each thin limb is named with its own count and floor, not rolled into one "
           "blanket line", str(_pf)[:400])
        # v77 / P11.106. THE FILE LIMB'S FLOOR WAS ASSERTED NOWHERE, and the operand it is
        # computed from — the PREVIOUS release's inventory — was exercised only where both sides
        # were 83 and 82 against a floor of 60, which cannot tell them apart. Measured: the
        # mutation `counts["shipped file"] = (len(ninv), len(gone_files))`, the NEW package's
        # count, passed this suite whole. Under it a thin predecessor is invisible and P9.41 is
        # reintroducible with the gate green, so the pair below is deliberately LOPSIDED — 5
        # files on the prior side, 65 on the new one. The real module refuses and names the five;
        # a limb counting the new side sees 65, clears the floor and says nothing at all.
        _t3 = tempfile.mkdtemp(dir=_t941)
        _FIVE106 = {"SKILL.md": "**197.** anchor rule\nC21 clause\n",
                    "pipeline/sources.py": "REGISTRY = {'a': 1}\n",
                    "references/a.md": "a\n", "references/b.md": "b\n",
                    "harvest/out/c.json": "{}\n"}
        _WIDE106 = dict(_FIVE106)
        _WIDE106.update({f"harvest/out/w{i}.json": "{}\n" for i in range(60)})
        _thin106 = _mkpkg(_t3, "stock-analysis-v3", _FIVE106)
        _wide106 = _mkpkg(_t3, "stock-analysis-v4", _WIDE106)
        _p106, _c106 = R.compare(_wide106, _thin106, verbose=False)
        ok(any("EXAMINED TOO LITTLE" in x and "5 shipped file(s)" in x for x in _p106),
           "P11.106 a predecessor carrying five shipped files is REPORTED as too thin to compare "
           "against, and the refusal names FIVE — the denominator is the PRIOR release's "
           "inventory and nothing else, which is the one thing an 83-against-82 fixture cannot "
           "show", str([x[:90] for x in _p106])[:300])
        ok(_c106["shipped file"] == (5, 0),
           "P11.106 and the receipt reads the prior side too — 5 examined, 0 gone, while the "
           "package being judged carries 65", str(_c106["shipped file"]))

        _pfull, _cfull = R.compare(_V66, pkg("v65"), verbose=False)
        _FL941 = _has(R, "FLOORS")
        # v77 / P11.111: the receipt below named SEVEN classes as a typed literal
        # ("55/22/48/13/19/88/213 at v66") and R.FLOORS has carried EIGHT since v76/P11.86 added
        # the file inventory, so the sentence describing the measurement had stopped describing
        # it — the predicate was right and its receipt was a release out of date. Both halves are
        # DERIVED from the dict the predicate reads, so a ninth class cannot make it stale again.
        _ENUM111 = ("/".join(str(_cfull[k][0]) for k in _FL941)
                    if _FL941 and all(k in _cfull for k in _FL941) else "unreadable")
        ok(_FL941 and not any("EXAMINED TOO LITTLE" in x for x in _pfull)
           and all(_cfull[k][0] >= v for k, v in _FL941.items()),
           f"P9.41 and the real release pair clears every floor with room — all "
           f"{len(_FL941 or {})} classes, counted on this pair at {_ENUM111} against floors "
           f"{'/'.join(str(v) for v in (_FL941 or {}).values())}, so an honest release cannot "
           f"trip them", f"floors={_FL941} counts={ {k: v[0] for k, v in _cfull.items()} }")
    finally:
        shutil.rmtree(_t941, ignore_errors=True)
else:
    ok(False, "P9.41 no v66 package to build the unparsable-predecessor fixture from")


print("\n-- v66 / P9.40: C1 and C3's supersession excuse is a RANGE, not a whole paragraph")
# NO SUITE ANYWHERE CONSTRUCTED A PACKAGE C1, C2 OR C3 SHOULD FAIL. That gap is why this
# survived. The fixture is the shipped corpus with the exact C1-banned phrasing of P8.66 — the
# backstop target 209a(ii) superseded in v34, worth 3.0 subscore points on the bear rail —
# re-inserted into the SKILL.md:588 paragraph, which carries `superseded` for an unrelated
# reason. That paragraph is ~2,900 characters; the marker switched C1 off for all of it.
_PH940 = "use **the deepest reference that sits below price**"
if os.path.exists(_V66):
    _t940 = tempfile.mkdtemp()
    try:
        def _reinsert(root, marked=True):
            sk = os.path.join(root, "SKILL.md")
            lines = open(sk, encoding="utf-8").read().split("\n")
            i = next(n for n, l in enumerate(lines)
                     if "anchor PRINTS ITS PROVENANCE" in l and len(l) > 2000)
            line = lines[i]
            # Inserted at the point FURTHEST from any supersession marker in the paragraph —
            # which is where new instruction lands when an author edits a corrected passage.
            allm = []
            for m in C.SUPERSEDED:
                j = line.find(m)
                while j != -1:
                    allm.append(j)
                    j = line.find(m, j + 1)
            allm = sorted(allm) or [0]
            best, at = -1, 0
            for a, b in zip([0] + allm, allm + [len(line)]):
                if b - a > best:
                    best, at = b - a, (a + b) // 2
            lines[i] = line[:at] + " " + _PH940 + " " + line[at:]
            open(sk, "w", encoding="utf-8").write("\n".join(lines))
            return best
        _reins = _variant(_t940, "stock-analysis-v66", _reinsert)
        _f940 = C.check(package=_reins, tree=None, verbose=False)
        _c1 = [str(d) for lab, _t, det in _f940 if lab == "C1" for d in det]
        ok(any("deepest reference" in d for d in _c1),
           "P9.40 a supersession marker excuses a character range, not a 2,900-character "
           "paragraph — re-inserting the banned P8.66 phrasing into SKILL.md:588 left C1 "
           "PASSING, because that paragraph carries `superseded` for an unrelated reason and "
           "the excuse was `if ph in line`", str(_c1)[:300])
        ok(any(":588:" in d or ":58" in d for d in _c1),
           "P9.40 and the failure carries the LINE NUMBER and the text at the hit — in a corpus "
           "where a line is a paragraph, 'somewhere in SKILL.md' is not a finding", str(_c1)[:200])
        # THE EXCUSE PATH, UNTOUCHED. The same phrase with a marker BESIDE it still ships: the
        # discipline is that the correction is visible AT the old location.
        def _reinsert_marked(root):
            sk = os.path.join(root, "SKILL.md")
            t = open(sk, encoding="utf-8").read()
            open(sk, "w", encoding="utf-8").write(
                t + f"\n\n~~{_PH940}~~ **SUPERSEDED v64 / P8.66 — 209a(ii) replaces with the "
                    f"shallowest reference above price.**\n")
            return 0
        _marked = _variant(_t940, "stock-analysis-v66", _reinsert_marked)
        _fm = C.check(package=_marked, tree=None, verbose=False)
        # v67: scoped to THIS phrase. C1 gained four rule-220 entries in v67 (P9.52-P9.55) that
        # the v66 corpus genuinely violates — that is the point of them — so "no C1 detail at
        # all" would now be asserting v66 was clean when it was not. The claim under test here
        # is about the EXCUSE PATH and nothing else: this phrase, struck, is excused.
        _mdet = [d for lab, _t, det in _fm if lab == "C1" for d in det]
        ok(not [d for d in _mdet if "deepest reference" in str(d)],
           "P9.40 the SAME phrase struck through with its marker beside it still PASSES — the "
           "narrowing is a range, not the removal of the excuse",
           str([d for d in _mdet if "deepest reference" in str(d)])[:200])
        # AND THE SHIPPED CORPUS ITSELF. A stricter C1/C3 that failed the current clean corpus
        # would block the build; all five excuses v66 actually relies on sit inside 200 chars.
        # AND THE CORPUS ITSELF. A stricter C1/C3 that failed a clean corpus would block the
        # build; all five excuses the corpus actually relies on sit inside 200 chars.
        #
        # v67, AND THIS IS THE MORE USEFUL FORM OF THE CLAIM. This assertion used to read "the
        # shipped v66 corpus passes C1 and C3 entirely", and v67 falsified it — not by breaking
        # the narrowing, but by adding the four rule-220 entries P9.52-P9.55, which v66
        # GENUINELY VIOLATES: `references/data-sources.md` named a second provider for six
        # pinned fields, and CONTRADICTIONS had carried no 220 entry since the doctrine shipped
        # in v45. Weakening the assertion to make the build green would have thrown away the
        # finding. It is split in two instead, and both halves say more than the original:
        #   (i) NO PRE-v67 ENTRY fires on v66 — the narrowing broke nothing, which is the
        #       original claim, now stated about the thing it was always about; and
        #   (ii) the v67 entries DO fire on v66 — the new entries catch a real shipped defect
        #       rather than sitting inert, which nothing else in this suite asserts.
        # Matched on the entry NAME, which is what C1 reports in its verdict tuple — the
        # canonical label ("220 (v45) / P9.52 (v67)") stays in CONTRADICTIONS and never
        # reaches the caller, so filtering on the row id would silently match nothing and
        # this assertion would pass by examining an empty set. That is the C0 failure mode
        # one level down, inside a test written to catch it.
        # v69 · THE SPLIT IS DERIVED FROM THE TABLE, NOT ENUMERATED BESIDE IT. `_V67_ENTRIES`
        # was a four-name hand allowlist, and the nine entries written in the v69 pass broke it
        # the moment they landed — a hand list going stale one release later, which is the
        # defect this whole pass keeps finding (P11.48 is the same argument one check over).
        # An entry's VINTAGE is in its canonical-rule field, which is where this module already
        # writes it: "220 (v45) / P9.52 (v67)" is a v67 entry. An entry written AFTER the
        # package under test was built may legitimately fire on it; one that predates the
        # package may not. The threshold is read from the package FILENAME, the same string C7
        # parses, so the next release's entries cannot re-break this.
        _PKGV = int(re.search(r"-v(\d+)", os.path.basename(_V66)).group(1))

        def _vintage(rule):
            """The latest release named in an entry's canonical-rule field, or 0 for one that
            names none. `\\(v(\\d+)` and not a bare `v\\d+`: `consistency v44` is a module
            description, `(v44)` is a vintage."""
            return max([int(x) for x in re.findall(r"\(v(\d+)", str(rule))] or [0])

        _AFTER = {lab for lab, rule, _ph in C.CONTRADICTIONS if _vintage(rule) > _PKGV}
        _fclean = C.check(package=_V66, tree=None, verbose=False)
        _c1c3 = [(lab, _t, _d) for lab, _t, _d in _fclean if lab in ("C1", "C3")]
        _old = [(lab, _t) for lab, _t, _d in _c1c3 if str(_t) not in _AFTER]
        _new = [(lab, _t) for lab, _t, _d in _c1c3 if str(_t) in _AFTER]
        _v69 = [(lab, _t) for lab, _t, _d in _c1c3
                if str(_t) in _AFTER and _vintage(
                    next(r for l, r, _p in C.CONTRADICTIONS if l == str(_t))) >= 69]
        ok(not _old,
           f"P9.40 and NO C1/C3 entry PREDATING v{_PKGV} fires on the shipped v{_PKGV} corpus "
           f"under the narrowed excuse — measured, not argued: research.md:31, "
           f"valuation.md:260, data-sources.md:466 and both R² hits at SKILL.md:430 all keep "
           f"their markers within 200 characters. The split is derived from each entry's own "
           f"vintage now, because the hand allowlist that used to express it went stale one "
           f"release later",
           str(_old)[:300])
        ok(len(_new) >= 2,
           "P9.54/P9.52 and the rule-220 entries added in v67 DO fire on v66 — CONTRADICTIONS "
           "carried no 220 entry at all since the doctrine shipped in v45, so the requisition "
           "catalogue could name a SECOND PROVIDER for six pinned fields with nothing in the "
           "gate able to see it. An entry that fires on no corpus is an entry nobody has tested",
           str(_new)[:300])
        _n69 = sum(1 for _l, r, _p in C.CONTRADICTIONS if _vintage(r) >= 69)
        ok(len(_v69) >= 20,
           f"P11.49/P11.25 and the v69 entries FIRE on v66, which shipped every one of those "
           f"phrasings as live instruction — {len(_v69)} of the {_n69} written this pass. Among "
           f"them P11.25's, the capital-structure reroute P9.55 corrected in memo.md in v67 "
           f"while the same ACT stayed live at its source in data-sources.md, because that "
           f"entry banned one worded example of it rather than the act",
           f"{len(_v69)} of {_n69} fired: {str(_v69)[:200]}")
    finally:
        shutil.rmtree(_t940, ignore_errors=True)
else:
    ok(False, "P9.40 no v66 package to re-insert the P8.66 phrasing into")

# THE SCALE, MEASURED. 89 of 2,555 non-blank lines carry a marker; 73,419 characters, 12.9% of
# the rulebook, inside which C1 and C3 could not fire at all.
_WIN940 = _has(C, "SUPERSESSION_WINDOW")
if os.path.exists(_V66) and _WIN940:
    _r940, _tt940 = C._extract(_V66)
    try:
        _docs940 = C._docs(_r940)
        _lines = [l for t in _docs940.values() for l in t.split("\n") if l.strip()]
        _marked_lines = [l for l in _lines if any(m in l for m in C.SUPERSEDED)]
        _tot = sum(len(l) for l in _lines)
        _mch = sum(len(l) for l in _marked_lines)
        def _full(line):
            """Is the WHOLE line still excused once the excuse is a window?"""
            spans = []
            for m in C.SUPERSEDED:
                j = line.find(m)
                while j != -1:
                    spans.append((max(0, j - _WIN940), min(len(line), j + len(m) + _WIN940)))
                    j = line.find(m, j + 1)
            cov, end = 0, 0
            for a, b in sorted(spans):
                a = max(a, end)
                if b > a:
                    cov += b - a
                    end = b
            return cov >= len(line)
        _still = sum(1 for l in _marked_lines if _full(l))
        ok(len(_marked_lines) == 89 and _still <= 20,
           f"P9.40 {len(_marked_lines)} of {len(_lines)} non-blank lines carry a marker "
           f"({_mch:,} chars, {100*_mch/_tot:.1f}% of the rulebook); after the narrowing only "
           f"{_still} of them are still excused end to end, and those are short lines that ARE "
           f"their own correction note", f"{len(_marked_lines)} marked, {_still} fully excused")
    finally:
        shutil.rmtree(_tt940, ignore_errors=True)
else:
    ok(False, "P9.40 the un-gated fraction could not be measured: no v66 package, or C1 and C3 "
              "carry no bounded excuse window at all — the marker excused the whole line")


print("\n-- v66 / P9.47: C2 must see EITHER TTM stamp leave the enumeration")
# P6.5 (v61) established that the canonical list is FIVE stamps and its claim names this exact
# defect — "C2's pattern is case-sensitive and its member list omits TTM-BRIDGED" — but its
# probe is a SKILL.md string, so C14 attested the PROSE half and the code half never shipped.
# Two independent holes, each sufficient: the member list was four, and membership was a bare
# substring test, so `TTM` was satisfied by the `TTM·BRIDGED` beside it.
_ANCH = ("The anchor PRINTS ITS PROVENANCE — `GUIDED`, `CONSENSUS` (197c), "
         "`COMPONENT-BRIDGED` (197d), `TTM·BRIDGED` or `TTM`; five stamps.\n")
_t947 = tempfile.mkdtemp()
try:
    def _c2fails(pkgpath):
        return [str(d) for lab, _t, det in C.check(package=pkgpath, tree=None, verbose=False)
                if lab == "C2" for d in det]
    _five = _mkpkg(_t947, "stock-analysis-v70", {"SKILL.md": _ANCH})
    _no_bridged = _mkpkg(_t947, "stock-analysis-v71",
                         {"SKILL.md": _ANCH.replace("`TTM·BRIDGED` or ", "")})
    _no_ttm = _mkpkg(_t947, "stock-analysis-v72",
                     {"SKILL.md": _ANCH.replace("`TTM·BRIDGED` or `TTM`", "`TTM·BRIDGED`")})
    ok(_c2fails(_five) == [],
       "P9.47 the five-stamp enumeration passes C2", str(_c2fails(_five)))
    ok(any("TTM·BRIDGED" in d for d in _c2fails(_no_bridged)),
       "P9.47 deleting either TTM stamp must fail C2 — deleting `TTM·BRIDGED` passed with "
       "missing=[] because the member list carried FOUR stamps where P6.5 made the canonical "
       "list FIVE", str(_c2fails(_no_bridged)))
    ok(any(d.count("TTM") and "missing" in d for d in _c2fails(_no_ttm)),
       "P9.47 and deleting PLAIN `TTM` fails too — membership was `x not in seg`, a bare "
       "substring, so `TTM` was satisfied by the `TTM·BRIDGED` standing beside it and either "
       "stamp could be deleted unseen", str(_c2fails(_no_ttm)))
    ok(len(C.ENUMERATIONS[0][1]) == 5 and "TTM·BRIDGED" in C.ENUMERATIONS[0][1],
       "P9.47 the member list is the canonical FIVE", str(C.ENUMERATIONS[0][1]))
    _MP947 = _has(C, "_member_present")
    ok(_MP947 is not None and _MP947("`TTM·BRIDGED` alone", "TTM") is False
       and _MP947("`TTM·BRIDGED`", "TTM·BRIDGED") is True,
       "P9.47 and a member counts only where it stands as itself, not as the head of a longer "
       "stamp")
    if os.path.exists(_V66):
        # v69 · SPLIT BY ENTRY, for the reason the P9.40 block above states in full: v69 added
        # a SECOND C2 entry (the five-member topology block, P11.31) and v66 GENUINELY VIOLATES
        # it — that release printed "Topology, four lines" and then named five, with the
        # Firecrawl line written as a parenthetical. Asserting "v66 passes C2 entirely" would
        # now be asserting v66 was clean when it was not, and weakening it to make the build
        # green would throw the finding away. The claim under test here is P9.47's and is about
        # the PROVENANCE STAMPS.
        _c2v66 = [(lab, det) for l, lab, det in C.check(package=_V66, tree=None, verbose=False)
                  if l == "C2"]
        _stamps = [d for lab, det in _c2v66 if "provenance" in str(lab) for d in det]
        _topo = [d for lab, det in _c2v66 if "topology" in str(lab) for d in det]
        ok(_stamps == [],
           "P9.47 while the SHIPPED corpus still PASSES C2's provenance entry on both of its "
           "segments — the fix reads the rulebook's own five-stamp sentence, it does not invent "
           "a sixth", str(_stamps))
        ok(_topo != [],
           "P11.31 and the topology entry added in v69 DOES fire on v66, which shipped the "
           "block at four lines while naming five — an entry that fires on no corpus is an "
           "entry nobody has tested", str(_topo)[:200])
    else:
        ok(False, "P9.47 no v66 package to re-check C2 against")
finally:
    shutil.rmtree(_t947, ignore_errors=True)


print("\n-- v67 / P9.77: a comma-grouped quantity is not a rule number")
# THE FIFTH TURN OF THE P7.7 / P8.55 / P8.84 / P9.76 FAMILY, and the second in this pass. It
# blocked the v67 build: rewriting the version header dropped the v66 header's own measurement
# "**22,134,730 bytes of raw documents to 329,398", and C11 reported that RULE 22 had vanished.
# There is no rule 22. Two independent filters passed it between them — `_RULE_QTY` skips only
# dots and spaces before hunting the digit that proves a quantity, and a comma is neither; and
# the P8.55 positive discriminator CONFIRMED the token, because `**22.0%**` in evidence.md
# matched the rule-DEFINITION heading form "a bolded number followed by a period".
_P977_QTY = "trimmed to **22,134,730 bytes of raw documents to 329,398, 1.49%** every value"
_P977_PCT = "the scope-matched one **22.0%**, a difference large enough to move the weighting"
_P977_REAL = ("**213, 217b and 220** all govern here, per 213 and per 220, and rule 217b too. "
              "**15. Sum-of-the-parts.** **222 (v56). THE FLOOR PATHOLOGY** and rule 222.")
ok("22" not in R._rule_tokens(_P977_QTY + " " + _P977_PCT),
   "P9.77 a comma-grouped quantity is not a rule number — `**22,134,730 bytes` presented "
   "`,134,730` to the quantity filter, which skips leading dots and spaces before looking for "
   "a digit, so the comma matched nothing and '22' entered the rule set; `**22.0%**` then "
   "CONFIRMED it as a rule-definition heading, and C11 blocked the v67 build over a rule that "
   "does not exist",
   str(sorted(R._rule_tokens(_P977_QTY + " " + _P977_PCT))))
ok("22" not in R._rule_tokens(_P977_PCT),
   "P9.77 and a percentage is not a rule-definition heading — a heading's period ENDS the "
   "number, a decimal point does not, so the `**NNN.` form now refuses a following digit",
   str(sorted(R._rule_tokens(_P977_PCT))))
_p977_real = R._rule_tokens(_P977_REAL)
ok({"213", "15", "222"} <= _p977_real,
   "P9.77 while the corpus's own MULTI-RULE CITATION form survives — in `**213, 217b and 220**` "
   "the bolded token is 213 and what follows it is a comma then a SPACE, not thousands "
   "grouping; simply adding ',' to the quantity filter's leading character class would have "
   "dropped it, and with it every rule the rulebook cites in a bolded list. That is the "
   "failure P8.55's note calls worse than the one being fixed. The two heading forms P8.55 "
   "kept — `**15. Sum-of-the-parts.**` and `**222 (v56)` — are asserted here too, because the "
   "P9.77 correction narrows the very `[\\.\\(]` limb that admits them",
   str(sorted(_p977_real)))
# AND ON THE REAL CORPUS PAIR, which is the only measurement that decides a build.
if os.path.exists(_V66):
    _r977, _t977 = C._extract(_V66)
    try:
        _a977 = R._rule_tokens("\n".join(C._docs(_r977).values()))
        # HERE, not "." — release.sh runs the suites from its own working directory, so a
        # relative root reads an empty corpus and every token reads as LOST. A check whose
        # denominator can silently go to zero is the whole subject of this pass; it would be
        # a poor place to write one.
        _b977 = R._rule_tokens("\n".join(C._docs(HERE).values()))
        ok(not (_a977 - _b977),
           "P9.77 and no numbered rule vanishes between the shipped package and this tree — "
           "measured on the real pair, not on a synthetic: the only token the correction "
           "removes from v66 is '22', which the corpus cites as a rule exactly zero times",
           f"lost: {sorted(_a977 - _b977)}")
    finally:
        shutil.rmtree(_t977, ignore_errors=True)
else:
    ok(False, "P9.77 no v66 package to measure the rule-token pair against")


print("\n-- v66 / P9.51: C6's source-module limb must FAIL THE BUILD, not merely print FAIL")
# `say(f"{'PASS' if src else 'FAIL'} ...")` had no matching `fails.append`, unlike the fixture
# limb three lines below. Only C0's "C6 source modules": 12 floor stood behind it, so a printed
# C6 failure was attributed to a different check — and the day that floor is lowered or that
# count key renamed, the limb disappears with it.
_t951 = tempfile.mkdtemp()
try:
    _nosrc = _mkpkg(_t951, "stock-analysis-v73",
                    {"SKILL.md": "> **Version v73**\n\n**197.** anchor rule\n"})
    _f951 = C.check(package=_nosrc, tree=None, verbose=False)
    _c6 = [t for lab, t, _d in _f951 if lab == "C6"]
    ok(any("source module" in t for t in _c6),
       "P9.51 C6's source-module limb now fails the build it used to only print FAIL for — a "
       "package shipping ZERO source modules printed 'FAIL 0 source modules in package' and "
       "appended nothing to `fails`, so the red build came from C0's floor on a different "
       "check and the limb itself would vanish the day that floor moved",
       f"C6 entries: {_c6}")
    ok(len(_c6) == 2,
       "P9.51 and BOTH C6 limbs fire independently on a package missing both — the fixture "
       "limb three lines below always had its `fails.append`; the source-module limb above it "
       "did not, and one blanket C6 entry would have hidden which", f"C6 entries: {_c6}")
finally:
    shutil.rmtree(_t951, ignore_errors=True)

print("\n-- v68 / P10.19: the manifest's sort must not depend on the ambient collation")
# THE MANIFEST IS THE FINGERPRINT THE LOOP'S STOP CONDITION IS COMPUTED FROM. It is consumed by
# DIFFING two runs (.claude/skills/audit-loop/SKILL.md:117-118), and its `sort` carried no
# LC_ALL=C, so it ordered the file list under the AMBIENT COLLATION: the same package
# fingerprinted in two different LINE ORDERS. Measured under two locales — both manifests hashed
# their sorted content identically (21fbf5e04d2fee39ff539bad01a7e7cb), both had 80 lines, and
# diff reported 14 CHANGED LINES. An unchanged package read as fourteen changed files: a false
# "not clean" on the one verdict the whole loop exists to reach.
_SORT_SCRIPTS = ["manifest.sh", "release.sh", "negative_control.sh"]


def _unpinned_sorts(name):
    """Every `sort` in a script that is NOT pinned to byte order. COMMENTS ARE STRIPPED FIRST:
    the comments at these three sites quote the old unpinned form, and a checker that cannot
    tell an instruction from a description of a defect is the mistake this file has made once
    already (the C12 two-decimal class, v64)."""
    out = []
    for i, ln in enumerate(open(os.path.join(HERE, "scripts", name),
                                encoding="utf-8").read().split("\n"), 1):
        if ln.lstrip().startswith("#"):
            continue
        for seg in ln.split("|"):
            s = seg.strip()
            if _re.match(r"^(?:[A-Z_]+=\S+\s+)*sort\b", s) and not s.startswith("LC_ALL=C "):
                out.append(f"{name}:{i}: {s}")
    return out


_unpinned = [s for _n in _SORT_SCRIPTS for s in _unpinned_sorts(_n)]
ok(_unpinned == [],
   "P10.19 every sort in manifest.sh, release.sh and negative_control.sh is pinned to LC_ALL=C "
   "— the register asked for all three at once: the manifest sort is the one measured changing "
   "its answer, and the two `sort -g` predecessor selections are the same construction",
   f"unpinned: {_unpinned}")

# AND EXECUTED, because "LC_ALL=C is present" is a spelling check. `sort` IS the locale-sensitive
# component, so the two collations are supplied by a `sort` on PATH that reads the locale the way
# POSIX says to (LC_ALL, then LC_COLLATE, then LANG — that precedence is the standard's own rule,
# not a fallback for a missing input) and orders by codepoint under C and by an
# en_US.UTF-8-style key — punctuation and case not primary — under anything else. Only en_US and
# C are installed on the machines this was measured on, and neither is guaranteed here, so the
# collation is carried by the shim rather than by a locale that may not exist.
_SORT_SHIM = (
    "#!/usr/bin/env python3\n"
    "import os, sys\n"
    "loc = None\n"
    "for _v in ('LC_ALL', 'LC_COLLATE', 'LANG'):\n"
    "    if os.environ.get(_v):\n"
    "        loc = os.environ[_v]; break\n"
    "lines = sys.stdin.read().split('\\n')\n"
    "if lines and lines[-1] == '':\n"
    "    lines.pop()\n"
    "if loc is None or loc.split('.')[0].upper() in ('C', 'POSIX'):\n"
    "    lines.sort(key=lambda s: s.encode())\n"
    "else:\n"
    "    lines.sort(key=lambda s: (''.join(c for c in s.lower() if c.isalnum()), s))\n"
    "sys.stdout.write(''.join(l + '\\n' for l in lines))\n")
_NAMES1019 = {"SKILL.md": "> **Version v90**\n\nanchor\n",
              "pipeline/a-c.py": "def c(): return 1\n",
              "pipeline/aB.py": "def b(): return 2\n",
              "pipeline/a_b.py": "def ab(): return 3\n",
              "pipeline/ab.py": "def a(): return 4\n"}
_t1019 = tempfile.mkdtemp()
try:
    _shimdir = os.path.join(_t1019, "shim")
    os.makedirs(_shimdir)
    _shim = os.path.join(_shimdir, "sort")
    open(_shim, "w").write(_SORT_SHIM)
    os.chmod(_shim, 0o755)

    def _run1019(script_args, lang, stdin=None):
        env = dict(os.environ)
        for _v in ("LC_ALL", "LC_COLLATE"):
            env.pop(_v, None)
        env["LANG"] = lang
        env["PATH"] = _shimdir + os.pathsep + env["PATH"]
        return _sp.run(script_args, capture_output=True, text=True, env=env, input=stdin,
                       timeout=120)

    # THE CONTROL FIRST. If the shim does not actually reorder, everything below passes for the
    # reason nothing was ever tested — the denominator-goes-to-zero failure this pass is about.
    _feed = "\n".join("./" + k for k in _NAMES1019) + "\n"
    _oc = _run1019([_shim], "C", stdin=_feed).stdout
    _ou = _run1019([_shim], "en_US.UTF-8", stdin=_feed).stdout
    ok(_oc != _ou and sorted(_oc.split()) == sorted(_ou.split()),
       "P10.19 the two collations really do order one file list differently — the control, "
       "without which the manifest comparison below would pass vacuously",
       f"C={_oc.split()} en_US={_ou.split()}")

    _pkg1019 = _mkpkg(_t1019, "stock-analysis-v90", _NAMES1019)
    _m1 = _run1019(["bash", os.path.join(HERE, "scripts", "manifest.sh"), _pkg1019], "C")
    _m2 = _run1019(["bash", os.path.join(HERE, "scripts", "manifest.sh"), _pkg1019],
                   "en_US.UTF-8")
    _changed = [a for a, b in zip(_m1.stdout.split("\n"), _m2.stdout.split("\n")) if a != b]
    ok(_m1.returncode == 0 and _m2.returncode == 0 and _m1.stdout.strip() != ""
       and _m1.stdout == _m2.stdout,
       "P10.19 ONE package fingerprinted under two collations produces ONE manifest, byte for "
       "byte — it used to produce two orderings of the same lines, and the loop consumes this "
       "by `diff`, so an UNCHANGED package reported as changed and the pass read 'not clean'",
       f"{len(_changed)} lines differ; rc={_m1.returncode}/{_m2.returncode}")
    ok(sorted(_m1.stdout.split("\n")) == sorted(_m2.stdout.split("\n"))
       and len(_m1.stdout.strip().split("\n")) == len(_NAMES1019),
       "P10.19 and both runs carry the SAME LINES and one line per file — which is why the "
       "defect was invisible to anything that hashed the sorted content: same 80 lines, same "
       "21fbf5e04d2fee39ff539bad01a7e7cb, 14 lines 'changed'",
       f"{len(_m1.stdout.strip().split(chr(10)))} lines vs {len(_NAMES1019)} files")
finally:
    shutil.rmtree(_t1019, ignore_errors=True)


print("\n-- v68 / P10.20: the build must be REPRODUCIBLE, and the printed sha256 an identity")
# THE SUITE'S OWN FINDING WAS THAT NOTHING IN THE ELEVEN SUITES BUILDS TWICE AND COMPARES. This
# does. `cp -rL` reset every mtime to the build instant and `zip -qr` stored it, so two builds of
# a byte-identical tree produced two different packages — measured at e1288d912d00cd02 against
# 8a6e79f397d9819c, identical sizes of 991822, identical entry set and order, ALL FILE CONTENTS
# IDENTICAL, and 90 of 90 entries differing only in stored mtime. Rule 219 gates the ARTIFACT;
# an artifact whose name cannot be re-derived from the tree it came from cannot be verified by
# rebuilding it.
_BP1020 = _re.search(r"# --- BEGIN build_package.*?# --- END build_package ---", _rs, _re.S)
ok(_BP1020 is not None,
   "P10.20 release.sh carries an EXTRACTABLE build_package — the build path stood open inside "
   "step 3 and no suite had ever executed it, which is precisely why it went eleven releases "
   "storing the wall clock")


def _build_harness():
    """release.sh's build path as a runnable fragment. The marked function when there is one;
    otherwise the step-3 region lifted verbatim, which is how the P10.20 measurement was taken —
    a test that could only run against the fixed script would prove nothing about the defect."""
    pro = ('set -uo pipefail\n'
           'fail() { echo "  BUILD ABORTED — $1" >&2; exit 1; }\n'
           'TREE="$1"; VER="$2"; STAGE="$3"; STAGED="$4"; PKG="$4"; STAGEDIR=""\n')
    if _BP1020 is not None:
        return pro + _BP1020.group(0) + '\nbuild_package "$TREE" "$VER" "$STAGE" "$STAGED"\n'
    i = _rs.find("3. build")
    j = _rs.find('echo "   built', i)
    if i == -1 or j == -1:
        return ""
    return pro + _rs[i:j]


def _build_once(dest, tz, ver, stage):
    """One build, in one time zone. POSIX TZ strings, not zone names: tzdata need not be
    installed for this to be two different local times."""
    h = tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False)
    h.write(_build_harness())
    h.close()
    env = dict(os.environ)
    env["TZ"] = tz
    try:
        r = _sp.run(["bash", h.name, HERE, ver, stage, dest], capture_output=True, text=True,
                    env=env, timeout=600)
    finally:
        os.unlink(h.name)
    import hashlib
    d = hashlib.sha256(open(dest, "rb").read()).hexdigest() if os.path.exists(dest) else ""
    return r, d


_VER1020 = "v67"
_t1020 = tempfile.mkdtemp()
try:
    _d1, _d2 = os.path.join(_t1020, "one.skill"), os.path.join(_t1020, "two.skill")
    _s1, _s2 = os.path.join(_t1020, "s1"), os.path.join(_t1020, "s2")
    os.makedirs(_s1); os.makedirs(_s2)
    # Two time zones, 7 hours apart. zip converts the mtime to LOCAL time for the DOS stamp it
    # stores, so under the old build these two differ EVERY TIME rather than only when the two
    # builds straddle a two-second DOS tick — the defect, made deterministic instead of flaky.
    _r1, _h1 = _build_once(_d1, "UTC0", _VER1020, _s1)
    _r2, _h2 = _build_once(_d2, "XXX-07", _VER1020, _s2)
    ok(_r1.returncode == 0 and _r2.returncode == 0 and os.path.exists(_d1),
       "P10.20 release.sh's build path runs standalone over THIS tree, twice",
       f"rc={_r1.returncode}/{_r2.returncode} {_r1.stderr.strip()[-200:]}")
    _n1 = zipfile.ZipFile(_d1).infolist() if os.path.exists(_d1) else []
    _n2 = zipfile.ZipFile(_d2).infolist() if os.path.exists(_d2) else []
    ok(len(_n1) > 50 and any(i.filename == "stock-analysis/SKILL.md" for i in _n1),
       "P10.20 and it built a REAL package — an identity bought by shipping nothing would "
       "match itself perfectly", f"{len(_n1)} entries")
    ok(_h1 != "" and _h1 == _h2,
       "P10.20 TWO BUILDS OF ONE TREE ARE ONE PACKAGE, byte for byte. They were two: the sha256 "
       "release.sh prints was a BUILD-TIME STAMP that could not be re-derived from the tree it "
       "was built from, so a shipped .skill could not be verified by rebuilding it",
       f"{_h1[:16]} vs {_h2[:16]}")
    # The stored mtime is DERIVED FROM THE VERSION: 1980-01-01T00:00:00Z plus one day per tenth
    # of a version. v67 -> 670 days -> 1981-11-01. Nothing here reads the clock.
    import time as _time1020
    _epoch1020 = 315532800 + 86400 * (67 * 10)
    _want1020 = _time1020.gmtime(_epoch1020)[:6]
    _wrong = sorted({i.date_time for i in _n1} - {_want1020})
    ok(_n1 and _wrong == [],
       f"P10.20 every entry stores {_want1020}, the epoch DERIVED from {_VER1020} — every entry "
       f"used to store the build instant, which is what made 90 of 90 entries differ between "
       f"two builds of one tree", f"other stamps: {_wrong[:3]}")
    ok(_n1 and all(i.extra == b"" for i in _n1),
       "P10.20 and no entry carries an extra field — `zip -X` drops the extended timestamp AND "
       "the uid/gid, so the package does not carry a second clock reading or the identity of "
       "the account that built it",
       str([i.filename for i in _n1 if i.extra != b""][:3]))
    _order = [i.filename for i in _n1]
    ok(_order == sorted(_order, key=lambda s: s.rstrip("/").encode()),
       "P10.20 entries are in LC_ALL=C byte order, not readdir order — the same ambient-"
       "collation hazard as P10.19, one layer down inside the archive",
       str(_order[:5]))
    ok(_n1 and [(i.filename, i.CRC, i.file_size) for i in _n1]
       == [(i.filename, i.CRC, i.file_size) for i in _n2],
       "P10.20 and the two packages agree entry for entry on name, CRC and size — the identity "
       "is of the CONTENTS, not of an empty container")
finally:
    shutil.rmtree(_t1020, ignore_errors=True)

# A VERSION THE EPOCH CANNOT BE DERIVED FROM IS REFUSED. Falling back to the clock here would
# restore the defect silently, on exactly the build that had something odd about its name.
if _BP1020 is not None:
    _h1020 = tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False)
    _h1020.write("set -uo pipefail\n" + _BP1020.group(0) + '\nzip_epoch "$1"\n')
    _h1020.close()
    try:
        _good = _sp.run(["bash", _h1020.name, "v67"], capture_output=True, text=True)
        _minor = _sp.run(["bash", _h1020.name, "v67.1"], capture_output=True, text=True)
        _bad = _sp.run(["bash", _h1020.name, "v6a"], capture_output=True, text=True)
    finally:
        os.unlink(_h1020.name)
    ok(_good.returncode == 0 and _good.stdout == str(315532800 + 86400 * 670)
       and _minor.returncode == 0 and _minor.stdout == str(315532800 + 86400 * 671),
       "P10.20 the epoch is a pure function of the version — v67 and v67.1 land one day apart "
       "and both re-derive from the package FILENAME C7 already parses",
       f"v67={_good.stdout!r} v67.1={_minor.stdout!r}")
    ok(_bad.returncode != 0 and "v6a" in _bad.stderr,
       "P10.20 and a version it cannot parse ABORTS, naming the version — a fallback to the "
       "wall clock would put the unreproducible build back with nobody told",
       f"rc={_bad.returncode} {_bad.stderr.strip()[-120:]}")
else:
    ok(False, "P10.20 no build_package block to check the epoch derivation against")
    ok(False, "P10.20 no build_package block to check the unparsable-version refusal against")

ps8 = ("\n" + "=" * 70
       + "\n  PASS 8 / LENS L4 — the gate turned on the corpus it ships\n" + "=" * 70)
print(ps8)

# Imported the way every helper in this file is reached: by name, with the absence of one
# reported as a FAILED ASSERTION rather than as an AttributeError that aborts the file and
# leaves every later fixture unrun. A crash is not a verdict (the rule the P8.57 block states).
import crossrules as X
import sources as S


def _c13(root=None, verbose=False):
    """C13's (problems, decisions), or None where this build's C13 cannot be given a root.

    The pre-P11.49 `check()` had no `root` parameter at all — it opened no document — so a
    fixture pointing it at a corpus is exactly the thing that could not be expressed."""
    try:
        return X.check(verbose=verbose, with_decisions=True, root=root)
    except TypeError:
        return None


def _probs(res):
    """C13's problems, or [] where C13 could not be run with a corpus at all. Every assertion
    below reads through this: a build whose C13 cannot open a document must be reported as a
    FAILED ASSERTION and not as an exception that aborts the file (the P8.57 rule)."""
    return res[0] if res else []


def _corpus_copy(dest, edit=None):
    """The SHIPPED corpus, copied, with one edit applied. The tamper is made on a copy of the
    real twelve documents rather than on a synthetic pair, because a synthetic corpus proves the
    extractor works and proves nothing about the rulebook the gate ships (the _variant rule)."""
    os.makedirs(os.path.join(dest, "references"), exist_ok=True)
    shutil.copy(os.path.join(HERE, "SKILL.md"), os.path.join(dest, "SKILL.md"))
    for p in glob.glob(os.path.join(HERE, "references", "*.md")):
        shutil.copy(p, os.path.join(dest, "references", os.path.basename(p)))
    if edit:
        edit(dest)
    return dest


print("\n-- v69 / P11.49: C13 reads the SHIPPED CORPUS and compares its numbers")
# THE HEADLINE REPRO, VERBATIM FROM THE REGISTER: this register's own P6.8 re-introduced at a
# SECOND LIVE SITE — "Factor E at 70% and Factor Q at 20%" inserted into references/memo.md
# while references/scoring.md:163's corrected "At 30%" stays put. Measured before this fix:
# C13 problems [], full gate fails [], 11/11 suites PASS. C13 opened no document at all —
# `open(` did not occur in crossrules.py — so the corpus's 602 unit-bearing quantities were
# outside the whole gate's denominator and C1, a 25-entry hand list of already-found phrasings,
# was the only prose-vs-prose limb there was.
_t1149 = tempfile.mkdtemp()
try:
    def _reintroduce_P68(root):
        p = os.path.join(root, "references", "memo.md")
        open(p, "a", encoding="utf-8").write(
            "\n\n**The weights.** The score is built with Factor E at 70% and Factor Q at 20%, "
            "which is how the scorecard reads it.\n")
    _clean = _corpus_copy(os.path.join(_t1149, "clean"))
    _tamper = _corpus_copy(os.path.join(_t1149, "tampered"), _reintroduce_P68)

    _res_clean = _c13(_clean)
    _res_tamper = _c13(_tamper)
    ok(any("factor-Q-weight" in p and "TWO VALUES" in p for p in _probs(_res_tamper)),
       "P11.49 P6.8 RE-INTRODUCED AT A SECOND LIVE SITE FAILS C13 — 'Factor Q at 20%' written "
       "into memo.md while scoring.md keeps 30% is one governed quantity with two values. The "
       "same tampered corpus was rebuilt into a package and passed the full gate and 11/11 "
       "suites, because C13 opened no document and C1 had no entry for a phrasing nobody had "
       "found yet",
       str(_probs(_res_tamper))[:300] if _res_tamper else "check() takes no root: it opens nothing")
    ok(_res_clean is not None and not [p for p in _probs(_res_clean)
                                       if "GOVERNED QUANTITY" in p or "governed quantit" in p],
       "P11.49 and the UNTAMPERED shipped corpus is CLEAN on the same limb — the fix is a check "
       "that fires, not one that cries wolf on the rulebook as it stands",
       str(_probs(_res_clean))[:300] if _res_clean else "no root parameter")

    # (a) THE DENOMINATOR IS DECLARED, WITH A FLOOR. A check with no floor cannot report
    # vacuity: that is P1.8, C10's empty denominator invisible for seven releases, and it is the
    # most repeated defect in this register. C13 runs OUTSIDE consistency.py, so C0 cannot reach
    # it and the floors are its own (P11.54, on P9.41's argument for C11).
    _fl = _has(X, "FLOORS")
    ok(_fl is not None and "corpus quantity statements compared" in _fl
       and "governed quantities compared" in _fl,
       "P11.49(a) C13 declares the corpus limb's denominator — the number of governed "
       "quantities and the number of statements actually compared — with floors of its own",
       str(sorted(_fl)) if _fl else "C13 has no FLOORS at all")
    _stated = X.quantity_statements() if _has(X, "quantity_statements") else {}
    _nst = sum(len(v) for v in _stated.values())
    # `(_fl or {})` — a build whose C13 has NO floors at all must be reported as a failed
    # assertion, not as a TypeError that aborts the file and leaves every later fixture unrun.
    _stfloor = (_fl or {}).get("corpus quantity statements compared")
    ok(_stfloor is not None and _nst >= _stfloor and _nst >= 40,
       f"P11.49(a) and the floor is set at today's real value: {_nst} statements of "
       f"{len(_stated)} governed quantities across the twelve shipped documents, against a "
       f"floor of {_stfloor}", str(_nst))
    # AND THE FLOOR BINDS. A corpus with the governed quantities stripped out must FAIL, or the
    # floor is decoration — which is the P1.8 shape exactly.
    _empty = os.path.join(_t1149, "hollow")
    os.makedirs(os.path.join(_empty, "references"))
    open(os.path.join(_empty, "SKILL.md"), "w").write("# a rulebook that states no quantity\n")
    open(os.path.join(_empty, "references", "scoring.md"), "w").write("# nothing here either\n")
    _res_hollow = _c13(_empty)
    ok(any("EXAMINED TOO LITTLE" in p for p in _probs(_res_hollow)),
       "P11.49(a) a corpus stating none of the governed quantities FAILS C13 by name instead of "
       "passing with an empty denominator — 'I checked and found nothing wrong' and 'I checked "
       "nothing' are the two verdicts this gate exists to tell apart",
       str(_probs(_res_hollow))[:200])

    # (b) THE EXCUSE IS KEYED TO THE REGISTER. The corpus carries known contradictions reserved
    # to the owner; a limb that blocked the build on them would be bypassed inside one release,
    # and a free-text allowlist would never expire. So an OPEN row in the SHIPPED defects.py
    # excuses a collision BY ID, and a collision with no row FAILS.
    _known = _has(X, "KNOWN_DISAGREEMENTS")
    ok(_known is not None and _known and all(re.match(r"^P\d+\.\d+$", v)
                                             for v in _known.values()),
       "P11.49(b) every excuse names a REGISTER ROW, not a free-text reason — an allowlist that "
       "says 'this is allowed' names nothing that can ever be closed", str(_known))
    _dec = _res_clean[1] if _res_clean else []
    ok(any("P11.15" in d for d in _dec),
       "P11.49(b) a KNOWN contradiction reserved to the owner REPORTS as an open decision "
       "against its OPEN row — the time-since-high diagnostic banded at five years in memo.md "
       "and three in research.md — and does not block the build", str(_dec)[:250])
    # AND A COLLISION WITH NO ROW FAILS. The excuse table is re-pointed at an id the register
    # does not carry; the same corpus must now be a FAILURE, not a decision.
    _save = dict(_known or {})
    _res_norow = None
    if _known is not None:
        try:
            _known.clear()
            _known["years-since-high-structural-impairment"] = "P99.99"
            _res_norow = _c13(_clean)
        finally:
            _known.clear()
            _known.update(_save)
    ok(any("P99.99" in p and "DOES NOT CARRY" in p for p in _probs(_res_norow)),
       "P11.49(b) and an excuse naming a row the shipped register does not carry FAILS — the "
       "binding is to the register or it is not a binding", str(_probs(_res_norow))[:250])
    _res_none = None
    if _known is not None:
        try:
            _known.clear()
            _res_none = _c13(_clean)
        finally:
            _known.clear()
            _known.update(_save)
    ok(any("ONE GOVERNED QUANTITY, TWO VALUES" in p for p in _probs(_res_none)),
       "P11.49(b) with the excuse removed the SAME collision blocks — so the excuse is what "
       "makes it a report, and an unregistered disagreement is a failure",
       str(_probs(_res_none))[:200])
finally:
    shutil.rmtree(_t1149, ignore_errors=True)

print("\n-- v69 / P11.49 third limb: route (b) is run against a pin")
_routes = X._routes(S) if _has(X, "_routes") else ()
ok(tuple(_routes) == ("a", "b", "c"),
   "P11.49 C13 walks every route `sources.pin_for_route` accepts, READ OUT OF IT — the limb "
   "iterated a hand-written ('a', 'c') while the pin function took three, so a third of the "
   "mandated plans were never compared against a pin at all", str(_routes))
_buf13 = io.StringIO()
with contextlib.redirect_stdout(_buf13):
    X.check(verbose=True)
_out13 = _buf13.getvalue()
ok("route (b):" in _out13 and "route (a):" in _out13 and "route (c):" in _out13,
   "P11.49 and the receipt names all three routes with the rows each compared — a route that "
   "prints nothing is a route nobody can tell went unchecked", _out13[:400])

print("\n-- v69 / P11.48: the pre-lock set is DERIVED from the registry, not enumerated")
_plbr = _has(X, "PRE_LOCK_BY_RULE")
_pinned_pre = {f for f, v in S.REGISTRY.items() if v[2] == "pre_lock"}
ok(_plbr is not None and set(_plbr) >= _pinned_pre,
   "P11.48 every field rule 220 pins pre_lock is NAMED in PRE_LOCK_BY_RULE with the rule that "
   "requires it there — the table held 14 keys against 23 pre-lock fields, and nine of them "
   "(earnings_surprise, envelope_close, filings_8k, fiscal_calendar, insider_form4, "
   "report_calendar, segment_history, splits, transcript) had no row at all",
   f"unnamed: {sorted(_pinned_pre - set(_plbr or {}))}")
ok(_plbr is not None and X.__dict__.get("PRE_LOCK_BY_RULE") is _plbr,
   "P11.48 and the table is READABLE FROM OUTSIDE `check()` — it was a local, and a table that "
   "cannot be read from outside the function cannot be asserted about, which is the sentence "
   "beside KEYFIELD and the reason P9.43 moved that one out")
# THE MUTATION. Flip a field with no row under the old table — `splits`, which rule 216's
# severance runs on — to post_lock and the limb must fire BY NAME. Measured before the fix:
# five such flips gave C13 [], the full gate [], 11/11 suites PASS, while sources.plan() raised
# phase_violation on every one of them at run time.
_flipped = None
for _fld in ("splits", "filings_8k", "transcript"):
    if _fld not in S.REGISTRY:
        continue
    _orig = S.REGISTRY[_fld]
    try:
        S.REGISTRY[_fld] = tuple(_orig[:2]) + ("post_lock",) + tuple(_orig[3:])
        _flipped = (_fld, _c13())
    finally:
        S.REGISTRY[_fld] = _orig
    break
ok(_flipped is not None and any(repr(_flipped[0]) in p and "REGISTRY FORBIDS" in p
                                for p in _probs(_flipped[1])),
   f"P11.48 flipping {_flipped[0] if _flipped else '?'!r} to post_lock FAILS C13 by name — a "
   f"field outside the hand list was outside the limb whose own message is THE REGISTRY "
   f"FORBIDS WHAT THE RULEBOOK REQUIRES, which is where P2.1 lived",
   str([p for p in _probs(_flipped[1] if _flipped else None) if "FORBIDS" in p])[:250])
# AND THE DERIVATION MUST TOLERATE GROWTH. A registry key added pre_lock enters the CHECKED set
# on its own; what it needs in the same pass is its citation, and the message says which.
_grow = None
try:
    # Shaped exactly like a real pin — provider, endpoint, phase, av_cost, rationale — because
    # a fixture row of the wrong arity tests the unpacker, not the limb.
    S.REGISTRY["fixture_new_field"] = ("edgar", "fixture endpoint", "pre_lock", 0,
                                       "a field Fixer E might add tomorrow")
    _grow = _c13()
finally:
    del S.REGISTRY["fixture_new_field"]
ok(any("fixture_new_field" in p and "PRE_LOCK_BY_RULE names no rule" in p
       for p in _probs(_grow)),
   "P11.48 a NEW pre_lock registry key is checked immediately and is reported until a row "
   "names the rule that requires it — the derivation is what stops the list going stale in "
   "silence, and this is the case that used to be invisible", str(_probs(_grow))[-300:])

print("\n-- v69 / P11.54: C13 counts COMPARISONS, and carries floors of its own")
_buf54 = io.StringIO()
with contextlib.redirect_stdout(_buf54):
    X.check(verbose=True)
_out54 = _buf54.getvalue()
ok("declared dependencies checked" not in _out54 and "pair(s) COMPARED" in _out54,
   "P11.54 the dependency limb reports the (field, input) pairs it COMPARED, not the size of "
   "the table — one of the three declared rows is post_lock and is skipped before any "
   "comparison, so the two numbers coincided by accident and the receipt overstated by 33%",
   _out54[_out54.find("2b."):_out54.find("2b.") + 300])
# The mutation: move `beta_own` off pre_lock and the limb has one row left to compare. The old
# receipt printed three.
_bo = S.REGISTRY["beta_own"]
_buf54b = io.StringIO()
try:
    S.REGISTRY["beta_own"] = tuple(_bo[:2]) + ("post_lock",) + tuple(_bo[3:])
    with contextlib.redirect_stdout(_buf54b):
        X.check(verbose=True)
finally:
    S.REGISTRY["beta_own"] = _bo
_line54 = [l for l in _buf54b.getvalue().split("\n") if "COMPARED" in l]
ok(_line54 and _line54[0].strip().startswith("1 (field, input) pair(s) COMPARED"),
   "P11.54 with `beta_own` moved off pre_lock the limb says it compared ONE — it used to say "
   "'3 declared dependencies checked' having compared one", str(_line54))
ok(_fl is not None and set(_fl) >= {"plan rows compared against a pin", "pre-lock fields "
                                    "checked", "dependency pairs compared"},
   "P11.54 and C13 declares a floor for every limb — it runs OUTSIDE consistency.py, so C0's "
   "vacuity guard never reached it, which is stated in this file's own limb-1 note and was "
   "registered nowhere until now (P9.41's argument for C11, on the same grounds)",
   str(sorted(_fl)) if _fl else "no FLOORS")

print("\n-- v69 / P11.52: C0 must declare the PHRASINGS C1 and C3 examined, not the docs opened")
# P8.60 fixed exactly this for C2 one check over and its own note — "the doc count stays only as
# C1's and C3's, which is whose it always was" — is the sentence showing the neighbours were
# considered and left. Reproduced by emptying both tables in the packaged consistency.py:
# 0 entries either side, GATE fails [], C0 printing PASS C1 docs 12 (floor 5) beside it.
ok("C1 phrasings" in C.FLOORS and "C3 phrasings" in C.FLOORS,
   "P11.52 C0 carries a floor on the quantity each verdict depends on", str(sorted(C.FLOORS)))
_t1152 = tempfile.mkdtemp()
try:
    _docs1152 = {"SKILL.md": "> **Version v80**\n\nrule text\n"}
    for _n in ("scoring", "memo", "research", "valuation", "evidence"):
        _docs1152[f"references/{_n}.md"] = f"# {_n}\n"
    _p1152 = _mkpkg(_t1152, "stock-analysis-v80", _docs1152)
    _saveC, _saveD = list(C.CONTRADICTIONS), list(C.DELETIONS)
    try:
        C.CONTRADICTIONS[:] = []
        C.DELETIONS[:] = []
        _buf1152 = io.StringIO()
        with contextlib.redirect_stdout(_buf1152):
            _f1152 = C.check(package=_p1152, tree=None, verbose=True)
    finally:
        C.CONTRADICTIONS[:] = _saveC
        C.DELETIONS[:] = _saveD
    _c01152 = [str(d) for lab, _t, det in _f1152 if lab == "C0" for d in det]
    ok(any("C1 phrasings" in d for d in _c01152) and any("C3 phrasings" in d for d in _c01152),
       "P11.52 emptying CONTRADICTIONS and DELETIONS now FAILS C0 by name on both — the doc "
       "count was the whole of what these two checks declared, and it is not a quantity either "
       "verdict depends on", str(_c01152))
    ok("C1 docs" in _buf1152.getvalue(),
       "P11.52 and the document count is still declared beside it — a corpus of five documents "
       "is also something C1 examined; what was missing was the other half")
finally:
    shutil.rmtree(_t1152, ignore_errors=True)

# THE SECOND HALF: a dropped C1 entry must become a C11 LOSS. CONTRADICTIONS is a list of
# tuples, so it stood in no PATTERN and in no REGISTRY_DICT, and all 25 entries could leave the
# package with no report from C0, C11 or C14. Twelve register rows stand behind them.
ok("CONTRADICTIONS" in R.REGISTRY_DICTS and "DELETIONS" in R.REGISTRY_DICTS,
   "P11.52 C1's and C3's tables are inside C11's comparison", str(R.REGISTRY_DICTS))
if os.path.exists(_V66):
    _t1152b = tempfile.mkdtemp()
    try:
        _cut1152 = _variant(
            _t1152b, "stock-analysis-v66",
            lambda root: _cut_entry(os.path.join(root, "pipeline", "consistency.py"),
                                    '("R-squared as a beta dropout trigger"'))
        _p1152b, _c1152b = R.compare(_cut1152, _V66, verbose=False)
        ok(any("R-squared as a beta dropout trigger" in x for x in _p1152b),
           "P11.52 a C1 ENTRY DELETED from the shipped package is a C11 loss, named — the only "
           "prose-vs-prose check in the gate could be emptied entry by entry with nothing "
           "reported anywhere", str([x for x in _p1152b if "vanished" in x])[:250])
    finally:
        shutil.rmtree(_t1152b, ignore_errors=True)
else:
    ok(False, "P11.52 no v66 package in this tree to cut a C1 entry out of")

print("\n-- v69 / P11.49 second limb: a FIXED prose row that no C1 entry names is COUNTED")
# SKILL.md:769 mandates the C1 entry in the same pass as the change. Measured on the shipped
# register: 55 FIXED rows sited in SKILL.md or references/*.md, exactly 12 named by an entry —
# so 43 corrected rules can be restated the old way at a second site with the gate clean, which
# is what P6.8 did. Landed as a DECLARED, COUNTED REPORT with a ratcheting floor: failing the
# build on day one for 43 rows of pre-existing debt is a gate people learn to bypass, and a
# check that never counts is P1.8 again.
ok("C14 prose-sited FIXED rows" in C.FLOORS
   and "C14 prose rows named by a C1 entry" in C.FLOORS,
   "P11.49 both halves are declared to C0: how many prose-sited FIXED rows there are, and how "
   "many of them a C1 entry names", str(sorted(C.FLOORS)))
# `_has`, not a bare attribute: a build with no naming test at all must be reported as a
# failed assertion, not as an AttributeError that aborts the file (the P8.57 rule).
_c1n = _has(C, "_c1_names") or (lambda _i: None)
ok(_c1n("P9.52") and not _c1n("P6.8"),
   "P11.49 the naming test is by REGISTER ID against the entries — P9.52 is named by rule 220's "
   "entry, P6.8 is named by none, which is why it could be re-introduced at a second site",
   f"P9.52={_c1n('P9.52')} P6.8={_c1n('P6.8')}")
ok(_c1n("P11.25") and _c1n("P11.17"),
   "P11.49 and the entries written in THIS pass name their rows, which is the discipline being "
   "enforced rather than described")
ok(_has(C, "_c1_names") is not None and not _c1n("P11.2"),
   "P11.49 an id must stand as ITSELF — `P11.2` is not satisfied by the `P11.25` beside it, the "
   "same boundary discipline P9.47 applied to the enumeration stamps")
_t1149b = tempfile.mkdtemp()
try:
    _rows1149 = [_row(f"Z{i}", "FIXED", test="pipeline/test_z.py", probe="z probe")
                 for i in range(45)]
    for _r in _rows1149:
        _r["where"] = "references/scoring.md:1"
    _pk1149 = _mkpkg(_t1149b, "stock-analysis-v81",
                     {"pipeline/defects.py": _register(_rows1149),
                      "pipeline/test_z.py": "# z probe\n",
                      "SKILL.md": "> **Version v81**\n"})
    _f1149b = C.check(package=_pk1149, tree=None, verbose=False)
    _c01149 = [str(d) for lab, _t, det in _f1149b if lab == "C0" for d in det]
    ok(any("C14 prose rows named by a C1 entry" in d for d in _c01149),
       "P11.49 a register of 45 prose-sited FIXED rows that NO C1 entry names FAILS C0 — the "
       "floor ratchets at today's twelve and may only be raised, so a release that deletes an "
       "entry is caught here before C11 sees it", str(_c01149))
finally:
    shutil.rmtree(_t1149b, ignore_errors=True)

print("\n-- v69 / P11.30 + P11.31: C2 gains a second and third entry, and a presence guard")
# C2's table carried EXACTLY ONE entry through this entire audit, and three rows this pass
# (P11.13, P11.31, P11.43) name that emptiness as the reason they survived. P11.31's topology
# block said "four lines" and then named five. P11.30 is a different shape again: nothing was
# struck, the reroutes are RESERVED TO THE OWNER on P10.22, and what is needed is that the
# reservation STAY — which C1 cannot express, because C1 bans text.
ok(len(C.ENUMERATIONS) >= 2 and any("topology" in lab for lab, _m, _p in C.ENUMERATIONS),
   "P11.31 C2 carries the topology block beside the provenance stamps — its table had exactly "
   "ONE entry through this entire audit", str([lab for lab, _m, _p in C.ENUMERATIONS]))
_reqp = _has(C, "REQUIRED_PASSAGES")
ok(_reqp is not None and any("reservation" in lab for lab, _w, _p in _reqp)
   and any("C14 probe" in lab for lab, _w, _p in _reqp),
   "P11.30 and the PRESENCE guard is its own instrument, not C2 bent into a shape it does not "
   "have: C1 and C3 both ban text, and what a reserved decision needs is that its text STAY",
   str([lab for lab, _w, _p in (_reqp or [])]))
_t1131 = tempfile.mkdtemp()
try:
    _docs31 = dict(C._docs(HERE))
    # (a) A MEMBER DROPPED FROM THE TOPOLOGY BLOCK. The Firecrawl line is the one P11.31 found
    # written as a parenthetical afterthought while the count said four.
    def _pkg31(mutate):
        d = tempfile.mkdtemp(dir=_t1131)
        files = {k: (mutate(k, v) if mutate else v) for k, v in _docs31.items()}
        files["pipeline/defects.py"] = _register([])
        return _mkpkg(d, "stock-analysis-v82", files)
    _drop = _pkg31(lambda k, v: v.replace("· **`Firecrawl: n credits this run`**", "·") )
    _f31 = C.check(package=_drop, tree=None, verbose=False)
    _c2 = [str(d) for lab, _t, det in _f31 if lab == "C2" for d in det]
    ok(any("Firecrawl" in d for d in _c2),
       "P11.31 a member deleted from the topology block FAILS C2 by name — the block a run "
       "prints on EVERY execution had nothing mechanically holding its membership",
       str(_c2)[:250])
    # (b) THE PRESENCE GUARD. Delete the reservation and C3b must fail by name.
    _gone = _pkg31(lambda k, v: v.replace("OPEN, REGISTERED, AND NOT DECIDED HERE",
                                          "resolved in passing"))
    _f30 = C.check(package=_gone, tree=None, verbose=False)
    _c3b = [t for lab, t, _d in _f30 if lab == "C3b"]
    ok(any("reservation" in str(t) for t in _c3b),
       "P11.30 deleting the reserved-decision marker FAILS C3b by name — C11 watches tokens, "
       "C14 watches the register, C1 watches for text that should be GONE, and nothing watched "
       "for text that must STAY. A run may not quietly inherit a decision the owner has not "
       "taken", str(_c3b)[:250])
    # AND THE ANCHORS OTHER CHECKS STAND ON. P6.13's C14 probe is the case that would have gone
    # wrong this very pass: P11.39 completed the enumeration clause beside it and left the
    # general half verbatim ON PURPOSE, and nothing but a commit message said so.
    _probe = _pkg31(lambda k, v: v.replace(
        "BAND CONVENTION, STATED ONCE AND GOVERNING EVERY DISCRETE TIER", "band convention"))
    _f613 = C.check(package=_probe, tree=None, verbose=False)
    ok(any("C14 probe" in str(t) for lab, t, _d in _f613 if lab == "C3b"),
       "P11.30/P6.13 and rewording the sentence C14 GREPS to attest P6.13 fails C3b — an "
       "attestation anchor is load-bearing text and had no guard of its own",
       str([t for lab, t, _d in _f613 if lab == "C3b"])[:200])
    _fok = C.check(package=_pkg31(None), tree=None, verbose=False)
    ok(not [d for lab, _t, det in _fok if lab in ("C2", "C3b") for d in det],
       "P11.30/P11.31 and the UNTOUCHED corpus passes both C2 entries and all three required "
       "passages, so neither addition blocks the build it was written for",
       str([d for lab, _t, det in _fok if lab in ("C2", "C3b") for d in det])[:200])
finally:
    shutil.rmtree(_t1131, ignore_errors=True)

print("\n-- v69 / P11.47: the resolver's ten concepts are not the rulebook's nine primitives")
sys.path.insert(0, os.path.join(HERE, "scripts"))
import xbrl as _XB
ok(_XB.coverage.__doc__.splitlines()[0].strip().startswith("Resolution table for the TEN"),
   "P11.47 coverage()'s first line no longer calls its table 'all primitives' — SKILL.md:956 "
   "makes the primitives NINE with a hard 7-of-9 scoring gate, and this table is TEN concepts "
   "sharing seven names with it. On a filer resolving 7 of the ten with capex, sbc and shares "
   "absent the receipt reads 7/10 while the rulebook's count is 6/9: one leg publishes a score "
   "and the other refuses", _XB.coverage.__doc__.splitlines()[0])
_pm = _has(_XB, "PRIMITIVE_OF")
ok(_pm is not None and set(_pm) == set(_XB.CONCEPTS)
   and sum(1 for v in _pm.values() if v) == 7,
   "P11.47 and the site RECORDS which of the ten map onto which of the nine — seven do; ebit, "
   "equity and leases are modelling inputs and are not primitives",
   str(sorted(k for k, v in (_pm or {}).items() if v)))
ok(tuple(_has(_XB, "PRIMITIVES_NOT_IN_THIS_TABLE") or ()) == ("latest guidance", "share price"),
   "P11.47 and the two primitives that CANNOT come out of an XBRL table are named, because a "
   "map that records only what it has is how a list silently goes short (P9.47)")
_dsm = open(os.path.join(HERE, "references", "data-sources.md"), encoding="utf-8").read()
ok("resolved n/10" in _dsm,
   "P11.47 the PRINTED RECEIPT LABEL is untouched: references/data-sources.md:510 mandates "
   "'resolved n/10' and changing one side of that pair alone would break it. The code half of "
   "this row is the docstring and the map; the prose half is reported, not edited here")
_savec = dict(_XB.CONCEPTS)
_pmerr = None
try:
    _XB.CONCEPTS["fixture_concept"] = ["FixtureTag"]
    try:
        _XB.primitive_map()
    except Exception as e:
        _pmerr = e
finally:
    _XB.CONCEPTS.clear()
    _XB.CONCEPTS.update(_savec)
ok(getattr(_pmerr, "code", None) == "xbrl.primitive_map_stale",
   "P11.47 a concept added with no primitive row RAISES, CODED — interventions.Handler routes "
   "on .code, and a resolver that cannot say whether a concept is a primitive must not be "
   "quoted at a primitive count at all", f"{type(_pmerr).__name__}: {_pmerr}")

print("\n-- v69 / P11.74: THE COMMITTED PACKAGE MUST RE-DERIVE FROM THE TREE AT HEAD")
# C8 proves the package under test is byte-identical to the tree it was built from, and it
# proves that for WHATEVER package it is handed — so a package built from an older tree passes
# C8 against that older tree, a rebuild of today's tree passes C8 against today's tree, and the
# two are different packages. Nothing compared the artifact COMMITTED TO THE REPO against a
# rebuild from HEAD. Measured on main at 8dfcc06: committed stock-analysis-v68.skill
# 02421c03d7f7db05e against a rebuild of a1c7ae06bfa917af, 27 of 90 entries differing in
# CONTENT with an IDENTICAL ENTRY SET — nothing in the package named the drift. The register is
# the measurable half: 299 rows and ZERO P11 rows shipped against 373 on the tree, so the whole
# of pass 8 plus P11.73 lived on the tree and in no artifact anyone could install.
# scripts/shipcheck.sh closes it, and this executes shipcheck END TO END in BOTH directions —
# a check that only ever passes is the empty denominator C0 exists to refuse.
_SHIP = os.path.join(HERE, "scripts", "shipcheck.sh")
ok(os.path.exists(_SHIP),
   "P11.74  the committed .skill must re-derive from the tree at HEAD — scripts/shipcheck.sh "
   "ships inside the package that has to be checkable")

if os.path.exists(_SHIP):
    _ss = open(_SHIP).read()
    # P7.8, one script over: release.sh's zip step runs inside `cd "$STAGE"`, so a relative
    # outdir wrote the package somewhere the EXIT trap then deleted while `zip` returned 0.
    ok("mktemp -d" in _ss and 'REBUILT="$WORK/' in _ss,
       "P11.74 and it rebuilds into an ABSOLUTE mktemp -d, never a relative outdir (P7.8)")
    ok("[ -s \"$REBUILT\" ]" in _ss and "[ -f \"$REBUILT\" ]" in _ss,
       "P11.74 and a missing or EMPTY rebuild is a loud failure — zip can return 0 on a package "
       "with nothing in it, and an empty artifact must never read as a match")
    # Re-typing the build is the drift that produced P8.6, P8.55 and P9.13. shipcheck lifts
    # release.sh's own marked function; if the markers move it REFUSES rather than falling back
    # to a local copy, because a copy answers a question about itself, not about rule 219's
    # sanctioned build path.
    ok("BEGIN build_package" in _ss and "zip -q" not in _ss,
       "P11.74 and it EXTRACTS release.sh's build_package rather than re-typing the zip step")
    ok("fail \"could not extract build_package" in _ss or "could not extract build_package" in _ss,
       "P11.74 and a build path it cannot extract is REFUSED, not silently replaced")

    # ---- END TO END, BOTH DIRECTIONS, on a throwaway copy of this very tree ----
    _t74 = tempfile.mkdtemp()
    try:
        _tree74 = os.path.join(_t74, "tree")
        shutil.copytree(HERE, _tree74, symlinks=False,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.skill"))
        _ship74 = os.path.join(_tree74, "scripts", "shipcheck.sh")

        def _shipcheck():
            r = _sp.run(["bash", _ship74], capture_output=True, text=True, timeout=900)
            return r.returncode, r.stdout + r.stderr

        # (a) NO PACKAGE AT ALL is a refusal, not a pass. A tree that has never shipped is a
        # real state; reporting it as "matches" is the silent-nothing-examined failure C14 and
        # C0 both exist to stop.
        _rc_none, _out_none = _shipcheck()
        ok(_rc_none != 0 and "no stock-analysis-v" in _out_none,
           "P11.74 and with NO committed package it REFUSES — nothing examined is never a pass",
           f"rc={_rc_none} {_out_none.strip()[-160:]}")

        # (b) a package built FROM THIS TREE must pass.
        _h74 = tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False)
        _h74.write(_build_harness()); _h74.close()
        _stage74 = os.path.join(_t74, "stage"); os.makedirs(_stage74)
        _pkg74 = os.path.join(_tree74, "releases", "stock-analysis-v69.skill"); os.makedirs(os.path.dirname(_pkg74), exist_ok=True)
        _b74 = _sp.run(["bash", _h74.name, _tree74, "v69", _stage74, _pkg74],
                       capture_output=True, text=True, timeout=900)
        os.unlink(_h74.name)
        ok(_b74.returncode == 0 and os.path.exists(_pkg74),
           "P11.74 and the fixture package built from the fixture tree",
           f"rc={_b74.returncode} {_b74.stderr.strip()[-160:]}")

        _rc_ok, _out_ok = _shipcheck()
        ok(_rc_ok == 0 and "re-derives from the tree at HEAD" in _out_ok,
           "P11.74 PASSES when the committed package IS what the tree builds",
           f"rc={_rc_ok} {_out_ok.strip()[-300:]}")

        # (c) MOVE THE TREE ONE FILE and it must fail, naming the file. This is the direction
        # that matters: the defect was a check that did not exist, so a shipcheck that could
        # only ever agree would reproduce it exactly.
        with open(os.path.join(_tree74, "SKILL.md"), "a") as _f74:
            _f74.write("\n<!-- P11.74 fixture: the tree moved after the package was built -->\n")
        _rc_bad, _out_bad = _shipcheck()
        ok(_rc_bad != 0,
           "P11.74 and it FAILS the moment the tree moves past the shipped package — this is "
           "the whole defect: a pass could land rows on the tree that never reached the artifact",
           f"rc={_rc_bad}")
        ok("CONTENT DIFFERS" in _out_bad and "stock-analysis/SKILL.md" in _out_bad,
           "P11.74 and it NAMES the differing file rather than reporting a bare hash mismatch — "
           "the pass that has to fix it needs to know which files, which is why C8 compares "
           "extracted per-file contents too",
           _out_bad.strip()[-300:])
    finally:
        shutil.rmtree(_t74, ignore_errors=True)
else:
    for _m74 in ("absolute outdir", "empty rebuild", "extracted build", "refusal",
                 "no package", "fixture build", "passes when identical",
                 "fails when moved", "names the file"):
        ok(False, f"P11.74 scripts/shipcheck.sh is absent — {_m74} unverifiable")

print("\n-- v70 / P11.74 residue: a count shipcheck PRINTS is a count it PROVES")
# The v69 report printed "91 entries" from the rebuild and "82 entries" in the comparison and
# nothing reconciled them. Benign as it stood — 82 regular files plus 9 directory entries is
# exactly 91 — but the dangerous reading has the identical shape: nine regular files dropped by
# the filter would print the same two numbers and would mean P11.74 was closed over a partial
# comparison. Asserted now, in the check itself, on both packages it opens.
if os.path.exists(_SHIP):
    _s70 = open(_SHIP).read()
    ok("len(files) + len(dirs) != len(entries)" in _s70,
       "P11.74r shipcheck ASSERTS files + dirs == entries rather than filtering silently — the "
       "two counts it prints are now reconciled by arithmetic, not by the reader")
    ok("i.is_dir()" in _s70 and "by_flag != set(dirs)" in _s70,
       "P11.74r and it cross-checks the archive's own is_dir() against the trailing-slash test, "
       "so an entry whose KIND is ambiguous aborts rather than being quietly excluded")
    ok('print(f"   committed: {len(committed)} files + {n_dir_c} dirs = {n_ent_c} entries")' in _s70,
       "P11.74r and both counts are printed with the arithmetic shown, on every run")

print("\n-- v70 / P11.75: THE SHIPCHECK IS GATED, NOT REMEMBERED")
# v69 closed P11.74 with a script and then named it a fourth CLEAN condition in two PROSE files
# that nothing executes. That is P8.6's class — a guard fitted to some of the entry points — and
# release.sh's own header states the principle it missed: "the discipline is structural rather
# than remembered". Two limbs land here. The WEAK one is in release.sh and only catches this
# script writing its output somewhere other than where it says (the P7.8 family). The REAL one
# is the merge, and it is asserted below when the workflow is readable — it is not packaged, so
# a suite run from an extracted package cannot see it and says so instead of passing vacuously.
_rel70 = _rs  # release.sh, already read at the top of this file
ok(_before('mv -f "$STAGED" "$PKG"', 'shipcheck.sh" "$PKG"'),
   "P11.75 release.sh runs shipcheck AFTER the package reaches its final location — before the "
   "move there is nothing at $PKG to check")
ok('shipcheck.sh" "$PKG"' in _rel70,
   "P11.75 and it passes $PKG EXPLICITLY — with a non-repo outdir the newest .skill beside the "
   "tree is a DIFFERENT file, and silently judging the wrong artifact is worse than no check")
ok('fail "scripts/shipcheck.sh is missing' in _rel70,
   "P11.75 and a release that cannot make the assertion REFUSES rather than skipping it (220)")

_WF = os.path.join(HERE, ".github", "workflows", "automerge.yml")
if os.path.exists(_WF):
    _wf = open(_WF).read()
    # THE TRIGGER IS UNCHANGED. This pass was scoped to what the workflow VERIFIES, never to
    # what fires it; the trailer match is whole-line, fixed-string and case-sensitive, and a
    # regression here would arm the gate on mid-pass checkpoints again.
    ok("grep -qxF 'Automerge: pass-closed'" in _wf,
       "P11.75 the pass-closed trailer logic is untouched — whole-line, fixed-string, exact")
    # v72 / P11.80 moved the `branches:` filter into .github/workflows/automerge-trigger.yml,
    # where it belongs once the handler is `on: workflow_run`. THE FILTER IS ASSERTED ON THE
    # FILE THAT NOW CARRIES IT, not deleted: this line used to read `_wf.count("branches:") == 1`
    # against the handler, and an assertion whose subject moves is an assertion that quietly
    # stops binding — which is the whole reason C11 exists.
    ok("branches:" not in _wf,
       "P11.75/P11.80 and the handler no longer carries a branch filter at all: it is woken by "
       "a workflow_run of the trigger, so `branches:` here would be a second answer to a "
       "question the trigger already owns", _wf[:0])
    # PRE-MERGE, BLOCKING, AGAINST THE BRANCH'S OWN TREE.
    _i_ship = _wf.find("bash scripts/shipcheck.sh )")
    _i_merge = _wf.find('git merge --ff-only "$SRC_SHA"')
    ok(_i_ship != -1 and _i_merge != -1 and _i_ship < _i_merge,
       "P11.75 shipcheck runs BEFORE the merge decision — the merge is the enforcement point, "
       "and a branch whose committed .skill is not what its tree builds must not reach main",
       f"ship@{_i_ship} merge@{_i_merge}")
    ok("git worktree add --detach /tmp/branch-tree refs/automerge/source" in _wf,
       "P11.75 and it judges the BRANCH'S OWN tree, not the merged one — a --no-ff merge of two "
       "legs yields a tree neither leg's package re-derives from, which is true and is not the "
       "branch's fault, so blocking on it would wedge every concurrent merge")
    ok("carries no scripts/shipcheck.sh" in _wf and "exit 1" in _wf,
       "P11.75 and a branch without the script is REFUSED, never checked with main's copy — "
       "running a different tree's checker answers a question about that checker (219)")
    # POST-MERGE, LOUD.
    _i_push = _wf.find("if git push origin main; then")
    _i_post = _wf.find("post-merge shipcheck")
    ok(_i_push != -1 and _i_post != -1 and _i_push < _i_post,
       "P11.75 and a SECOND limb re-runs it on what actually landed, after the push — the merged "
       "tree is checked where it is loud rather than obstructive",
       f"push@{_i_push} post@{_i_post}")
    ok("main landed on a STALE package" in _wf,
       "P11.75 and a stale landing turns the run RED by name — silence is how main carried a "
       "package 27 files behind its tree for a whole release")

    # ------------------------------------------------ v72 / P11.80 · THE GUARD RAN FROM THE
    # BRANCH IT WAS GUARDING. For a `push` event GitHub runs the workflow file FROM THE PUSHED
    # REF, so every limb P11.75 added above was the BRANCH'S copy: delete the shipcheck step in
    # your own automerge.yml and you merged without shipcheck. Nothing else watched the file —
    # it is not packaged, so C8, C11 and C14 never see it, and the assertions in this very block
    # are inside `if os.path.exists(_WF)` and stand down when the suite runs from an extracted
    # package. P11.75's class, one level up. The handler is now `on: workflow_run`, which GitHub
    # always runs from the DEFAULT BRANCH.
    print("\n-- v72 / P11.80: THE MERGE GATE MAY NOT BE EDITED BY THE BRANCH IT IS GATING")
    _on = _wf.split("\njobs:")[0]
    ok("workflow_run:" in _on and "on:\n  push:" not in _wf,
       "P11.80 the handler is triggered by workflow_run and NOT by push — a push-triggered "
       "workflow is read from the pushed ref, which is what let a branch delete its own guard",
       _on[_on.find("\non:"):][:120])
    ok('workflows: ["automerge trigger"]' in _wf and "types: [completed]" in _wf,
       "P11.80 and it names the trigger workflow, matched on that workflow's `name:` and "
       "resolved on the DEFAULT BRANCH")
    # CODE, NOT COMMENTS. Both files EXPLAIN what they refuse to do, and a substring test over
    # the raw text reads the explanation as the deed — the same defect as matching the automerge
    # trailer anywhere in a message instead of as a whole line, and the same fix P11.78's own
    # test used one file over. `#` at the first non-space column covers YAML comments and the
    # shell comments inside `run:` blocks alike.
    def _code(t):
        return "\n".join(l for l in t.split("\n")
                          if l.strip() and not l.lstrip().startswith("#"))
    _wfc = _code(_wf)
    ok("conclusion" not in _wfc,
       "P11.80 and it does NOT trust the triggering run's conclusion anywhere — a branch "
       "controls whether its own trigger succeeds, so reading that verdict would hand the "
       "decision back to the thing being judged",
       "\n".join(l for l in _wfc.split("\n") if "conclusion" in l)[:200])
    ok("github.event.workflow_run.head_sha" in _wf,
       "P11.80 and the ONE fact it takes from the triggering run is WHICH COMMIT")
    ok("github.event.head_commit.message" not in _wf
       and "git log -1 --format=%B refs/automerge/source" in _wf,
       "P11.80 and the trailer is read off that commit with git, not out of the event payload "
       "— the message never enters an environment variable or a shell")
    _i_ck = _wf.find("ref: main")
    ok(_i_ck != -1 and _i_ck < _i_ship,
       "P11.80 and the handler checks out main before it verifies anything",
       f"checkout@{_i_ck} ship@{_i_ship}")
    ok("- name: shipcheck — does the branch's committed .skill re-derive from its own tree?" in _wf,
       "P11.80 and shipcheck is its own NAMED STEP, so a refusal is attributable by step name "
       "in the Actions UI rather than buried in a log group")
    # v73. THE FIX IS NOT IN UNTIL THE OLD PATH IS OUT. v72 had to carry
    # .github/workflows/automerge-bootstrap.yml -- v71's push-triggered gate under a new name --
    # because workflow_run fires only for handlers ALREADY on the default branch, so the release
    # installing the handler could not be merged by it (measured: run 33481317415, the trigger
    # firing alone, main unmoved). While that file was on main a claude/** branch still carried
    # its own copy of a merge gate and could still edit it, so P11.80 stayed OPEN through v72.
    # v73 deletes it, and this check is what stops it coming back.
    ok(not os.path.exists(os.path.join(HERE, ".github", "workflows", "automerge-bootstrap.yml")),
       "P11.80 and the v72 bootstrap gate is GONE — a second, push-triggered merge path on main "
       "is the hole itself, whatever it is called, and the row could not close while one existed")

    # v74 · THE HANDLER DELETES THE BRANCH IT MERGED, because the session that opened it cannot:
    # its `git push origin --delete` goes through a sandbox proxy that answers "Everything
    # up-to-date" and leaves the ref standing. Twenty-one dead branches by v73. These checks are
    # about WHERE the delete sits and what guards it, not that it exists — a delete on an error
    # path would destroy the only copy of work that did not land.
    _i_push74 = _wf.find("if git push origin main; then")
    _i_del74 = _wf.find('git push origin --delete "${SRC_REF}"')
    ok(_i_del74 != -1 and _i_push74 != -1 and _i_push74 < _i_del74,
       "P11.79/v74 the branch delete is INSIDE the successful-push arm — a branch that was "
       "refused is the only copy of work that has not landed, so the delete must be unreachable "
       "from every error path", f"push@{_i_push74} delete@{_i_del74}")
    ok('[ "$REMOTE_NOW" != "$SRC_SHA" ]' in _wf and "moved during the gate" in _wf,
       "v74 and it refuses to delete a ref that MOVED during the gate — another push may have "
       "landed on that branch while the job ran, and that work is not merged")
    ok("claude/*|proof/*) DELETABLE=yes" in _wf,
       "v74 and only claude/** and proof/** are deletable — the same names the trigger accepts, "
       "so `main` cannot match")
    ok(_wf.find('git ls-remote origin "refs/heads/${SRC_REF}"', _i_del74) > _i_del74,
       "v74 and the deletion is VERIFIED by re-reading the ref, never assumed from the exit code "
       "— `git push --delete` reporting success and leaving the ref standing is exactly how pass "
       "12's cleanup silently did nothing (P11.81's lesson, one layer over)")

    _TRG = os.path.join(HERE, ".github", "workflows", "automerge-trigger.yml")
    if os.path.exists(_TRG):
        _trg = open(_TRG).read()
        ok("name: automerge trigger" in _trg,
           "P11.80 the trigger's name is the string the handler matches on — rename it on a "
           "branch and that branch fires nothing, which is fail-closed")
        ok(_trg.count("branches:") == 1 and "'claude/**'" in _trg and "'proof/**'" in _trg,
           "P11.80 and the branch filter lives here now: claude/** for passes, proof/** so a "
           "claim about the gate can be PROVEN by pushing a tampered branch at it")
        ok("permissions: {}" in _trg,
           "P11.80 and the trigger — the half a branch CAN rewrite — is granted nothing")
        _trgc = _code(_trg)
        # The INVOCATION, not the word: the trigger's step summary NAMES `shipcheck.sh` when it
        # tells the reader what the handler will do to this push, and banning the word would
        # make the file unable to describe itself — P11.60's hazard, and the reason the checks
        # above match forms rather than mentions. `scripts/` is the invocation form and appears
        # nowhere in it; nor does any git command, nor a checkout.
        ok("scripts/" not in _trgc and "git " not in _trgc
           and "actions/checkout" not in _trgc,
           "P11.80 and the trigger runs NOTHING from the repository — no script, no git command, "
           "not even a checkout: everything a branch can edit is everything the handler refuses "
           "to trust",
           "\n".join(l for l in _trgc.split("\n")
                     if any(k in l for k in ("scripts/", "git ", "actions/checkout")))[:200])
    else:
        ok(False, "P11.80 .github/workflows/automerge-trigger.yml is MISSING — the handler is "
                  "on: workflow_run of a trigger that does not exist, so nothing merges at all")
else:
    ok(True, "P11.75 .github/workflows/automerge.yml is not packaged — not readable from an "
             "extracted package, and asserting nothing beats asserting vacuously")

print("\n-- v71 / P11.77: TWO LEGS MAY NOT CLAIM THE SAME VERSION NUMBER")
# Every pass derived its version from origin/main AT PASS START and nothing re-checked it, so two
# legs starting before either merged both built the same vNN from different trees. Nothing in the
# gate could see it: C7 checks the package NAME against the header, so both legs pass — each is
# internally consistent; C8 proves package<->tree identity for whatever package it is handed, so
# both pass; C11 diffs against the highest-versioned predecessor BESIDE the package, which for
# each leg is its own tree's vNN-1, never the other leg's vNN; and shipcheck compares the
# committed package to a rebuild from HEAD, which AGREE after a bad fast-forward, because the
# pair that survives is consistent and the loser's rows are simply gone with nothing on the tree
# to name the loss. Measured: claude/stoic-sagan-cwfaen at 8a676f8f committed
# stock-analysis-v69.skill hashing 966e3d3b465634f0 with 291 register rows while main's v69
# hashed 8fa3a010146b4377 with 294. Two packages, one version number.
#
# The lock is three limbs and all three are asserted here. The DECISION limb is exercised BY
# EXECUTION, not by reading the script: a stop rule that has never been run is a stop rule
# nobody has seen stop.
import subprocess as _sp77, datetime as _dt77
_PL = os.path.join(HERE, "scripts", "passlock.sh")

def _decide(line, self_branch="claude/this-leg", extra=None):
    """Run passlock.sh's decision over one IN FLIGHT line. Returns (rc, stdout)."""
    cmd = ["bash", _PL, "decide", self_branch] + (extra or [])
    r = _sp77.run(cmd, input=line, capture_output=True, text=True, timeout=60)
    return r.returncode, (r.stdout + r.stderr)

def _stamp(hours_ago):
    t = _dt77.datetime.now(_dt77.timezone.utc) - _dt77.timedelta(hours=hours_ago)
    return t.replace(microsecond=0).isoformat().replace("+00:00", "Z")

if os.path.exists(_PL):
    _pl = open(_PL, encoding="utf-8").read()

    # ---- limb (b), the stop rule, BY EXECUTION -------------------------------------------
    _rc, _out = _decide("IN FLIGHT: none\n")
    ok(_rc == 0 and "PASSLOCK: PROCEED" in _out,
       "P11.77 the pass reads the lock off origin/main before anything else — an unheld lock "
       "(exactly 'IN FLIGHT: none') PROCEEDS", _out.strip()[:160])

    _fresh = "IN FLIGHT: claude/other-leg | version v71 | claimed %s | lens L5\n" % _stamp(0)
    _rc, _out = _decide(_fresh)
    ok(_rc == 0 and "PASSLOCK: STOP" in _out and "pass not run — lock held by claude/other-leg" in _out,
       "P11.77 and ANOTHER leg's claim under 6 hours old STOPS the pass, reporting 'pass not run "
       "— lock held by <branch> since <T>' and exiting ZERO: a held lock is not a failure of "
       "anything, and a non-zero exit here would read as a broken build", _out.strip()[:160])
    _rc, _out = _decide(_fresh, extra=["--require-free"])
    ok(_rc == 3 and "PASSLOCK: STOP" in _out,
       "P11.77 and the same verdict is available as a non-zero exit (--require-free), so a "
       "caller that can only test $? is not forced to parse prose — P11.75's class, answered "
       "in the same release rather than left for the next pass", _out.strip()[:160])

    _rc, _out = _decide("IN FLIGHT: claude/other-leg | version v71 | claimed %s | lens L5\n" % _stamp(7))
    ok(_rc == 0 and "PASSLOCK: PROCEED" in _out and "stale lock broken" in _out,
       "P11.77 and a claim OLDER than 6 hours is BROKEN and the break is named — a leg that dies "
       "mid-pass must not wedge the loop forever", _out.strip()[:160])
    _rc, _out = _decide("IN FLIGHT: claude/other-leg | version v71 | claimed %s | lens L5\n" % _stamp(5.9))
    ok(_rc == 0 and "PASSLOCK: STOP" in _out,
       "P11.77 and the threshold binds at 6 hours, not near it: 5.9h still STOPS",
       _out.strip()[:160])

    _rc, _out = _decide("IN FLIGHT: claude/this-leg | version v71 | claimed %s | lens L5\n" % _stamp(0),
                        self_branch="origin/claude/this-leg")
    ok(_rc == 0 and "already held by this branch" in _out,
       "P11.77 and a leg re-reading its OWN claim is not blocked by it — section 0 runs again on "
       "a resumed pass, and a lock that stops its own holder cannot be released. The comparison "
       "normalises refs/heads/, refs/remotes/<x>/ and origin/ off both sides",
       _out.strip()[:160])

    # ---- THE FAILURE DIRECTION. Doctrine 220: a lock that cannot be READ is not a lock that
    # is free. This is the whole reason the block is machine-readable rather than prose.
    for _bad, _why in (
        ("", "no LOOP-STATE.md at the ref at all"),
        ("# LOOP STATE\n    STATUS: RUNNING\n", "a LOOP-STATE.md with no IN FLIGHT line"),
        ("IN FLIGHT: something-odd\n", "an IN FLIGHT line that does not parse"),
        ("IN FLIGHT: claude/o | version v71 | claimed 2026-09-01T05:00:00 | lens L5\n",
         "a timestamp with no timezone, which would be read in the box's own zone"),
        ("IN FLIGHT: claude/o | version v71 | claimed yesterday | lens L5\n",
         "a claim whose age cannot be computed"),
    ):
        _rc, _out = _decide(_bad)
        ok(_rc == 2 and "PASSLOCK: REFUSED" in _out,
           f"P11.77 and {_why} REFUSES with exit 2 rather than reading as an unheld lock (220)",
           _out.strip()[:160])

    # A line that is INDENTED is documentation, not a claim. LOOP-STATE.md states the grammar in
    # its own header, and a substring match would read that statement as a live claim — the same
    # defect as matching the automerge trailer as a substring instead of a whole line.
    _rc, _out = _decide("    IN FLIGHT: claude/other | version v71 | claimed %s | lens L5\n"
                        "IN FLIGHT: none\n" % _stamp(0))
    ok(_rc == 0 and "PROCEED" in _out,
       "P11.77 and the block is anchored at COLUMN 0 — an indented statement of the grammar is "
       "documentation and can never be read as a claim", _out.strip()[:160])

    # ---- limb (c), the version re-check ---------------------------------------------------
    ok('git -C "$TREE" ls-tree --name-only "$REF"' in _pl and "REF=\"${1:-origin/main}\"" in _pl,
       "P11.77 the next version is derived from what is SHIPPED AT THE REF, never from this "
       "tree — a local tree carrying vNN says nothing about whether another leg has taken vNN")
    ok(_pl.count('fetch --no-tags origin') >= 3,
       "P11.77 and claim, version and verify each RE-FETCH before answering: judging the lock "
       "or the version from a stale local ref is the exact state the collision is made in")
    ok("LC_ALL=C sort -g" in _pl,
       "P11.77 and the version sort is pinned to byte order — `sort -g` reads the locale's "
       "decimal separator, which is P10.19, measured reporting 14 changed lines on an UNCHANGED "
       "package")
    ok("PASSLOCK: TAKEN" in _pl and "Do NOT force and" in _pl,
       "P11.77 and `verify vNN` REFUSES the overwrite by name: overwriting is the half of this "
       "defect that leaves no trace, because the surviving package and tree stay consistent and "
       "shipcheck passes over the loss")
    for _sub in ("claim", "decide", "version", "verify"):
        ok(f"  {_sub})" in _pl, f"P11.77 and `passlock.sh {_sub}` exists")
else:
    ok(False, "P11.77 scripts/passlock.sh is absent — the pass lock is unverifiable, and this "
              "file is PACKAGED, so absence here is a real loss and not an unreadable surface")

# ---- limb (b) in the skill, and limb (a) in LOOP-STATE.md. NEITHER IS PACKAGED, so a suite run
# from an extracted package cannot see them and says so instead of asserting vacuously — the same
# construction P11.75 uses for .github/workflows/automerge.yml.
_AL = os.path.join(HERE, ".claude", "skills", "audit-loop", "SKILL.md")
if os.path.exists(_AL):
    _al = open(_AL, encoding="utf-8").read()
    _i0 = _al.find("## 0 · THE PASS LOCK")
    _i1 = _al.find("## 1 · THE NEGATIVE CONTROL")
    _i6 = _al.find("## 6 · BUILD")
    _i7 = _al.find("## 7 · CLOSE THE PASS")
    ok(_i0 != -1 and _i1 != -1 and _i0 < _i1,
       "P11.77 section 0's stop rule is the FIRST action of a pass, ahead of the negative "
       "control — a pass that audits, fixes and builds before discovering another leg holds the "
       "lock has already done the work twice", f"lock@{_i0} negctl@{_i1}")
    ok("passlock.sh claim" in _al[_i0:_i1],
       "P11.77 and section 0 names the check that makes the decision, rather than describing it "
       "for a reader to perform — P11.75's finding, applied to the rule written to answer it")
    ok("pass not run — lock held by" in _al[_i0:_i1] and "exit zero" in _al[_i0:_i1],
       "P11.77 and it states the STOP verdict and that the pass exits zero on it")
    ok(_i6 != -1 and "passlock.sh version" in _al[_i6:_i7],
       "P11.77 and section 6 RE-DERIVES the version immediately before release.sh — the lock "
       "alone cannot prevent the collision, because a leg cannot write IN FLIGHT to main until "
       "it merges, so between two pass starts the block on main reads none for both")
    ok(_i7 != -1 and "passlock.sh verify" in _al[_i7:],
       "P11.77 and section 7 re-checks it once more immediately before the final commit — the "
       "build takes minutes and another leg can land inside them")
    # v75 / P11.82, the owner's decision. This asserted the OLD rule — released in the same
    # commit as the trailer — which is sound only while a pass closes once. Pass 12 landed twice
    # (P11.80's workflow_run handler cannot be merged by itself, so its proof runs could not
    # exist until it had landed), and obeying the old rule would have put `IN FLIGHT: none` on
    # main while the pass still held v73, with §6 deriving the next number from main: P11.77,
    # re-opened by the rule written to close it. The release is now an explicit step.
    # THE OLD RULE'S ABSENCE, not a word's presence. The first cut of this asked whether
    # "explicit" appeared anywhere in section 7 — and it did, in P11.81's unrelated "`bash`
    # EXPLICITLY", so the check passed against the very text it was written to reject. That is
    # this file's own recurring defect (match the FORM, never a mention) caught in the check
    # written to close P11.82. The coupling is named exactly and must be GONE.
    _OLD82 = "in the same commit that carries the `Automerge: pass-closed` trailer"
    ok(_OLD82 not in _al,
       "P11.82 the lock is released by an EXPLICIT STEP at the close of the pass — the old "
       "coupling, releasing it in the commit that carries the trailer, appears nowhere in the "
       "procedure any more", _al[_al.find(_OLD82) - 80:_al.find(_OLD82) + 80] if _OLD82 in _al else "")
    ok("IN FLIGHT: none" in _al[_i7:],
       "P11.82 and section 7 still names the value the release writes — an explicit step with no "
       "stated target is a step a reader cannot perform")
    ok("keeps `IN FLIGHT` SET ACROSS EVERY LANDING" in _al[_i7:],
       "P11.82 and a pass that lands more than once KEEPS the claim across every landing — "
       "releasing at the first one writes `none` to main while the pass still holds the next "
       "version number, which is P11.77 exactly")
else:
    ok(True, "P11.77 .claude/skills/audit-loop/SKILL.md is not packaged — not readable from an "
             "extracted package, and asserting nothing beats asserting vacuously")

_LS = os.path.join(HERE, "LOOP-STATE.md")
if os.path.exists(_LS):
    _ls = open(_LS, encoding="utf-8").read()
    _claims = [l for l in _ls.split("\n") if l.startswith("IN FLIGHT:")]
    ok(len(_claims) == 1,
       "P11.77 LOOP-STATE.md carries EXACTLY ONE column-0 IN FLIGHT line — two would be two "
       "answers to the question the lock exists to answer", str(_claims))
    if _claims:
        _rc, _out = _decide(_claims[0] + "\n", self_branch="claude/some-other-leg")
        ok(_rc != 2,
           "P11.77 and the line this repository actually carries PARSES under the same decision "
           "the stop rule makes — a lock file that only its author can read is not a lock",
           _out.strip()[:160])
    # v71 / P11.76, the values half: the counter and the table may not disagree again.
    _rows = [l for l in _ls.split("\n")
             if l.startswith("| ") and l.split("|")[1].strip().isdigit()]
    _pc = [l for l in _ls.split("\n") if l.strip().startswith("PASSES COMPLETED:")]
    ok(len(_pc) == 1 and len(_rows) > 0 and f"PASSES COMPLETED: {len(_rows)}" in _ls,
       "P11.76 PASSES COMPLETED equals the pass table's row count — three bookkeeping surfaces "
       "gave three different answers and both fields are operands of the loop's terminator",
       f"rows={len(_rows)} field={_pc[0].strip()[:60] if _pc else 'absent'}")
    ok("L4 (cross-rule contradiction, pass 8)" in _ls,
       "P11.76 and LENSES USED records L4, which pass 9 had to read off defects.py's PART 11 "
       "header because this line had not recorded it")
    # THE COMMENTS, not the phrase. The first cut of this banned the substring, and the pass 11
    # section that records their removal names them — so the file describing the fix failed the
    # check enforcing it. That is P11.60's hazard (a defect quoted verbatim in the note that
    # closes it is a live statement of the wrong thing) and the answer is the same one the
    # column-0 IN FLIGHT anchor and the whole-line automerge trailer both use: match the FORM,
    # so the corpus stays free to talk about it.
    _stray = [l for l in _ls.split("\n")
              if l.lstrip().startswith("<!--") and "automerge gate verification" in l]
    ok(not _stray,
       "P11.76 and the leftover automerge-verification comments are gone — as COMMENTS; naming "
       "them in prose is how a pass records what it removed", str(_stray)[:160])
    # HEADINGS, counted at column 0 — not mentions. The prose above refers to `## Pass log`
    # by name twice, and a substring count would read those references as second sections,
    # which is the same defect the column-0 anchor on the IN FLIGHT line exists to avoid.
    _heads = [l for l in _ls.split("\n") if l.startswith("## ")]
    _nso = sum(1 for l in _heads if l.startswith("## Still open at"))
    _npl = sum(1 for l in _heads if l.startswith("## Pass log"))
    ok(_nso == 1 and _npl == 1,
       "P11.76 and there is ONE still-open section and ONE pass log — the duplicates were two "
       "stale snapshots of a register that is recomputable, and an empty heading between them",
       f"stillopen={_nso} passlog={_npl}")
else:
    ok(True, "P11.77 LOOP-STATE.md is not packaged — not readable from an extracted package")


print("\n-- v76: the manual branch-cleanup job is MERGED-ONLY, and every limb is a refusal")
# 17 branches pre-date v74's auto-deletion step and the session that made them cannot remove
# them — its `git push origin --delete` goes through a sandbox proxy that answers "Everything
# up-to-date" and leaves the ref standing. This job runs on GitHub's infrastructure, where that
# is not true. It is the most dangerous thing in .github/, so the checks below are about the
# GUARDS, not about whether it exists. Simulated against the real remote at v75: 8 of 16
# candidates merged, 8 carrying unmerged commits — among them claude/stoic-sagan-cwfaen, which
# P11.77's row names as holding pass 8's fixes that never landed. The merged-only guard is not
# theoretical protection here; it is the only thing standing between that branch and deletion.
_BC = os.path.join(HERE, ".github", "workflows", "branch-cleanup.yml")
if os.path.exists(_BC):
    _bc = open(_BC, encoding="utf-8").read()
    _bcc = "\n".join(l for l in _bc.split("\n") if l.strip() and not l.lstrip().startswith("#"))
    ok("workflow_dispatch:" in _bcc and "on:\n  push:" not in _bc and "schedule:" not in _bcc,
       "v76 the cleanup job is MANUAL ONLY — no push trigger and no schedule, so it never runs "
       "because something else happened")
    ok('git merge-base --is-ancestor "$TIP" "$MAIN"' in _bcc,
       "v76 and it deletes only where the tip is ALREADY AN ANCESTOR OF MAIN — a branch that is "
       "not merged is the only copy of work that has not landed, which is why the automerge "
       "handler's own delete sits inside its successful-push arm and nowhere else")
    # v77 / P11.96: the second operand here was `"DEFAULT_BRANCH=main" in _bcc` — the hard-coded
    # literal, in the one place the file's own banner promised the name was READ rather than
    # assumed. P11.96 moved it onto `github.event.repository.default_branch`, and an assertion
    # whose subject moves is an assertion that quietly stops binding (P11.80's note, one file
    # over), so it is asserted on the form that carries it now AND on the literal's absence.
    ok("claude/*|proof/*)" in _bcc
       and "DEFAULT_BRANCH: ${{ github.event.repository.default_branch }}" in _bcc
       and "DEFAULT_BRANCH=main" not in _bcc,
       "v76/P11.96 and it is name-filtered to the two prefixes the automerge trigger accepts, "
       "with the default branch read off the event and refused by name — a job that hard-codes "
       "the name it refuses is refusing a guess",
       f"literal={'DEFAULT_BRANCH=main' in _bcc}")
    ok('[ "${CONFIRM:-}" != "DELETE" ]' in _bcc and 'default: \'dry-run\'' in _bc,
       "v76 and it is a DRY RUN unless `confirm` is typed as the literal word DELETE — a "
       "destructive job whose default is destruction is a trap, not a tool")
    _i_del = _bcc.find('git push origin --delete "$B"')
    ok(_i_del != -1 and _bcc.find('git ls-remote origin "refs/heads/$B"', _i_del) > _i_del,
       "v76 and the deletion is VERIFIED by re-reading the ref, never inferred from an exit code "
       "— a delete that reports success and leaves the ref standing is exactly how pass 12's "
       "cleanup silently did nothing (P11.81, one layer over)")
    ok(_bcc.count("skipped") >= 3 and "GITHUB_STEP_SUMMARY" in _bcc,
       "v76 and it prints every branch it SKIPS with the reason, not only the ones it removes — "
       "a cleanup that reports only its deletions cannot be audited, and the skips are the half "
       "that shows the guard working")

    # ------------------------------------------------------------- v77 · EXECUTED, NOT READ
    print("\n-- v77 / P11.92-P11.96: the cleanup job's refusals, RUN against a real local remote")
    # EVERY DEFECT BELOW PASSED A READING OF THIS FILE AND FAILED THE FIRST EXECUTION OF IT. The
    # six checks above are text matches, and text was enough to see that a merged-only test and a
    # verified delete were PRESENT; it was not enough to see that the test judged a snapshot and
    # the delete named a branch, so the two were about different commits. GitHub Actions cannot
    # be run from this suite. The shell GitHub would run can: each step's `run:` body is lifted
    # out of the YAML and executed against a bare repository built here, with `git` shimmed where
    # the case needs a push that lands mid-job or a remote that cannot be read. That is the only
    # reason every `${{ }}` in this workflow is an `env:` binding — a body with an expansion
    # inlined is a body nothing outside Actions can run, and a guard nothing can run is a guard
    # nobody has seen refuse.
    import subprocess as _sp92
    _GIT92 = shutil.which("git")

    def _env92():
        e = dict(os.environ)
        e.update({"GIT_AUTHOR_NAME": "cleanup-fixture", "GIT_AUTHOR_EMAIL": "fixture@local",
                  "GIT_COMMITTER_NAME": "cleanup-fixture", "GIT_COMMITTER_EMAIL": "fixture@local",
                  "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
                  "GIT_TERMINAL_PROMPT": "0"})
        return e

    def _g92(cwd, *args):
        r = _sp92.run([_GIT92] + list(args), cwd=cwd, env=_env92(),
                      capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise RuntimeError(f"git {' '.join(args)} -> {r.returncode}: {r.stderr.strip()[:200]}")
        return r.stdout.strip()

    def _bcsteps92(text):
        """Every `run:` body in the cleanup job, by step name, lifted by block indentation.

        PyYAML is the reference and the two are compared below. The lift is written out so that
        an optional library cannot become the reason a BLOCKING check silently does not run —
        the failure mode P11.75's `if os.path.exists` arms exist to make explicit."""
        lines, out, name, i = text.split("\n"), {}, None, 0
        while i < len(lines):
            s = lines[i].strip()
            if s.startswith("- name:"):
                name = s[len("- name:"):].strip()
            elif s.startswith("run: |") and name is not None:
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                ind = (len(lines[j]) - len(lines[j].lstrip())) if j < len(lines) else 0
                body = []
                while j < len(lines) and (not lines[j].strip()
                                          or len(lines[j]) - len(lines[j].lstrip()) >= ind):
                    body.append(lines[j][ind:] if lines[j].strip() else "")
                    j += 1
                out[name] = "\n".join(body).rstrip() + "\n"
                i = j - 1
            i += 1
        return out

    _STEPS92 = _bcsteps92(_bc)
    _GUARD92 = "Refuse unless this is the default branch's own copy of the job"
    _MAIN92 = "List every branch, and delete only the merged ones"
    ok(_GUARD92 in _STEPS92 and _MAIN92 in _STEPS92
       and "set -euo pipefail" in _STEPS92.get(_MAIN92, ""),
       "v77 both steps this block executes are LIFTED FROM THE FILE by name — a fixture that "
       "silently lifted nothing would run an empty script and report every guard working",
       f"steps={sorted(_STEPS92)}")
    try:
        import yaml as _yaml92
    except ImportError:
        _yaml92 = None
    if _yaml92 is not None:
        _Y92 = {s["name"]: s["run"]
                for s in _yaml92.safe_load(_bc)["jobs"]["cleanup"]["steps"] if "run" in s}
        ok({k: v.strip() for k, v in _Y92.items()}
           == {k: v.strip() for k, v in _STEPS92.items()},
           "v77 and the bodies executed here are byte-identical to what a YAML parser reads out "
           "of the file — the block scalars are lifted by indentation so the check survives "
           "without PyYAML, and PyYAML confirms the lift wherever it is installed",
           f"yaml={sorted(_Y92)} lifted={sorted(_STEPS92)}")
    else:
        ok(True, "v77 PyYAML is not installed here, so the lift could not be cross-checked "
                 "against a parser — the indentation lift above is asserted on its own sentinel")

    def _world92(tmp, branches):
        """A bare `origin` whose default branch has three commits, plus the named branches:
        'merged' one commit back, 'unmerged' one commit ahead, 'at-default' on the tip."""
        origin, seed = os.path.join(tmp, "origin.git"), os.path.join(tmp, "seed")
        _g92(tmp, "init", "--bare", "-q", "-b", "main", origin)
        _g92(tmp, "init", "-q", "-b", "main", seed)
        shas = []
        for _i, _m in enumerate(("one", "two", "three")):
            open(os.path.join(seed, f"f{_i}.txt"), "w").write(_m + "\n")
            _g92(seed, "add", "-A")
            _g92(seed, "commit", "-qm", _m)
            shas.append(_g92(seed, "rev-parse", "HEAD"))
        _g92(seed, "push", "-q", origin, "main")
        for _n, _where in branches.items():
            if _where == "at-default":
                _tgt = shas[2]
            elif _where == "merged":
                _tgt = shas[1]
            elif _where == "unmerged":
                _g92(seed, "checkout", "-q", "-b", "_x", shas[2])
                open(os.path.join(seed, "x.txt"), "w").write(_n + "\n")
                _g92(seed, "add", "-A")
                _g92(seed, "commit", "-qm", "work that has not landed")
                _tgt = _g92(seed, "rev-parse", "HEAD")
                _g92(seed, "checkout", "-q", "main")
                _g92(seed, "branch", "-qD", "_x")
            else:
                raise RuntimeError(f"fixture: unknown branch placement {_where!r}")
            _g92(seed, "push", "-q", origin, _tgt + ":refs/heads/" + _n)
        work = os.path.join(tmp, "work")
        _g92(tmp, "clone", "-q", origin, work)
        return origin, work, seed, shas

    def _run92(script, work, env, shim=None):
        e = _env92()
        e.update(env)
        _summ = os.path.join(os.path.dirname(work), "summary.md")
        open(_summ, "w").close()
        e["GITHUB_STEP_SUMMARY"] = _summ
        if shim:
            e["PATH"] = shim + os.pathsep + e["PATH"]
        r = _sp92.run(["bash", "-c", script], cwd=work, env=e,
                      capture_output=True, text=True, timeout=300)
        return r.returncode, r.stdout + r.stderr, open(_summ, encoding="utf-8").read()

    def _shim92(tmp, tag, body):
        d = os.path.join(tmp, "shim-" + tag)
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "git")
        open(p, "w").write(body)
        os.chmod(p, 0o755)
        return d

    def _refs92(tmp, origin):
        return [l.split("\t")[1] for l in
                _g92(tmp, "ls-remote", "--heads", origin).split("\n") if l.strip()]

    if not _GIT92:
        ok(False, "v77 `git` is not on PATH, so none of the cleanup job's guards could be "
                  "executed — every check below this line would have been a text match")
    else:
        # ---- P11.92 · A PUSH THAT LANDS WHILE THE JOB RUNS. The merged test reads TIP, taken
        # from a remote-tracking ref at the top of the job, and the delete was BY NAME. The shim
        # pushes an unlanded commit onto the branch immediately after the enumeration TIP comes
        # from — the exact window — and the branch must survive.
        _tA = tempfile.mkdtemp(prefix="p1192a_")
        try:
            _oA, _wA, _sA, _shA = _world92(_tA, {"claude/wip": "merged"})
            _pushA = os.path.join(_tA, "concurrent.sh")
            open(_pushA, "w").write(
                "#!/bin/sh\nset -e\ncd %(seed)s\n"
                "%(git)s checkout -q -B _push %(base)s\n"
                "echo unlanded > wip.txt\n%(git)s add -A\n"
                "%(git)s commit -qm 'a commit that has not landed'\n"
                "%(git)s push -q %(origin)s +_push:refs/heads/claude/wip\n"
                % {"seed": _sA, "git": _GIT92, "base": _shA[1], "origin": _oA})
            os.chmod(_pushA, 0o755)
            _shimA = _shim92(
                _tA, "concurrent",
                "#!/bin/sh\ncase \"$1\" in\n  for-each-ref)\n"
                "    out=$(%(git)s \"$@\") || exit $?\n"
                "    if [ ! -f %(flag)s ]; then : > %(flag)s; sh %(push)s >/dev/null 2>&1; fi\n"
                "    printf '%%s\\n' \"$out\"; exit 0 ;;\nesac\nexec %(git)s \"$@\"\n"
                % {"git": _GIT92, "flag": os.path.join(_tA, "fired"), "push": _pushA})
            _rcA, _outA, _smA = _run92(_STEPS92[_MAIN92], _wA,
                                       {"CONFIRM": "DELETE", "DEFAULT_BRANCH": "main"},
                                       shim=_shimA)
            _aliveA = "refs/heads/claude/wip" in _refs92(_tA, _oA)
            ok(_aliveA and "moved during the job" in _outA and "deleted=0 " in _outA,
               "P11.92 A BRANCH THAT RECEIVES A PUSH WHILE THE JOB RUNS IS NOT DELETED. The "
               "merged test judged TIP — a snapshot taken at the top of the job — and the delete "
               "was by name with no old-value check, so the ref was destroyed on a verdict that "
               "was never about it: reproduced here, an unlanded commit gone with a receipt "
               "reading 'merged'. The ref is re-read immediately before the delete and must "
               "still be the SHA that was judged, which is the guard automerge.yml has carried "
               "since v74", f"rc={_rcA} survived={_aliveA} "
                            f"{[l for l in _outA.split(chr(10)) if l.startswith('deleted=')]}")
        except Exception as _eA:                      # noqa: BLE001 — a fixture that cannot run
            ok(False, "P11.92 the concurrent-push fixture could not be built or run",
               f"{type(_eA).__name__}: {_eA}")
        finally:
            shutil.rmtree(_tA, ignore_errors=True)

        # ---- P11.93 · A READ THAT FAILED IS A THIRD OUTCOME. `[ -z "$(git ls-remote … )" ]`
        # reads an unreadable remote as an absent ref, so the receipt claimed a deletion for
        # every ref that was still standing. Measured with this shim against the v76 file:
        # deleted=3 skipped=2 failed=0, exit 0, "3 deleted" in the step summary, six refs alive.
        _tB = tempfile.mkdtemp(prefix="p1193_")
        try:
            _oB, _wB, _sB, _shB = _world92(_tB, {"claude/a": "merged", "claude/b": "merged",
                                                 "proof/c": "merged", "claude/d": "unmerged",
                                                 "feature/e": "merged"})
            _shimB = _shim92(
                _tB, "unreadable",
                "#!/bin/sh\ncase \"$1\" in\n"
                "  ls-remote) echo 'fatal: unable to access the remote (fixture)' >&2; exit 128 ;;\n"
                "  push) case \"$*\" in *--delete*) exit 0 ;; esac ;;\nesac\n"
                "exec %(git)s \"$@\"\n" % {"git": _GIT92})
            _rcB, _outB, _smB = _run92(_STEPS92[_MAIN92], _wB,
                                       {"CONFIRM": "DELETE", "DEFAULT_BRANCH": "main"},
                                       shim=_shimB)
            _aliveB = _refs92(_tB, _oB)
            ok(len(_aliveB) == 6 and "DELETED" not in _outB and "deleted=0 " in _outB
               and "unverified=3" in _outB,
               "P11.93 A REMOTE THAT CANNOT BE READ IS NOT A REF THAT IS GONE: with every "
               "ls-remote failing and the delete reporting success, the job counts three "
               "UNVERIFIED and claims nothing. The same shim against the v76 file printed "
               "deleted=3 skipped=2 failed=0 and '3 deleted' in the step summary while all six "
               "refs stood — status and output are separate quantities and are captured "
               "separately", f"rc={_rcB} alive={len(_aliveB)} "
                             f"{[l for l in _outB.split(chr(10)) if l.startswith('deleted=')]}")
            ok(_rcB != 0 and "unverified" in _smB,
               "P11.93 and a run that could not read the remote does not close GREEN — the refs "
               "are untouched either way, so what this changes is the verdict, and a green "
               "receipt off a read that never ran is the one line this job must never print",
               f"rc={_rcB}")
        except Exception as _eB:                      # noqa: BLE001
            ok(False, "P11.93 the unreadable-remote fixture could not be built or run",
               f"{type(_eB).__name__}: {_eB}")
            ok(False, "P11.93 the verdict on an unreadable remote is unmeasured for the same "
                      "reason")
        finally:
            shutil.rmtree(_tB, ignore_errors=True)

        # ---- P11.95 · THE DRY RUN'S COUNTER. One variable served both arms, so a dry run that
        # removed nothing printed deleted=N and a step summary saying N had gone.
        _tC = tempfile.mkdtemp(prefix="p1195_")
        try:
            _oC, _wC, _sC, _shC = _world92(_tC, {"claude/a": "merged", "claude/b": "merged"})
            _rcC, _outC, _smC = _run92(_STEPS92[_MAIN92], _wC,
                                       {"CONFIRM": "dry-run", "DEFAULT_BRANCH": "main"})
            ok(_rcC == 0 and "would-delete=2" in _outC and "deleted=0 " in _outC
               and len(_refs92(_tC, _oC)) == 3,
               "P11.95 a DRY RUN reports would-delete=2 and deleted=0 — the two are different "
               "quantities and shared one counter, so the receipt of a run that deleted nothing "
               "read deleted=2", f"rc={_rcC} "
                                 f"{[l for l in _outC.split(chr(10)) if l.startswith('deleted=')]}")
        except Exception as _eC:                      # noqa: BLE001
            ok(False, "P11.95 the dry-run counter fixture could not be built or run",
               f"{type(_eC).__name__}: {_eC}")
        finally:
            shutil.rmtree(_tC, ignore_errors=True)

        # ---- P11.92 second limb and P11.96 · a branch sitting ON the default branch was
        # deleted, and the default branch itself was printed in NO receipt under a banner
        # promising EVERY BRANCH IS PRINTED.
        _tD = tempfile.mkdtemp(prefix="p1192b_")
        try:
            _oD, _wD, _sD, _shD = _world92(_tD, {"claude/fresh": "at-default"})
            _rcD, _outD, _smD = _run92(_STEPS92[_MAIN92], _wD,
                                       {"CONFIRM": "DELETE", "DEFAULT_BRANCH": "main"})
            ok("refs/heads/claude/fresh" in _refs92(_tD, _oD) and "deleted=0 " in _outD,
               "P11.92 A BRANCH POINTING AT THE DEFAULT BRANCH IS REFUSED: at that tip a branch "
               "created for work not yet started and a branch whose commits landed by "
               "fast-forward are indistinguishable, and the first is the only copy of a "
               "session's starting point. It passed the ancestor test and was deleted",
               f"rc={_rcD} {[l for l in _outD.split(chr(10)) if l.startswith('deleted=')]}")
            ok("| `main` |" in _smD and "the default branch" in _smD,
               "P11.96 and the DEFAULT BRANCH ITSELF IS PRINTED, with its reason. The refusal "
               "block that named it sat below an early `continue` that had already skipped it, "
               "so it was unreachable and main appeared in no receipt at all — under a banner "
               "reading EVERY BRANCH IS PRINTED",
               _smD[:200])
        except Exception as _eD:                      # noqa: BLE001
            ok(False, "P11.92 the branch-at-default fixture could not be built or run",
               f"{type(_eD).__name__}: {_eD}")
            ok(False, "P11.96 the default branch's receipt line is unmeasured for the same "
                      "reason")
        finally:
            shutil.rmtree(_tD, ignore_errors=True)

        # ---- P11.94 · THE DISPATCHED REF. workflow_dispatch runs the copy of the file that
        # exists on the ref it was dispatched from, so this job — the only one in .github/ with
        # contents: write outside the handler — was rewritable by any branch it might delete.
        # That is the property v72/P11.80 removed from the merge gate.
        _tE = tempfile.mkdtemp(prefix="p1194_")
        try:
            _oE, _wE, _sE, _shE = _world92(_tE, {})
            _rcE1, _outE1, _ = _run92(_STEPS92[_GUARD92], _wE,
                                      {"RUNNING_REF": "claude/some-branch",
                                       "DEFAULT_BRANCH": "main"})
            _rcE2, _outE2, _ = _run92(_STEPS92[_GUARD92], _wE,
                                      {"RUNNING_REF": "main", "DEFAULT_BRANCH": "main"})
            _rcE3, _outE3, _ = _run92(_STEPS92[_GUARD92], _wE,
                                      {"RUNNING_REF": "main", "DEFAULT_BRANCH": ""})
            ok(_rcE1 != 0 and "refusing to run from claude/some-branch" in _outE1 and _rcE2 == 0,
               "P11.94 the job REFUSES unless it is running as the default branch's own copy — "
               "a dispatch from claude/** fails before the checkout, so nothing from the "
               "repository runs at all, and the same job dispatched from main proceeds",
               f"branch={_rcE1} default={_rcE2}")
            ok(_rcE3 != 0 and "default branch is unknown" in _outE3,
               "P11.94/220 and an EMPTY default_branch refuses rather than defaulting — guessing "
               "`main` here would restore the literal P11.96 took out, and a job that cannot "
               "tell where it is running may not delete anything", f"rc={_rcE3}")
            _rcE4, _outE4, _ = _run92(_STEPS92[_MAIN92], _wE, {"CONFIRM": "DELETE"})
            ok(_rcE4 != 0 and "default branch is unknown" in _outE4,
               "P11.96 and the deleting step refuses the same way on its own — the two steps do "
               "not rely on each other for a fact each of them needs", f"rc={_rcE4}")
        except Exception as _eE:                      # noqa: BLE001
            ok(False, "P11.94 the dispatch-ref guard could not be executed",
               f"{type(_eE).__name__}: {_eE}")
            ok(False, "P11.94 the empty-default_branch refusal is unmeasured for the same reason")
            ok(False, "P11.96 the deleting step's own refusal is unmeasured for the same reason")
        finally:
            shutil.rmtree(_tE, ignore_errors=True)
else:
    # v77 / P11.97: this arm was `ok(False, "… is MISSING")` — a top-level FAIL for a file that
    # is NOT PACKAGED and cannot be there when the suite runs from an extracted package, which is
    # exactly how release.sh gates (219). Its three neighbours in this file — the automerge
    # handler, the audit-loop skill, LOOP-STATE.md — all stand down instead, and this one turned
    # every release build red for a surface it could not read. It stands down with them.
    ok(True, "v76/P11.97 .github/workflows/branch-cleanup.yml is not packaged — not readable "
             "from an extracted package, and asserting nothing beats asserting vacuously")


print("\n-- v76 / P11.86: A SHIPPED FILE THAT VANISHES IS A LOSS, AND C11 NOW SAYS SO")
# C11 tokenised TEXT AND SYMBOLS and had no notion of a PATH. Measured at v75 by construction —
# the only real test of a gate: a package built as v75 minus one file, re-zipped under a
# PARSEABLE name (the first cut of that harness named it mut-<check>.skill and C7 failed on every
# run for the FILENAME, masking every other verdict), then run through the gate and through C11.
#   harvest/companyfacts/CIK0000018230.json      -> CONSISTENCY GATE: PASS, C11 0 gone
#   pipeline/state/consensus_cache/COST.EARNINGS.json -> PASS, C11 0 gone
#   harvest/probe.py                             -> PASS  (C11 DID see it: 16 vanished functions)
# So the invisible set is DATA files, which carry no symbol for the token limbs to track — and
# those are the payloads the suites, the negative control and L8's live-fire read. C8 could not
# help: it iterates the files it finds IN the package, so a file the package lacks is never
# iterated, while its banner reads "byte-for-byte". shipcheck could not help: it compares the
# committed package to a REBUILD FROM THE SAME TREE, so a file that fell out of the tree is
# absent on both sides and the two agree. That is the Capital IQ and Kenneth French loss one
# layer down, at the level of files.
_INVDOC = inspect.getsource(R._inventory) if hasattr(R, "_inventory") else ""
ok(hasattr(R, "_inventory") and "shipped file" in inspect.getsource(R.compare),
   "P11.86 C11 compares the PACKAGE FILE INVENTORY release over release — a path in the previous "
   "release and absent from this one is a loss, reported like every other class",
   f"_inventory={hasattr(R, '_inventory')}")
ok("shipped file" in R.FLOORS and R.FLOORS["shipped file"] >= 60,
   "P11.86 and the new limb DECLARES ITS DENOMINATOR like every other one — a limb with no floor "
   "cannot report that it examined nothing (C0's rule, inside C11)",
   str(R.FLOORS.get("shipped file")))
# IT MUST FIRE. Packages built here: one identical, and one per victim missing a data file that
# carries no symbol — the exact case every existing limb was blind to.
# v77 / P11.107: THIS FIXTURE USED ONE VICTIM IN ONE ROOT, and a limb that skipped a whole root
# still fired on it. Measured: the mutation
# `pinv = {p for p in _inventory(proot) if not p.startswith("pipeline/state/")}` passed this
# suite, and under it a package built as v76 minus the consensus-cache payload reported NO
# PROBLEMS — the second of the two files the P11.86 row measured, invisible again, with the gate
# green. Both of the roots that row names are victims now, in a loop: harvest/ and
# pipeline/state/ are 40 of the package's 83 files, and a fixture that reads one of them has
# proven one of them.
_VICTIMS86 = ["harvest/companyfacts/CIK0000018230.json",
              "pipeline/state/consensus_cache/COST.EARNINGS.json"]
_v76 = pkg("v75")
if os.path.exists(_v76):
    _t86 = tempfile.mkdtemp(prefix="p1186_")
    try:
        for _n86, _victim in enumerate(_VICTIMS86):
            _d86 = os.path.join(_t86, f"x{_n86}")
            with zipfile.ZipFile(_v76) as z: z.extractall(_d86)
            _root86 = os.path.join(_d86, "stock-analysis")
            # The PREVIOUS release's inventory, read from the extraction BEFORE the victim is
            # taken out of it. It is the operand P11.106 exists to pin: see the identity below.
            _inv86 = R._inventory(_root86)
            _vp = os.path.join(_root86, _victim)
            if os.path.exists(_vp):
                os.remove(_vp)
                _mut = os.path.join(_t86, f"stock-analysis-v9{_n86}.skill")
                with zipfile.ZipFile(_mut, "w", zipfile.ZIP_DEFLATED) as _z:
                    for _b, _, _fs in os.walk(_d86):
                        for _f in _fs:
                            _q = os.path.join(_b, _f)
                            _z.write(_q, os.path.relpath(_q, _d86))
                _pr, _c = R.compare(_mut, _v76, verbose=False)
                ok(any("shipped FILE" in x and _victim in x for x in _pr),
                   f"P11.86/P11.107 and it FIRES on {_victim.split('/')[0]}/: a package built as "
                   f"v75 minus one data payload is a reported loss NAMING THAT PATH, where before "
                   f"this limb every class printed '0 gone' and the gate printed PASS",
                   f"{len(_pr)} problem(s): {[x[:60] for x in _pr][:2]}")
                # v77: this read `_c.get("shipped file", (0, 0))`, and a defaulted lookup of a
                # limb that must exist is the shape rule 220 forbids everywhere else — a MISSING
                # limb would have been read as a limb reporting nothing rather than as the defect
                # it is. Indexed now, like regression.py's own FLOORS loop.
                # v77 / P11.106: and the predicate was `[0] >= 60` under a message stating that
                # the count is the PREVIOUS release's total. Both sides are 83 and 82, so the
                # floor could not tell them apart and the mutation
                # `counts["shipped file"] = (len(ninv), len(gone_files))` passed. It is an
                # IDENTITY against that package's own inventory now, not a magnitude.
                ok(_c["shipped file"] == (len(_inv86), 1),
                   "P11.106 and the count it examined IS the previous release's file total — "
                   "asserted as an identity against the inventory read off that very package, "
                   "because a limb that counted the shrunken side could never see a shrink and a "
                   "floor of 60 cannot separate 83 from 82",
                   f"{_c['shipped file']} against ({len(_inv86)}, 1)")
            else:
                ok(False, "P11.86 the victim fixture is not in the package", _victim)
                ok(False, "P11.106 the inventory identity could not be measured for the same "
                          "reason", _victim)
        _pr2, _ = R.compare(_v76, _v76, verbose=False)
        ok(not any("shipped FILE" in x for x in _pr2),
           "P11.86 and it is SILENT on an unchanged inventory — a limb that fires on every "
           "release is a limb nobody reads")
    finally:
        shutil.rmtree(_t86, ignore_errors=True)
else:
    ok(True, "P11.86 no package beside the tree — asserting nothing beats asserting vacuously")


print("\n-- v77 / P11.88: THE FILE LIMB'S EXCUSE MUST NAME THE PATH, NOT MERELY MENTION IT")
# P11.86's limb handed `_excused` THE RAW PATH. Every other class hands it a NAMERS regex, and
# `_excused`'s own docstring states the contract — "a regex that matches the token only in a form
# that names it". The file class was the one class with no NAMERS entry, so any prose that
# MENTIONED a path within 120 characters of a deletion-marker word excused a real loss, and C11
# printed the affirmative DECLARED FILE REMOVAL receipt while it did. That is P8.82 reintroduced
# one layer down by the limb that closed P11.86, and it is the third time in this file that "the
# other limbs are safe, their tokens are qualified" has turned out to be a claim rather than the
# code (P8.82's note, P9.39's note, this).
#
# MEASURED, NOT ARGUED. On stock-analysis-v76.skill: 5 of 83 shipped paths were already excusable
# on a bare mention — SKILL.md among them, on references/scoring.md's sentence about the adequacy
# test naming a rule in SKILL.md — and 0 of 83 under the code-span form. The form is the corpus's
# and not an invention: of the 18 path-shaped tokens standing beside a marker in v76, not one is a
# declaration about a file; they are register rows quoting a path in single quotes, which is why
# the single-quoted form buys nothing here. Backticks are a naming rather than a mention exactly
# because they are rare — 133 of 1,573 path occurrences in v76 wear them.
_TICK = "`"          # NEVER a backticked path literal in this file: see the assembly note below
if "shipped file" not in R.NAMERS:
    ok(False, "P11.88 C11 has no NAMERS entry for the shipped-file class — the raw path is being "
              "compiled as the naming regex, so a MENTION excuses a deletion and a path carrying "
              "a regex metacharacter takes re.error out of compare() (P11.89)",
       str(sorted(R.NAMERS)))
    ok(False, "P11.88 the file-inventory limb does not route its excuse through NAMERS")
    ok(False, "P11.88 residual on the shipped inventory unmeasurable without a namer")
else:
    _N88 = R.NAMERS["shipped file"]
    _P88 = _N88("harvest/companyfacts/CIK0000018230.json")
    ok(re.search(_P88, "the payload harvest/companyfacts/CIK0000018230.json is gone") is None
       and re.search(_P88, "the payload " + _TICK + "harvest/companyfacts/CIK0000018230.json"
                     + _TICK + " is gone") is not None,
       "P11.88 the shipped-file namer matches the path ONLY in the form that NAMES it — a bare "
       "mention in running prose is not a naming, a code span is",
       _P88)
    # COMMENTS STRIPPED BEFORE THE GREP. This file's own voice explains a defect by quoting the
    # code that caused it, so a checker reading raw source can be satisfied by the note ABOUT the
    # repair instead of by the repair — the C13-on-its-own-comment mistake regression.py records
    # at v60. Only executable text is searched.
    _src88 = "\n".join(l.split("#")[0] for l in inspect.getsource(R.compare).splitlines())
    ok("NAMERS[\"shipped file\"]" in _src88 or "NAMERS['shipped file']" in _src88,
       "P11.88 and the limb ROUTES ITS EXCUSE THROUGH NAMERS like its seven siblings, rather "
       "than passing the raw path — one mechanism, not a parallel one",
       "raw path still passed to _excused")
    # THE RESIDUAL ON THE LATEST SHIPPED PACKAGE, which is the corpus the next release is
    # compared against. The P9.39 sweep above measures v66; this class was not in v66's world.
    _v88 = pkg("v76")
    if os.path.exists(_v88):
        _r88, _t88x = R._open(_v88)
        try:
            _a88 = R._all_text(_r88)
            _m88 = R._marker_spans(_a88)
            _i88 = sorted(R._inventory(_r88))
            _bare88 = sum(1 for f in _i88 if R._excused(_a88, _m88, re.escape(f)))
            _named88 = sum(1 for f in _i88 if R._excused(_a88, _m88, _N88(f)))
            ok(_named88 == 0,
               f"P11.88 residual on stock-analysis-v76.skill: {_named88} of {len(_i88)} shipped "
               f"paths are excusable by a coincidental marker, against {_bare88} of {len(_i88)} "
               f"when the raw path was the excuse — the measurement P11.90 now keeps",
               f"{_named88} still excusable")
        finally:
            shutil.rmtree(_t88x, ignore_errors=True)
    else:
        ok(False, "P11.88 stock-analysis-v76.skill is not in this tree, so the residual could "
                  "not be measured on the corpus the defect was found in — put it back")

# IT MUST FIRE ON THE REAL PACKAGE, AND THE DECLARED REMOVAL MUST STILL SHIP. P11.86's fixture
# tested the true positive (a file gone, corpus untouched) and the true negative (a package
# against itself) and had no FALSE-EXCUSE case at all — which is the case that shipped. Both
# halves are here: the same deletion with unrelated prose mentioning the path beside a marker
# word, and the same deletion DECLARED in the code-span form.
_V88 = pkg("v76")
if os.path.exists(_V88):
    _t88 = tempfile.mkdtemp(prefix="p1188_")
    try:
        _vic88 = "harvest/companyfacts/CIK0000018230.json"
        # ASSEMBLED, NEVER WRITTEN AS ONE LITERAL. This suite ships inside the package and
        # `_all_text` reads every .py in it, so a backticked path standing beside a marker word
        # in THIS FILE would be a live excuse for that path in every release that carries the
        # suite — the fixture would have disarmed the check it exists to prove.
        _decl88 = ("\n\n" + _TICK + _vic88 + _TICK + " was REMOVED — the drawdown worked example "
                   "reads a different issuer now (fixture).\n")
        # The FALSE excuse: ordinary prose that MENTIONS the path near a marker word and declares
        # nothing. This is P11.88's reproduction verbatim.
        _false88 = ("\n\nThe Ford companyfacts payload " + _vic88 + " is no longer the only "
                    "fixture the drawdown worked example reads.\n")

        def _drop(root):
            os.remove(os.path.join(root, _vic88))

        def _drop_false(root):
            _drop(root)
            open(os.path.join(root, "references", "research.md"), "a",
                 encoding="utf-8").write(_false88)

        def _drop_declared(root):
            _drop(root)
            open(os.path.join(root, "references", "research.md"), "a",
                 encoding="utf-8").write(_decl88)

        _mf = _variant(_t88, "stock-analysis-v98", _drop_false, src=_V88)
        _pf, _cf = R.compare(_mf, _V88, verbose=False)
        ok(any("shipped FILE" in x and _vic88 in x for x in _pf),
           "P11.88 A REAL DELETION WITH ONE SENTENCE OF UNRELATED PROSE BESIDE IT IS STILL A "
           "PROBLEM: v76 minus one companyfacts payload, with a line appended to "
           "references/research.md that merely mentions the path, returned PROBLEMS: [] and the "
           "affirmative DECLARED FILE REMOVAL receipt before this fix",
           f"{len(_pf)} problem(s): {[x[:70] for x in _pf][:2]}")
        # INDEXED, never a defaulted lookup (regression.py's own rule at the FLOORS loop): a
        # missing limb is a defect, and (0, 0) would read as a clean comparison.
        ok(_cf["shipped file"] == (83, 1),
           "P11.88 and the receipt is unchanged by the fix — 83 files in the previous release, "
           "1 gone. What moved is the VERDICT on that one, not the count",
           str(_cf["shipped file"]))
        _md = _variant(_t88, "stock-analysis-v97", _drop_declared, src=_V88)
        _pd, _ = R.compare(_md, _V88, verbose=False)
        # v77 / P11.108: THIS IS THE FIXTURE THAT COVERS THE EXCUSE BRANCH, and it was missing
        # from P11.86's block — the sibling classes have carried one since v64 (lines ~56, ~253,
        # ~639, ~1062) because a limb with no allowed-removal case blocks every intended deletion
        # for ever, which is P1.10's defect. Re-measured under the row's own mutation,
        # `unexplained = list(gone_files)`: 296/298 with this assertion among the two that fail,
        # against 298/298 clean. The mutant is dead here; no second fixture was added for it.
        ok(not any("shipped FILE" in x for x in _pd),
           "P11.88 and the SAME deletion, declared in the form the corpus names a path in, still "
           "ships — a stricter excuse that no intended removal could satisfy would be a gate "
           "people route around (P8.82's standard)",
           str([x[:70] for x in _pd])[:200])
    finally:
        shutil.rmtree(_t88, ignore_errors=True)
else:
    ok(False, "P11.88 stock-analysis-v76.skill is not in this tree, so the false-excuse "
              "reproduction could not be run — put it back or gate against a package that is here")
    ok(False, "P11.88 the receipt count could not be read for the same reason")
    ok(False, "P11.88 the declared-removal path could not be exercised for the same reason")

# v77 / P11.89: THE OTHER HALF OF THE SAME CALL. The raw path was COMPILED AS A REGEX, so `.` was
# a wildcard and any shipped filename carrying a metacharacter took `re.error` out of compare() —
# an unclassified exception with no `.code`, which `interventions.Handler` cannot route (217b),
# from a check whose whole job is to report. `re.escape` in the namer closes it. Exercised at
# both levels: the namer itself, and a package pair where such a file actually vanishes.
_META88 = ["references/notes(1.md", "harvest/a[b.json", "pipeline/x+y.py"]
if "shipped file" in R.NAMERS:
    _raised = []
    for _p in _META88:
        try:
            R._excused("nothing here", [], R.NAMERS["shipped file"](_p))
        except Exception as _e:                       # noqa: BLE001 — the point is WHICH class
            _raised.append(f"{_p}: {type(_e).__name__}")
    ok(not _raised,
       "P11.89 a shipped path carrying a regex metacharacter is ESCAPED, not compiled — "
       "`references/notes(1.md` took re.error out of compare() with no .code for the Handler to "
       "route", str(_raised))
else:
    ok(False, "P11.89 no namer, so the path is still compiled raw — re.error out of compare()")

_t89 = tempfile.mkdtemp(prefix="p1189_")
try:
    def _mk89(name, with_meta):
        root = os.path.join(_t89, name, "stock-analysis")
        os.makedirs(os.path.join(root, "references"), exist_ok=True)
        open(os.path.join(root, "SKILL.md"), "w", encoding="utf-8").write(
            "**197.** anchor rule\nC21 clause\nsources: damodaran.com\n")
        if with_meta:
            open(os.path.join(root, "references", "notes(1.md"), "w",
                 encoding="utf-8").write("a shipped file whose NAME is a regex metacharacter\n")
        z = os.path.join(_t89, name + ".skill")
        with zipfile.ZipFile(z, "w") as zf:
            for r, _, fs in os.walk(os.path.join(_t89, name)):
                for f in fs:
                    q = os.path.join(r, f)
                    zf.write(q, os.path.relpath(q, os.path.join(_t89, name)))
        return z
    _prev89, _new89 = _mk89("prev89", True), _mk89("new89", False)
    try:
        _p89, _c89 = R.compare(_new89, _prev89, verbose=False)
        ok(any("notes(1.md" in x for x in _p89),
           "P11.89 and the WHOLE LIMB survives it: a package that lost `references/notes(1.md` "
           "is a REPORTED loss, where compare() used to die inside re.compile before any verdict "
           "was reached", str([x[:70] for x in _p89])[:200])
    except Exception as _e89:
        ok(False, "P11.89 compare() RAISED on a shipped path carrying a regex metacharacter "
                  "instead of reporting the loss", f"{type(_e89).__name__}: {_e89}")
finally:
    shutil.rmtree(_t89, ignore_errors=True)


print("\n-- v75 / P11.85: WHAT THE CODE MANDATES, THE RULEBOOK MUST NAME")
# C5 asserts that every function rule 217b mandates is IMPORTABLE FROM THE PACKAGE. It has never
# asked whether the rulebook NAMES it. So a call could sit on the mandate list, ship in every
# release, pass C5 every time, and be nameable by nobody — the document a leg actually reads never
# said it existed, and a leg following the rulebook literally would do that work BY HAND, which is
# the one route 217b calls inadmissible. Measured at v74: TEN of thirty-nine were in that state —
# sources.{is_search_sourced, rejected, price_bearing, resolve_slug, assert_right_report,
# beta_providers, composite_legs, audit_composites}, acceptance.informative and crossrules.check.
# THE NEAR MISSES ARE THE TELL: "informative" appears eleven times in SKILL.md and every one is the
# English adjective; "crossrules" appears twice and both are the filename. A grep for the token
# finds them; a leg looking for the CALL does not. That is P1.12 at five times the size, eleven
# releases later, and this is the check that would have said so.
import re as _re85, consistency as _C85
_MDOCS = [os.path.join(HERE, "SKILL.md")] + sorted(glob.glob(os.path.join(HERE, "references", "*.md")))
if all(os.path.exists(d) for d in _MDOCS) and _MDOCS:
    # BACKTICKED CODE SPANS ONLY, never the raw text. The whole defect is that a bare token can be
    # an English word ("informative") or a filename ("crossrules.py") while the CALL is absent, so
    # matching prose would pass on exactly the cases this exists to catch — the same form-versus-
    # mention discipline as the whole-line automerge trailer and the column-zero IN FLIGHT anchor.
    _spans85 = []
    for _d in _MDOCS:
        _spans85 += _re85.findall(r"`([^`\n]{1,200})`", open(_d, encoding="utf-8").read())
    def _named85(mod, fn):
        pat = _re85.compile(r"(?<![A-Za-z0-9_])" + re.escape(fn) + r"\s*\(")
        return any(f"{mod}.{fn}" in sp or pat.search(sp) for sp in _spans85)
    _unnamed85 = [f"{m}.{f}" for m, f in _C85.MANDATED if not _named85(m, f)]
    ok(not _unnamed85,
       "P11.85 every function rule 217b mandates is NAMED IN THE RULEBOOK, as a qualified "
       "`module.call` or as a call `name(`, in at least one backticked code span — C5 proves the "
       "package can import it and this proves a leg can find it",
       f"{len(_unnamed85)} unnamed: {_unnamed85}")
    ok(len(_C85.MANDATED) >= 39,
       "P11.85 and the mandate list has not shrunk to make the check above easy — a denominator "
       "that can fall to zero is a check that reports PASS having examined nothing (C0's rule)",
       f"{len(_C85.MANDATED)} mandated")
else:
    ok(True, "P11.85 the rulebook is not readable here — asserting nothing beats asserting "
             "vacuously")


print("\n-- v72 / P11.81: A CHECK THAT DID NOT RUN MAY NOT RETURN THE CLEAN VERDICT")
# manifest.sh, negative_control.sh and release.sh shipped mode 100644 while passlock.sh and
# shipcheck.sh shipped 100755, so `scripts/manifest.sh ... > /tmp/new.man` — the form section 7
# prescribed — exited 126 Permission denied. `>` redirects STDOUT ONLY, so both manifests were
# created EMPTY and `diff` of two empty files SUCCEEDS: the recipe printed MATERIALLY IDENTICAL,
# which is the owner's stop condition, off a comparison of nothing. P1.1's class (C10 printing
# PASS for seven releases on an empty denominator) arriving in the CLEAN definition itself.
_MODE_SCRIPTS = ["manifest.sh", "negative_control.sh", "release.sh", "passlock.sh", "shipcheck.sh"]
_notx = [f for f in _MODE_SCRIPTS
         if os.path.exists(os.path.join(HERE, "scripts", f))
         and not (os.stat(os.path.join(HERE, "scripts", f)).st_mode & 0o111)]
ok(not _notx,
   "P11.81 every script in scripts/ is EXECUTABLE — three of the five were not, so the "
   "invocation form every prose surface prescribes exited 126 and the manifest comparison "
   "returned MATERIALLY IDENTICAL from two empty files", str(_notx))

# THE RECIPE MUST DEFEND ITSELF, because a mode bit does not survive every checkout, copy or
# archive and the CLEAN verdict may not depend on one. `bash` makes the invocation
# mode-independent; the emptiness guard makes a manifest that produced nothing a REFUSAL rather
# than an agreement. Both, not either: this is the same doctrine as sources.failed() raising.
if os.path.exists(_AL):
    _al81 = open(_AL, encoding="utf-8").read()
    ok("bash scripts/manifest.sh" in _al81 and "bash scripts/negative_control.sh" in _al81
       and "bash scripts/shipcheck.sh" in _al81,
       "P11.81 and every script the loop prescribes is invoked through `bash`, so the recipe no "
       "longer depends on a file mode at all")
    ok('[ ! -s /tmp/new.man ] || [ ! -s /tmp/prev.man ]' in _al81
       and "did not run" in _al81,
       "P11.81 a manifest that did not run is not MATERIALLY IDENTICAL — the recipe REFUSES an "
       "empty manifest instead of agreeing with it (220)")
    ok("Read the OUTPUT, never the exit code alone" in _al81,
       "P11.81 and section 1 says how to read the negative control: its criterion is THE GATE "
       "MUST FAIL, so a 126 that planted nothing reads as the control biting to any caller "
       "testing only for non-zero")
else:
    ok(True, "P11.81 .claude/skills/audit-loop/SKILL.md is not packaged — not readable from an "
             "extracted package, and asserting nothing beats asserting vacuously")


print("\n-- v77 / P11.91: a bolded MEASUREMENT in the version header must not read as a RULE")
# THE SIXTH TURN OF P7.7 / P8.55 / P8.84 / P9.76 / P9.77, and the first caught at its own build
# rather than at the next one. `_rule_tokens` keeps a bolded number only if the corpus CITES it
# as a rule, and `**951**` cited ITSELF: `_RULE_HEADING` reads a bolded number closed by `**` as
# a rule DEFINITION, so a measurement written in that form is its own attestation. The v76 header
# wrote "Of **951** suite assertions" and rule 951 -- which has never existed -- entered the
# shipped corpus; the next release to touch that sentence loses the token and C11 aborts the
# build on it, with removing the number WITHOUT a deletion marker being itself the loss.
#
# The discriminator here is neither a unit list (P7.7's, which went stale) nor a negative match:
# a real rule is attested somewhere OUTSIDE the version-header block, or is cited in an explicit
# citation form (`rule NNN`, `per NNN`, `§NNN`). A measurement that only ever appeared inside one
# header paragraph is neither. MEASURED FOR NOISE BEFORE IT WAS ASSERTED, across all thirteen
# shipped packages v64..v76 and the tree: every one returns the empty set except v76, which
# returns exactly ['951']. `126` and `209b` are header-only in all four recent releases and are
# real rules carried by the citation limb, which is why the citation limb is there.
_HDR = "> **Version v"
def _rule_offenders(skill_text, refs_dir):
    whole = skill_text + "\n"
    for _f in sorted(os.listdir(refs_dir)):
        if _f.endswith(".md"):
            whole += open(os.path.join(refs_dir, _f), encoding="utf-8").read() + "\n"
    bare = "\n".join(l for l in whole.split("\n") if not l.startswith(_HDR))
    header_only = R._rule_tokens(whole) - R._rule_tokens(bare)
    cited = set(R._RULE_CITED.findall(whole))
    return sorted(t for t in header_only if t not in cited)

_REFS = os.path.join(HERE, "references")
if os.path.isdir(_REFS) and os.path.exists(os.path.join(HERE, "SKILL.md")):
    _sk77 = open(os.path.join(HERE, "SKILL.md"), encoding="utf-8").read()
    _off77 = _rule_offenders(_sk77, _REFS)
    ok(_off77 == [],
       "P11.91 no bare bolded measurement in the version header can be read as a rule — every "
       "rule token this corpus carries is attested outside the header block or cited in an "
       "explicit citation form", str(_off77))
    # THE FAILING DIRECTION, against the package that actually shipped the defect. Without it
    # this is a check that passes because the corpus is clean today, which is the shape P11.87
    # registered and P11.90 found again: an assertion that cannot fail proves nothing.
    _v76p = os.path.join(HERE, "stock-analysis-v76.skill")
    if os.path.exists(_v76p):
        with zipfile.ZipFile(_v76p) as _z:
            _sk76 = _z.read("stock-analysis/SKILL.md").decode("utf-8")
        ok(_rule_offenders(_sk76, _REFS) == ["951"],
           "P11.91 and the same check against stock-analysis-v76.skill returns exactly the token "
           "that shipped — the detector is measured on the defect, not only on the repair",
           str(_rule_offenders(_sk76, _REFS)))
    else:
        ok(True, "P11.91 stock-analysis-v76.skill is not beside this tree — the failing "
                 "direction is unreachable here and asserting nothing beats asserting vacuously")
else:
    ok(True, "P11.91 references/ is not readable from here — asserting nothing beats asserting "
             "vacuously")

print("\n-- v77 / P11.112: this suite ships INSIDE the package, so its fixtures are corpus")
# A fixture that proves a declared deletion still lands was itself a LIVE DECLARATION: the P9.39
# block wrote the qualified Kenneth-French pin, backticked, eight characters from `is DELETED`,
# as ONE SOURCE LITERAL -- and `_all_text` reads every .py in the package. Measured on
# stock-analysis-v76.skill: REGISTRY.beta_industry was 1 of 146 registry keys excusable, on that
# line and nothing else. The pin is ASSEMBLED now. This assertion is the guard on that: the
# suite's own source must carry no contiguous naming form of a registry key standing beside a
# deletion marker, because the file the test lives in is not outside the corpus it tests.
_self = open(__file__, encoding="utf-8").read()
_self_spans = R._marker_spans(_self)
_leak = [k for k in ("REGISTRY.beta_industry", "REGISTRY.treasury_10y")
         if R._excused(_self, _self_spans, R._names_registry_key(k))]
ok(_leak == [],
   "P11.112 the declaration is ASSEMBLED, so this fixture is not itself a live deletion note in "
   "the shipped corpus", str(_leak))


print("\n-- v77 / P11.100: a FIXED row may not carry unlanded work in its NOTE")
# PASS 15 CARRIED C8's CONVERSE INSIDE THE NOTE OF A ROW MARKED FIXED, and the loop's own
# authoritative computation — [d for d in DEFECTS if d['status'] == 'OPEN'] — could not see it.
# Measured at v76: 129 OPEN rows and none of them was the carry; then the 889 characters of
# carried text were deleted from the register and the package rebuilt, and THE WHOLE GATE STAYED
# GREEN — C14 PASS, CONSISTENCY GATE PASS, C11 zero problems — where deleting an OPEN row fails
# C14 by construction. That is the register satisfying the letter of "Lose nothing" and none of
# its machinery: a note field is prose that happens to live inside a .py file, and a finding that
# lives only in prose is the loss this project was built around.
#
# C14 cannot see it, because C14 reads status, test and probe. So the check lives here: a FIXED
# row whose note says it is carrying something must NAME THE OPEN ROW that carries it. The
# carried item itself is P11.105 now, which is what makes P11.86's note legal.
import defects as _DEF
_CARRY = ("is CARRIED", "are CARRIED", "CARRIED, not fixed", "carried, not fixed",
          "is carried here", "left to the next pass")
_ids = {d["id"] for d in _DEF.DEFECTS}
_open_ids = {d["id"] for d in _DEF.DEFECTS if d["status"] == "OPEN"}
_carriers = []
for _d in _DEF.DEFECTS:
    if _d["status"] != "FIXED" or not _d.get("note"):
        continue
    if not any(_c in _d["note"] for _c in _CARRY):
        continue
    # It claims a carry. It is legal only if it names a row that is actually OPEN.
    if not any(_o in _d["note"] for _o in _open_ids):
        _carriers.append(_d["id"])
ok(_carriers == [],
   "P11.100 a FIXED row that says it is CARRYING something names the OPEN row carrying it — the "
   "loop computes its backlog from status, so a carry that is only prose is a carry that is lost",
   str(_carriers))
ok("P11.105" in _open_ids and any("P11.105" in (d.get("note") or "") for d in _DEF.DEFECTS
                                  if d["id"] == "P11.86"),
   "P11.100 and C8's converse is an OPEN row in its own right, pointed at from the note that "
   "used to be the only place it lived", str(sorted(_open_ids)[-4:]))

print("\n-- v77: the four pass-15 figures that did not reproduce are CORRECTED on every surface")
# P11.98/99/101/102/103/104/109. A register row is what the NEXT pass scopes itself from, so a
# row that misdescribes its own blast radius scopes the next pass to the wrong set — which is
# why these are corrections to the corpus and not merely notes in a report. The claims are left
# VERBATIM and the corrections appended, because a register that edits its findings to match
# today cannot be read backwards (the rule pass 12 wrote for P11.76's own claim).
_reg = open(os.path.join(HERE, "pipeline", "defects.py"), encoding="utf-8").read()
for _tag, _needle in (
        ("P11.98 the invisible set is 46 of 83 and contains the build toolchain",
         "scripts/f1_engine.py, scripts/release.sh, scripts/shipcheck.sh"),
        ("P11.99 the backtesting.md deletion failed through C3b and C14, not a document floor",
         "C1's and C3's document floors, and those floors PASS at 11 against a floor of 5"),
        ("P11.102 the ok(True) denominator is 963 in the shipped tree, not 956",
         "THE DENOMINATOR IS 963")):
    ok(_needle in _reg, _tag, _needle[:60])
# P11.101 is asserted by MEASUREMENT rather than by grepping the correction, because the number
# is cheap to compute and a test that greps a sentence passes on a sentence that is wrong in a
# new way. P11.86 published "40 of the package's 83 files" for the two payload roots and copied
# the same figure into pipeline/regression.py's comment; the package holds 33, and C6 counts 11
# of them with a hard floor, so "no check counts them" was wrong about a third of the set.
_pk101 = sorted(glob.glob(os.path.join(HERE, "stock-analysis-v*.skill")))
if _pk101:
    with zipfile.ZipFile(_pk101[-1]) as _z101:
        _f101 = [n for n in _z101.namelist() if not n.endswith("/")]
        _pay = [n for n in _f101 if "/harvest/" in n or "/pipeline/state/consensus_cache/" in n]
        _fix = [n for n in _f101 if "/harvest/out/" in n and n.endswith(".json")]
    ok(len(_pay) == 33 and len(_f101) == 83 and len(_fix) == 11,
       "P11.101 the two payload roots are 33 of the package's 83 files, not 40, and 11 of the 33 "
       "are the harvest/out fixtures C6 counts under a floor",
       f"payload={len(_pay)} total={len(_f101)} c6fixtures={len(_fix)}")
else:
    ok(True, "P11.101 no package beside this tree — asserting nothing beats asserting vacuously")

_chg = open(os.path.join(HERE, "CHANGELOG.md"), encoding="utf-8").read()
ok("**270/274**" in _chg and "P11.109" in _chg,
   "P11.109 the fails-before/passes-after receipt is corrected to the tree that actually shipped")
ok("5 merged and 11 carrying unmerged commits" in _chg,
   "P11.104 the branch-cleanup blast-radius simulation is corrected to what the job's own "
   "predicate returns")
_loop = os.path.join(HERE, "LOOP-STATE.md")
if os.path.exists(_loop):
    ok("**1,431 at v75**" in open(_loop, encoding="utf-8").read(),
       "P11.103 pass 15's suite delta is stated against its own predecessor")
else:
    ok(True, "P11.103 LOOP-STATE.md is not packaged — asserting nothing beats asserting vacuously")

print("\n-- v78 / P11.138: C12b's WATCHED-NAME COUNT is a denominator C0 can see")
# THE PRICE-BLIND WALL FAILED OPEN WHEN A NAME LEFT `KNOWN_TICKERS`. Measured by construction:
# one contaminating line — a worked example stating a locked bear rail at a live price —
# appended to a Phase-0 mandated read, the package rebuilt and re-gated twice. With the name
# declared, C12b FAILS the build and names it; with the identical line still standing and one
# entry taken out of the watched list, the consistency gate reported ZERO failures and C11 zero
# problems. C0 could not report it because the denominator this limb declared is the CHARACTER
# COUNT of what it opened — the P8.60 shape one check over — and C11 could not either, and not
# for P11.69's reason: the list is built by a call and a split, an ast.Call, so the walker above
# would not reach it even if the table were named in REGISTRY_DICTS.
# INDEXED BEHIND A MEMBERSHIP TEST, never a defaulted lookup and never a bare index: an ABSENT
# floor is precisely the defect these two lines exist to catch, and it must read as a failed
# assertion rather than as a KeyError that aborts the file and leaves every later fixture unrun
# (`_has`'s rule, and the P8.57 rule it states).
_FL138 = C.FLOORS["C12b names watched"] if "C12b names watched" in C.FLOORS else None
ok(_FL138 is not None and _FL138 >= 46,
   "P11.138 C0 carries a floor on the number of names C12b watches, not only on the characters "
   "it opened — 46 is today's measured value and it RATCHETS with the list", str(_FL138))
ok(_FL138 is not None and len(C.KNOWN_TICKERS) >= _FL138,
   "P11.138 and the shipped list satisfies its own floor — a floor set above the thing it "
   "measures would fail every honest release, which is how a gate gets bypassed",
   f"{len(C.KNOWN_TICKERS)} names against floor {_FL138}")
# THE CORRESPONDENCE, RE-VERIFIED IN THE SAME BREATH (constraint 3 of this pass). A denominator
# declared with no floor is a count nobody reads, and a floor with no denominator is a check on a
# key that is never assigned — pass 16 verified 20 against 20 with no orphan either way, and this
# pass makes it 21 against 21. It is DERIVED from the module's own source rather than re-typed,
# so it cannot agree with a stale copy of itself.
_declared138 = set(re.findall(r'counts\[\s*"([^"]+)"\s*\]', inspect.getsource(C)))
ok(_declared138 == set(C.FLOORS) and len(C.FLOORS) == 21,
   f"P11.138 C0's correspondence is exact both ways: {len(C.FLOORS)} floors against "
   f"{len(_declared138)} declared denominators, no orphan either side",
   f"floor-only={sorted(set(C.FLOORS) - _declared138)} "
   f"count-only={sorted(_declared138 - set(C.FLOORS))}")
# AND IT MUST FIRE. The watched list is shortened in place and the gate run against a package:
# C0 must name this denominator, which is the whole repair — what C12b EXAMINES is untouched.
_t138 = tempfile.mkdtemp()
try:
    _d138 = {"SKILL.md": "> **Version v80**\n\nrule text\n"}
    for _n138 in ("scoring", "memo", "research", "valuation", "evidence"):
        _d138[f"references/{_n138}.md"] = f"# {_n138}\n"
    _p138 = _mkpkg(_t138, "stock-analysis-v80", _d138)
    _save138 = list(C.KNOWN_TICKERS)
    try:
        C.KNOWN_TICKERS[:] = _save138[:5]
        _buf138 = io.StringIO()
        with contextlib.redirect_stdout(_buf138):
            _f138 = C.check(package=_p138, tree=None, verbose=True)
    finally:
        C.KNOWN_TICKERS[:] = _save138
    _c0138 = [str(d) for lab, _t138b, det in _f138 if lab == "C0" for d in det]
    ok(any("C12b names watched" in d for d in _c0138),
       "P11.138 a shortened watched list FAILS C0 by name — the list could be emptied entry by "
       "entry with the gate green, and no suite asserted that it may only grow", str(_c0138))
    _buf138b = io.StringIO()
    with contextlib.redirect_stdout(_buf138b):
        _f138b = C.check(package=_p138, tree=None, verbose=True)
    ok(not any("C12b names watched" in str(d)
               for lab, _t138c, det in _f138b if lab == "C0" for d in det)
       and "C12b names watched" in _buf138b.getvalue(),
       "P11.138 and the FULL list passes that floor while still being printed by name — a "
       "denominator a reader cannot see is the thing this repair removes")
finally:
    shutil.rmtree(_t138, ignore_errors=True)

print("\n-- v78 / P11.141: two more gate tables are inside C11's comparison")
# MEASURED BY CONSTRUCTION on the shipped tree: with one C2 enumeration entry cut — a WHOLE C2
# CHECK — the consistency gate, C13 and C11 all reported zero problems; with the ten-billion
# market-cap envelope floor cut out of C13's governed-quantity table, the same three reported
# zero. Neither vacuity floor binds (13 governed quantities against 10; a two-entry enumeration
# table against a floor of 1), and C3b's required-passage entry for the first still PASSES,
# because it guards the anchor TEXT IN THE CORPUS rather than the entry that reads it: the check
# vanishes while its guard reports clean.
ok("ENUMERATIONS" in R.REGISTRY_DICTS and "GOVERNED_QUANTITIES" in R.REGISTRY_DICTS,
   "P11.141 C2's enumeration table and C13's governed-quantity table are named in the tracked "
   "list — both are literal lists of tuples with a string label first, the shape P11.52 taught "
   "the walker to read, so naming them is the whole repair", str(R.REGISTRY_DICTS))
_V141 = pkg("v77")
if os.path.exists(_V141):
    _t141 = tempfile.mkdtemp()
    try:
        _cut141a = _variant(
            _t141, "stock-analysis-v77",
            lambda root: _cut_entry(os.path.join(root, "pipeline", "consistency.py"),
                                    '("anchor provenance stamps"'),
            src=_V141)
        _p141a, _c141a = R.compare(_cut141a, _V141, verbose=False)
        ok(any("ENUMERATIONS.anchor provenance stamps" in x for x in _p141a),
           "P11.141 a C2 ENUMERATION entry cut from the shipped package is a C11 loss, named — "
           "a whole C2 check could leave with the consistency gate, C13 and C11 all reporting "
           "zero", str([x for x in _p141a if "vanished" in x])[:250])
        _cut141b = _variant(
            _t141, "stock-analysis-v77b",
            lambda root: _cut_entry(os.path.join(root, "pipeline", "crossrules.py"),
                                    '("market-cap-floor-bn"'),
            src=_V141)
        _p141b, _c141b = R.compare(_cut141b, _V141, verbose=False)
        ok(any("GOVERNED_QUANTITIES.market-cap-floor-bn" in x for x in _p141b),
           "P11.141 and the $10bn certified-universe envelope floor, cut out of C13's limb-6 "
           "table, is a C11 loss too — the quantity whose two-value collision limb 6 exists to "
           "catch", str([x for x in _p141b if "vanished" in x])[:250])
        _pn141, _ = R.compare(_V141, pkg("v76"), verbose=False)
        ok(_pn141 == [],
           "P11.141 the non-regression on the real pair: v77 against v76 is still CLEAN under "
           "the widened extractor — a widening that reported losses in a shipped release would "
           "block the build, which is how a gate gets bypassed", str(_pn141)[:200])
    finally:
        shutil.rmtree(_t141, ignore_errors=True)
else:
    ok(False, "P11.141 no v77 package in this tree to cut a gate-table entry out of")

print("\n-- v78 / P11.142: the vacuity floors are PINNED, not merely satisfied")
# THE GUARD THAT GUARDS EVERY OTHER GUARD HAD NO REGRESSION TEST OF ITS OWN. Measured over 14
# mutations of gate and floor constants run against all five relevant suites: two were caught, by
# the checks P11.52 and P9.47 left behind, and FIVE SURVIVED EVERYTHING — the register floor, the
# runtime-character floor and three of C13's, including the pre-lock floor P11.54 exists for.
# C11 tracks dict KEYS and never VALUES, so a floor quietly lowered to zero is invisible to the
# gate as well as to the suites; that is the mechanism behind P11.141 and the reason P11.54 had
# to be found by hand. The suites asserted that the floors HOLD on the shipped corpus and none
# asserted what the floors ARE. Re-measured here: with `C12 runtime chars` and `C14 defects
# tracked` both set to 0 in the packaged module, the stashed suite returned 308/310 — the two
# failures being P11.141's widening and neither of them the zeroed floors.
# EACH NUMBER IS TODAY'S MEASURED VALUE and the comparison RATCHETS: a floor may be raised in the
# pass that earns the raise and may never be lowered, which is the shape `C14 prose rows named by
# a C1 entry` already uses. C13's seven are pinned in pipeline/test_crossrules.py, one check per
# suite, and these twenty-one plus C11's own eight are pinned here.
_FLOOR142C = {"C1 docs": 5, "C3 docs": 5, "C1 phrasings": 90, "C3 phrasings": 1,
              "C2 enum segments": 1, "C3b required passages": 3, "C4 modules named": 5,
              "C5 mandated calls": 39, "C6 source modules": 12, "C6 fixtures": 8,
              "C8 files compared": 60, "C9 pinned fields": 20, "C10 composites": 2,
              "C12 header chars": 400, "C12 runtime chars": 300_000,
              "C12b names watched": 46, "C14 defects tracked": 85,
              "C14 prior rows compared": 1, "C14 prior OPEN rows": 1,
              "C14 prose-sited FIXED rows": 40, "C14 prose rows named by a C1 entry": 13}
_FLOOR142R = {"numbered rule": 40, "C-clause": 15, "callable": 30, "data source": 8,
              "module ref": 12, "registry key": 60, "python function": 150, "shipped file": 60}
for _lab142, _mod142, _pin142 in (("C0", C.FLOORS, _FLOOR142C), ("C11", R.FLOORS, _FLOOR142R)):
    ok(set(_mod142) == set(_pin142),
       f"P11.142 {_lab142} declares exactly the {len(_pin142)} floors this check pins — a floor "
       f"added with no line here, or one taken out, is reported rather than absorbed",
       f"module={sorted(_mod142)} pinned={sorted(_pin142)}")
    for _k142 in sorted(_pin142):
        # INDEXED behind the set comparison above, never a defaulted lookup: an absent floor is
        # the defect this check exists for and must read as a failed assertion, not as a KeyError
        # that aborts the file and leaves every later fixture unrun (`_has`'s rule).
        _got142 = _mod142[_k142] if _k142 in _mod142 else None
        ok(_got142 is not None and _got142 >= _pin142[_k142],
           f"P11.142 {_lab142}'s floor for {_k142!r} is {_pin142[_k142]} and RATCHETS — the "
           f"register floor, the runtime-character floor and three of C13's could each be set "
           f"to 0 with all eleven suites green", f"got {_got142}")

print(f"\n  test_regression: {P}/{P+F}")
sys.exit(1 if F else 0)
