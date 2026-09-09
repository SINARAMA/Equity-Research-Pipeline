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
import re, os, ast, glob, zipfile, tempfile, shutil, sys, json, subprocess, bisect


class LossError(ValueError):
    """C11 could not judge loss AS SPECIFIED — as distinct from a release that lost something.

    v66 / P9.41: every way this check can fail to run used to have no vocabulary here. The
    empty-predecessor case raised a bare ValueError and the unparseable-module case raised
    nothing at all, and an unclassified exception cannot be routed by `interventions.Handler`,
    which routes on `.code`. It carries one now, so a caller can tell "you pointed me at a
    package with no rulebook in it" (fix the invocation) from "this package will not parse"
    (fix the package). ValueError is kept as the base ON PURPOSE: the empty-predecessor raise
    has been a ValueError since v64 and pipeline/test_regression.py catches it as one, and a
    coded raise that breaks its own caller is not an improvement."""

    def __init__(self, code, msg):
        super().__init__(f"{code}: {msg}")
        self.code = code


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


# v66 / P9.39. THE EXCUSE WAS A PROXIMITY TEST, NOT A NAMING TEST. Every limb asked whether any
# DELETION_MARKER sat within 160/200 (200/300 for keys and functions) characters of A MENTION of
# the token, and the registry-key limb searched the BARE key, `g.split('.')[-1]`. P8.82 fixed the
# FUNCTION limb's spelling and its note claimed the others were safe because they match tokens
# "already qualified or unique". That claim was FALSE: `beta_industry` is a bare word, `C1` is
# two characters, and a rule number is three digits. MEASURED, by deleting the whole
# `REGISTRY['beta_industry']` pin from the shipped v66 package — the Kenneth-French / Capital-IQ
# loss class C10 and C11 exist for — and re-gating: "registry key 88 in prior release; 1 gone",
# PROBLEMS: [], C11 PASSES, release.sh prints "nothing vanished without an explicit deletion
# marker". The excusing text was about a DIFFERENT object, a struck `macro.peer_betas` leg on the
# same paragraph-length line. Residual across the whole shipped corpus, before: 19/56 numbered
# rules (202d, 209, 217b and 220 among them), 5/22 C-clauses (C1, C8, C14), 13/88 registry keys
# (REGISTRY.beta_industry, PROVIDERS.edgar) and 18/213 python functions AFTER P8.82
# (f1_engine.run, sources.assert_clean).
#
# TWO THINGS ARE REQUIRED NOW, and the evidence says both are needed. First, the marker must
# stand beside an occurrence that NAMES the token in the form the corpus uses to name it — the
# qualified `DICT.key` or `DICT['key']` for a registry pin, `rule NNN` / `§NNN` / `**NNN` for a
# rule, a bold or backticked `Cnn` for a gate clause, `pipeline/mod.py` for a module. Second,
# the window is 120 characters rather than 200/300: in this corpus a markdown line IS a
# paragraph (SKILL.md:588 runs to ~2,900 chars), so "on the same line" bought nothing, and every
# false excuse measured above was a marker hundreds of characters away about another object.
# A real deletion note sits ON the name — "`valuation_model.total()` is DELETED", "`doomed` was
# REMOVED", "**Rule 213's `R² < 0.10` row is DELETED**" — never 400 characters from it.
EXCUSE_BEFORE, EXCUSE_AFTER = 120, 120


def _marker_spans(text):
    """Every DELETION_MARKER occurrence as (start, end), computed ONCE per corpus.

    The predicate this feeds used to be a `re.finditer` with a 500-character variable-width
    prefix run once per token: 213 functions x 1MB of corpus took minutes, which is a strong
    incentive not to run the measurement that found P9.39."""
    out = []
    for mk in DELETION_MARKERS:
        i = text.find(mk)
        while i != -1:
            out.append((i, i + len(mk)))
            i = text.find(mk, i + 1)
    return sorted(out)


def _excused(text, spans, naming):
    """True where a deletion marker stands beside an occurrence that NAMES the token.

    `naming` is a regex that matches the token only in a form that names it. The marker must
    fall entirely inside EXCUSE_BEFORE/EXCUSE_AFTER characters of that occurrence AND on the
    same line, which is where every genuine deletion note in this corpus sits."""
    starts = [a for a, _ in spans]
    for m in re.finditer(naming, text):
        ls = text.rfind("\n", 0, m.start()) + 1
        le = text.find("\n", m.end())
        if le == -1:
            le = len(text)
        lo, hi = max(ls, m.start() - EXCUSE_BEFORE), min(le, m.end() + EXCUSE_AFTER)
        for a, b in spans[bisect.bisect_left(starts, lo):]:
            if a >= hi:
                break
            if b <= hi:
                return True
    return False


