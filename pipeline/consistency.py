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
    # v67 / P9.52-P9.54 · RULE 220 HAD NO REGRESSION ENTRY AT ALL. The doctrine has been live
    # since v45 -- one field, one provider, `sources.failed()` RAISES and never returns an
    # alternative -- and CONTRADICTIONS carried no 220 entry, no `provider`, no `fallback`, no
    # `degraded`. So the requisition catalogue could instruct a SECOND PROVIDER for six pinned
    # fields, in the file a run reads first at Phase 0, and nothing in the gate could see it:
    # C9 audits sources.REGISTRY for one provider per field and reads no prose; C13 checks a
    # pinned field's phase and provider and never asks whether prose names another. v45 shipped
    # 220 without writing the entry SKILL.md:765 mandates in the same pass, which is the same
    # omission the register records for P8.30 and P8.66. These are the phrasings P9.52, P9.53
    # and P9.59 struck; each names a real second provider for a field the registry pins to one.
    ("a second provider for a pinned field", "220 (v45) / P9.52 (v67)",
     ["Web-search betas; the valuation band widens materially",
      "FRED DGS10 page (web)", "previous month's line on the same page",
      "Last 4 quarters from news; weaker"]),
    ("web search is a rung on the market-data hierarchy", "220 / research.md §1 / P9.53 (v67)",
     ["**Web search**, only where neither is available"]),
    ("the memo checklist certifies a degraded source", "220 / P9.55 (v67)",
     ["Capital IQ substituted", "web search only where neither exists"]),
    # v67 / P9.54 · rule 197's fewer-than-3 limb, superseded by its own (b) clause in v40 and
    # left unmarked for four releases. The strike is now in the corpus; this entry is what stops
    # it being written back UNSTRUCK. The phrase is banned only OUTSIDE its own strike, which is
    # what the P9.40 range excuse now expresses correctly.
    ("too few guides discards the guided anchor", "197 / 197(b) (v40) / P9.54 (v67)",
     ["or fewer than 3 guides exist in the capped window, do NOT use"]),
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
    # v64 additions. P8.66 is the reason this list exists at all: 209a(ii) superseded the
    # backstop's target in v34 and NOBODY WROTE THE REGRESSION ENTRY, so the dead phrase sat
    # eighteen lines above its own correction for four releases while the engine did the other
    # thing. Every rule this release changed gets its entry in the commit that changed it.
    ("the backstop replaces with the deepest reference", "209a(ii) / v64 P8.66",
     ["use **the deepest reference that sits below price**"]),
    ("the bear-exit position term has no lower clamp", "40 / v64 P8.30",
     ["× min(1, EPS cut ÷ full-scale cut)**"]),
    # NOT the bare "of the guided expansion assumed achieved" — that phrase is CORRECT live text
    # in the expansion branch now, and entering it would fail the build on the fix itself.
    ("the terminal-margin line divides by a giveback", "valuation Rule 4 / v64 P8.68",
     ["i.e. **n%** of the guided expansion", "**, as a percentage of the gap closed"]),
    ("the price-history table on the rejected basis", "203 / v64 P8.69",
     ["| Share price (split-adj) |"]),
    ("rule 210's compounded example overstated", "210 / v64 P8.33",
     ["an implied **−55%** total decline"]),
    ("Factor S's dissolution evidence miscounts the list", "205 / v64 P8.32",
     ["— four identical —"]),
    ("the calibration protocol's stale factor count", "backtesting / v64 P8.70",
     ["quantities: four factor weights"]),
    ("rule 214's drift evidence overstated 17x", "214 / v64 P8.71",
     ["Two thousandths, immaterial to any score"]),
    # v69 additions. Every rule this release changed gets its entry in the same pass that
    # changed it — which is SKILL.md:769's mandate and this module's own extension protocol,
    # and which the register measures the corpus failing 43 times over (P11.49). The eleven
    # delivery-instrument phrasings below were struck by this pass's memo / research /
    # runlog-template fixer and each was verified to return zero live hits before it was
    # entered here; the three that survive only inside `~~ ~~` quotes are excused by
    # `_live_hits` at the quote, which is the discipline, not an exception to it.
    ("the leading-indicator cap named as a live memo line", "P11.9 (v69)",
     ["whether the **leading-indicator cap on E** bound"]),
    ("the hypothesis register's stale wording stamp", "P11.10 (v69)",
     ["## Hypothesis register rows — current wording (v27)"]),
    ("the run-log budget and route lines from a retired shape", "P11.11 (v69)",
     ["pull xx (budget 15) · lock xx (30)", "Route: connected-folder / manual-attach"]),
    ("the route line that offers a scope with no value", "P11.12 (v69)",
     ["route (a) agentic / (b) supplied · scope:"]),
    ("the memo's judgment row naming dissolved factors", "P11.13 (v69)",
     ["Factors 3–7, the terminal ROIC"]),
    ("the carry-forward row's dissolved-factor enumeration", "P11.14 (v69)",
     ["factor running hot: [none|E|Q|M|S]"]),
    ("the peer-attribution test banded two ways", "P11.16 (v69)",
     ["company worse by ≥10pp → company-specific; within ±10pp of a peer median itself "
      "down ≥5% → industry-wide"]),
    ("the no-word-count instruction stated as a fact about the run", "P11.17 (v69)",
     ["no word count is run at any point in the run",
      "confirm no word count was run and no section was revisited"]),
    # v69 / P11.25 · BAN THE ACT, NOT ONE WORDED EXAMPLE OF IT. P9.55 corrected a runtime
    # reroute of a pinned field in `memo.md` in v67 and the entry it earned banned that memo's
    # worked example — "Capital IQ substituted" — so the SAME ACT survived at its source in
    # `data-sources.md:117`, instructing a reroute of `capital_structure` to Capital IQ classic
    # for two more releases. C14 attested P9.55 by finding its probe in `memo.md` and stopped,
    # which is the one-site attestation P8.69 and P9.47 both record. The phrasings here are the
    # DISPOSITION forms — a second terminal named as what to do when the pinned one is empty —
    # rather than the sentence one file happened to use. Capital structure sets the D/E that
    # relevers the industry beta under rule 202b: two legs on two ladders lock two discount
    # rates with nothing raising.
    ("a pinned field rerouted to a second terminal on failure", "220 / P9.55 / P11.25 (v69)",
     ["reroute to Capital IQ", "Capital IQ classic `CapStructureSummary`",
      "substitute Capital IQ", "If unavailable, use Capital IQ"]),
    # v69, second batch — the sourcing corpus (data-sources.md, requisition-manual.md,
    # backtesting.md, evidence.md). Each phrasing was verified to return zero live hits before
    # it was entered; several survive only inside their own correction notes, which is the
    # excuse working as designed rather than an exception to it.
    ("the price-history file staged unopened", "182 / registry / P11.21 (v69)",
     ["post-lock-tagged files (price history"]),
    ("the optional-file count from a scope that no longer exists", "P11.22 (v69)",
     ["12 optional in F1-only ONLY", "Five files, against fourteen for a full run"]),
    ("a second source for the profile and the close", "220 / P11.23 (v69)",
     ["(first source); Capital IQ profile", "or the feed's latest close"]),
    ("the company beta corroborated from a post-lock payload", "202a / P11.24 (v69)",
     ["Every run — the subject's own company beta",
      "**post-lock `COMPANY_OVERVIEW` corroboration**",
      "no API connector beyond the `COMPANY_OVERVIEW` beta leg"]),
    ("the country premium read only where the leg is non-zero", "P11.26 (v69)",
     ["`datafile/ctryprem.html` where the country leg is non-zero"]),
    ("a pinned field found separately when its provider does not answer",
     "220 / P11.27 (v69)",
     ["that route is taken and named in one line instead",
      "Compute EV manually; find the date separately", "the documented fallbacks stand",
      "Paired retrieval over **rule 197's"]),
    ("dissolved factors named in the evidence ledger", "v33 / P11.28 (v69)",
     ["**F5**, **F1**'s warranted multiple", "| **R** — the +10% base rate"]),
    ("the backtest's contribution arithmetic restated", "P11.29 (v69)",
     ["together contributing 2.44 of 4.21 and correctly identifying"]),
    ("the topology block stated at four lines", "P11.31 (v69)",
     ["Print four lines before the requisition", "Topology, four lines",
      "Print the topology in four lines"]),
    # v69, third batch — the rulebook itself (SKILL.md, scoring.md, valuation.md,
    # valuation-industry.md), P11.34-P11.46. Each verified absent as live text before entry.
    # ONE PHRASE IS DELIBERATELY NOT HERE: the general half of scoring.md's band-convention
    # sentence, "BAND CONVENTION, STATED ONCE AND GOVERNING EVERY DISCRETE TIER TABLE IN THIS
    # FILE", is P6.13's C14 PROBE and must stay present. P11.39 completed the em-dash
    # enumeration beside it and left the general half verbatim on purpose; banning it would
    # fail the build on the fix itself, which is the mistake the P8.68 entry above records, and
    # it would break C14's attestation of P6.13 as well. C3b's REQUIRED_PASSAGES holds it from
    # the other side.
    ("the expectation bar read as three anchors rather than a partition", "P11.34 (v69)",
     ["<20th receptive · 40–60th neutral · >80th hostile", "40–60th neutral"]),
    ("rule 219's own suite count restated", "219 / 214 / P11.35 (v69)",
     ["it runs the three suites", "and the eight suites"]),
    ("the terminal's reinvestment charge priced from a stale gap", "P11.36 (v69)",
     ["worth ~12% of terminal value", "most of a 10.9% gap"]),
    ("a mandated read described as optional in an F1-only run", "P11.37 (v69)",
     ["is optional in an F1-only run", "in F1-only and named as such"]),
    ("the four-factor score, dissolved in v33", "v33 / P11.38 (v69)",
     ["four factors, full memo", "Score all four factors", "the full four-factor run",
      "the Factor Q and Factor M reads", "the Factor Q / Factor M reads",
      "The Four-Factor Investment Opportunity Score",
      "Factors M, Q and S are stated judgments"]),
    ("the band convention's two-member enumeration", "P6.13 / P11.39 (v69)",
     ["— this ladder and the Risk Class ladder in §8 (P6.13, v61)",
      "| 9.0–10.0 | Exceptional; extremely rare |", "| 8.0–8.9 | Highly attractive |"]),
    ("the scenario count stated two ways", "P11.40 (v69)",
     ["Two is the *minimum*, not the target", "typically two to five"]),
    ("a survivability floor the ladder does not produce", "211 / P11.41 (v69)",
     ["the structural floor for Factor Q's survivability ladder",
      "structural floor Factor Q's survivability ladder requires",
      "Substituting the survivability floor"]),
    ("the anti-double-counting map routing to dissolved factors", "v33 / P11.43 (v69)",
     ["Current KPI direction → **Factor 4**", "Long-run competitive relevance → **Factor 5**",
      "Expectation bar and relative rerating → **Factor 6**", "| Key-person risk | Factor 5",
      "tied to Factor 5"]),
    ("the reproduction-value worked example's stale gap", "P11.44 (v69)",
     ["silence cost 7% of the floor", "a prior 7% gap closed to zero"]),
    ("the ROIC-WACC ladder's three-point bottom band", "P11.46 (v69)",
     ["| Negative | 0–3 |"]),
]

