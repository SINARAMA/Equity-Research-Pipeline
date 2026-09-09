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


def _routes(S):
    """The routes rule 220's own pin function ACCEPTS, read out of it.

    v69 / P11.49: limb 1 walked a hand-written `("a", "c")` while `pin_for_route` accepts three
    routes and `receptivity.plan()` emits rows on all three, so route (b) was never compared
    against a pin at all. A second hand copy of the route list would drift the same way the
    first one did, so the list is DERIVED — the same technique limb 5 uses to read the engine's
    terminal, and with the same precaution: comments are stripped first, because a checker that
    cannot tell an instruction from a description of one is C13's own v60 mistake.
    """
    import inspect
    src = "\n".join(l.split("#")[0] for l in inspect.getsource(S.pin_for_route).splitlines())
    m = re.search(r"route\s+not\s+in\s*\(([^)]*)\)", src)
    routes = tuple(re.findall(r"['\"]([a-z])['\"]", m.group(1))) if m else ()
    if not routes:
        raise CrossRuleError(
            "C13-ROUTES-UNREADABLE",
            "`sources.pin_for_route` no longer states which routes it accepts in a form C13 can "
            "read, so C13 cannot know how many routes it is supposed to run rule 220's pins "
            "against. It will NOT fall back to a hand list — that is the defect P11.49 records, "
            "where the hand list said two and the pin function accepted three. Restore the "
            "`if route not in (...)` guard, or teach this reader the new form.")
    return routes


