"""
pipeline/regression.py — C11, THE RELEASE-OVER-RELEASE LOSS DETECTOR (v54).

WHY THIS EXISTS. The owner asked, twice in one session, what had happened to a data source he
remembered — Capital IQ's leg of the beta average, then Kenneth French's leg of the industry
beta. Both times he was right. Both times I had dropped it. Both times he caught it, not a gate.

So he asked the obvious next question: what ELSE has been lost across fifty-odd releases?

THE ANSWER, from a mechanical diff of v29 through v53 (SKILL.md + references/, changelog
excluded because it narrates history rather than instructing):

  * numbered rules lost .................. NONE  (v53 carries 44)
  * C-clauses lost ....................... NONE  (v53 carries 21)
  * backticked callables lost ............ NONE
  * external data sources/domains lost ... NONE
  * python functions lost ................ TWO, both `drawdowns` move-base-rate machinery,
                                           removed DELIBERATELY in v30 with the reasoning
                                           still carried at the deletion site in v53
  * factor structure ..................... 0.70E + 0.30Q since v33, unchanged; R/M/S mention
                                           counts frozen at 4/7/6 since v34
  * rulebook size ........................ grew monotonically, 344k -> 550k chars

**THE RULEBOOK NEVER LOST ANYTHING.** Kenneth French, Capital IQ, Damodaran and
`ff_industry_beta` are all still in v53's live text — 3, 28, 36 and 5 occurrences.

WHAT ACTUALLY BROKE was `pipeline/sources.py`, which I created in v45: a NEW derived artifact
that failed to mirror a rulebook that was itself intact. That is a much narrower fault than
"fifty versions of erosion", and it is the fault C10 now catches.

But the audit itself should not have needed asking for. C11 makes it automatic: every release
is diffed against its predecessor, and ANY disappearance fails the build unless the new package
carries an explicit deletion marker naming it — the same discipline C1 applies to changed rules.
The `drawdowns` case is the model: the functions are gone and the paragraph explaining why is
still sitting where they used to be.
"""
import re, os, ast, glob, zipfile, tempfile, shutil

# A loss is EXCUSED where the new package explains it at the site. Same shape as C1's SUPERSEDED.
SHRINK_MARKERS = ("DECLARED SHRINK OF THE LIVE RULEBOOK",)

# v64 / P8.23: THE SHRINK TRIGGER WAS A BARE RATIO (0.98) AGAINST A CORPUS THAT GROWS EVERY
# RELEASE, so the quantity of live rulebook that could vanish unreported grew with the rulebook:
# 6.9k characters at v29's 344k, 11,110 characters at v63's 555k. A v63 rebuilt with 10,900
# contiguous characters deleted -- one third of references/research.md -- returned PROBLEMS: []
# and printed the loss as an ordinary receipt line at 1.96%, inside the deadband. The named-token
# limbs cannot cover for it: deleted prose that repeats no rule number, callable, module ref or
# registry key surviving nowhere else is invisible to every other limb here. The trigger is now
# ABSOLUTE **or** relative, whichever binds first, so the tolerance stops tracking the corpus.
SHRINK_ABS_CHARS = 2000
SHRINK_REL = 0.005

DELETION_MARKERS = ("was REMOVED", "is DELETED", "are DELETED", "was DELETED", "DELETED —",
                    "ROW DELETED", "struck v", "SUPERSEDED", "no longer", "retired")

# The trailing class includes the POSSESSIVE. `**rule 211b's**` is a citation form the
# rulebook uses and the v61 draft of this pattern missed it — caught by its own test.
_RULE_BASE = re.compile(r"\*\*(?:rule\s+)?(\d{2,3}[a-z]?)([\.\s\(,—\*'’][^\n]{0,14})", re.I)
_RULE_QTY = re.compile(r"^[\.\s]*(?:\d|of\b|pp\b|%|files\b|chars\b|characters\b|names\b|"
                       r"minutes\b|min\b|calls\b|entries\b|rows\b|checks\b|defects\b|"
                       r"quarters\b|guides\b|hits\b|seconds\b|bp\b|basis\b|per\b|out\b)", re.I)


def _rule_tokens(text):
    """Bolded numbers that are RULE CITATIONS, not quantities. See P7.7 at the PATTERNS site."""
    keep = set()
    for m in _RULE_BASE.finditer(text):
        if not _RULE_QTY.match(m.group(2)):
            keep.add(m.group(1))
    return keep