def _names_rule(tok):
    """`rule 202d`, `rules 209 and 210`, `per 217b`, `§5.1`, `**202d`. The citation forms are
    P8.55's, taken from the corpus rather than invented; a bare `202d` in running prose names
    nothing, and 19 of 56 rules were excusable on one."""
    return r"(?:\brules?\s+|\bper\s+|§|\*\*(?:rule\s+)?)" + re.escape(tok) + r"\b"


def _names_clause(tok):
    """A gate clause is named in bold or in a code span, or as `check C11` / `clause C11`.
    `C1`, `C8` and `C20` were all excusable on one prose list of clause numbers."""
    return r"(?:\*\*|`|\b(?:check|clause)\s+)" + re.escape(tok) + r"\b"


def _names_registry_key(g):
    """`REGISTRY.beta_industry`, `REGISTRY['beta_industry']`, `S.REGISTRY[\"beta_industry\"]`.
    THE QUALIFIED FORM, which is what the limb was reporting all along and what the excuse was
    never asked for: it searched `g.split('.')[-1]`, so a pin vanished on the strength of any
    prose using its bare name."""
    d, k = g.split(".", 1)
    return re.escape(d) + r"(?:\s*\.\s*|\s*\[\s*['\"]?\s*)" + re.escape(k) + r"\b"


def _names_func(g):
    """P8.82's forms — the qualified `module.name`, a call `name(`, or a code span — with the
    left boundary P8.82 left off: `check(` matched inside `cross-check (`, which is how
    `consistency.check` and `crossrules.check` were both excusable by one sentence about peer
    betas. A qualified call is still matched by the first alternative."""
    short = g.split(".")[-1]
    return (r"(?:" + re.escape(g) + r"|(?<![\w.\-])" + re.escape(short) + r"\s*\(|`"
            + re.escape(short) + r"`)")


NAMERS = {
    "numbered rule": _names_rule,
    "C-clause":      _names_clause,
    # `callable` and `data source` tokens are qualified or unique by construction —
    # `macro.ff_industry_beta`, `damodaran.com` — so naming them is spelling them.
    "callable":      lambda g: r"`?" + re.escape(g) + r"\b",
    "data source":   lambda g: r"\b" + re.escape(g) + r"\b",
    # NOT the bare module name: this pattern captures `regression` out of
    # `` `pipeline/regression.py` ``, and `regression`, `sources` and `consensus` are ordinary
    # words in this rulebook.
    "module ref":    lambda g: r"(?:pipeline|scripts)/" + re.escape(g) + r"\.py",
    # v77 / P11.88. THE FILE CLASS WAS THE ONE CLASS WITH NO ENTRY HERE, AND IT SHOWED. The
    # inventory limb P11.86 added handed `_excused` THE RAW PATH where every sibling hands it a
    # naming regex, so any prose that merely MENTIONED a path within 120 characters of a
    # deletion-marker word excused a real loss — and C11 printed the affirmative
    # `DECLARED FILE REMOVAL` receipt while it did. That is P8.82's defect one layer down,
    # reintroduced by the limb written to close P11.86. Measured on the shipped v76: 5 of 83
    # paths were ALREADY excusable — SKILL.md among them, on a sentence in references/scoring.md
    # about the adequacy test that names the file only in passing — and a v76 built minus
    # harvest/companyfacts/CIK0000018230.json with one ordinary sentence appended to
    # references/research.md returned PROBLEMS: [].
    #
    # A path is NAMED in this corpus in the code-span form and in no other: 0 of 83 are
    # excusable on a backticked path against 5 on a bare one, and of the 18 path-shaped tokens
    # standing beside a marker in v76 not one is a declaration ABOUT A FILE — they are register
    # rows quoting a path in single quotes, which is why the single-quoted form is not admitted
    # here. Backticks cost a declaration two characters (only 133 of 1,573 path mentions in v76
    # wear them, which is exactly what makes them a naming form rather than a mention), and the
    # problem text below spells the required shape out so an intended removal can still ship.
    # The path is `re.escape`d, which is P11.89: a shipped filename carrying a regex
    # metacharacter was compiled AS A PATTERN, and `references/notes(1.md` took `re.error` out
    # of compare() as an exception with no `.code` for `interventions.Handler` to route (217b).
    "shipped file":  lambda g: r"`" + re.escape(g) + r"`",
}