# v66 / P9.40 · THE SUPERSESSION EXCUSE WAS PER-LINE, AND IN THIS CORPUS A LINE IS A PARAGRAPH.
# C1 and C3 both asked whether THE WHOLE LINE carried a marker anywhere in it — written in
# words rather than in the old expression, because a comment in the defect's own shape is
# matched by any checker that greps this source (the C13-on-its-own-comment mistake). SKILL.md:588
# is a single line of about 2,900 characters; the rulebook's authoring style puts a correction
# marker INSIDE every corrected paragraph, so any paragraph carrying `superseded`, `stale`,
# `~~` or `(v44` anywhere switched both checks off for its entire length — 89 of 2,555 non-blank
# lines, 73,419 characters, 12.9% OF THE RULEBOOK BY CHARACTER. The passages most likely to be
# edited next were exactly the un-gated ones. MEASURED by re-inserting the C1-banned phrasing
# "the backstop replaces with the deepest reference" (P8.66, worth 3.0 subscore points on the
# bear rail) into the SKILL.md:588 paragraph, which carries `superseded` for an unrelated
# reason: the dead phrase is live instruction again and C1's verdict is PASS.
# The excuse is a CHARACTER RANGE around the matched phrase now, the same narrowing P8.82
# applied to C11's deletion markers. 200 characters, measured rather than chosen: all five
# supersession excuses the shipped v66 corpus actually relies on survive it (research.md:31,
# valuation.md:260, data-sources.md:466 and both R² hits at SKILL.md:430), 120 would break the
# first of the SKILL.md:430 pair, and 12.9% of un-gated rulebook falls to 5.7%.
SUPERSESSION_WINDOW = 200