def check(verbose=True, with_decisions=False, root=None):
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
    for route in _routes(S):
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
            # v78 / P11.140: this was a defaulting lookup of a key the plan rows did not carry,
            # so it answered None on every row and the branch below could not be entered — the
            # limb was dead on all three routes while the receipt beside it counted rows the
            # PROVIDER comparison had made, which is a check that cannot fire standing behind a
            # count that says it ran. `receptivity.plan()` emits the phase on the row now, and
            # this is INDEXED: a plan row with no phase is a broken plan, on the same footing as
            # the `row["key"]` above it, and defaulting it back to None would restore exactly the
            # silence this repair removes.
            rowph = row["phase"]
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
    counts["plan rows compared against a pin"] = compared

    # ---- 2. anything the rulebook uses PRE-LOCK must PLAN pre-lock without raising
    say("  2. fields the rulebook builds before the lock must not be phase-blocked")
    # v69 / P11.48 · THE SET CHECKED IS DERIVED, NOT ENUMERATED. It used to be the hand table's
    # keys alone, so a field the registry pins pre_lock and the table never named was outside
    # this limb entirely. The union is walked now: every field rule 220 pins pre_lock, plus
    # every field the rulebook cites as pre-lock whatever the registry currently says — the
    # second half is what makes a field FLIPPED to post_lock visible, because its citation stays
    # put when its phase tag moves.
    pinned_pre = {f for f, v in S.REGISTRY.items() if v[2] == "pre_lock"}
    n_pre = 0
    for f in sorted(pinned_pre | set(PRE_LOCK_BY_RULE)):
        if f not in S.REGISTRY:
            # A citation for a field rule 220 does not pin at all. The reverse assertion P9.43
            # wrote down for the key->field map, applied to this table: a dead row is the tell
            # that it has drifted from the registry it is checked against, and `continue` used
            # to swallow it without a word.
            problems.append(
                f"C13's pre-lock-by-rule table cites {f!r} ({PRE_LOCK_BY_RULE[f]}), and rule "
                f"220's registry does not pin that field at all. Delete the row or restore the "
                f"pin — a citation for a field that does not exist checks nothing.")
            continue
        # `why` is branched explicitly, never a defaulting lookup: a pre_lock field with no
        # citation is a DIFFERENT state from one the rulebook demands pre-lock, and the two
        # produce different messages below.
        cited = f in PRE_LOCK_BY_RULE
        why = (PRE_LOCK_BY_RULE[f] if cited else
               "rule 220's registry pins it pre_lock and no PRE_LOCK_BY_RULE row states which "
               "rule requires it")
        n_pre += 1
        try:
            S.plan([f], phase="pre_lock")
        except S.Raise as e:
            problems.append(
                f"{f!r} is phase-tagged {S.REGISTRY[f][2]!r} so plan(pre_lock) raises "
                f"{e.code}, but {why}. THE REGISTRY FORBIDS WHAT THE RULEBOOK REQUIRES.")
    # THE COVERAGE ASSERTION, which is the whole of P11.48. The table held 14 keys against 23
    # pre_lock fields; flipping five of the nine unnamed ones to post_lock gave C13 [], the full
    # gate [], and 11/11 suites PASS, while `sources.plan()` raised phase_violation on every one
    # of them at run time. Six of the nine — segment_history, report_calendar, insider_form4,
    # filings_8k, transcript, envelope_close — were caught by NOTHING anywhere. A hand list
    # cannot see its own gap; this is the discipline P8.55 and P8.83 applied to two other hand
    # lists in this codebase. A field ADDED to the registry pre_lock needs its row here in the
    # same pass, exactly as a changed rule needs its C1 entry, and the message says so.
    for f in sorted(pinned_pre - set(PRE_LOCK_BY_RULE)):
        problems.append(
            f"rule 220 pins {f!r} pre_lock and C13's PRE_LOCK_BY_RULE names no rule that "
            f"requires it there. The phase tag is then its own only witness: flip it to "
            f"post_lock and this limb — the one whose message is THE REGISTRY FORBIDS WHAT THE "
            f"RULEBOOK REQUIRES — has nothing left to compare, which is how nine of the "
            f"twenty-three pre-lock fields sat outside the price-blind wall's own check. Add a "
            f"row naming the rule that builds {f!r} before the lock.")
    say(f"     {n_pre} pre-lock field(s) checked · {len(pinned_pre)} pinned pre_lock by rule "
        f"220 · {len(PRE_LOCK_BY_RULE)} cited by rule in PRE_LOCK_BY_RULE")
    counts["pre-lock fields checked"] = n_pre

    # ---- 2b. A FIELD IS ONLY AS REACHABLE AS ITS INPUTS. v59 moved `beta_own` to pre-lock
    # and left `price_history_10y` and `benchmark_history_10y` -- the two series it is DEFINED
    # AS BEING COMPUTED FROM -- at post-lock. The mandated pre-lock plan therefore still raised
    # on the inputs to the field it had just unblocked: the same defect, one layer down, and
    # the one that cost leg B an hour on WM. A list of pre-lock fields cannot catch that. A
    # dependency check can, and it catches the next one too.
    say("  2b. a pre-lock field's INPUTS must also be reachable pre-lock")
    # v69 / P11.54: this receipt read `{len(DEPENDS)} declared dependencies checked` — the size
    # of the TABLE, not the number of comparisons made — one limb over from where P9.43 fixed
    # exactly that and wrote the standard down at the head of limb 1. The two numbers coincide
    # by accident under the current registry: DEPENDS has three rows and makes three (field,
    # input) comparisons, but one row, `multiple_percentile` -> `current_close`, is post_lock
    # and is skipped before any comparison, so the receipt already overstates by 33% the moment
    # anything moves. Move `beta_own` off pre_lock and it printed three having compared one.
    # Comparisons are counted now, and the rows that made none are named rather than absorbed.
    dep_pairs, inert, unpinned = 0, [], []
    for f, needs in DEPENDS.items():
        if f not in S.REGISTRY:
            unpinned.append(f)
            problems.append(
                f"C13 declares what {f!r} is computed from, and rule 220's registry does not "
                f"pin {f!r} at all. A dependency row for a field that does not exist compares "
                f"nothing and is the tell that this table has drifted (P9.43's reverse "
                f"assertion, applied here).")
            continue
        if S.REGISTRY[f][2] != "pre_lock":
            inert.append(f)
            continue
        for n in needs:
            if n not in S.REGISTRY:
                problems.append(
                    f"C13 says {f!r} is computed from {n!r}, which rule 220's registry does not "
                    f"pin. The input cannot be phase-checked, so this dependency is DECLARED "
                    f"and never compared.")
                continue
            dep_pairs += 1
            if S.REGISTRY[n][2] == "post_lock":
                problems.append(
                    f"{f!r} is pre_lock but is computed from {n!r}, which is post_lock. "
                    f"A FIELD IS ONLY AS REACHABLE AS ITS INPUTS — plan(pre_lock) succeeds on "
                    f"the field and raises on the thing it is made of.")
    say(f"     {dep_pairs} (field, input) pair(s) COMPARED · {len(DEPENDS)} row(s) declared · "
        f"{len(inert)} inert under this registry ({sorted(inert) or 'none'})"
        + (f" · {len(unpinned)} unpinned" if unpinned else ""))
    counts["dependency pairs compared"] = dep_pairs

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
    counts["certified pages checked"] = len(pages)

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
    counts["certified slugs checked"] = len(S.CERTIFIED_SLUGS)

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

    # ---- 6. THE PROSE CORPUS's OWN NUMBERS: one governed quantity, one value (v69 / P11.49)
    say("  6. one governed quantity, one value — across all twelve Phase-0 documents")
    stated = quantity_statements(root)
    n_q = sum(1 for v in stated.values() if v)
    n_st = sum(len(v) for v in stated.values())
    counts["governed quantities compared"] = n_q
    counts["corpus quantity statements compared"] = n_st
    status = register_status()
    for qid, hits in sorted(stated.items()):
        vals = sorted({h[0] for h in hits})
        if len(vals) < 2:
            continue
        first = {}
        for val, loc, _snip in hits:
            first.setdefault(val, loc)          # the first site stating each value
        where = "; ".join(f"{v} at {first[v]}" for v in vals)
        # THE EXCUSE IS KEYED TO THE REGISTER, not to a free-text allowlist. This corpus carries
        # known contradictions that are RESERVED TO THE OWNER — a band endpoint, a diagnostic
        # banded two ways — and a limb that blocked the build on them would be bypassed within a
        # release. So a collision reports ONLY when a row in the SHIPPED `defects.py` is OPEN
        # against it, by id, which is the same excuse shape C11 and C14 already carry; a
        # collision with no row FAILS, and a row that has been closed while the collision
        # survives FAILS, which is what stops an excuse outliving its defect.
        if qid in KNOWN_DISAGREEMENTS:
            row = KNOWN_DISAGREEMENTS[qid]
            if row not in status:
                problems.append(
                    f"{qid}: the corpus states it at {vals} and C13 excuses that on register "
                    f"row {row}, WHICH THE SHIPPED REGISTER DOES NOT CARRY. An excuse naming a "
                    f"row nobody can read is a free-text allowlist wearing an id.")
            elif status[row] != "OPEN":
                problems.append(
                    f"{qid}: the corpus still states it at {vals} ({where}), and register row "
                    f"{row} — the row that excused it — now reads {status[row]}. The defect was "
                    f"closed and the disagreement was not; fix the corpus or reopen the row.")
            else:
                decisions.append(
                    f"{qid}: stated at {vals} ({where}) — OPEN register row {row}, reserved to "
                    f"the owner. Reported on every release, never silently carried.")
            continue
        problems.append(
            f"ONE GOVERNED QUANTITY, TWO VALUES: {qid} is stated at {vals} in the Phase-0 "
            f"corpus ({where}). Two legs reading two documents read two different numbers and "
            f"neither is wrong on the face of it. Correct the stale site, or — if the "
            f"disagreement is real and reserved — register it and name the row in "
            f"`crossrules.KNOWN_DISAGREEMENTS`.")
    # THE REVERSE ASSERTION (P9.43's standard, applied to the excuse table): an excuse for a
    # quantity that no longer disagrees, or for one nothing governs, is a dead entry, and a dead
    # entry is how a table drifts away from what it excuses for four releases.
    for qid, row in sorted(KNOWN_DISAGREEMENTS.items()):
        if qid not in stated:
            problems.append(
                f"`KNOWN_DISAGREEMENTS` excuses {qid!r} on row {row}, and GOVERNED_QUANTITIES "
                f"carries no such quantity. Delete the excuse or restore the quantity.")
        elif len({h[0] for h in stated[qid]}) < 2:
            decisions.append(
                f"`KNOWN_DISAGREEMENTS` still excuses {qid!r} on row {row}, and the corpus now "
                f"states it at one value. The excuse is spent: close the row and delete it.")
    say(f"     {n_q} governed quantit(ies) with a live statement · {n_st} statement(s) compared "
        f"across {len(_corpus(root))} document(s)")

    # ---- C13'S OWN VACUITY GUARD (v69 / P11.54). C0 fails a check that examined nothing, and
    # C13 runs OUTSIDE consistency.py — the note at limb 1 has said so since v66 and nothing
    # acted on it. A limb whose denominator collapsed used to print its receipt and pass. This
    # is P9.41's argument for C11, on the same grounds, in the one other check that runs outside
    # the vacuity guard. A thin limb is a PROBLEM, not a receipt line, because release.sh keys
    # on the return value of `check()` and reads nothing else.
    for k, floor in FLOORS.items():
        n = counts[k]        # indexed, never .get: a limb that declared no count is the defect
        if n < floor:
            problems.append(
                f"C13 EXAMINED TOO LITTLE TO MEAN ANYTHING: {n} {k} against a floor of {floor}. "
                f"A quantity outside the denominator cannot be seen to disagree, so this limb "
                f"has not passed — it did not run.")
    if verbose:
        print("\n  C13 denominators")
        for k, floor in FLOORS.items():
            print(f"     {'PASS' if counts[k] >= floor else 'FAIL'}  {k:38s} {counts[k]:4d}  "
                  f"(floor {floor})")

    if verbose:
        print()
        print(f"  C13: {'PASS' if not problems else 'FAIL — ' + str(len(problems))}"
              f"{'  · ' + str(len(decisions)) + ' OPEN DECISION(S)' if decisions else ''}")
        for x in problems:
            print(f"     FAIL - {x}")
        for x in decisions:
            print(f"     OPEN - {x}")
    return (problems, decisions) if with_decisions else problems