# v66 / P9.41. C11 DECLARED NO DENOMINATOR TO ANYONE. consistency.py's C0 has failed a check
# that examined nothing since v44 — "PASS 0 modules named" is not a pass — and C11 runs outside
# consistency.py, so nothing held it to that contract: it returned `counts` and release.sh
# discarded them. Measured with a syntax error planted in the PRIOR package's
# pipeline/sources.py and both registry dicts renamed away in the new one: "PASS registry key 3
# in prior release; 0 gone / PASS python function 191 in prior release; 0 gone", PROBLEMS: [] —
# 85 of 88 registry keys had left the DENOMINATOR, so their disappearance could not be seen, and
# the whole provider registry was deleted with no loss reported. The floors are set well under
# the shipped corpus (55 rules, 22 clauses, 48 callables, 13 domains, 19 module refs, 88 keys,
# 213 functions at v66) so an honest release cannot trip them, and far above the collapse the
# repro produced.
FLOORS = {"numbered rule": 40, "C-clause": 15, "callable": 30, "data source": 8,
          "module ref": 12, "registry key": 60, "python function": 150,
          # v76 / P11.86. THE NEW LIMB DECLARES ITS DENOMINATOR LIKE EVERY OTHER ONE. 60 against
          # a real 83: a previous release that somehow held fewer than 60 files is not a
          # predecessor this limb can reason about, and saying so beats comparing against it.
          "shipped file": 60}

# The trailing class includes the POSSESSIVE. `**rule 211b's**` is a citation form the
# rulebook uses and the v61 draft of this pattern missed it — caught by its own test.
_RULE_BASE = re.compile(r"\*\*(?:rule\s+)?(\d{2,3}[a-z]?)([\.\s\(,—\*'’][^\n]{0,14})", re.I)
_RULE_QTY = re.compile(r"^[\.\s]*(?:\d|of\b|pp\b|%|files\b|chars\b|characters\b|names\b|"
                       r"minutes\b|min\b|calls\b|entries\b|rows\b|checks\b|defects\b|"
                       r"quarters\b|guides\b|hits\b|seconds\b|bp\b|basis\b|per\b|out\b)", re.I)
# v67 / P9.77. THE FIFTH TURN OF THE P7.7/P8.55/P8.84/P9.76 FAMILY, and the first where the
# quantity was COMMA-GROUPED. `_RULE_QTY` skips leading dots and spaces before looking for the
# digit that proves a quantity, so `**22,134,730 bytes` — the v66 header's own measurement of
# the companyfacts trim — presented `,134,730 bytes` and matched nothing: the comma is neither
# a dot nor a space, and `,` is not `\d`. Token '22' therefore entered the rule set. It stayed
# there because `_RULE_HEADING` accepted `**22.0%**` in references/evidence.md as a rule
# DEFINITION heading — a bolded number followed by a period — so the positive P8.55
# discriminator confirmed it, and BOTH independent filters passed a percentage and a byte count
# between them. Rewriting the header for v67 then read as RULE 22 VANISHING and blocked the
# build, exactly as the register count did at v64 and at v66.
#
# Two narrow corrections, and the narrowness is the point: a comma followed by exactly three
# digits is thousands grouping and nothing else, and a rule heading is never followed by a
# DIGIT. `,` was NOT simply added to the leading character class — that would read `**213, 217b
# and 220**`, the corpus's own multi-rule citation form, as a quantity and drop three real
# rules, which is the failure P8.55's note warns is worse than the one being fixed.
_RULE_THOUSANDS = re.compile(r"^,\d{3}(?!\d)")


# v64 / P8.55. P7.7's discriminator was NEGATIVE — a bolded number counted as a rule unless a
# hand-maintained list of unit words followed it — and that list is a list, so it goes stale the
# first time a release narrates a quantity in a word nobody enumerated. It did: the v63 header
# wrote "**98 tracked · 90 FIXED ... · 8 OPEN**", `tracked` was not among the units, and C11
# blocked the v64 build reporting that RULE 98 had vanished. There is no rule 98. That is P7.7's
# own failure mode a second time, and adding `tracked` to the list would only defer it a third.
#
# The discriminator is POSITIVE now: a token is a rule if the corpus cites it AT LEAST ONCE the
# way the corpus cites rules — `rule 202d`, `rules 209 and 210`, `§5.1`, or a `**202d**` heading
# whose bold contains nothing but the number. A register count is never written that way, and a
# real rule always is, somewhere. The unit list is kept as a SECOND filter rather than deleted,
# because two independent reasons to drop a token are strictly safer than one, and because
# deleting it would be exactly the silent loss this module exists to catch.
#
# The citation forms are taken from the corpus, not invented: `rule 202d` / `rules 209 and 210` /
# `per 217b` / `§5.1`, and the rule-DEFINITION heading, which is a bolded number followed by a
# period or an opening paren — `**15. Sum-of-the-parts.**`, `**222 (v56). THE FLOOR PATHOLOGY`,
# `**218z (v40, THE PINNING PASS)`. A first draft of this fix required a `**NNN**` heading with
# nothing else inside the bold and DROPPED 222, 200c, 203a, 206b, 217c and 218z — real rules,
# which C11 would then have let vanish in silence. That is a worse failure than the one being
# fixed, and it is why the two forms below are both here.
#
# Over-inclusiveness in this set is SAFE: it only ever readmits a token that the unit filter has
# already had its own chance to drop. Under-inclusiveness is not safe at all.
_RULE_CITED = re.compile(r"(?:\brules?\s+|\bper\s+|§)(\d{2,3}[a-z]?)\b", re.I)
# v67 / P9.77: the `[\.\(]` limb accepted `**22.0%**` as a rule-definition heading, which is how
# a percentage became a CITED rule. A heading's period ends the number; a decimal point does not.
_RULE_HEADING = re.compile(r"\*\*(\d{2,3}[a-z]?)(?:\*\*|\s*[\.\(](?!\d))")