def _live_hits(text, phrase):
    """Every occurrence of `phrase` that NO supersession marker stands beside.

    Returns (line_no, snippet). The window is clipped to the line: a marker in the paragraph
    below never excused anything and must not start to."""
    out = []
    i = text.find(phrase)
    while i != -1:
        ls = text.rfind("\n", 0, i) + 1
        le = text.find("\n", i + len(phrase))
        if le == -1:
            le = len(text)
        seg = text[max(ls, i - SUPERSESSION_WINDOW):min(le, i + len(phrase) + SUPERSESSION_WINDOW)]
        if not any(m in seg for m in SUPERSEDED):
            out.append((text.count("\n", 0, i) + 1, text[i:i + 90].strip()))
        i = text.find(phrase, i + 1)
    return out


# ---------------------------------------------------------------- C2 · enumerations
# v66 / P9.47: THE MEMBER LIST WAS FOUR AND THE CANONICAL LIST IS FIVE. P6.5 (v61) established
# five stamps and is marked FIXED — but its probe is a SKILL.md string, so C14 attested the
# PROSE half and the code half never shipped: `TTM·BRIDGED` was missing from this list, and
# membership was a bare `x not in seg` substring test, so plain `TTM` was satisfied by the
# `TTM·BRIDGED` beside it. Two independent holes, each sufficient: measured against the live
# segment, DELETING `TTM·BRIDGED` passed with missing=[] and DELETING plain `TTM` passed with
# missing=[] as well. A stale short list is how a reader silently loses a branch, which is the
# sentence at the head of this file, and the enumeration this check exists for was the one it
# could not read. The middle dot is U+00B7, as the rulebook writes it at SKILL.md:588 and :608.
ENUMERATIONS = [
    ("anchor provenance stamps",
     ["GUIDED", "CONSENSUS", "COMPONENT-BRIDGED", "TTM·BRIDGED", "TTM"],
     r"anchor PRINTS ITS PROVENANCE[^\n]*"),
    # v69 / P11.31 · THE ONE ENUMERATION A RUN PRINTS ON EVERY EXECUTION and the only table in
    # this list until now was the provenance stamps — three separate register rows this pass
    # (P11.13, P11.31, P11.43) name that emptiness as the reason they survived. The topology
    # block said "four lines" and then named five; a count that disagrees with its own list is
    # how two legs print topology blocks of different length for the same run. The anchor is the
    # five-member form at SKILL.md:156 and data-sources.md:13 and NOT the route-(c) variant at
    # data-sources.md:373, which prints different lines by design and says so in its own text.
    ("topology block members (§1, the five-line form)",
     ["the terminal browser", "the folder-bridge device", "the verified download destination",
      "Alpha Vantage: n/25 used this run", "Firecrawl: n credits this run"],
     r"\*\*the terminal browser\*\* \(name, platform, deviceId\)[^\n]{0,400}"),
]


# ---------------------------------------------------------------- C3b · required passages
# v69 / P11.30 · THE CONVERSE OF C3, AND C1 CANNOT EXPRESS IT. C1 and C3 both ban text; what
# some rows need is that text STAY. Four as-of reroutes in `backtesting.md` §2 have no route to
# be declared on, the row is attached to P10.22 and is RESERVED TO THE OWNER, and nothing was
# struck — so a banned-phrase entry is the wrong instrument entirely. Deleting the reservation
# would let a run quietly inherit a decision the owner has not taken, and no check in this gate
# could see it: C11 watches tokens, C14 watches the register, C1 watches for text that should
# be gone.
# The second and third entries are ANCHORS OTHER CHECKS DEPEND ON. C2's topology entry is
# keyed to a sentence, and an anchor that silently stops matching turns that entry into a check
# of nothing (the P8.60 shape). P6.13's C14 probe is the same hazard one register row over: the
# general half of scoring.md's band-convention sentence is what C14 greps to attest P6.13, and
# it survived this pass's edit of the enumeration clause beside it BY INTENT — this entry is
# what says so mechanically rather than in a commit message.
# (label, why it must stay, [passages that must appear in the corpus])
REQUIRED_PASSAGES = [
    ("the backtest reroute reservation stands unresolved", "P11.30 / P10.22 (v69)",
     ["OPEN, REGISTERED, AND NOT DECIDED HERE", "RESERVED TO THE OWNER",
      "reports the position and picks no provider"]),
    ("C2's topology anchor", "P11.31 (v69)",
     ["**the terminal browser** (name, platform, deviceId)"]),
    ("P6.13's C14 probe — the band convention's general half", "P6.13 (v61) / P11.39 (v69)",
     ["BAND CONVENTION, STATED ONCE AND GOVERNING EVERY DISCRETE TIER"]),
]


def _member_present(seg, member):
    """A member counts as present only where it stands as ITSELF, not as the head of a longer
    stamp: `TTM` was satisfied by `TTM·BRIDGED`, so either stamp could be deleted unseen
    (v66 / P9.47). The boundary class carries the corpus's own joiners, `·` and `-`."""
    return re.search(r"(?<![\w·\-])" + re.escape(member) + r"(?![\w·\-])",
                     seg) is not None


# ---------------------------------------------------------------- C3 · deletions
DELETIONS = [("rule 213's R² < 0.10 defect row", "R² < 0.10")]

# ---------------------------------------------------------------- C1 <-> C14 · the entry that
# was never written (v69 / P11.49). A defect whose SITE is a prose file is a rule that was
# changed, and SKILL.md:769 requires the C1 regression entry in the same pass as the change.
# Without it the correction is a one-time edit: the old wording can be restated at a SECOND
# site and nothing in the gate objects. That is not hypothetical — P6.8 was corrected at
# scoring.md:163 and re-introduced verbatim into references/memo.md in a tampered corpus that
# then passed the whole gate and 11/11 suites.
PROSE_SITES = ("SKILL.md", "references/")