def _corpus(root=None):
    """The twelve Phase-0 documents AS SHIPPED — SKILL.md plus references/*.md.

    v69 / P11.49: C13 had no reader at all. `open(` did not appear in this file, so the 602
    unit-bearing quantities in the 611,456-character rulebook were outside the entire gate's
    denominator. A corpus that is not there RAISES, coded: this limb's whole subject is that a
    check which examined nothing has not passed, and returning `{}` here would make it pass by
    examining nothing."""
    root = ROOT if root is None else root
    out = {}
    for p in ([os.path.join(root, "SKILL.md")]
              + sorted(glob.glob(os.path.join(root, "references", "*.md")))):
        if os.path.exists(p):
            out[os.path.relpath(p, root)] = open(p, encoding="utf-8").read()
    if not out:
        raise CrossRuleError(
            "C13-CORPUS-ABSENT",
            f"C13 found no Phase-0 documents under {root!r}: no SKILL.md and nothing in "
            f"references/. Limb 6 compares the values the rulebook states for each governed "
            f"quantity, and it cannot do that against a corpus that is not there. Point C13 at "
            f"the extracted package (rule 219), not at a directory beside it.")
    return out


# WORDS THE CORPUS WRITES ITS SMALL COUNTS IN. `memo.md:57` says "Five years or more" where
# `research.md:245` says "over three years", and a limb that only read digits would compare
# neither of them (v69 / P11.49).
_WORD_NUMBER = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
                "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12}