PATTERNS = {
    # The trailing class MUST include `*`. A rule written `**202d**` — number inside the bold
    # markers, which the rulebook does in places — was invisible to this pattern, so such a
    # rule could have been deleted without C11 ever seeing it. Found by the fixture.
    # v60: uppercase-only with no re.I meant `**rule 209b**` -- the rulebook's own
    # lower-case prose form -- was NOT among the numbers C11 can see. 209b could have
    # been deleted in v60 with nothing reported.
    # v61 / P7.7: THIS PATTERN CANNOT TELL A RULE NUMBER FROM A BOLDED QUANTITY. It blocked
    # the v61 release by reporting rules '38' and '52' as lost, when what had actually gone
    # was the v60 header's "**38 of 67 files**" and "**52.8pp**". A gate that cries wolf on
    # every release whose narration bolds a figure is a gate people learn to bypass, so the
    # extractor now drops a token whose EVERY occurrence sits in a quantity context. A real
    # rule is always cited somewhere without a unit after it. Verified across v60 -> v61:
    # zero real rules lost, '38' and '52' gone, '213' and '211b' kept.
    "numbered rule": _rule_tokens,
    "C-clause":      r"\b(C\d{1,2})\b",
    "callable":      r"`([a-z_]+\.[a-z_0-9]+)\(",
    "data source":   r"\b([a-z0-9\-]+\.(?:com|org|edu|gov))\b",
    # v60. C11 COULD NOT SEE ITS OWN MODULE VANISH. Replacing the v59 version header dropped
    # `pipeline/regression.py` and `pipeline/test_identity.py` from the rulebook entirely --
    # C4 counted 17 named modules and then 15 -- and no pattern here was watching. C4 checks
    # that a NAMED module EXISTS; nothing checked that an existing module is still NAMED.
    "module ref":    r"`(?:pipeline|scripts)/([a-z_]+)\.py`",
}


def _open(pkg):
    tmp = tempfile.mkdtemp(prefix="reg-")
    with zipfile.ZipFile(pkg) as z:
        z.extractall(tmp)
    inner = os.path.join(tmp, "stock-analysis")
    return (inner if os.path.isdir(inner) else tmp), tmp


def _docs(root):
    """The LIVE rulebook. CHANGELOG is excluded on purpose: it narrates what a release did,
    so a rule named only there is a historical record, not an instruction."""
    return "\n".join(open(p, encoding="utf-8", errors="ignore").read()
                     for p in glob.glob(root + "/**/*.md", recursive=True)
                     if "CHANGELOG" not in os.path.basename(p))


def _all_text(root):
    return "\n".join(open(p, encoding="utf-8", errors="ignore").read()
                     for p in glob.glob(root + "/**/*", recursive=True)
                     if os.path.isfile(p) and p.endswith((".md", ".py")))


REGISTRY_DICTS = ("PROVIDERS", "REGISTRY", "COMPOSITES", "ROUTE_A_OVERRIDES",
                  "ROUTE_A_REQUESTS", "CERTIFIED_SLUGS", "SLUG_TRAPS", "REJECTED", "PAGE_MASKED")


def _registry_keys(root):
    """Every literal key of every pinned registry dict, as `DICT.key`.

    A dropped provider is a dict entry disappearing. `_funcs` sees `def`s and PATTERNS see
    markdown; neither could see Kenneth French leave `PROVIDERS`."""
    out = set()
    for p in glob.glob(root + "/**/*.py", recursive=True):
        if os.path.basename(p).startswith("test_"):
            continue
        try:
            tree = ast.parse(open(p, encoding="utf-8", errors="ignore").read())
        except Exception:
            continue
        for n in ast.walk(tree):
            if not isinstance(n, ast.Assign):
                continue
            names = [x.id for x in n.targets if isinstance(x, ast.Name)]
            for nm in names:
                if nm not in REGISTRY_DICTS:
                    continue
                v = n.value
                if isinstance(v, ast.Dict):
                    for k in v.keys:
                        if isinstance(k, ast.Constant) and isinstance(k.value, str):
                            out.add(f"{nm}.{k.value}")
                elif isinstance(v, ast.Set):
                    for e in v.elts:
                        if isinstance(e, ast.Constant) and isinstance(e.value, str):
                            out.add(f"{nm}.{e.value}")
    return out


def _funcs(root):
    out = set()
    for p in glob.glob(root + "/**/*.py", recursive=True):
        if os.path.basename(p).startswith("test_"):
            continue
        try:
            tree = ast.parse(open(p, encoding="utf-8", errors="ignore").read())
        except Exception:
            continue
        mod = os.path.basename(p)[:-3]
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_"):
                out.add(f"{mod}.{n.name}")
    return out