def _prose_sited(where):
    """Does this register row's `where` name a Phase-0 prose document?"""
    return any(m in where for m in PROSE_SITES)


def _c1_names(defect_id):
    """Does any CONTRADICTIONS entry NAME this register row?

    The id must stand as itself: `P11.4` may not be satisfied by the `P11.47` beside it, which
    is the same boundary discipline `_member_present` applies to the enumeration stamps
    (v66 / P9.47). The entry's label, its canonical-rule field and its phrasings are all
    searched, because the corpus's own entries cite the row in whichever of the three fits."""
    pat = re.escape(defect_id) + r"(?![\w.])"
    return any(re.search(pat, " ".join([label, rule] + list(phrasings)))
               for label, rule, phrasings in CONTRADICTIONS)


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
FLOORS = {"C1 docs": 5, "C3 docs": 5,
          # v69 / P11.52: `C1 docs` and `C3 docs` were THE WHOLE of what these two checks
          # declared, and a document count is not a quantity either verdict depends on — C1's
          # depends on the phrasings in CONTRADICTIONS and C3's on the phrases in DELETIONS.
          # This is P8.60's finding one check over, and P8.60's own note ("the doc count stays
          # only as C1's and C3's, which is whose it always was") is the sentence that shows the
          # neighbours were looked at and left. Measured by emptying both tables in the packaged
          # consistency.py and changing nothing else: 0 entries either side, GATE fails [], and
          # C0 printing PASS C1 docs 12 (floor 5) and PASS C3 docs 12 (floor 5) beside it.
          # The counts below are PHRASINGS ACTUALLY PUT THROUGH `_live_hits`, so they collapse
          # when the table empties AND when the corpus does — the doc counts stay because a
          # corpus of five documents is also something C1 examined. The C1 floor is 30 against
          # a shipped 35: it rises with the table, never with the corpus.
          # The C1 floor RATCHETS with the table and never with the corpus: 90 against the 99
          # phrasings the v69 table carries. A slack floor is what P8.57 measured failing on
          # "C14 defects tracked" — 85 against 98 could not bind — so this one is set close.
          "C1 phrasings": 90, "C3 phrasings": 1,
          # v64 / P8.60: `C2 docs` was the DOCUMENT count — the same number C1 and C3 declare,
          # and not a quantity C2's verdict depends on. C2 matching zero enumeration segments
          # printed PASS with a floor of 5 satisfied by documents it had merely opened. The
          # floor is now on SEGMENTS MATCHED. It is 1 because the ENUMERATIONS table carries
          # one entry: the floor states "at least one entry found its anchor", and it rises
          # with the table, not with the corpus.
          # v69 / P11.31: the table carried ONE entry through this whole audit and now carries
          # two — the provenance stamps and the five-line topology block. The floor STAYS at 1
          # deliberately: it is a floor on segments matched across the whole table, and a
          # fixture corpus carrying one enumeration is a legitimate input to C2. What guards an
          # individual entry's anchor from silently ceasing to match is C3b's REQUIRED_PASSAGES
          # below, which names the anchor text itself; raising this number instead would fail
          # every one-enumeration fixture in the suite while still not naming the entry that
          # went quiet.
          "C2 enum segments": 1,
          # v69 / P11.30: the required-passage limb's own denominator. It is the size of the
          # table, because every entry is checked against every document on every run.
          "C3b required passages": 3,
          "C4 modules named": 5, "C5 mandated calls": 39, "C6 source modules": 12, "C6 fixtures": 8,
          "C8 files compared": 60, "C9 pinned fields": 20, "C10 composites": 2,
          "C12 header chars": 400, "C12 runtime chars": 300_000,
          # v78 / P11.138 · THE PRICE-BLIND WALL FAILED OPEN WHEN A NAME LEFT THE LIST C12b
          # WATCHES, AND NOTHING IN THE GATE COULD SEE THE LIST SHRINK. `C12 runtime chars` is
          # the CHARACTER COUNT of what C12b opened — 698,659 of them — and not the number of
          # names it watches, which is verbatim the P8.60 shape one limb over, where the declared
          # denominator was the document count rather than a quantity the verdict depends on.
          # Measured by construction on the shipped corpus: one contaminating line — a worked
          # example stating a locked bear rail at a live price — appended to a Phase-0 mandated
          # read, the package rebuilt and re-gated twice. With the name declared, C12b FAILS the
          # build and names it; with the identical line still standing and ONE ENTRY TAKEN OUT
          # of `KNOWN_TICKERS`, the consistency gate reported zero failures and C11 zero
          # problems. C11 cannot reach it either, and NOT for P11.69's reason: the list is built
          # by `"...".split()`, an ast.Call, and `regression._registry_keys` walks only the four
          # literal container nodes, so naming that table in REGISTRY_DICTS would not touch it.
          # This declares the WATCHED-NAME COUNT as its own denominator and nothing more — what
          # C12b examines is untouched, because widening a gate check's scope is a decision C0
          # must be told about in its own right (P10.41/P10.42) and declaring a denominator that
          # already exists is not that. The floor is 46, TODAY'S MEASURED VALUE against the 46
          # names the shipped list carries, and it RATCHETS: it rises when a name is added, in
          # the same pass, exactly as `C14 prose rows named by a C1 entry` above rises with the
          # entries that raise it. A release that drops a name fails here before C12b is reached.
          "C12b names watched": 46,
          # v61: the register may not quietly shrink. A row deleted is a defect lost,
          # and losing findings between versions is this project's oldest failure.
          # v64 / P8.57: this floor was the WHOLE of that protection, and it could not bind —
          # 85 against a register of 98 is thirteen rows of slack, and only eight rows are
          # OPEN. Deleting every OPEN row, both BLOCKING ones included, left 90 and the gate
          # returned PASS. The floor stays as a coarse shrink alarm; the row-level guard is
          # `C14 prior OPEN rows` below, which compares ID SETS against the previous package.
          "C14 defects tracked": 85,
          # The count of previous-release ids actually compared. A comparison that examined
          # nothing may not print PASS: that is C0's whole contract, and this limb is exactly
          # the shape of check that had been evading it.
          # v64 / P8.48: `C14 prior OPEN rows` was the only denominator here, which declared
          # the size of the OPEN subset and said nothing about the ninety rows the comparison
          # was not making. The whole-register denominator is the one that binds now; the OPEN
          # count stays beside it because the OPEN promise is worded separately and is checked
          # separately, and a reader is entitled to see both numbers.
          "C14 prior rows compared": 1, "C14 prior OPEN rows": 1,
          # v69 / P11.49, second limb · THE C1 ENTRY THAT WAS NEVER WRITTEN.
          # SKILL.md:769 mandates that a rule changed in a release gets its C1 regression entry
          # in the SAME PASS, and this module's own extension protocol says the same thing at
          # the head of the file. Measured against the shipped register: of 55 rows marked FIXED
          # whose site is SKILL.md or references/*.md, exactly 12 are named by a C1 entry. The
          # other 43 corrected rules — P6.8, P6.13 and P6.17 among them — can be restated the
          # old way at a SECOND site with the whole gate clean, which is what P6.8 did.
          # THIS IS A COUNTED REPORT, NOT A BLOCK, and the reason is stated rather than hidden:
          # failing the build on day one for 43 rows of pre-existing debt is a gate people learn
          # to bypass (P7.7), and weakening it to nothing is P1.8 again. So the DENOMINATOR is
          # declared (how many prose-sited FIXED rows there are) and the COVERAGE is declared
          # with a floor that RATCHETS — 12 is today's real value, and it may only be raised.
          # A release that writes a C1 entry raises it; a release that DELETES one fails C0 here
          # before it reaches C11.
          # 13 is TODAY'S MEASURED VALUE, not a target: 55 prose-sited FIXED rows, 13 of them
          # named by an entry. The v69 pass wrote 34 entries naming rows that are still OPEN as
          # this ships; when those rows are flipped to FIXED the measured value rises to about
          # 42 and this floor must be raised with it, in the same pass, exactly as the entry
          # itself must be written in the same pass as the change.
          "C14 prose-sited FIXED rows": 40, "C14 prose rows named by a C1 entry": 13}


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