def _value(raw):
    """One captured value, normalised so `0.70`, `70` and `seventy` cannot masquerade as three
    different readings of one number. Returns a canonical STRING; a token that is neither a
    number nor a number-word RAISES rather than being dropped, because a form that captured
    something unreadable has stopped comparing what it claims to compare."""
    t = raw.strip().lower().replace(",", "")
    if t in _WORD_NUMBER:
        return f"{float(_WORD_NUMBER[t]):g}"
    try:
        return f"{float(t):g}"
    except ValueError:
        raise CrossRuleError(
            "C13-QUANTITY-UNREADABLE",
            f"a GOVERNED_QUANTITIES form captured {raw!r}, which is neither a number nor a "
            f"number-word. Narrow the form: a capture C13 cannot read is a statement it is not "
            f"comparing, and silently skipping it is how a denominator goes to zero unseen.")


def _superseded_near(text, a, b):
    """Is this occurrence STRUCK rather than live instruction?

    The rulebook's authoring style puts the correction marker inside the corrected paragraph and
    quotes the old wording verbatim beside it — `read “At 20% it is the second-heaviest factor”`
    — so a limb reading numbers out of prose reads the CORRECTED value and the SUPERSEDED one
    side by side unless it knows the difference. The markers and the 200-character range are
    C1's, imported rather than copied: two definitions of "struck" that merely agree today is
    how the price wall came to have two halves (P8.49)."""
    import consistency as K
    ls = text.rfind("\n", 0, a) + 1
    le = text.find("\n", b)
    if le == -1:
        le = len(text)
    seg = text[max(ls, a - K.SUPERSESSION_WINDOW):min(le, b + K.SUPERSESSION_WINDOW)]
    return any(m in seg for m in K.SUPERSEDED)