# v66 / P8.84. THE HEADER'S OWN REGISTER COUNT KEEPS COLLIDING WITH A RULE NUMBER, and this
# is the THIRD time this family has blocked a build: P7.7 (a bolded number is not a rule),
# P8.55 (a bolded 98 followed by `tracked` read as rule 98, which does not exist), and now the
# same shape at 177 read as RULE 177, WHICH DOES EXIST. That last turn is why neither earlier
# fix caught it: the count inherited a real rule's legitimacy. P8.55's positive
# discriminator asks "does the corpus cite this token as a rule anywhere?" — and rule 177 is
# real and cited, so the register count inherited its legitimacy. Bumping the register from 177
# Bumping the register by one then read as that rule VANISHING, and C11 blocked v66 on a rule
# nobody had touched. (Written without the bold-number form on purpose: a comment that spells
# the defect out in the defect's own shape is the C13-on-its-own-comment mistake, v60.)
#
# Adding `tracked` to the unit list is what P8.55 says not to do, in terms: a hand-maintained
# list defers the failure rather than closing it. The counts are DERIVED instead — read out of
# that package's own `pipeline/defects.py` — so they cannot go stale, and a token is dropped
# only when BOTH hold: it equals one of that package's register counts, AND the bold it sits in
# is followed by the register's own vocabulary. Two independent reasons, which is this module's
# stated standard, and it is what keeps a genuine deletion of a rule whose number happens to
# equal a count visible.
_REGISTER_WORD = re.compile(r"^[\s·.]*(?:tracked|FIXED|OPEN|BLOCKING|SUPERSEDED)\b", re.I)


def _register_counts(root):
    """(total, FIXED, OPEN) as strings, from the package's OWN register. Empty on any failure:
    this is a filter that removes false positives, so failing to read it must make C11 STRICTER,
    never looser."""
    path = os.path.join(root, "pipeline", "defects.py")
    if not os.path.exists(path):
        return set()
    code = ("import sys, json;"
            f"sys.path[:] = [{os.path.join(root, 'pipeline')!r}];"
            "import defects as X;"
            "print(json.dumps([len(X.DEFECTS),"
            " sum(1 for r in X.DEFECTS if r['status'] == 'FIXED'),"
            " sum(1 for r in X.DEFECTS if r['status'] == 'OPEN')]))")
    # NOT a bare except. The first cut of this swallowed a NameError — `subprocess` was not
    # imported in this module — and returned an empty set, which silently disabled the filter
    # while every test still passed. That is the fail-open shape C11 exists to catch, in C11.
    # A failure here is REPORTED and makes the check STRICTER (no tokens excluded), never
    # looser, because this filter only ever removes false positives.
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        print(f"  ….  C11 could not read {root}'s register to exclude its counts "
              f"({(r.stderr.strip().splitlines() or ['no stderr'])[-1][:90]}) — "
              f"no count is excluded, so this comparison is STRICTER, not looser")
        return set()
    return {str(n) for n in json.loads(r.stdout)}


def _rule_tokens(text, counts=()):
    """Bolded numbers that are RULE CITATIONS, not quantities. See P7.7, P8.55 and P8.84 at the
    PATTERNS site. A token survives only if the corpus cites it somewhere AS a rule, and is
    dropped when it is this package's own register count wearing the register's vocabulary."""
    cited = set(_RULE_CITED.findall(text)) | set(_RULE_HEADING.findall(text))
    counts = set(counts)
    keep = set()
    for m in _RULE_BASE.finditer(text):
        tok = m.group(1)
        if _RULE_QTY.match(m.group(2)):
            continue                     # a unit follows it — a quantity (P7.7)
        if _RULE_THOUSANDS.match(m.group(2)):
            continue                     # comma-grouped: `**22,134,730 bytes` (P9.77)
        if tok in counts and _REGISTER_WORD.match(m.group(2)):
            continue                     # the register's own count, twice over (P8.84)
        if tok not in cited:
            continue                     # never cited AS a rule anywhere — a count (P8.55)
        keep.add(tok)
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


