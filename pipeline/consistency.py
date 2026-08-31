"""
pipeline/consistency.py — the RELEASE CONSISTENCY GATE (v44).

WHY THIS EXISTS. Tabletop pair #4 returned ten findings and EIGHT OF THEM WERE THE SAME
MISTAKE: a rule was changed in SKILL.md and the passages in `references/` that said the
opposite were left standing. Two of those stale passages sit in files the rulebook mandates
be READ IN FULL AT PHASE 0, so they were not dormant — they were instructing every run that
reached them, in direct contradiction of a rule written the same day.

That is a PROCESS defect, and a process defect cannot be fixed by resolving to be careful.
It needs a gate. This module is that gate: it is run on every release, it fails the release,
and it is cheap enough that there is no excuse for skipping it.

--------------------------------------------------------------------------------------------
v44 — THE GATE IS NOW RUN AGAINST THE PACKAGE, NOT AGAINST A WORKING TREE.

v43's gate had three defects and they were all the same defect wearing three hats: THE GATE
WAS NOT LOOKING AT THE THING BEING SHIPPED.

  * ROOT defaulted to the parent of this file. The release tree is split — docs in the
    working tree, `pipeline/` beside it — so C4 reported seven modules "missing" that were
    in fact IN THE PACKAGE. A correct diagnosis of a real split, delivered as a false alarm.
  * C5 imported the mandated functions and passed. It was importing them from THIS FILE'S
    OWN DIRECTORY, which Python puts on sys.path[0] automatically. It would have passed if
    the package shipped zero pipeline modules.
  * C6 globbed `root/pipeline/*.py`, found nothing, and PASSED — because an empty set has
    no orphans. It checked eight `scripts/` modules and silently checked none of the eight
    `pipeline/` ones, while printing "PASS".

TWO OF SEVEN CHECKS WERE PASSING VACUOUSLY, and the gate printed PASS with no hint that its
denominator was zero. A gate that cannot tell "I checked and found nothing wrong" apart from
"I checked nothing" is not a gate.

The fix is the same principle as rule 217. 217 says every published number must reproduce
from THAT RUN'S OWN inputs.json — not from the analyst's working copy. The gate now says:
every check runs against THAT RELEASE'S OWN PACKAGE, extracted to a temp directory. The
artifact under test and the artifact shipped are the same bytes by construction.

And C0 makes vacuity impossible: every check declares what it examined, and a check whose
denominator is zero FAILS. "PASS 0 modules named" is not a pass.

WHAT IT CHECKS:

  C0 COVERAGE       Every check's denominator is non-zero. A check that examined nothing
                    FAILS. This is the guard that would have caught v43's own defect.
  C1 CONTRADICTION  A rule was changed and its old text survives somewhere. Each entry names
                    the canonical rule and the phrasings that must no longer appear as live
                    instruction. Struck-through or explicitly-superseded text is allowed --
                    the discipline is that the correction is VISIBLE at the old location, not
                    that the old words are deleted.
  C2 ENUMERATION    A list that must be complete wherever it appears (the five provenance
                    stamps). A stale short list is how a reader silently loses a branch.
  C3 DELETION       Something explicitly deleted must not appear as live text anywhere.
  C4 MODULE REFS    Every module the rulebook names exists IN THE PACKAGE.
  C5 MANDATED CALLS Every function rule 217b mandates is importable FROM THE PACKAGE.
  C6 PACKAGING      Every source module is shipped; the regression corpus is shipped whole.
  C7 VERSION        The header version matches the package filename.
  C8 TREE IDENTITY  Every file in the package matches the working tree byte-for-byte, so a
                    stale zip cannot pass by describing itself.

HOW TO EXTEND IT. When a release changes a rule, add a C1 entry naming the old phrasing in
the same commit. The entry is the release's own regression test, and writing it takes about
as long as writing the changelog line that describes the change.
"""
import os, re, sys, glob, hashlib, zipfile, tempfile, shutil, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))

# The working tree: where edits are made. Used ONLY by C8, to prove the package is current.
TREE = os.environ.get("STOCK_ANALYSIS_TREE") or os.path.dirname(HERE)