# THE ONE PRICE PATTERN. C12 (the header) and C12b (the whole runtime-read surface) read this
# object and nothing else.
# v64 / P8.25: THERE WERE THREE REGEXES AND TWO READINGS OF ONE SENTENCE. The rule at the C12
# site says "A PRICE is a currency amount WITH CENTS"; C12's dollar branch demanded `\d{2}`,
# C12's currency branch allowed `\d{1,2}`, and this pattern demanded `\d{2}` on both. So
# `$ 1,306.3` in the Phase-0 version header was INVISIBLE to the wall while the identical
# `USD 1,306.3` failed the build, and C12b saw neither. Worse in that direction than in this
# one: the limb that let a one-decimal quote through is the 555k-char RUNTIME limb, the one
# that actually stands between a locked valuation and a price. FactSet renders one-decimal
# currency amounts -- the shell the v60 comment below quotes -- which is why the currency
# branch was widened in v60 and the `$` branch was left behind. The decimal class is stated
# ONCE now, and it is one-or-two, NOT one-or-more: a threshold is a round magnitude ($10bn,
# $50/month) and the trailing \b already refuses "$10.5bn".
# P1.9 (this regex once carried the very hole it was written to catch) and P2.3 (a regex fix
# that silently narrowed while its test watched a dead detector) are why the widening was
# MEASURED rather than argued. Verified against the shipped v63 corpus: the wider class adds
# ZERO hits in 555,505 runtime characters, on a ticker line or off one, so it flags nothing
# that was already there.
# The amount is a NAMED literal, byte-identical to `sources._PRICE_AMOUNT`, and
# pipeline/test_sources.py asserts the two are equal string-for-string (P8.49). Two copies
# that merely agree today is exactly how the gate came to refuse a price the RUNTIME wall
# accepted — the wall has two halves and they must be one predicate.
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
    # v66 / P8.83: THE STDLIB WAS KEPT BY A HARD-CODED `/usr` PREFIX. The filter below used to
    # read `p.startswith('/usr') or 'site-packages' in p`, which is a machine-specific absolute
    # path standing in for "the interpreter's own modules" -- the same species as P7.9's
    # `/home/claude/v37/scripts` and P4.14, one layer down and inside THE GATE. Any interpreter
    # not rooted at /usr loses the pure-Python stdlib entirely: on a GitHub runner with
    # actions/setup-python the stdlib is under /opt/hostedtoolcache, so C5 reported
    # "primitives: ModuleNotFoundError: No module named 'datetime'" and FAILED the build for
    # three of its 39 mandated calls. pyenv, conda, Homebrew, a venv in $HOME and Windows all
    # break it the same way. The interpreter is asked where its own modules are now, through
    # `sysconfig`, which is what "the standard library" means and cannot go stale.
    code = (
        "import sys, json, sysconfig;"
        "_keep = [p for p in ("
        "  sysconfig.get_paths().get('stdlib'), sysconfig.get_paths().get('platstdlib'),"
        "  sysconfig.get_paths().get('purelib'), sysconfig.get_paths().get('platlib'),"
        ") if p];"
        # lib-dynload (C extensions) and the stdlib zip are on sys.path but are not named by
        # get_paths(); they live under the stdlib prefix, so keep anything rooted there.
        "_keep += [p for p in sys.path if p and any("
        "    p == k or p.startswith(k.rstrip('/') + '/') for k in _keep)];"
        "_keep += [p for p in sys.path if 'site-packages' in p or 'dist-packages' in p];"
        f"sys.path[:] = [{os.path.join(root,'pipeline')!r}, {os.path.join(root,'scripts')!r}]"
        " + list(dict.fromkeys(_keep));"
        f"import {mod} as m;"
        "print(json.dumps({'file': m.__file__, 'attrs': dir(m)}))"
    )
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        return None, (r.stderr.strip().splitlines() or ["import failed"])[-1]
    return json.loads(r.stdout), None


class GateError(RuntimeError):
    """The gate could not be run as specified — as distinct from the artifact being bad.

    v64 / P8.57: the new C14 limb reads a SECOND package, and every way that can go wrong used
    to have no vocabulary here. An unclassified RuntimeError cannot be routed by
    `interventions.Handler`, so this carries a `.code`; a caller can tell "you pointed me at a
    package that is not there" (fix the invocation) from "this release deleted an OPEN row"
    (fix the release). It is raised, never swallowed: a gate that cannot run has not passed."""

    def __init__(self, code, msg):
        super().__init__(f"{code}: {msg}")
        self.code = code