def _is_changelog(path):
    """The one exclusion both corpora share. See `_docs` for the rationale; it is stated once
    and applied twice so the two halves of C11 cannot drift apart again (v64 / P8.59)."""
    return "CHANGELOG" in os.path.basename(path)


def _docs(root):
    """The LIVE rulebook. CHANGELOG is excluded on purpose: it narrates what a release did,
    so a rule named only there is a historical record, not an instruction."""
    return "\n".join(open(p, encoding="utf-8", errors="ignore").read()
                     for p in glob.glob(root + "/**/*.md", recursive=True)
                     if not _is_changelog(p))


def _all_text(root):
    """The live rulebook PLUS the source modules — markdown and python, changelog excluded.

    v64 / P8.59: this read every .md in the package, CHANGELOG.md included, while the shrink
    limb ten lines below it read `_docs()`, which excludes it. Two halves of one check on two
    different corpora, 310kB apart. The consequence was not academic: a rule deleted from the
    LIVE rulebook stayed visible to C11 for as long as that release's OWN changelog line still
    named it — and narrating the deletion in the changelog is what every real deletion does, so
    the limb was blind in precisely the case it was written for. Reproduced on two synthetic
    packages: `**rule 917.**` dropped from SKILL.md but narrated in CHANGELOG.md returned
    problems: []; dropped from both, it was correctly reported.
    The `.py` files STAY IN. The v60 widening from `_docs()` to this function existed to make
    C11 see `pipeline/sources.py` — defect P1.2, the Kenneth French loss — and undoing that in
    the name of fixing this would trade one blindness for another."""
    return "\n".join(open(p, encoding="utf-8", errors="ignore").read()
                     for p in glob.glob(root + "/**/*", recursive=True)
                     if os.path.isfile(p) and p.endswith((".md", ".py"))
                     and not _is_changelog(p))


# v69 / P11.52: `CONTRADICTIONS` and `DELETIONS` — C1's and C3's whole verdict, and the ONLY
# prose-vs-prose protection the gate carries — stood in no pattern here. They are LISTS OF
# TUPLES, not dicts, so the extractor below could not see them even if they had been named: an
# entry could leave the package with no report from C0 (which declared the DOCUMENT count),
# from C11 (no pattern matched a tuple label) or from C14 (which reads defects.py, not this
# table). Measured by emptying both tables in the packaged consistency.py: 0 entries, GATE
# fails [], C11 problems []. Twelve register rows stand behind those 25 entries, P8.66 and
# P9.52-P9.55 among them. The label of an entry is its name in this module's vocabulary now,
# so deleting one is a `CONTRADICTIONS.<label>` token vanishing and must be explained at the
# site like any other loss.
# v78 / P11.141: TWO MORE GATE TABLES STOOD OUTSIDE THIS TUPLE, so an entry could be taken out
# of either with the entire gate green. `consistency.ENUMERATIONS` is C2's whole verdict and
# `crossrules.GOVERNED_QUANTITIES` is limb 6's, and neither was named here — measured by
# construction on the shipped tree: with C2's provenance-stamp entry cut, a WHOLE C2 CHECK, the
# consistency gate reported zero failures, C13 zero problems and C11 zero problems; with the
# ten-billion market-cap envelope floor cut out of the second, the same three reported zero.
# Neither floor binds either: 13 governed quantities against a floor of 10, and a two-entry
# enumeration table against a floor of 1 that P11.31's note deliberately holds at 1. C3b's
# required-passage entry does not reach it either, because that guards the ANCHOR TEXT IN THE
# CORPUS and not the entry that reads it, so the check vanishes while its guard reports clean.
# Both are literal lists of tuples with a string label first, which is exactly the shape P11.52
# taught the walker below to read, so both are seen the moment they are named — which is the
# whole repair. This is the class OPEN row P11.69 records for a third table; unlike P11.138,
# whose list is an `ast.Call` the walker cannot reach, these two ARE reachable by naming them.
REGISTRY_DICTS = ("PROVIDERS", "REGISTRY", "COMPOSITES", "ROUTE_A_OVERRIDES",
                  "ROUTE_A_REQUESTS", "CERTIFIED_SLUGS", "SLUG_TRAPS", "REJECTED", "PAGE_MASKED",
                  "CONTRADICTIONS", "DELETIONS", "ENUMERATIONS", "GOVERNED_QUANTITIES")