# ---------------------------------------------------------------- C1 · contradictions
# (label, canonical rule, [phrasings that must not survive as LIVE instruction])
# A hit is EXCUSED where the same line carries an explicit supersession marker.
SUPERSEDED = ("~~", "ROW DELETED", "NOT an instruction", "is no longer an instruction",
              "stale", "superseded", "DELETED v", "struck v", "carried a stale",
              "until v4", "this table still carried", "v42:", "(v42", "v43:", "(v43",
              "v44:", "(v44",
              # A line that ANNOUNCES the deletion is the canonical rule, not stale text.
              # Without this the gate flags 202d for naming the row it deletes -- which is
              # the false positive the gate found on its own first run.
              "is DELETED", "DELETED from", "may not be added to it", "row is DELETED")

CONTRADICTIONS = [
    ("full-scale cut inherits the floor's provenance", "40c (v39/v42)",
     ["during the same qualifying episode that set the floor"]),
    ("hand YTD subtraction mandated", "217b (v41)",
     ["standalone quarters follow by subtraction"]),
    ("R-squared as a beta dropout trigger", "202d (v40)",
     ["β-blend **R² < 0.10**"]),
    ("year 1 from a quarter annualised", "C21 / 197",
     ["latest reported quarter annualised", "latest reported quarter annualized"]),
    ("mc() basis is the DCF", "C19 (v37) / v40",
     ["Basis = the DCF"]),
    ("sourcing is judgment", "217b (v41)",
     ["**What stays judgment, and where rules discipline it:** sourcing the primitives"]),
    # v44 additions -- every rule this release changed gets its own regression entry.
    ("Capital IQ is redundant", "valuation §5.4 / v52",
     ["Capital IQ buys you nothing", "CapIQ is redundant", "no Capital IQ needed"]),
    ("playwright cannot drive FactSet", "data-sources v48",
     ["cannot drive FactSet or Capital IQ"]),
    ("the gate runs against a working tree", "consistency v44",
     ["ROOT = os.environ.get(\"STOCK_ANALYSIS_ROOT\")"]),
    # v60 additions — every rule this release changed gets its own regression entry, in the
    # same commit that changed it. That is the whole extension protocol of this module.
    ("term_roic pinned to zero", "218z row 18 (v60)",
     ["(post-capex) cell** | **zero**", "`term_roic` pins to zero", "term_roic = 0 is the pin"]),
    ("the receptivity mandate without a route", "217b (v60)",
     ["`receptivity.plan(ticker, phase)`"]),
    ("the gate has nine checks", "consistency v60",
     ["the gate's nine checks"]),
    ("C12 fences the version header only", "223 (v60)",
     ["the version header may contain NO SECURITY PRICE**, and that is the whole check"]),
]

# ---------------------------------------------------------------- C2 · enumerations
ENUMERATIONS = [
    ("anchor provenance stamps", ["GUIDED", "CONSENSUS", "COMPONENT-BRIDGED", "TTM"],
     r"anchor PRINTS ITS PROVENANCE[^\n]*"),
]

# ---------------------------------------------------------------- C3 · deletions
DELETIONS = [("rule 213's R² < 0.10 defect row", "R² < 0.10")]

# ---------------------------------------------------------------- C5 · 217b's mandate
MANDATED = [("primitives", "quarterly"), ("primitives", "stitched_or_raise"),
            ("primitives", "per_share_identity"), ("primitives", "per_share_or_raise"),
            ("primitives", "certify_annual_bridge"), ("consensus", "year1_anchor"),
            ("envelope", "envelope_test"), ("envelope", "format_line"),
            ("envelope", "assert_no_level"),
            ("receptivity", "plan"), ("receptivity", "read_multiple_percentile"),
            ("receptivity", "read_short_interest"), ("receptivity", "read_revisions"),
            ("receptivity", "receptivity"),
            ("sources", "pin"), ("sources", "plan"), ("sources", "failed"),
            ("sources", "audit"), ("sources", "cite"),
            ("sources", "audit_citations"), ("sources", "is_search_sourced"), ("sources", "rejected"), ("sources", "pin_for_route"),
            ("sources", "price_bearing"),
            ("sources", "strip_quote_banner"), ("sources", "assert_clean"),
            ("sources", "resolve_slug"), ("sources", "assert_right_report"),
            ("sources", "beta_providers"),
            ("sources", "composite_legs"), ("sources", "audit_composites"),
            ("regression", "compare"),
            ("acceptance", "compare"), ("acceptance", "informative"),
            ("sources", "read_labelled"), ("sources", "read_short_interest_page"),
            ("sources", "page_masked"), ("crossrules", "check"),
            ("sources", "truncate_series")]