PREV_PACKAGE_ENV = "STOCK_ANALYSIS_PREV_PACKAGE"


def _version_key(path):
    """(major, minor, ...) from `stock-analysis-vNN[.N].skill`, or None if unparseable."""
    m = re.search(r"-v([0-9]+(?:\.[0-9]+)*)\.skill$", os.path.basename(path))
    return tuple(int(x) for x in m.group(1).split(".")) if m else None


def _previous_package(package):
    """The package this release is compared against, and why. Returns (path, reason).

    WHERE IT COMES FROM, AND WHY (v64 / P8.57). C14's new limb needs the PREVIOUS release's own
    register, and there is exactly one place in this repository that already answers "which
    package came before this one": release.sh's C11 step, which lists
    `stock-analysis-v*.skill` NEXT TO THE PACKAGE IT JUST BUILT, drops the one under test and
    takes the highest version left. This mirrors that rule deliberately — C11 and C14 must
    judge the SAME PAIR, or the two release-over-release checks are reporting on two different
    histories and the build's own narration ("no silent loss, against v62") is a lie about C14.
    Discovery is therefore relative to the package under test, not to the working tree: rule
    219 says the gate looks at packages, and a working-tree-relative search would have found
    whatever happened to be lying in the repo.

    `STOCK_ANALYSIS_PREV_PACKAGE` overrides it for a caller that knows better (a test, a
    re-gate of an old artifact). An override that names a file which is not there RAISES — it
    does NOT quietly fall back to discovery, because the whole failure mode this limb exists to
    stop is a comparison that silently examined nothing.
    """
    if PREV_PACKAGE_ENV in os.environ:
        p = os.environ[PREV_PACKAGE_ENV]
        if not os.path.isfile(p):
            raise GateError("C14-PREV-NOT-FOUND",
                            f"{PREV_PACKAGE_ENV}={p!r} names no file. Point it at the previous "
                            f"release's .skill, or unset it to let the gate find the package "
                            f"beside the one under test.")
        return p, f"{PREV_PACKAGE_ENV}={os.path.basename(p)}"
    if not package:
        return None, ("no package under test — the gate is inspecting a working tree, which is "
                      "not a release verdict for anything")
    here = os.path.dirname(os.path.abspath(package))
    mine = os.path.realpath(package)
    cands = [(k, p) for p in sorted(glob.glob(os.path.join(here, "stock-analysis-v*.skill")))
             for k in [_version_key(p)]
             if k is not None and os.path.realpath(p) != mine]
    if not cands:
        return None, (f"no other stock-analysis-v*.skill sits beside {os.path.basename(package)} "
                      f"in {here} — there is no previous register to compare against")
    return max(cands)[1], f"highest-versioned sibling in {here}"


def _register_rows(root, whose):
    """The defect register AS SHIPPED IN THAT PACKAGE, or a raise naming which package failed.

    v64 / P8.57: read in a subprocess for the same reason `_import_from` does — this file's own
    directory is on sys.path[0] and would otherwise answer with the DEVELOPER'S register, which
    is the exact substitution rule 219 exists to forbid, and which would make the comparison
    compare the working tree with itself.
    """
    path = os.path.join(root, "pipeline", "defects.py")
    if not os.path.exists(path):
        raise GateError("C14-REGISTER-ABSENT",
                        f"{whose} carries no pipeline/defects.py. If that package predates the "
                        f"register, gate against one that does not; if it does not, the "
                        f"register was deleted and that is the finding.")
    code = ("import sys, json;"
            f"sys.path[:] = [{os.path.join(root, 'pipeline')!r}];"
            "import defects as X;"
            "print(json.dumps(X.DEFECTS))")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise GateError("C14-REGISTER-UNREADABLE",
                        f"{whose}'s pipeline/defects.py did not import: "
                        f"{(r.stderr.strip().splitlines() or ['no stderr'])[-1][:160]}")
    return json.loads(r.stdout)


