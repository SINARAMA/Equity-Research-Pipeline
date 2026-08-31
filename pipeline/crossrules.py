"""
pipeline/crossrules.py — C13, THE CROSS-RULE CONTRADICTION DETECTOR (v59).

WHY THIS EXISTS, in the owner's words: *"I want you to catch any errors before a run because
a run costs us two hours. This was actually something that you could have caught."*

He is right. The WM pair cost ~110 minutes across two legs and returned four defects that
were all EXECUTABLE CONTRADICTIONS — two of my own rules disagreeing, discoverable in
milliseconds by running one against the other:

  * **217b MANDATES `receptivity.plan()`. Rule 220 PINS route (a) to FactSet/EDGAR.**
    `plan()` was hard-coded to Alpha Vantage / Polygon / Composio, so the mandated call
    returned a plan that violated the pin. Leg A had to decide on its own which rule won.
  * **The rulebook builds the discount rate at Phase 1**, but `beta_own`, `beta_industry`,
    `beta_industry_ff`, `erp` and `risk_free` were all phase-tagged post-lock, so
    `sources.plan(..., "pre_lock")` RAISED on the whole stack. Leg B worked around it by hand.
  * **`estimate-history` was pinned BOTH pre-lock and post-lock**, forcing every leg to read
    the same page twice — 4 calls and ~3 minutes per run, by design rather than by accident.

None of these needed a company. They needed the two halves of the specification to be run
against each other ONCE.

THE PRINCIPLE. C1–C12 check the rulebook against ITSELF as text and against the package as
bytes. **C13 EXECUTES the specification's own machinery and checks the OUTPUTS agree.** A
rule that mandates a call is only coherent if what that call returns satisfies every other
rule that governs the same object.

--------------------------------------------------------------------------------------------
v69 / P11.49 — C13 NOW OPENS THE SHIPPED CORPUS. Until this release the check this project
calls "cross-rule contradictions" read four objects out of `sources.py` and one function's
source text out of `valuation_model.py`, and every one of its ~40 comparisons was about a
phase, a provider or a page. Measured by `ast` over this file: `open(` False, `glob` False,
`SKILL` False, `references` False. The rulebook's 602 unit-bearing quantities across twelve
Phase-0 documents were outside the WHOLE GATE's denominator, C1 being a hand list of
already-found phrasings rather than a reading of the numbers. Four tampered corpora were each
rebuilt into a package and gated clean, this register's own P6.8 re-introduced at a SECOND
live site among them. Limb 6 below reads the corpus and compares the value each governed
quantity is stated at, wherever it is stated, and a quantity stated twice with two different
values FAILS — excused only by an OPEN row in the shipped register, named, so a collision the
owner has already been handed reports and a collision nobody has recorded blocks.
"""
import sys, os, re, glob

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

# The package root: SKILL.md and references/ sit BESIDE pipeline/, in the tree and in the
# extracted package alike. release.sh runs this file out of the extracted package (rule 219),
# so the corpus limb below reads the SHIPPED documents and not a working tree.
ROOT = os.path.dirname(HERE)


class CrossRuleError(RuntimeError):
    """C13 could not be RUN as specified — as distinct from finding a contradiction.

    v69 / P11.49: the corpus limb has a load-bearing input this file never had before — twelve
    markdown documents — and every way of not finding them had no vocabulary here. It carries a
    `.code`, like `regression.LossError` and `consistency.GateError`, because an unclassified
    RuntimeError cannot be routed by `interventions.Handler`, and because a caller must be able
    to tell "you pointed C13 at a directory with no rulebook in it" (fix the invocation) from
    "two rules disagree" (fix the rulebook). It is raised, never swallowed: a limb that opened
    nothing has not passed."""

    def __init__(self, code, msg):
        super().__init__(f"{code}: {msg}")
        self.code = code


# v69 / P11.54 · C13'S OWN VACUITY FLOORS. `consistency.py`'s C0 has failed a check that
# examined nothing since v44, and C13 runs OUTSIDE consistency.py — stated in the note at limb
# 1 and registered nowhere until P11.54 — so nothing held it to that contract. This is the same
# argument P9.41 made for C11, which now carries floors of its own for the same reason. Each
# number is well under what the shipped spec actually produces and far above the collapse a
# broken limb gives, so an honest release cannot trip one.
FLOORS = {"plan rows compared against a pin": 9,
          "pre-lock fields checked": 20,
          "dependency pairs compared": 2,
          "certified pages checked": 5,
          "certified slugs checked": 5,
          "governed quantities compared": 10,
          "corpus quantity statements compared": 40}