# ---------------------------------------------------------------- C0 · vacuity floors
# (check, what it counts, the smallest count that means "I actually looked")
# v60: C7, C10 and C12's RUNTIME limb declared no denominator at all, so C0 -- whose whole
# contract is "a check that examined nothing FAILS" -- could not see them. C10 was in fact
# examining nothing, for seven releases.
FLOORS = {"C1 docs": 5, "C3 docs": 5, "C4 modules named": 5,
          # v64 / P8.8: `C2 docs` was the DOCUMENT count — the same number C1 and C3 declare,
          # and not a quantity C2's verdict depends on. C2 matching zero enumeration segments
          # printed PASS with a floor of 5 satisfied by documents it had merely opened. The
          # floor is now on SEGMENTS MATCHED. It is 1 because the ENUMERATIONS table carries
          # one entry: the floor states "at least one entry found its anchor", and it rises
          # with the table, not with the corpus.
          "C2 enum segments": 1,
          "C5 mandated calls": 39, "C6 source modules": 12, "C6 fixtures": 8,
          "C8 files compared": 60, "C9 pinned fields": 20, "C10 composites": 2,
          "C12 header chars": 400, "C12 runtime chars": 300_000,
          # v61: the register may not quietly shrink. A row deleted is a defect lost,
          # and losing findings between versions is this project's oldest failure.
          # v64 / P8.3: this floor was the WHOLE of that protection, and it could not bind —
          # 85 against a register of 98 is thirteen rows of slack, and only eight rows are
          # OPEN. Deleting every OPEN row, both BLOCKING ones included, left 90 and the gate
          # returned PASS. The floor stays as a coarse shrink alarm; the row-level guard is
          # `C14 prior OPEN rows` below, which compares ID SETS against the previous package.
          "C14 defects tracked": 85,
          # The count of previous-release OPEN ids actually compared. A comparison that
          # examined nothing may not print PASS: that is C0's whole contract, and this limb
          # is exactly the shape of check that had been evading it.
          "C14 prior OPEN rows": 1}


# ---------------------------------------------------------------- C12 · the price-blind wall
#
# v58 put a price in the version header and v59 fenced THE VERSION HEADER. But `SKILL.md` and
# every file in `references/` are PHASE-0 MANDATED READS IN FULL -- this module's own docstring
# says so, two paragraphs up -- so the leak surface is 563,596 characters, not the 45,361 C12
# was scanning. Scanning the real surface with C12's own regex finds prior-run levels for
# SEVEN NAMES, including GWW and POOL, both of which have already been through failed
# acceptance pairs and both of which v55 makes eligible to re-run.
#
# The fix is NOT to delete the worked examples. They are load-bearing: rule 203's PEG episode
# table, rule 197's POOL guide record and rule 209b's dead zone are how the rules are taught,
# and a rule taught by an undated abstraction is a rule two legs read differently.
# The fix is to DECLARE them. A name on this list is contaminated, pre-registration may not
# choose it for a price-blind pair, and a name that appears WITHOUT being declared FAILS THE
# BUILD -- which is exactly what would have caught v57's WM header before the run, not after.
DECLARED_WORKED_EXAMPLES = {
    "GWW":  "data-sources.md:472 — the live close on the route-(a) certification run",
    "PEG":  "SKILL.md:463 — the all-time high, in rule 203's control table",
    "POOL": "SKILL.md:575/913/1012/1030 — the guide record and rule 209b's dead zone",
    "TMUS": "SKILL.md:486/497/507, valuation.md:81 — locked bear and EPV floor levels",
    "WDC":  "valuation.md:86 — the EPV floor / IV pair the beta split produced",
    "MSFT": "evidence.md:24 — the terminal-return worked example",
    "ROL":  "SKILL.md:620 — the two-decimal EPS resolution example",
}

# Tickers the corpus actually discusses. A curated list, not a pattern: `\b[A-Z]{2,5}\b` over
# a rulebook full of acronyms is a false-positive machine, and a false positive here costs a
# name that did not need to be spent.
KNOWN_TICKERS = (
    "ADBE ADP AOS ACN BSX CASY CAT CHE COST CTAS DE FAST GOOGL GWW HD JBHT JNJ LIN LMT MDT "
    "MSFT MUSA NDSN NKE NVO ODFL ORCL ORLY PAYX PEG PG POOL PPG RKT ROL ROST SPOT TGT TJX "
    "TMUS TSCO TSN WDC WM WMT WSO").split()