def check(package=None, root=None, tree=TREE, verbose=True):
    """Run the gate. `package` is the .skill under test and is REQUIRED for a real verdict:
    without it the gate can only inspect a working tree, which is not what ships."""
    # `skipped` — a limb that COULD NOT RUN, with the reason. v64 / P8.57: the C14 comparison
    # needs a second package, and a gate run standalone may not have one. A limb in here is
    # neither PASS nor FAIL: C0 prints it as SKIP with its reason and the verdict banner
    # repeats the count, so "nothing was compared" can never read as "nothing was wrong".
    fails, counts, skipped, tmp = [], {}, {}, None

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
        # v64 / P8.60: `C2 docs` used to be assigned here alongside C1 and C3, which meant C0's
        # declared denominator for C2 was THE NUMBER OF DOCUMENTS OPENED — a quantity C2's own
        # verdict does not depend on. C2's pattern is case-sensitive and anchored on one
        # sentence; lower-case that sentence and C2 matches zero segments, examines nothing,
        # and prints PASS while C0 prints "C2 docs 12 (floor 5)" beside it. C2 now declares
        # `C2 enum segments` — what it actually looked at — and the doc count stays only as
        # C1's and C3's, which is whose it always was.
        counts["C1 docs"] = counts["C3 docs"] = len(docs)

        say("\nC1  contradictions — a rule changed and its old text survived")
        # v69 / P11.52: the count of phrasings this loop actually scanned — the quantity C1's
        # verdict depends on. It was never declared, so emptying CONTRADICTIONS left C1 with
        # nothing to look for and C0 printed the DOCUMENT count beside it as a pass.
        c1_scanned = set()
        for label, rule, phrasings in CONTRADICTIONS:
            live = []
            for path, text in docs.items():
                for ph in phrasings:
                    c1_scanned.add((label, ph))
                    # v66 / P9.40: this walked LINES and excused a hit whenever the line
                    # carried a marker anywhere. A line here is a paragraph of up to ~2,900
                    # characters, so the excuse covered 12.9% of the rulebook. It is a
                    # 200-character range around the phrase now.
                    for ln, snippet in _live_hits(text, ph):
                        live.append(f"{path}:{ln}: {snippet}")
            say(f"  {'PASS' if not live else 'FAIL'}  {label}  (canonical: {rule})")
            for h in live[:3]:
                say(f"          LIVE STALE -> {h}")
            if live:
                fails.append(("C1", label, live))
        counts["C1 phrasings"] = len(c1_scanned)
        say(f"  {len(CONTRADICTIONS)} entr(ies) · {len(c1_scanned)} phrasing(s) scanned across "
            f"{len(docs)} document(s)")

        say("\nC2  enumerations that must be complete wherever they appear")
        segments = 0
        for label, members, pattern in ENUMERATIONS:
            bad, hits = [], 0
            for path, text in docs.items():
                for m in re.finditer(pattern, text):
                    hits += 1
                    seg = m.group(0)
                    # v66 / P9.47: `x not in seg` — a bare substring test — counted `TTM` as
                    # present because `TTM·BRIDGED` was in the segment, so deleting EITHER
                    # stamp passed with missing=[].
                    missing = [x for x in members if not _member_present(seg, x)]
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
        # for, one check further along (v64 / P8.60).
        counts["C2 enum segments"] = segments

        say("\nC3  explicit deletions must not appear as live text")
        # v69 / P11.52: same as C1 above — DELETIONS carries one entry, and emptying it left C3
        # examining nothing while C0 read out the twelve documents it had merely opened.
        c3_scanned = set()
        for label, phrase in DELETIONS:
            if docs:
                c3_scanned.add(phrase)
            # v66 / P9.40: the same per-line excuse C1 carried, and the same fix — a marker
            # anywhere in a 2,900-character paragraph used to switch this check off for the
            # whole of it.
            live = [f"{p}:{n}: {snip}" for p, t in docs.items()
                    for n, snip in _live_hits(t, phrase)]
            say(f"  {'PASS' if not live else 'FAIL'}  {label}")
            for h in live[:3]:
                say(f"          LIVE -> {h}")
            if live:
                fails.append(("C3", label, live))
        counts["C3 phrasings"] = len(c3_scanned)
        say(f"  {len(DELETIONS)} entr(ies) · {len(c3_scanned)} phrase(s) scanned across "
            f"{len(docs)} document(s)")

        say("\nC3b passages that must STILL BE THERE — the converse C1 and C3 cannot express")
        # v69 / P11.30: a reservation deleted, or an anchor another check depends on quietly
        # reworded, is invisible to every other limb here. `docs` is indexed by nothing: the
        # passage must appear in SOME shipped document, which is exactly the claim.
        req = 0
        for label, why, passages in REQUIRED_PASSAGES:
            req += 1
            absent = [p for p in passages
                      if not any(p in text for text in docs.values())]
            say(f"  {'PASS' if not absent else 'FAIL'}  {label}  (canonical: {why}; "
                f"{len(passages)} passage(s))")
            for p in absent[:3]:
                say(f"          GONE -> {p[:80]}")
            if absent:
                fails.append(("C3b", f"{label} — a passage that must remain is GONE from the "
                                     f"corpus ({why})", absent))
        counts["C3b required passages"] = req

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
        # v66 / P9.51: THIS LIMB PRINTED FAIL AND DID NOT FAIL THE BUILD. It had no
        # `fails.append` at all, unlike the fixture limb three lines below, so the only thing
        # standing behind it was C0's "C6 source modules": 12 floor — a printed C6 failure
        # attributed to a different check, and gone entirely the day that floor is lowered or
        # that count key renamed. Unreachable today (src == [] is the only input that prints
        # FAIL, and C0 catches that), so this was a latent escape rather than a live one.
        if not src:
            fails.append(("C6", "no source modules in the package", [str(len(src))]))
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
        # v64 / P8.25: this limb held its OWN two regexes, whose decimal classes disagreed with
        # each other and with C12b's -- `$ 1,306.3` passed the header wall, `USD 1,306.3` on the
        # same line failed the build. Both limbs now read the single `_PRICE` above; there is
        # one definition of "a price" in the module and no second copy left to drift.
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
        # v78 / P11.138: the character count declared above is what this limb OPENED; the
        # quantity its verdict depends on is how many names it watches, and that was declared
        # nowhere, so `KNOWN_TICKERS` could lose an entry with the whole gate green. It is
        # counted here, beside the characters, and held to a ratcheting floor at C0.
        counts["C12b names watched"] = len(KNOWN_TICKERS)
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
            # v64 / P8.57: the reader here used to substitute an EMPTY LIST whenever the
            # subprocess exited non-zero. A register that crashed on read therefore became a
            # register with no rows — no duplicate ids, no FIXED row missing a test, no OPEN
            # row to lose — so C14 printed "PASS 0 defects tracked" and only C0's floor stood
            # between that and a shipped release. It raises now, named, and the raise IS the
            # finding: a register that cannot be read has not been checked.
            rows = _register_rows(root, os.path.basename(package) if package else f"tree {root}")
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

            # ---- v69 / P11.49, second limb · A FIXED PROSE ROW WITH NO C1 ENTRY IS A ONE-TIME
            # EDIT, NOT A RULE CHANGE. `d["where"]` is indexed, never .get: a row with no site
            # cannot be classified, and guessing one would decide the very fact this limb turns
            # on. Reported and COUNTED rather than failed — see the two floors at FLOORS, where
            # the reason is written out. The coverage floor ratchets; the denominator floor says
            # the limb looked at a real register rather than an empty one.
            prose_fixed = [d for d in rows if d["status"] == "FIXED" and _prose_sited(d["where"])]
            unnamed = sorted(d["id"] for d in prose_fixed if not _c1_names(d["id"]))
            counts["C14 prose-sited FIXED rows"] = len(prose_fixed)
            counts["C14 prose rows named by a C1 entry"] = len(prose_fixed) - len(unnamed)
            say(f"  REPORT  {len(prose_fixed) - len(unnamed)} of {len(prose_fixed)} FIXED rows "
                f"sited in SKILL.md or references/ are named by a C1 entry; "
                f"{len(unnamed)} are NOT — each of those is a corrected rule that can be "
                f"restated the old way at a second site with this gate clean "
                f"(SKILL.md:769 requires the entry in the same pass as the change)")
            if unnamed:
                say(f"          unnamed: {', '.join(unnamed[:12])}"
                    f"{' …' if len(unnamed) > 12 else ''}")

            # ---- v64 / P8.57 · THE OPEN-ROW SET, AGAINST THE PREVIOUS RELEASE'S OWN REGISTER
            # CLAUDE.md and this register's own docstring both promise that a row marked OPEN,
            # deleted, FAILS THE BUILD. Nothing enforced it. The whole protection was C0's
            # floor on the TOTAL row count -- 85 against a register of 98, thirteen rows of
            # slack, when only eight rows are OPEN -- so the guard could not bind: deleting
            # every OPEN row, both BLOCKING ones included, left 90 rows and the gate returned
            # PASS. Reproduced against the real v63 package. C11 was no help either; DEFECTS is
            # a list of calls, not one of REGISTRY_DICTS, and a row id matches none of its
            # PATTERNS.
            # A count cannot see a deletion. An ID SET can: a row legitimately leaving OPEN
            # does so by becoming FIXED or SUPERSEDED, and both keep the row -- so every id
            # that was OPEN in the previous package must still be SOMEWHERE in this one,
            # whatever its status. Absent means deleted, and deleted is the finding.
            # v64 / P8.48: the comparison landed for P8.57 covering the OPEN rows ONLY, and that
            # left the other ninety rows guarded by nothing but the coarse total-count floor
            # this limb was written because it could not bind. A FIXED row IS the record that a
            # repair has a test — id, test file and probe string — so deleting one deletes the
            # only thing C14 checks a repair against, and the row's own claim with it. Every id
            # in the previous register is compared now, whatever its status. The two failures
            # stay worded apart: an OPEN row deleted breaks the promise CLAUDE.md makes in so
            # many words, a FIXED or SUPERSEDED row deleted breaks the register's other one,
            # and a message that blurred them would leave the reader guessing which.
            prev_pkg, prev_why = _previous_package(package)
            if prev_pkg is None:
                counts["C14 prior rows compared"] = counts["C14 prior OPEN rows"] = 0
                skipped["C14 prior rows compared"] = prev_why
                skipped["C14 prior OPEN rows"] = prev_why
                say(f"  SKIP  the previous-release OPEN-row comparison DID NOT RUN: {prev_why}. "
                    f"Nothing here can see an OPEN row deleted, so the register is UNVERIFIED "
                    f"for this run — set {PREV_PACKAGE_ENV} or gate beside the prior package.")
            else:
                proot, ptmp = _extract(prev_pkg)
                try:
                    prev_rows = _register_rows(proot, os.path.basename(prev_pkg))
                finally:
                    shutil.rmtree(ptmp, ignore_errors=True)
                pname = os.path.basename(prev_pkg)
                # d["status"] indexed, never .get: a prior row with no status is a broken
                # register, and guessing a status for it would be inventing the very fact the
                # comparison turns on.
                prev_status = {d["id"]: d["status"] for d in prev_rows}
                prev_open = sorted(i for i, s in prev_status.items() if s == "OPEN")
                prev_ids = sorted(prev_status)
                counts["C14 prior rows compared"] = len(prev_ids)
                counts["C14 prior OPEN rows"] = len(prev_open)

                lost_open = [i for i in prev_open if i not in seen]
                lost_other = [i for i in prev_ids if i not in seen and i not in prev_open]
                for i in lost_open:
                    bad_reg.append(
                        f"{i}: was OPEN in {pname} and is GONE from "
                        f"this register — a row leaves OPEN by becoming FIXED or "
                        f"SUPERSEDED, which keeps it visible; deleting it loses the defect")
                for i in lost_other:
                    bad_reg.append(
                        f"{i}: stood in {pname} as {prev_status[i]} and is GONE from this "
                        f"register — a row may change status, it may not disappear. A FIXED "
                        f"row is the record that the repair has a test, and C14 cannot check "
                        f"a test it can no longer see named")
                say(f"  {'PASS' if not (lost_open or lost_other) else 'FAIL'}  "
                    f"{len(prev_ids)} row(s) in {pname} ({prev_why}); still present here: "
                    f"{len(prev_ids) - len(lost_open) - len(lost_other)}; "
                    f"DELETED: {sorted(lost_open + lost_other) or 'none'}")
                if not prev_open:
                    # Not a pass and not a failure: the prior register had nothing OPEN to
                    # lose. Saying so beats a floor that fails a release for a clean history --
                    # a gate that cries wolf is a gate people learn to bypass (P7.7). The
                    # WHOLE-SET line above still binds, so the register is not unwatched here;
                    # only this one sub-limb has nothing to look at (v64 / P8.48).
                    skipped["C14 prior OPEN rows"] = (
                        f"{pname} carries {len(prev_rows)} row(s), none OPEN")
                    say(f"  SKIP  {pname} has no OPEN rows to compare "
                        f"against ({len(prev_rows)} rows read)")
                else:
                    say(f"  {'PASS' if not lost_open else 'FAIL'}  {len(prev_open)} of them "
                        f"OPEN; DELETED: {lost_open or 'none'}")
            for h in bad_reg[:5]:
                say(f"          {h}")
        if bad_reg:
            fails.append(("C14", "the defect register does not hold", bad_reg))

        say("\nC0  vacuity guard — did each check actually examine anything?")
        thin = []
        for k, floor in FLOORS.items():
            # v64 / P8.57: a limb that could not run at all is reported as SKIP, not scored
            # against its floor. It is still printed, by name, with the reason — the one thing
            # a limb that examined nothing may never be is invisible.
            if k in skipped:
                say(f"  SKIP  {k:22s}  --  {skipped[k]}")
                continue
            n = counts.get(k, 0)
            mark = "PASS" if n >= floor else "FAIL"
            say(f"  {mark}  {k:22s} {n:3d}  (floor {floor})")
            if n < floor:
                thin.append(f"{k}={n} < {floor}")
        if thin:
            fails.append(("C0", "a check examined too little to mean anything", thin))

        say("\n" + "=" * 62)
        # v64 / P8.57: the banner used to say PASS or FAIL and nothing else, so a limb that had
        # not run left no trace in the one line a reader actually reads. A skipped limb is
        # named here as well as at C0.
        verdict = 'PASS' if not fails else 'FAIL — ' + str(len(fails)) + ' problem(s)'
        if skipped:
            verdict += (f"  [{len(skipped)} limb(s) SKIPPED, NOT VERIFIED: "
                        + ", ".join(sorted(skipped)) + "]")
        say(f"  CONSISTENCY GATE: {verdict}")
        say("=" * 62)
        return fails
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    pkg = sys.argv[1] if len(sys.argv) > 1 else None
    sys.exit(1 if check(package=pkg) else 0)