def _parse(p, whose):
    """The AST of one shipped module, or a coded raise naming it.

    v66 / P9.41: BOTH EXTRACTORS SWALLOWED EVERY EXCEPTION HERE AND CARRIED ON — written
    without the old two-line form, because a comment in the defect's own shape is matched by
    any checker that greps this source (the C13-on-its-own-comment mistake, v60). A .py file the
    gate's interpreter cannot parse was skipped in silence, and in the PREVIOUS package that
    removed its keys and its functions from the comparison's DENOMINATOR — so their absence
    from the new release could not be seen. Measured with a syntax error in the prior package's
    pipeline/sources.py: 85 of 88 registry keys left the comparison and the entire provider
    registry was deleted from the new one with PROBLEMS: []. A predecessor the gate cannot parse
    (one built under a newer Python, say) is a check that COULD NOT RUN, and this module's whole
    subject is that such a check has not passed. It raises, named, and the raise is the finding."""
    try:
        return ast.parse(open(p, encoding="utf-8", errors="ignore").read())
    except SyntaxError as e:
        raise LossError("C11-MODULE-UNPARSABLE",
                        f"{whose} ships {os.path.relpath(p, os.path.dirname(p))!r} "
                        f"({p}), which this interpreter cannot parse: {e}. C11 cannot count "
                        f"what it cannot read, and skipping it would drop that module's keys "
                        f"and functions out of the comparison instead. Re-gate with an "
                        f"interpreter that parses the package, or fix the module.") from e


def _registry_keys(root, whose="the package"):
    """Every literal key of every pinned registry dict, as `DICT.key`.

    A dropped provider is a dict entry disappearing. `_funcs` sees `def`s and PATTERNS see
    markdown; neither could see Kenneth French leave `PROVIDERS`."""
    out = set()
    for p in glob.glob(root + "/**/*.py", recursive=True):
        if os.path.basename(p).startswith("test_"):
            continue
        tree = _parse(p, whose)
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
                elif isinstance(v, (ast.Set, ast.List, ast.Tuple)):
                    # v69 / P11.52: only `ast.Set` was walked here, so a pinned table written as
                    # a LIST OF TUPLES — which is what C1's CONTRADICTIONS and C3's DELETIONS
                    # are — contributed nothing to the comparison even once it was named in
                    # REGISTRY_DICTS. An entry's LABEL is the first element of its tuple and is
                    # the name the module itself prints for it, so that is the token; a bare
                    # string element keeps the set/list behaviour it always had.
                    for e in v.elts:
                        if isinstance(e, ast.Constant) and isinstance(e.value, str):
                            out.add(f"{nm}.{e.value}")
                        elif (isinstance(e, (ast.Tuple, ast.List)) and e.elts
                              and isinstance(e.elts[0], ast.Constant)
                              and isinstance(e.elts[0].value, str)):
                            out.add(f"{nm}.{e.elts[0].value}")
    return out


def _funcs(root, whose="the package"):
    out = set()
    for p in glob.glob(root + "/**/*.py", recursive=True):
        if os.path.basename(p).startswith("test_"):
            continue
        tree = _parse(p, whose)          # v66 / P9.41: a module that will not parse RAISES
        mod = os.path.basename(p)[:-3]
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_"):
                out.add(f"{mod}.{n.name}")
    return out