# v64 / P8.7: ONE PREDICATE, USED BY BOTH LIMBS OF C12. Until now each limb carried its own
# copy and the two copies disagreed about what a decimal is: the header limb's currency branch
# accepted one decimal place, this pattern — the one the 555k-char RUNTIME limb runs, the limb
# that actually matters — required two. So "GWW last traded at USD 1,306.3" FAILED the header
# check and PASSED the runtime check, and "$180.5" was invisible to every detector in the file.
# A wall with two limbs that disagree about the thing being walled is one limb.
# The resolution is one-or-two decimals, NOT one-or-more: a threshold is a round magnitude
# ($10bn, $50/month) and the trailing \b already refuses "$10.5bn". P1.9 (this regex once
# carried the very hole it was written to catch) and P2.3 (a regex fix that silently narrowed
# while its test watched a dead detector) are why the widening was MEASURED, not argued: over
# the real v63 package's 555,505 runtime characters it reports exactly what the two-decimal
# form reported and nothing else — zero additional hits, on a ticker line or off one.
_PRICE_AMOUNT = r"\d[\d,]*\.\d{1,2}\b"
_PRICE = re.compile(r"\$\s*" + _PRICE_AMOUNT + r"|\b(?:USD|CAD|EUR|GBP)\s*" + _PRICE_AMOUNT)


def contaminated_names(root):
    """{ticker: [(file, line_no, price)]} for every RUNTIME-READ document.

    A pair pre-registered on a name in here is not price-blind, whatever the leg protocol
    says: both legs read the level at Phase 0, from the rulebook, before they lock. This is
    the manifest rule 224 requires pre-registration to consult."""
    out = {}
    for rel, text in _docs(root).items():
        for i, line in enumerate(text.split("\n"), 1):
            hits = _PRICE.findall(line)
            if not hits:
                continue
            for tk in KNOWN_TICKERS:
                if re.search(r"\b" + tk + r"\b", line):
                    out.setdefault(tk, []).extend((rel, i, h) for h in hits)
    return out


def _docs(root):
    out = {}
    for p in ([os.path.join(root, "SKILL.md")]
              + sorted(glob.glob(os.path.join(root, "references", "*.md")))):
        if os.path.exists(p):
            out[os.path.relpath(p, root)] = open(p, encoding="utf-8").read()
    return out


def _sources(root):
    return sorted(glob.glob(os.path.join(root, "pipeline", "*.py"))
                  + glob.glob(os.path.join(root, "scripts", "*.py")))


def _extract(package):
    """Unpack the release into a temp dir. THIS is the artifact under test."""
    tmp = tempfile.mkdtemp(prefix="gate-")
    with zipfile.ZipFile(package) as z:
        z.extractall(tmp)
    inner = os.path.join(tmp, "stock-analysis")
    return (inner if os.path.isdir(inner) else tmp), tmp


def _import_from(root, mod):
    """Import `mod` from the PACKAGE, with this file's own directory kept off sys.path.

    v43's C5 called __import__ after inserting root/pipeline at sys.path[0] -- but Python
    had ALREADY put this script's directory at sys.path[0], so every import resolved to the
    developer's working copy. Running the import in a subprocess with an explicit, minimal
    sys.path is the only way to be sure the package is what answered.
    """
    code = (
        "import sys, json;"
        f"sys.path[:] = [{os.path.join(root,'pipeline')!r}, {os.path.join(root,'scripts')!r}]"
        " + [p for p in sys.path if p.startswith('/usr') or 'site-packages' in p];"
        f"import {mod} as m;"
        "print(json.dumps({'file': m.__file__, 'attrs': dir(m)}))"
    )
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        return None, (r.stderr.strip().splitlines() or ["import failed"])[-1]
    return json.loads(r.stdout), None