def compare(new_pkg, prev_pkg, verbose=True):
    """Every token in the PREVIOUS release that is gone from the NEW one, minus those the new
    package explicitly explains. Returns (problems, counts)."""
    nroot, ntmp = _open(new_pkg)
    proot, ptmp = _open(prev_pkg)
    try:
        ndocs, pdocs = _docs(nroot), _docs(proot)
        # v60: PATTERNS used to run over `_docs()` -- MARKDOWN ONLY. The loss C11 exists
        # for happened in `pipeline/sources.py`, and this module's own docstring says so.
        # Deleting Kenneth French from the registry passed C11 clean; reproduced.
        nall, pall = _all_text(nroot), _all_text(proot)
        ndocs, pdocs = ndocs, pdocs                  # kept: the char-count receipt below
        # v64 / P8.23: the shrink limbs divide by the PRIOR rulebook size, so an empty
        # predecessor is not a comparison — it is a missing input, and C11 must say so rather
        # than divide by zero or wave the release through. Under the old ratio test an empty
        # predecessor silently reported no shrink at all.
        if not pdocs:
            raise ValueError(
                f"C11 cannot judge loss: the PREVIOUS package {prev_pkg!r} carries 0 chars of "
                f"live rulebook (no .md outside CHANGELOG). Point --prev at the real previous "
                f"release package, or fix the packaging step that dropped its docs.")
        problems, counts = [], {}

        for label, pat in PATTERNS.items():
            # A PATTERN may be a regex or an EXTRACTOR. `numbered rule` needs the second,
            # because a bolded number is not necessarily a rule (P7.7).
            if callable(pat):
                new, prev = pat(nall), pat(pall)
            else:
                new = set(re.findall(pat, nall))
                prev = set(re.findall(pat, pall))
            gone = sorted(prev - new)
            counts[label] = (len(prev), len(gone))
            for g in gone:
                near = [m.group(0) for m in
                        re.finditer(r"[^\n]{0,160}\b" + re.escape(g) + r"\b[^\n]{0,200}", nall)]
                if any(any(mk in seg for mk in DELETION_MARKERS) for seg in near):
                    continue                          # explained at the site — allowed
                problems.append(f"{label} {g!r} vanished with no deletion marker")

        # v60: a PROVIDER or a REGISTRY PIN is a dict key, not a def and not a markdown
        # token, so neither `_funcs` nor PATTERNS could see one vanish.
        nk, pk = _registry_keys(nroot), _registry_keys(proot)
        gonek = sorted(pk - nk)
        counts["registry key"] = (len(pk), len(gonek))
        for g in gonek:
            near = [m.group(0) for m in
                    re.finditer(r"[^\n]{0,200}\b" + re.escape(g.split(".")[-1]) + r"\b[^\n]{0,300}", nall)]
            if any(any(mk in seg for mk in DELETION_MARKERS) for seg in near):
                continue
            problems.append(f"registry key {g!r} vanished with no deletion marker")

        nf, pf = _funcs(nroot), _funcs(proot)
        gonef = sorted(pf - nf)
        counts["python function"] = (len(pf), len(gonef))
        for g in gonef:
            short = g.split(".")[-1]
            near = [m.group(0) for m in
                    re.finditer(r"[^\n]{0,200}" + re.escape(short) + r"[^\n]{0,300}", nall)]
            if any(any(mk in seg for mk in DELETION_MARKERS) for seg in near):
                continue
            problems.append(f"python function {g!r} vanished with no deletion marker")

        # The rulebook has grown at every release. A shrink is not automatically wrong, but it
        # has never happened, so it is worth a look rather than a silent pass.
        # v60: the shrink check had NO EXCUSE MECHANISM, unlike every other limb here — so a
        # deliberate, principled reduction could only be shipped by ignoring the gate, which is
        # how people learn to ignore gates. A shrink is now allowed exactly when the new package
        # DECLARES it, in the same shape a deletion is declared at its site.
        # v64 / P8.23: the test was `len(ndocs) < len(pdocs) * 0.98` — a pure ratio, so the
        # absolute loss it tolerated scaled with the corpus and a third of a reference file
        # could go unreported. It now fires on EITHER limb: SHRINK_ABS_CHARS characters or
        # SHRINK_REL of the prior rulebook, whichever is smaller at this corpus size. The
        # SHRINK_MARKERS excuse path is untouched — a principled reduction must still ship.
        shrunk_by = len(pdocs) - len(ndocs)
        if shrunk_by >= SHRINK_ABS_CHARS or shrunk_by >= len(pdocs) * SHRINK_REL:
            pct = 100 * (1 - len(ndocs) / len(pdocs))
            if not any(mk in nall for mk in SHRINK_MARKERS):
                problems.append(f"live rulebook SHRANK {len(pdocs):,} -> {len(ndocs):,} chars "
                                f"(−{shrunk_by:,} chars, {pct:.2f}%) — unprecedented; confirm "
                                f"the deletion is intended by declaring it (see SHRINK_MARKERS)")
            elif verbose:
                print(f"  DECLARED SHRINK  {len(pdocs):,} -> {len(ndocs):,} chars "
                      f"(−{shrunk_by:,} chars, {pct:.2f}%)")

        if verbose:
            for k, (tot, lost) in counts.items():
                print(f"  {'PASS' if not lost else '….'}  {k:18s} {tot:>4d} in prior release; "
                      f"{lost} gone")
            # v64 / P8.23: the receipt printed the two sizes and left the reader to subtract,
            # which is how a 10,900-character deletion read as an unremarkable line. The delta
            # is stated.
            print(f"       rulebook {len(pdocs):,} -> {len(ndocs):,} chars "
                  f"({len(ndocs) - len(pdocs):+,})")
        return problems, counts
    finally:
        shutil.rmtree(ntmp, ignore_errors=True)
        shutil.rmtree(ptmp, ignore_errors=True)