def quantity_statements(root=None):
    """{quantity id: [(value, 'file:line', snippet), ...]} over the LIVE corpus.

    Every governed quantity, every place the corpus states it, with struck text excluded. This
    is the denominator limb 6 declares: the number of statements actually compared."""
    docs = _corpus(root)
    out = {qid: [] for qid, _what, _forms in GOVERNED_QUANTITIES}
    for qid, _what, forms in GOVERNED_QUANTITIES:
        for path, text in docs.items():
            for form in forms:
                for m in re.finditer(form, text):
                    if _superseded_near(text, m.start(), m.end()):
                        continue
                    ln = text.count("\n", 0, m.start()) + 1
                    out[qid].append((_value(m.group(1)), f"{path}:{ln}",
                                     text[m.start():m.end()].strip()))
    return out


def register_status():
    """{defect id: status} from the register SHIPPED IN THIS PACKAGE.

    `r["status"]` is indexed and the import is not guarded: the excuse mechanism below decides
    whether a contradiction blocks the build, so a register it cannot read must make C13
    STRICTER by failing, never looser by excusing everything."""
    import defects as D
    return {r["id"]: r["status"] for r in D.DEFECTS}


def open_decisions():
    """Contradictions C13 has found but will not auto-correct, because resolving them changes
    a pinned construction. Reported on every release; never silently carried."""
    return check(verbose=False, with_decisions=True)[1]