def _inventory(root):
    """Every shipped file in the package, as a set of package-relative paths.

    v76 / P11.86. `__pycache__` is excluded for the same reason C8 excludes it — it is build
    output, not a shipped artefact, and its presence varies with whether anything imported the
    package before it was zipped.
    """
    out = set()
    for base, _, files in os.walk(root):
        if "__pycache__" in base:
            continue
        for f in files:
            out.add(os.path.relpath(os.path.join(base, f), root).replace(os.sep, "/"))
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
        # v64 / P8.59: `_all_text` carried the changelog, which `_docs` beneath it drops, so
        # this line and the shrink limb judged two different corpora. Both drop it now; the
        # .py files stay, so v60's reason for this line is untouched.
        nall, pall = _all_text(nroot), _all_text(proot)
        ndocs, pdocs = ndocs, pdocs                  # kept: the char-count receipt below
        # v64 / P8.23: the shrink limbs divide by the PRIOR rulebook size, so an empty
        # predecessor is not a comparison — it is a missing input, and C11 must say so rather
        # than divide by zero or wave the release through. Under the old ratio test an empty
        # predecessor silently reported no shrink at all.
        if not pdocs:
            # v66 / P9.41: coded, so `interventions.Handler` can route it. ValueError still,
            # because that is what this raise has always been and what its test catches.
            raise LossError(
                "C11-PREV-RULEBOOK-EMPTY",
                f"C11 cannot judge loss: the PREVIOUS package {prev_pkg!r} carries 0 chars of "
                f"live rulebook (no .md outside CHANGELOG). Point --prev at the real previous "
                f"release package, or fix the packaging step that dropped its docs.")
        problems, counts = [], {}
        # ONCE per corpus, not once per token (v66 / P9.39).
        marks = _marker_spans(nall)

        for label, pat in PATTERNS.items():
            # A PATTERN may be a regex or an EXTRACTOR. `numbered rule` needs the second,
            # because a bolded number is not necessarily a rule (P7.7).
            if callable(pat):
                # v66 / P8.84: the header's "**N tracked" may not masquerade as a rule with
                # that number. The counts of BOTH packages are excluded from BOTH sides —
                # P8.84 gave each side only its own, and the register moves every release, so
                # the moment a count LANDS on a number the other package reads as a rule the
                # difference shows a rule vanishing. Found by building this tree against the
                # shipped v66: the register had grown to 254 rows / 98 OPEN, `**98 tracked`
                # was dropped from the new side as a count and kept on the old side as a rule
                # — the corpus cites "rule 98" in the very prose explaining that THERE IS NO
                # RULE 98 (P8.55) — and C11 blocked the build on it. That is P8.55's and
                # P8.84's failure a fourth time, in the direction that cries wolf, and the
                # narrowing this release makes to the deletion-marker excuse does not touch
                # it: the stashed pre-P9.39 module reports the same problem on the same pair.
                # Two independent reasons are still required for a drop — the token must equal
                # a register count AND wear the register's own vocabulary — so a genuine
                # deletion of a rule whose number equals a count is still visible.
                both = _register_counts(nroot) | _register_counts(proot)
                new, prev = pat(nall, both), pat(pall, both)
            else:
                new = set(re.findall(pat, nall))
                prev = set(re.findall(pat, pall))
            gone = sorted(prev - new)
            counts[label] = (len(prev), len(gone))
            for g in gone:
                # v66 / P9.39: the excuse asked whether a marker sat NEAR A MENTION of the
                # token; it asks now whether one stands beside an occurrence that NAMES it.
                if _excused(nall, marks, NAMERS[label](g)):
                    continue                          # explained at the site — allowed
                problems.append(f"{label} {g!r} vanished with no deletion marker")

        # v60: a PROVIDER or a REGISTRY PIN is a dict key, not a def and not a markdown
        # token, so neither `_funcs` nor PATTERNS could see one vanish.
        nk = _registry_keys(nroot, f"the NEW package {os.path.basename(new_pkg)}")
        pk = _registry_keys(proot, f"the PREVIOUS package {os.path.basename(prev_pkg)}")
        gonek = sorted(pk - nk)
        counts["registry key"] = (len(pk), len(gonek))
        for g in gonek:
            # v66 / P9.39: this limb searched `g.split('.')[-1]` — THE BARE KEY. Deleting the
            # whole `REGISTRY['beta_industry']` pin from the shipped v66 package was excused by
            # a sentence about a struck `macro.peer_betas` leg that happened to use the words
            # `beta_industry` on the same paragraph-long line. The marker must name the pin.
            if _excused(nall, marks, _names_registry_key(g)):
                continue
            problems.append(f"registry key {g!r} vanished with no deletion marker")

        nf = _funcs(nroot, f"the NEW package {os.path.basename(new_pkg)}")
        pf = _funcs(proot, f"the PREVIOUS package {os.path.basename(prev_pkg)}")
        gonef = sorted(pf - nf)
        counts["python function"] = (len(pf), len(gonef))
        for g in gonef:
            # v64 / P8.82: THE EXCUSE MATCHED THE SHORT NAME AS A BARE SUBSTRING, so a function
            # whose name is an ordinary English word was excused by any prose that happened to
            # use the word near a deletion marker. Measured on this very build:
            # `valuation_model.total()` — the second F1 implementation P8.28 replaced with an
            # engine re-run — vanished and was EXCUSED by a sentence in data-sources.md about
            # Alpha Vantage quotas, "escalating to at most 5 total …~~ **SUPERSEDED v61/P6.6**".
            # 96 segments in the corpus contain "total"; exactly one carried a marker, and it
            # was about call budgets. The deletion was legitimate and the excuse was a
            # coincidence, which is the worse half: this limb is the only thing standing between
            # a function quietly leaving the package and a reader noticing, and `run`, `check`,
            # `plan`, `total` and `report` are all names it could not defend.
            # The marker must now NAME the function, not merely share a word with it: the
            # qualified `module.name`, a call `name(`, or a code span `` `name` ``.
            # v66 / P9.39: the note that stood here claimed C11's other limbs were safe because
            # they match tokens "already qualified or unique (rule numbers, registry keys)".
            # THAT CLAIM WAS FALSE — the registry-key limb matched the BARE key and the rule
            # limb matched three bare digits — and 18 of 213 functions were still excusable
            # after this fix, because the window was 500 characters of a paragraph-length line.
            # The naming forms are shared with the other limbs now and the window is 120.
            if _excused(nall, marks, _names_func(g)):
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

        # v66 / P9.41 · THE VACUITY FLOOR. C11's denominator is the PRIOR side of each limb:
        # a token that never entered it cannot be seen to leave. Nothing checked that
        # denominator, so "PASS registry key 3 in prior release; 0 gone" printed as a pass while
        # 85 keys sat outside the comparison. This is C0's contract — a check that examined
        # nothing FAILS — applied to the one release check that runs outside consistency.py.
        # A thin limb is a PROBLEM, not a receipt line, because release.sh keys on `problems`
        # and discards `counts`.
        # ------------------------------------------------------ v76 / P11.86 · THE FILE INVENTORY
        # C11 tokenises TEXT AND SYMBOLS and had no notion of a PATH, so a shipped FILE could
        # vanish between releases and every limb above reported "0 gone" — measured: a v76 built
        # as v75 minus harvest/companyfacts/CIK0000018230.json printed 0 gone on all seven
        # classes, and the whole CONSISTENCY GATE printed PASS. C8 could not see it either: it
        # iterates the files it finds IN THE PACKAGE and compares each to the tree, so a file the
        # package does not contain is never iterated, while its banner reads "byte-for-byte".
        # And shipcheck compares the committed package to a REBUILD FROM THE SAME TREE, so a file
        # that fell out of the tree is absent on both sides and the two agree.
        #
        # THAT IS THE CAPITAL IQ AND KENNETH FRENCH LOSS ONE LAYER DOWN — the loss this module
        # exists for — at the level of files rather than tokens. harvest/ and
        # pipeline/state/consensus_cache/ are 40 of the package's 83 files and nothing counted
        # them. The excuse mechanism is the one this module already uses for every other class:
        # an explicit deletion marker naming the path, so an intended removal is DECLARED and an
        # accidental one is a problem.
        # v77 / P11.88: "the one this module already uses for every other class" was the claim
        # and not the code — this limb alone passed a bare path where the others pass a NAMERS
        # regex, which is P8.82's own claim ("the other limbs are safe, their tokens are
        # qualified") failing a third time in the same file. It is true as written now.
        ninv = _inventory(nroot)
        pinv = _inventory(proot)
        gone_files = sorted(pinv - ninv)
        counts["shipped file"] = (len(pinv), len(gone_files))
        if gone_files:
            spans = _marker_spans(nall)
            # v77 / P11.88: this passed the BARE PATH as the naming regex — the only class that
            # did — so a MENTION excused a deletion where every other limb requires a NAMING.
            # It goes through NAMERS exactly like its seven siblings now.
            unexplained = [f for f in gone_files
                           if not _excused(nall, spans, NAMERS["shipped file"](f))]
            if unexplained:
                # v77 / P11.88: the instruction below read "by naming the path", which was the
                # whole ambiguity — a bare mention counted as a naming and excused the loss. It
                # states the form the excuse actually requires now, because a gate that refuses
                # without saying what it wants is a gate people route around.
                problems.append(
                    f"{len(unexplained)} shipped FILE(s) in the previous release are gone from "
                    f"this one with no deletion marker naming them: "
                    + ", ".join(unexplained[:8])
                    + (" …" if len(unexplained) > 8 else "")
                    + ". A file that leaves the package leaves the offline gate, the suites and "
                      "the negative control with it. Declare the removal by naming the path in "
                      "a BACKTICKED code span beside a deletion marker (see DELETION_MARKERS), "
                      "or restore the file.")
            elif verbose:
                print(f"  DECLARED FILE REMOVAL  {len(gone_files)}: {', '.join(gone_files[:4])}")

        for label, floor in FLOORS.items():
            tot = counts[label][0]           # indexed, never .get: a missing limb is a defect
            if tot < floor:
                problems.append(
                    f"C11 EXAMINED TOO LITTLE TO MEAN ANYTHING: only {tot} {label}(s) were "
                    f"found in the PREVIOUS release {os.path.basename(prev_pkg)} (floor "
                    f"{floor}). A token outside the denominator cannot be seen to vanish, so "
                    f"this limb has not passed — it did not run. Check that the previous "
                    f"package is the real predecessor and that its modules parse.")

        if verbose:
            for k, (tot, lost) in counts.items():
                floor = FLOORS[k] if k in FLOORS else None
                thin = floor is not None and tot < floor
                print(f"  {'PASS' if not lost and not thin else '….'}  {k:18s} "
                      f"{tot:>4d} in prior release; {lost} gone"
                      + (f"  — BELOW THE FLOOR OF {floor}" if thin else ""))
            # v64 / P8.23: the receipt printed the two sizes and left the reader to subtract,
            # which is how a 10,900-character deletion read as an unremarkable line. The delta
            # is stated.
            print(f"       rulebook {len(pdocs):,} -> {len(ndocs):,} chars "
                  f"({len(ndocs) - len(pdocs):+,})")
        return problems, counts
    finally:
        shutil.rmtree(ntmp, ignore_errors=True)
        shutil.rmtree(ptmp, ignore_errors=True)
