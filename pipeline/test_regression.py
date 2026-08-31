"""pipeline/test_regression.py — C11. Verified to FIRE, not merely to pass."""
import os, sys, os, zipfile, shutil, tempfile
import glob, json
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
_pkg83 = sorted(glob.glob(os.path.join(HERE, "stock-analysis-v*.skill")))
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

print(f"\n  test_regression: {P}/{P+F}")
sys.exit(1 if F else 0)