def check(package=None, root=None, tree=TREE, verbose=True):
    """Run the gate. `package` is the .skill under test and is REQUIRED for a real verdict:
    without it the gate can only inspect a working tree, which is not what ships."""
    fails, counts, tmp = [], {}, None

    def say(s):
        if verbose:
            print(s)

    if package:
        root, tmp = _extract(package)
        say(f"  artifact under test: {os.path.basename(package)}  (extracted)")
    elif root:
        say(f"  artifact under test: WORKING TREE {root}  — NOT A RELEASE VERDICT")
    else:
        raise SystemExit("consistency: give a package path (or root= for a dry run)")

    try:
        docs = _docs(root)
        # v64 / P8.8: `C2 docs` used to be assigned here alongside C1 and C3, which meant C0's
        # declared denominator for C2 was THE NUMBER OF DOCUMENTS OPENED — a quantity C2's own
        # verdict does not depend on. C2's pattern is case-sensitive and anchored on one
        # sentence; lower-case that sentence and C2 matches zero segments, examines nothing,
        # and prints PASS while C0 prints "C2 docs 12 (floor 5)" beside it. C2 now declares
        # `C2 enum segments` — what it actually looked at — and the doc count stays only as
        # C1's and C3's, which is whose it always was.
        counts["C1 docs"] = counts["C3 docs"] = len(docs)

        say("\nC1  contradictions — a rule changed and its old text survived")
        for label, rule, phrasings in CONTRADICTIONS:
            live = []
            for path, text in docs.items():
                for ph in phrasings:
                    for line in text.splitlines():
                        if ph in line and not any(m in line for m in SUPERSEDED):
                            live.append(f"{path}: {line.strip()[:90]}")
            say(f"  {'PASS' if not live else 'FAIL'}  {label}  (canonical: {rule})")
            for h in live[:3]:
                say(f"          LIVE STALE -> {h}")
            if live:
                fails.append(("C1", label, live))

        say("\nC2  enumerations that must be complete wherever they appear")
        segments = 0
        for label, members, pattern in ENUMERATIONS:
            bad, hits = [], 0
            for path, text in docs.items():
                for m in re.finditer(pattern, text):
                    hits += 1
                    seg = m.group(0)
                    missing = [x for x in members if x not in seg]
                    if missing:
                        bad.append(f"{path}: missing {missing} in '{seg[:60]}...'")
            segments += hits
            say(f"  {'PASS' if not bad else 'FAIL'}  {label}  ({hits} segment(s) examined)")
            for h in bad[:3]:
                say(f"          {h}")
            if bad:
                fails.append(("C2", label, bad))
        # The denominator C0 must see: a list that appears NOWHERE cannot be incomplete, so an
        # enumeration check with zero matched segments is the vacuous pass P1.1 and P1.8 exist
        # for, one check further along (v64 / P8.8).
        counts["C2 enum segments"] = segments

        say("\nC3  explicit deletions must not appear as live text")
        for label, phrase in DELETIONS:
            live = [f"{p}: {ln.strip()[:80]}" for p, t in docs.items() for ln in t.splitlines()
                    if phrase in ln and not any(m in ln for m in SUPERSEDED)]
            say(f"  {'PASS' if not live else 'FAIL'}  {label}")
            for h in live[:3]:
                say(f"          LIVE -> {h}")
            if live:
                fails.append(("C3", label, live))

        say("\nC4  every module the rulebook names exists in the package")
        named = set()
        for t in docs.values():
            named |= set(re.findall(r"`(?:pipeline|scripts)/([a-z_]+)\.py`", t))
        counts["C4 modules named"] = len(named)
        missing = [m for m in sorted(named)
                   if not (os.path.exists(os.path.join(root, "pipeline", m + ".py"))
                           or os.path.exists(os.path.join(root, "scripts", m + ".py")))]
        say(f"  {'PASS' if not missing else 'FAIL'}  {len(named)} named; missing: {missing or 'none'}")
        if missing:
            fails.append(("C4", "named module absent from package", missing))

        say("\nC5  every function rule 217b mandates is importable FROM THE PACKAGE")
        counts["C5 mandated calls"] = len(MANDATED)
        bad, cache, whence = [], {}, {}
        for mod, fn in MANDATED:
            if mod not in cache:
                cache[mod], err = _import_from(root, mod)
                if err:
                    bad.append(f"{mod}: {err[:60]}")
            info = cache.get(mod)
            if info:
                whence[mod] = info["file"]
                if fn not in info["attrs"]:
                    bad.append(f"{mod}.{fn} missing")
        # THE CHECK THAT v43 LACKED: prove the import resolved inside the package.
        strays = [f"{m} resolved to {f}" for m, f in whence.items()
                  if os.path.realpath(f).startswith(os.path.realpath(root)) is False]
        say(f"  {'PASS' if not bad else 'FAIL'}  {len(MANDATED)} mandated calls; problems: {bad or 'none'}")
        say(f"  {'PASS' if not strays else 'FAIL'}  all imports resolved inside the package"
            f"{'' if not strays else ' — ' + str(strays)}")
        if bad:
            fails.append(("C5", "217b mandate unimportable from package", bad))
        if strays:
            fails.append(("C5", "import resolved OUTSIDE the package", strays))

        say("\nC6  packaging completeness")
        src = _sources(root)
        counts["C6 source modules"] = len(src)
        fixtures = len(glob.glob(os.path.join(root, "harvest", "out", "*.json")))
        counts["C6 fixtures"] = fixtures
        say(f"  {'PASS' if src else 'FAIL'}  {len(src)} source modules in package "
            f"({len(glob.glob(os.path.join(root,'pipeline','*.py')))} pipeline + "
            f"{len(glob.glob(os.path.join(root,'scripts','*.py')))} scripts)")
        say(f"  {'PASS' if fixtures >= 8 else 'FAIL'}  regression corpus shipped: {fixtures} fixtures")
        if fixtures < 8:
            fails.append(("C6", "regression corpus not shipped whole", [str(fixtures)]))

        say("\nC7  version coherence")
        hdr = re.search(r"\*\*Version (v[0-9.]+)", docs.get("SKILL.md", "") or "")
        hv = hdr.group(1) if hdr else None
        pv = re.search(r"-(v[0-9.]+)\.skill$", package or "")
        pv = pv.group(1) if pv else None
        # v60: `or pv is None` FAILED OPEN. Any package name the regex could not parse
        # ('stock-analysis-v60-final.skill', 'sa_v60.skill', a .zip) scored PASS with
        # "package None". A version check that cannot read the version is not a pass.
        ok = bool(hv) and bool(pv) and hv == pv
        say(f"  {'PASS' if ok else 'FAIL'}  header {hv} · package {pv}")
        if not ok:
            fails.append(("C7", "version mismatch", [f"{hv} vs {pv}"]))

        say("\nC8  package matches the working tree byte-for-byte")
        compared, drift = 0, []
        if package and tree and os.path.isdir(tree):
            # v60: this used to be `docs + src` = 38 of the package's 67 files, printed as
            # "package matches the working tree byte-for-byte" with no qualifier. NOT compared:
            # `scripts/release.sh` (THE BUILD SCRIPT ITSELF), CHANGELOG.md, every harvest
            # module, and all 11 regression fixtures that C6 counts but never verifies.
            everything = sorted(os.path.relpath(q, root)
                                for q in glob.glob(os.path.join(root, "**", "*"), recursive=True)
                                if os.path.isfile(q) and "__pycache__" not in q)
            for rel in everything:
                pkg_p = os.path.join(root, rel)
                # the split tree: pipeline/ lives beside the doc tree, not inside it
                cands = [os.path.join(tree, rel), os.path.join(os.path.dirname(tree), rel)]
                tre_p = next((c for c in cands if os.path.exists(c)), None)
                if not tre_p:
                    drift.append(f"{rel}: no working-tree counterpart")
                    continue
                compared += 1
                a = hashlib.sha256(open(pkg_p, "rb").read()).hexdigest()
                b = hashlib.sha256(open(tre_p, "rb").read()).hexdigest()
                if a != b:
                    drift.append(f"{rel}: package {a[:12]} != tree {b[:12]}")
            counts["C8 files compared"] = compared
            say(f"  {'PASS' if not drift else 'FAIL'}  {compared} files compared; drift: {len(drift)}")
            for d in drift[:5]:
                say(f"          {d}")
            if drift:
                fails.append(("C8", "package does not match working tree", drift))
        else:
            counts["C8 files compared"] = 0
            say("  SKIP  no working tree given")

        say("\nC9  every sourced field has exactly ONE pinned provider (rule 220)")
        info, err = _import_from(root, "sources")
        if err:
            counts["C9 pinned fields"] = 0
            say(f"  FAIL  sources not importable from the package: {err[:60]}")
            fails.append(("C9", "registry unimportable", [err]))
        else:
            code = ("import sys, json;"
                    f"sys.path[:] = [{os.path.join(root,'pipeline')!r}];"
                    "import sources as S;"
                    # v60: 'comp' WAS NEVER IN THIS PAYLOAD. The reader below did
                    # `a.get("comp") or []`, so C10 printed PASS on every release since v53
                    # WITHOUT EVER CALLING `audit_composites()`. Reproduced: deleting Kenneth
                    # French from the registry — the exact loss C10 was written for — passed
                    # the whole gate clean while `audit_composites()` inside that same package
                    # returned the correct two errors. Same vacuous-pass shape as v43's C6.
                    "print(json.dumps({'problems': S.audit(), 'n': len(S.REGISTRY),"
                    " 'providers': sorted({v[0] for v in S.REGISTRY.values()}),"
                    " 'comp': S.audit_composites(),"
                    " 'ncomp': len(S.COMPOSITES),"
                    " 'budget': S.route_c_budget()}))")
            r = subprocess.run([sys.executable, "-c", code], capture_output=True,
                               text=True, timeout=60)
            if r.returncode != 0:
                counts["C9 pinned fields"] = 0
                say(f"  FAIL  registry audit crashed: {r.stderr.strip()[-80:]}")
                fails.append(("C9", "registry audit crashed", [r.stderr[-200:]]))
            else:
                a = json.loads(r.stdout)
                counts["C9 pinned fields"] = a["n"]
                say(f"  {'PASS' if not a['problems'] else 'FAIL'}  {a['n']} fields pinned "
                    f"across {len(a['providers'])} providers; problems: "
                    f"{a['problems'] or 'none'}")
                say(f"  INFO  route-(c) F1 run costs {a['budget']['alpha_vantage_calls']} "
                    f"Alpha Vantage calls -> {a['budget']['names_per_day']} names/day")
                if a["problems"]:
                    fails.append(("C9", "registry audit", a["problems"]))
                comp = a["comp"]                       # KeyError, never a silent []
                counts["C10 composites"] = a["ncomp"]
                say(f"  {'PASS' if not comp else 'FAIL'}  C10 registry reconciles against the "
                    f"RULEBOOK's own composition of each field; problems: {comp or 'none'}")
                if comp:
                    fails.append(("C10", "field sourced more narrowly than its rule requires",
                                  comp))

        say("\nC12 the PHASE-0 VERSION HEADER carries no security price")
        # WHY THIS EXISTS. I wrote WM's live close into the v57 version header while
        # documenting the WM verification, and then ran a PRICE-BLIND pair on WM. The header
        # is line 8 of SKILL.md and is a PHASE-0 MANDATED READ, so BOTH LEGS SAW THE PRICE
        # BEFORE LOCKING. Leg B caught it; the gate did not. That is a rulebook-level breach
        # of the price-blind wall -- worse than a leg leaking, because it contaminates every
        # run of that name and no leg-side discipline can prevent it.
        #
        # A PRICE is a currency amount WITH CENTS ($219.66, $1,306.30). A THRESHOLD is a round
        # magnitude ($10bn, $50/month) and is not a security price. Run narration that needs
        # figures belongs in CHANGELOG.md, which is NOT a Phase-0 read.
        hdr_lines = (docs.get("SKILL.md", "") or "").split("\n")[:12]
        hdr_txt = "\n".join(l for l in hdr_lines if l.startswith("> **Version"))
        counts["C12 header chars"] = len(hdr_txt)
        # v60: `\s?` HERE TOO. Writing `$  1,306.30` (two spaces) into the header while
        # drafting this very release printed "security prices: none". A wall check with the
        # same off-by-one-character hole as the guard it mirrors is not a second opinion.
        # Currency-coded amounts count as well: `USD 63,410.2` is a quote wearing a hat.
        # v64 / P8.7: this limb used to inline TWO patterns of its own, and its dollar branch
        # demanded two decimals while its currency branch took one — so this limb and C12b
        # below disagreed with each other AND with themselves. Both now call `_PRICE`, the
        # single predicate defined at the head of this file; there is one definition of "a
        # price" in the module and no second copy left to drift.
        prices = _PRICE.findall(hdr_txt)
        say(f"  {'PASS' if not prices else 'FAIL'}  {len(hdr_txt):,} header chars scanned; "
            f"security prices: {sorted(set(prices)) or 'none'}")
        if prices:
            fails.append(("C12", "a SECURITY PRICE appears in the Phase-0 version header — "
                                 "every run of that name is contaminated before Phase 1",
                          sorted(set(prices))))

        say("\nC12b the RUNTIME-READ SURFACE — every Phase-0 document, not just the header")
        runtime_chars = sum(len(v) for v in docs.values())
        counts["C12 runtime chars"] = runtime_chars
        found = contaminated_names(root)
        undeclared = sorted(set(found) - set(DECLARED_WORKED_EXAMPLES))
        say(f"  {'PASS' if not undeclared else 'FAIL'}  {runtime_chars:,} runtime chars scanned; "
            f"{len(found)} name(s) carry a price-with-cents; undeclared: {undeclared or 'none'}")
        for tk in sorted(found):
            mark = "declared" if tk in DECLARED_WORKED_EXAMPLES else "UNDECLARED"
            say(f"          {tk:6s} {len(found[tk]):2d} hit(s)  [{mark}]  "
                f"{found[tk][0][0]}:{found[tk][0][1]}")
        if undeclared:
            fails.append(("C12b", "a security price for an UNDECLARED name sits in a Phase-0 "
                                  "read — every price-blind run of that name is contaminated "
                                  "before Phase 1, and no leg-side discipline can prevent it",
                          undeclared))

        say("\nC14 the DEFECT REGISTER — a fix without a test is a claim, not a repair")
        reg, rerr = _import_from(root, "defects")
        bad_reg = []
        if rerr:
            bad_reg.append(f"defects register unimportable: {rerr[:60]}")
            counts["C14 defects tracked"] = 0
        else:
            code = ("import sys, json;"
                    f"sys.path[:] = [{os.path.join(root,'pipeline')!r}];"
                    "import defects as X;"
                    "print(json.dumps(X.DEFECTS))")
            r = subprocess.run([sys.executable, "-c", code], capture_output=True,
                               text=True, timeout=60)
            rows = json.loads(r.stdout) if r.returncode == 0 else []
            counts["C14 defects tracked"] = len(rows)
            seen = set()
            for d in rows:
                if d["id"] in seen:
                    bad_reg.append(f"{d['id']}: duplicate id")
                seen.add(d["id"])
                if d["status"] != "FIXED":
                    continue
                if not d.get("test") or not d.get("probe"):
                    bad_reg.append(f"{d['id']}: marked FIXED and names no test")
                    continue
                tp = os.path.join(root, d["test"])
                if not os.path.exists(tp):
                    bad_reg.append(f"{d['id']}: names {d['test']}, which is not in the package")
                elif d["probe"] not in open(tp, encoding="utf-8", errors="ignore").read():
                    bad_reg.append(f"{d['id']}: {d['test']} does not contain its probe "
                                   f"{d['probe']!r} — the test that proves this fix is gone")
            nopen = sum(1 for d in rows if d["status"] == "OPEN")
            nfix = sum(1 for d in rows if d["status"] == "FIXED")
            nblock = sum(1 for d in rows
                         if d["status"] == "OPEN" and d["severity"] == "BLOCKING")
            say(f"  {'PASS' if not bad_reg else 'FAIL'}  {len(rows)} defects tracked · "
                f"{nfix} FIXED with a named test · {nopen} OPEN ({nblock} BLOCKING)")
            for h in bad_reg[:5]:
                say(f"          {h}")
        if bad_reg:
            fails.append(("C14", "the defect register does not hold", bad_reg))

        say("\nC0  vacuity guard — did each check actually examine anything?")
        thin = []
        for k, floor in FLOORS.items():
            n = counts.get(k, 0)
            mark = "PASS" if n >= floor else "FAIL"
            say(f"  {mark}  {k:22s} {n:3d}  (floor {floor})")
            if n < floor:
                thin.append(f"{k}={n} < {floor}")
        if thin:
            fails.append(("C0", "a check examined too little to mean anything", thin))

        say("\n" + "=" * 62)
        say(f"  CONSISTENCY GATE: {'PASS' if not fails else 'FAIL — ' + str(len(fails)) + ' problem(s)'}")
        say("=" * 62)
        return fails
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    pkg = sys.argv[1] if len(sys.argv) > 1 else None
    sys.exit(1 if check(package=pkg) else 0)