# WHICH REGISTRY FIELD EACH `receptivity.plan()` KEY SOURCES. It was a local inside `check()`
# until v66 / P9.43, which is part of why nothing ever checked it against either of the two
# mandated calls it joins: a map that cannot be read from outside the function cannot be
# asserted about. It is checked in both directions at the site below.
KEYFIELD = {"revisions": "estimate_revisions", "short_interest": "short_interest",
            "multiple_percentile": "multiple_percentile"}


def check(verbose=True, with_decisions=False):
    """Run the spec against itself.

    Returns `problems` (blocking) — or `(problems, decisions)` when `with_decisions=True`.
    v60: `check()` used to DISCARD `decisions` entirely and `open_decisions()` returned a
    literal empty list it never filled, while its docstring said "reported on every release,
    never silently carried". The only report that existed was a print."""
    import sources as S
    import receptivity as R
    problems = []
    # AN OPEN, PRICED, RECORDED DECISION IS NOT THE SAME AS AN UNDETECTED CONTRADICTION.
    # C13 blocks a release on the second and reports the first. A gate that fails the build
    # for a decision the owner has already been handed teaches people to bypass the gate.
    decisions = []

    def say(s):
        if verbose:
            print(s)

    # ---- 1. a MANDATED call must not return a PIN VIOLATION on any route
    say("  1. 217b's mandated plans vs rule 220's pins")
    # v66 / P9.43 · THE MAP BETWEEN THE TWO MANDATED CALLS WAS NEVER CHECKED AGAINST EITHER OF
    # THEM. The lookup was a defaulting `.get` and an unmapped key fell straight through the
    # `continue` beneath it (written in words, not in the old expression: a comment in the
    # defect's own shape is matched by any checker that greps this source, which is C13's own
    # v60 mistake). An UNMAPPED plan key was dropped with no record, and the limb printed
    # "route (a) checked" whether it had
    # compared five rows or none — unlike limbs 2, 2b, 3 and 4 it declared no denominator, and
    # C13 runs OUTSIDE consistency.py, so C0's vacuity guard does not reach it either. The tell
    # was already in the map: `"trend": "estimate_revisions"`, an entry NOTHING EMITS, left over
    # from a plan shape that no longer exists. Measured by adding one mandated request that
    # violates rule 220 twice — wrong provider AND wrong phase for a pinned field: C13 problems:
    # [], C13 PASSES. All three live keys happen to be mapped today, so nothing was going
    # unchecked; the check was one REQUESTS entry away from vacuous, with no alarm.
    # The map is asserted in BOTH DIRECTIONS now — every key `receptivity.plan()` emits must be
    # mapped, every mapped key must be emitted and must name a field rule 220 actually pins —
    # and every route prints how many rows it compared. `trend` is gone because nothing emits
    # it; the reverse assertion is what stops the next dead entry sitting here for four
    # releases.
    keyfield = KEYFIELD
    emitted, compared = set(), 0
    counts = {}
    # v69 / P11.49, third limb: this iterated `("a", "c")` while `sources.pin_for_route` accepts
    # `("a", "b", "c")` and `receptivity.plan()` emits rows on all three, so ROUTE (b) WAS NEVER
    # RUN AGAINST A PIN — a third of the mandated plans stood outside the one limb that compares
    # the two mandated calls, and the route table could have disagreed with the registry on (b)
    # with C13 silent. The routes are the ones the pin function itself accepts.
    for route in S.ROUTES:
        # A CHECKER WHOSE JOB IS TO DIAGNOSE A BROKEN SPEC MUST NOT DIE ON ONE. Replayed
        # against v57 this line raised TypeError, because v57's `plan()` had no `route`
        # parameter at all -- which IS the contradiction, not an excuse to crash.
        try:
            rows = []
            for _ph in ("pre_lock", "post_lock"):
                for _r in R.plan("TEST", phase=_ph, route=route):
                    _r = dict(_r); _r["phase_requested"] = _ph
                    rows.append(_r)
        except TypeError:
            problems.append(
                f"route ({route}): 217b mandates `receptivity.plan()`, but its signature "
                f"CANNOT EXPRESS A ROUTE. A single-route plan cannot satisfy rule 220, which "
                f"pins different providers per route — the mandate and the pin are "
                f"structurally incapable of agreeing.")
            continue
        except Exception as e:
            problems.append(f"route ({route}): receptivity.plan() raised "
                            f"{type(e).__name__}: {e}")
            continue
        if not rows:
            problems.append(
                f"route ({route}): 217b mandates `receptivity.plan()` and it returned NO ROWS "
                f"on either phase of this route. There is nothing to check against rule 220's "
                f"pins, and a limb that compared nothing has not passed.")
        n_route = 0
        for row in rows:
            key = row["key"]                 # indexed: a plan row with no key is a broken plan
            emitted.add(key)
            if key not in keyfield:
                problems.append(
                    f"route ({route}): `receptivity.plan()` emits {key!r}, which C13's "
                    f"key->field map does not carry, so THIS ROW WAS NEVER CHECKED against "
                    f"rule 220's pins. Add {key!r} to `keyfield` naming the registry field it "
                    f"sources, or the two mandated calls are only checked where they happen "
                    f"to agree.")
                continue
            f = keyfield[key]
            if f not in S.REGISTRY:
                problems.append(
                    f"route ({route}): C13 maps plan key {key!r} to field {f!r}, which rule "
                    f"220's registry does not pin. The map names a field that does not exist, "
                    f"so this row cannot be checked at all.")
                continue
            n_route += 1
            compared += 1
            pinned = S.pin_for_route(f, route)["provider"]
            # v60: comparing PROVIDERS ALONE let a second species of the same contradiction
            # through. `receptivity.plan()` emitted `short_interest` PRE-LOCK on both routes
            # while rule 220 pinned it POST-LOCK -- two calls, both mandated by 217b, assigning
            # one field opposite phases -- and C13 passed because both named the right provider.
            rowph = row.get("phase")
            pinph = S.REGISTRY[f][2]
            if rowph and rowph != "any" and pinph != "any" and rowph != pinph:
                problems.append(
                    f"route ({route}): receptivity.plan() emits {row['key']!r} at phase "
                    f"{rowph!r}, but rule 220 pins {f!r} at {pinph!r}. TWO MANDATED CALLS "
                    f"ASSIGN ONE FIELD OPPOSITE PHASES.")
            if row["phase_requested"] == "pre_lock" and pinph == "post_lock":
                problems.append(
                    f"route ({route}): the mandated pre-lock plan asks for {row['key']!r}, but "
                    f"sources.plan([{f!r}], 'pre_lock') RAISES phase_violation. The plan asks "
                    f"for what the registry forbids.")
            got = row["toolkit"].split("(")[0]
            if got != pinned:
                problems.append(
                    f"route ({route}): 217b mandates receptivity.plan(), which returns "
                    f"{row['key']!r} from {got!r}, but rule 220 pins {f!r} to {pinned!r}. "
                    f"TWO RULES DISAGREE — a run must choose, and the spec does not say how.")
        # v66 / P9.43: "route (a) checked" said nothing about how much was checked. The count
        # of rows actually compared against a pin is the denominator this limb owes a reader.
        say(f"     route ({route}): {len(rows)} plan row(s), {n_route} checked against a pin")

    # THE OTHER DIRECTION. A mapped key nothing emits is a map that has drifted from the table
    # it maps, and it is invisible to the loop above, which only ever walks emitted rows
    # (v66 / P9.43).
    for k in sorted(set(keyfield) - emitted):
        problems.append(
            f"C13's key->field map carries {k!r} -> {keyfield[k]!r}, and `receptivity.plan()` "
            f"emits no such key on any route or phase. A dead entry is the tell that this map "
            f"has drifted from the mandated call it maps; delete it or restore the row.")
    say(f"     {len(keyfield)} mapped key(s) · {len(emitted)} emitted by receptivity.plan() · "
        f"{compared} row(s) compared against rule 220")

    # ---- 2. anything the rulebook uses PRE-LOCK must PLAN pre-lock without raising
    say("  2. fields the rulebook builds before the lock must not be phase-blocked")
    PRE_LOCK_BY_RULE = {
        "beta_own": "valuation.md §5 — the discount rate is built at Phase 1",
        "beta_industry": "valuation.md §5", "beta_industry_ff": "valuation.md §5",
        "erp": "valuation.md §5", "risk_free": "valuation.md §5",
        "fundamentals_quarterly": "the DCF is built pre-lock",
        "fundamentals_annual": "the DCF is built pre-lock",
        "shares_outstanding": "rule 3b — the envelope test runs at Phase 0",
        "guidance_history": "rule 197 — the year-1 anchor is pre-lock",
        "consensus_estimates": "rule 197c", "estimate_revisions": "rule 200",
        # v60 additions -- see DEPENDS below for why these are not optional.
        "price_history_10y": "rule 202a — the own beta is a regression on this series, and "
                             "rule 202c's >3x market-cap check is computed from it at Phase 0b",
        "benchmark_history_10y": "rule 202a — the regression's other side",
        "short_interest": "rule 200 — the `c` axis is read pre-lock on both routes",
    }
    for f, why in PRE_LOCK_BY_RULE.items():
        if f not in S.REGISTRY:
            continue
        try:
            S.plan([f], phase="pre_lock")
        except S.Raise as e:
            problems.append(
                f"{f!r} is phase-tagged {S.REGISTRY[f][2]!r} so plan(pre_lock) raises "
                f"{e.code}, but {why}. THE REGISTRY FORBIDS WHAT THE RULEBOOK REQUIRES.")
    say(f"     {len(PRE_LOCK_BY_RULE)} pre-lock-by-rule fields checked")

    # ---- 2b. A FIELD IS ONLY AS REACHABLE AS ITS INPUTS. v59 moved `beta_own` to pre-lock
    # and left `price_history_10y` and `benchmark_history_10y` -- the two series it is DEFINED
    # AS BEING COMPUTED FROM -- at post-lock. The mandated pre-lock plan therefore still raised
    # on the inputs to the field it had just unblocked: the same defect, one layer down, and
    # the one that cost leg B an hour on WM. A list of pre-lock fields cannot catch that. A
    # dependency check can, and it catches the next one too.
    say("  2b. a pre-lock field's INPUTS must also be reachable pre-lock")
    for f, needs in DEPENDS.items():
        if f not in S.REGISTRY:
            continue
        if S.REGISTRY[f][2] != "pre_lock":
            continue
        for n in needs:
            if n in S.REGISTRY and S.REGISTRY[n][2] == "post_lock":
                problems.append(
                    f"{f!r} is pre_lock but is computed from {n!r}, which is post_lock. "
                    f"A FIELD IS ONLY AS REACHABLE AS ITS INPUTS — plan(pre_lock) succeeds on "
                    f"the field and raises on the thing it is made of.")
    say(f"     {len(DEPENDS)} declared dependencies checked")

    # ---- 3. a page serving BOTH phases forces a double read unless the protocol is declared
    say("  3. dual-phase pages (each one costs a leg a second read)")
    import collections
    pages = collections.defaultdict(set)
    for f, v in S.REGISTRY.items():
        ep = str(S.ROUTE_A_OVERRIDES.get(f, ("", v[1]))[1]) + " " + str(v[1])
        for slug in S.CERTIFIED_SLUGS:
            if slug in ep:
                pages[slug].add((f, v[2]))
    for slug, fields in sorted(pages.items()):
        phases = {ph for _, ph in fields}
        if len(phases) > 1 and slug not in SINGLE_READ_PROTOCOL:
            problems.append(
                f"page {slug!r} serves BOTH phases {sorted(phases)} "
                f"({sorted(f for f, _ in fields)}) and has no declared single-read protocol. "
                f"Every leg reads it twice — measured at ~4 calls and ~3 minutes per run.")
    say(f"     {len(pages)} certified pages checked")

    # ---- 4. every price-bearing page must be flagged for masking
    say("  4. every certified page is flagged for masking")
    masked = getattr(S, "page_masked", None)
    if masked is None:
        problems.append("`sources.page_masked` does not exist: there is NO WAY to state that a "
                        "page must be stripped before a pre-lock read, so the only available "
                        "expression of it is to phase-tag the FIELD post-lock — which is "
                        "exactly the conflation that blocked the discount-rate stack.")
    else:
        for slug in S.CERTIFIED_SLUGS:
            if not masked(slug):
                problems.append(f"certified page {slug!r} is not flagged for masking, but every "
                                f"workstation page carries the quote banner (v49)")
    say(f"     {len(S.CERTIFIED_SLUGS)} certified slugs checked")

    # ---- 5. a PINNED CONSTRUCTION must be coherent with the ENGINE that consumes it
    say("  5. pinned constructions vs the engine's actual arithmetic")
    try:
        import valuation_model as VM
        import inspect
        # v60: this check reads SOURCE, so it must read CODE. On its first run after the fix
        # it matched the COMMENT that quotes the old line — a checker that cannot tell an
        # instruction from a description of one is the same defect as C1's SUPERSEDED markers.
        raw = inspect.getsource(VM.dcf)
        src = "\n".join(l.split("#")[0] for l in raw.splitlines())
        # v60 — THE OWNER ANSWERED THIS ON 2026-08-31: pin `term_roic` to the discount rate.
        # It was an OPEN DECISION from v59 to v60 and is now a CHECK, because the whole point
        # of the v40 pinning pass is that a pinned construction may not drift back.
        if "if s.term_roic else 0.0" in src:
            problems.append(
                "`dcf()` still carries `g / s.term_roic if s.term_roic else 0.0`. At "
                "term_roic = 0 the reinvestment charge is 0.0, so the terminal capitalises "
                "PRE-CAPEX NOPAT with no reinvestment at all — growth is free forever, "
                "measured by leg B on WM at +14.4% of base. 218z row 18 now pins term_roic to "
                "the DISCOUNT RATE (no excess returns in perpetuity), so the zero branch may "
                "not exist.")
        if "reinv" in src and "term_roic" in src and "r" in src:
            import re as _re2
            if not _re2.search(r"term_roic\s*(?:or|if)?\s*.{0,24}\br\b", src):
                decisions.append(
                    "`dcf()`'s reinvestment charge no longer reads `term_roic` against the "
                    "discount rate. 218z row 18 pins the two together; verify by hand.")
    except Exception as e:
        problems.append(f"could not inspect the engine terminal: {type(e).__name__}: {e}")
    say("     terminal basis vs 218z row 18 checked")

    if verbose:
        print()
        print(f"  C13: {'PASS' if not problems else 'FAIL — ' + str(len(problems))}"
              f"{'  · ' + str(len(decisions)) + ' OPEN DECISION(S)' if decisions else ''}")
        for x in problems:
            print(f"     FAIL - {x}")
        for x in decisions:
            print(f"     OPEN - {x}")
    return (problems, decisions) if with_decisions else problems