# WHICH RULE REQUIRES EACH FIELD BEFORE THE LOCK — the rulebook's claim, not the registry's.
# It was a local inside `check()` until v69 / P11.48, which is part of why nothing ever
# measured it against the registry it is checked against: a table that cannot be read from
# outside the function cannot be asserted about, which is the sentence beside KEYFIELD above.
# Fourteen of these rows are older than the derivation; the eleven marked v69 were added
# because the coverage assertion at limb 2 found them missing, and their citations are the ones
# the registry rationale and the rulebook already carry for those fields.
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
    # v69 / P11.48 — the nine the coverage assertion found unnamed, plus the two fields the
    # discount-rate stack gained this release.
    "filings_8k": "rule 197 — the year-1 guidance anchor is located from the results 8-K, "
                  "which is the same rule that earns `guidance_history` its row above",
    "transcript": "rule 197 — the guide-vs-actual record is built from the call, and the "
                  "anchor it feeds is set before the lock",
    "splits": "rule 216 — `split_guard` runs before `episodes()` on every route-(c) run and "
              "the severance it computes is cross-checked against this endpoint",
    "fiscal_calendar": "rule 207b — the day-count straddle needs the filer's own period ends "
                       "before any bridge is built",
    "report_calendar": "rule 197c / the score expiry — the next earnings date is a pinned "
                       "field on every route and is read at Phase 0",
    "earnings_surprise": "rule 200 — the beat/miss record WITH ITS PRICE REACTION is an "
                         "expectations read, and expectations are read before the lock",
    "insider_form4": "rule 201 — the Form 4 record is a Phase-0 entity fact; edgar.form4s "
                     "carries no price and nothing in it waits on the lock line",
    "segment_history": "rule 206 / the country-risk weights — the geographic revenue split is "
                       "what `country_risk_premium` is revenue-weighted BY, and that field is "
                       "itself pre-lock",
    "envelope_close": "rule 3b — the held-aside trailing bar from "
                      "`sources.truncate_series(dates, values, at=as_of)` is released ONLY "
                      "into `envelope.envelope_test(shares_outstanding, close, as_of)`, which "
                      "runs at Phase 0",
    "country_risk_premium": "valuation.md §5 — the Ke table is revenue-weighted at Phase 1, "
                            "with the discount-rate stack",
    "capital_structure": "valuation.md §5 — the D/E the relevering step uses is read with the "
                         "rest of the discount-rate stack",
}

# WHAT EACH FIELD IS COMPUTED FROM, as the RULEBOOK defines it — not as the registry pins it.
# This is the spec's own claim about composition, which is why it lives here and not in
# `sources.REGISTRY`: C13's job is to run the two against each other.
DEPENDS = {
    "beta_own":              ["price_history_10y", "benchmark_history_10y"],
    "beta_industry":         ["beta_industry_ff"],
    "multiple_percentile":   ["current_close"],
}

# ---------------------------------------------------------------------------------------------
# THE GOVERNED QUANTITIES (v69 / P11.49).
#
# `(id, what it is, [statement forms])`. Each form is a regex with EXACTLY ONE group, which
# captures the value; the id is the quantity, not the phrasing. That distinction is the whole
# difference between this table and C1's: C1 lists PHRASINGS ALREADY FOUND WRONG, so it can only
# ever catch a defect that has already been found once, and 43 of the register's 55 corrected
# prose rules have no entry at all. This table lists the QUANTITY, and every place the corpus
# states it is then compared mechanically — so P6.8's "Factor Q at 20%", re-inserted into
# `memo.md` at a second live site while `scoring.md:163`'s corrected "At 30%" stays put, is a
# quantity with two values and fails, without anyone having written that phrasing down.
#
# THE FORMS ARE THE CORPUS'S OWN, taken from it rather than invented, exactly as P8.55 took
# C11's rule-citation forms from the corpus. Two of them are worth their notes:
#   * the weight vector is matched only where NOTHING FOLLOWS the Q term — `0.70E + 0.30Q` and
#     not `0.60E+0.20Q+0.10M+0.10S`. The v5 four-factor vector is LIVE text in five places
#     (the calibration protocol requires every backtest to state the score under both weight
#     versions), and reading its 0.60 as this quantity would report a contradiction where the
#     corpus is doing exactly what it is told to do.
#   * the primitive count is matched only where the word `primitives` stands beside it. The
#     `resolved n/10` receipt at `data-sources.md:510` counts `xbrl.CONCEPTS`, which is a
#     DIFFERENT LIST — that conflation is P11.47 and it is a naming defect, not one number
#     stated twice, so it is not decided here.
GOVERNED_QUANTITIES = [
    ("factor-E-weight",
     "Factor E's weight in the live score vector (0.70E + 0.30Q, frozen since v33)",
     [r"\b0\.(\d\d)\s*E\s*\+\s*0\.\d\d\s*Q(?!\s*[\+0-9])",
      r"Factor E[^\n]{0,80}?\((\d{2})%\)",
      r"\bE at \*{0,2}(\d{2})%"]),
    ("factor-Q-weight",
     "Factor Q's weight in the live score vector",
     [r"\b0\.\d\d\s*E\s*\+\s*0\.(\d\d)\s*Q(?!\s*[\+0-9])",
      r"Factor Q[^\n]{0,80}?\((\d{2})%\)",
      r"\bQ at \*{0,2}(\d{2})%"]),
    ("scored-factor-count",
     "how many scored factors the framework has (two since v33, when M and S dissolved)",
     [r"(?i)\*{0,2}(two|three|four|five)\*{0,2}\s+scored factors\b"]),
    ("primitives-count",
     "how many primitives the 7-of-9 hard scoring gate counts",
     [r"\bof (\d+) primitives\b", r"[Pp]rimitives sourced:\s*n\s*/\s*(\d+)",
      r"\bprimitives n/(\d+)"]),
    ("primitives-gate-threshold",
     "how many primitives must be obtainable before a numeric score may be published",
     [r"[Ff]ewer than (\d+) of \d+ primitives"]),
    ("structural-bear-gate-cap",
     "the Factor Q cap the structural-bear gate applies when either limb fires",
     [r"cap (?:Factor )?Q at \*{0,2}(\d\.\d)"]),
    ("structural-bear-outyear-cut",
     "the out-year consensus cut that fires the structural-bear gate's second limb",
     [r"out-year[^\n]{0,30}?consensus cut (?:of more than|>)\s*\*{0,2}(\d{1,2})%"]),
    ("market-cap-floor-bn",
     "the certified universe's market-capitalisation floor, in $bn",
     [r"\$(\d+)bn (?:certified )?(?:floor|boundary|universe)",
      r"market cap[^\n]{0,40}?≥\s*\*{0,2}\$(\d+)bn"]),
    ("exit-T1-score",
     "the score at which T1 sells half (rule 73's exit plan)",
     [r"score falls to \*{0,2}(\d\.\d)\*{0,2}\s*(?:—|--)\s*sell half",
      r"T1 = the score-(\d\.\d) price"]),
    ("exit-T2-score",
     "the score at which T2 sells the rest",
     [r"score falls to \*{0,2}(\d\.\d)\*{0,2}\s*(?:—|--)\s*sell the rest",
      r"T2 = the score-(\d\.\d) price"]),
    ("buy-price-score",
     "the score the buy price is solved for, and the score re-entry requires",
     [r"price at which the score reads \*{0,2}(\d\.\d)",
      r"score is already ≥ \*{0,2}(\d\.\d)",
      r"fresh run scoring ≥ \*{0,2}(\d\.\d)"]),
    ("price-history-years",
     "how many years of price history the certified export carries",
     [r"[Pp]rice history \| \*\*(\d+) years\*\*", r"from listing date or (\d+) years",
      r"\*\*(\d+) years\*\* of (?:daily )?price history"]),
    ("years-since-high-structural-impairment",
     "the time since the all-time high that reads as structural impairment",
     [r"(\w+) years? or more suggests structural impairment",
      r"over (\w+) years?[^\n]{0,30}?suggests structural impairment"]),
]

# THE EXCUSE, KEYED TO THE REGISTER (v69 / P11.49, constraint (b)). `{quantity id: register
# row}`. The row must be OPEN in the SHIPPED `defects.py` for the collision to report instead of
# blocking — so a disagreement the owner has already been handed is a decision, a disagreement
# nobody has recorded is a failure, and an excuse whose row has been closed is a failure too.
# A free-text allowlist here would be the thing this limb was written to replace: it would say
# "this is allowed" and name nothing that could ever expire.
KNOWN_DISAGREEMENTS = {
    # P11.15 (RECORDED, OPEN): memo.md:57 bands the time-since-high diagnostic at "Five years or
    # more" and research.md:245 at "over three years", leaving 3-to-5 years in no band on one
    # side and in structural impairment on the other. Prose diagnosis, not a scored input, and
    # reserved to the owner.
    "years-since-high-structural-impairment": "P11.15",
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