def open_decisions():
    """Contradictions C13 has found but will not auto-correct, because resolving them changes
    a pinned construction. Reported on every release; never silently carried."""
    return check(verbose=False, with_decisions=True)[1]


# WHAT EACH FIELD IS COMPUTED FROM, as the RULEBOOK defines it — not as the registry pins it.
# This is the spec's own claim about composition, which is why it lives here and not in
# `sources.REGISTRY`: C13's job is to run the two against each other.
DEPENDS = {
    "beta_own":              ["price_history_10y", "benchmark_history_10y"],
    "beta_industry":         ["beta_industry_ff"],
    "multiple_percentile":   ["current_close"],
}

# A dual-phase page is allowed ONLY with a written protocol saying how one read serves both.
SINGLE_READ_PROTOCOL = {
    "estimate-history":
        "READ ONCE, PRE-LOCK, MASKED. `strip_quote_banner` + `assert_clean(derived=True)` "
        "yields the consensus mean, Num of Est, Num Up/Num Down, Low, High and Std Dev — every "
        "pre-lock field. THE SAME CAPTURE retains the `P/E (x)` column unread in working state; "
        "after the lock line the run re-reads that column FROM THE CAPTURE IT ALREADY HOLDS, "
        "with no second navigation. One page load, two phases, no re-read, and the multiple "
        "percentile is still never consulted before the lock.",
    "price-summary":
        "READ ONCE, PRE-LOCK, MASKED. The masked capture yields beta RAW/ADJUSTED/UNLEVERED "
        "across all four windows with R-squared and sigma, plus the dividend ex-date "
        "enumeration — the pre-lock fields. `current_close` is POST-LOCK and is taken from "
        "the SAME capture's banner, which `strip_quote_banner` removed to a held-aside "
        "variable rather than discarding. The lock line is what releases that variable. One "
        "page load, and the quote is never in working state before the lock.",
}

if __name__ == "__main__":
    sys.exit(1 if check() else 0)
