"""
pipeline/acceptance.py — THE TWIN-PAIR COMPARISON, AND THE FLOOR FIX (v56).

THE PATHOLOGY, stated precisely. `_interp` returns `table[0][1]` for every x at or below the
table's lowest edge, so on T_HOLD a price-warranted return of -10.1% and one of -90% both score
exactly 0. Any name priced far enough above its own modelled bull pins BOTH legs, and the pair
returns 0.0 = 0.0 no matter what the two analysts actually believed. That is what killed the
GWW pair, and it is the FOURTH manufactured convergence in five pairs (cap, floor, boundary,
floor).

THE FIX IS NOT TO RE-FIT THE TABLES. I nearly did that, and it would have been wrong.

**A name trading 40% above its own modelled bull IS a zero.** The score is correct. Re-fitting
T_HOLD to give it 0.37 instead of 0.00 would corrupt a correct scale to rescue a test — the
tail wagging the dog, and precisely the "adjusting the machinery in prose" that valuation.md
§166 prohibits.

**The test was reading the wrong number.** The engine already computes the raw pre-floor
quantities and rule F7-floor already MANDATES printing them: *"where any E leg sits below its
table's lowest band edge, every mandatory sensitivity prints its raw PW figures beside the
floored subscore."* Those raw figures were sitting in the output the whole time and the
comparison never looked at them.

So: the headline decides when it is informative, and the RAW LEGS decide when it is not. A
floored headline stops being evidence of agreement and becomes a signal to look one level down
— which is exactly what the §7 override was always reaching for.

WHAT THIS DOES NOT DO. It cannot re-adjudicate GWW: that pair's per-leg raw figures were not
retained, so the FAIL stands as recorded. It changes what happens NEXT time.
"""

import os
import sys

# v64 / P8.22. `_capped` tested a FLAG and never a VALUE, so fixing it needed the cap edge
# itself. Rule 214 forbids restating a constant, so E_CAP is imported from the one file that
# owns it rather than written here. The path is resolved from this file's own location with an
# env override -- the shape `primitives.py` already uses -- so the package runs wherever it is
# unzipped, and a missing `scripts/` says what is missing instead of failing on an ImportError
# naming a directory the operator has never seen (P7.9, one layer down).
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.environ.get("STOCK_ANALYSIS_ROOT") or os.path.dirname(_HERE)
_SCRIPTS = os.environ.get("STOCK_ANALYSIS_SCRIPTS") or os.path.join(_ROOT, "scripts")
if not os.path.isdir(_SCRIPTS):
    raise ImportError(
        f"stock-analysis: acceptance.py needs `scripts/constants.py` for E_CAP and cannot find "
        f"the `scripts/` directory. Looked in {_SCRIPTS!r}. Set STOCK_ANALYSIS_SCRIPTS, or run "
        f"from a checkout where `scripts/` sits beside `pipeline/`.")
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)
from constants import E_CAP

RAISE = "acceptance."


class Raise(Exception):
    def __init__(self, code, detail=""):
        self.code, self.detail = RAISE + code, detail
        super().__init__(f"{self.code}: {detail}")


# Pre-registered tolerances that do not depend on the name.
HEADLINE_TOL = 0.5          # |F1_A - F1_B|
RAW_LEG_TOL = 0.05          # 5pp on a price-warranted RETURN, when the headline is uninformative


def _pinned(leg):
    # v64 / P8.26: this read `(leg or {}).get("floor_pinned") or {}`, so a leg carrying no
    # `floor_pinned` KEY AT ALL read INFORMATIVE by default -- and {f1, pw6, pwiv_ret} with no
    # flags is exactly the shape `f1_engine._srow` (f1_engine.py:421) emits for every mandatory
    # sensitivity row. A missing flag that decides WHICH OF TWO TOLERANCES adjudicates the pair
    # is not answerable by a default: absent, the pair was judged at the headline tolerance on
    # the strength of a key nobody had supplied. It raises, and names the emitter that carries
    # the flag. Same reasoning as `no_raw_legs` below, one field over.
    if not isinstance(leg, dict):
        raise Raise("malformed_leg", f"leg is {type(leg).__name__}, not a dict")
    if "floor_pinned" not in leg:
        raise Raise("no_pin_flags",
                    "leg carries no 'floor_pinned'. That flag decides whether the headline is "
                    "evidence at all — i.e. WHICH TOLERANCE judges this pair — so its absence "
                    "cannot be read as False. `f1_block()` emits it on every leg; a bare "
                    "{f1, pw6, pwiv_ret} sensitivity row must be compared as a sensitivity, "
                    "not handed to compare() as a leg.")
    fp = leg["floor_pinned"]
    if not isinstance(fp, dict) or "hold" not in fp or "int" not in fp:
        raise Raise("no_pin_flags",
                    f"'floor_pinned' is {fp!r}: it must carry both 'hold' and 'int'. F7-floor "
                    f"is about ANY floored E leg, so a half-filled flag decides nothing.")
    # v60: `and` REQUIRED BOTH LEGS FLOORED. The hold leg carries 60% of E, so a leg
    # floored on hold alone reported `informative` and the pair was then adjudicated on
    # a HEADLINE that clipping had manufactured. Reproduced: two legs whose `pw6` differ
    # by 52.8pp -- against RAW_LEG_TOL = 0.05 -- both floor on hold, both read
    # informative, and compare() returns PASS, headline basis, |dF1| = 0.00. That is the
    # FIFTH manufactured convergence, inside the instrument built to catch the first four.
    # F7-floor's own wording is "where ANY E leg sits below its table's lowest band edge".
    return bool(fp["hold"]) or bool(fp["int"])


def _capped(leg):
    # v64 / P8.22: this was `bool(leg.get("cap_bound") or leg.get("capped"))` -- rule 206's
    # INPUT FLAG, which says only that the cap is ENGAGED, read as if it said the score was
    # PINNED AT the cap. f1_engine.py:273 is `f1 = min(e, E_CAP) if cap_bound else e` and
    # f1_engine.py:406 takes the flag straight from the run's inputs, so a cap-bound leg
    # scoring E 3.0 is not clipped by anything. Two such legs, at 3.00 and 4.06 under the 6.0
    # cap, were BOTH declared uninformative, routed to the looser raw test, and reported as
    # "between two pinned constants" -- a FAIL on dF1 = 1.10 returned as PASS (raw). The
    # sibling `_pinned` had always tested the VALUE against the table edge; this now does the
    # same against E_CAP, which is what SKILL.md:732 ("pinned TO a cap") asks for and what
    # H7's "every entry records whether it bound" distinguishes.
    if not isinstance(leg, dict):
        raise Raise("malformed_leg", f"leg is {type(leg).__name__}, not a dict")
    flags = [k for k in ("cap_bound", "capped") if k in leg]
    if not flags:
        raise Raise("no_cap_flag",
                    "leg carries neither 'cap_bound' nor 'capped'. Rule 206's cap flag decides "
                    "whether the headline can be pinned, i.e. WHICH TOLERANCE judges this pair, "
                    "so its absence cannot be read as False. A run whose cap did not bind "
                    "states cap_bound=False; `f1_block()` emits it either way.")
    if not any(bool(leg[k]) for k in flags):
        return False
    # And the value the flag is tested against is the UNCAPPED E, never `f1`: `f1` is already
    # min(e, E_CAP) AND rounded to one decimal, so an uncapped 5.96 prints 6.0 and would read
    # as pinned — the same flag/value confusion one decimal down. A leg that claims the cap
    # engaged without publishing `e_uncapped` has not recorded whether it bound, which is the
    # one thing H7 requires of it, so it raises rather than being guessed at.
    if "e_uncapped" not in leg:
        raise Raise("no_uncapped_e",
                    "leg says the cap is engaged but carries no 'e_uncapped', so whether the "
                    "score is AT the cap or merely under it cannot be told. `f1` is the "
                    "post-cap rounded number and is not a substitute. `f1_block()` emits "
                    "'e_uncapped' on every leg — pass the engine's own output.")
    return float(leg["e_uncapped"]) >= E_CAP - 1e-9


def informative(leg):
    """Is this leg's HEADLINE carrying information, or is it pinned to an extreme?

    A headline at a cap or a floor is a constant, not a measurement. Two constants matching
    tells you nothing about whether the analysts agreed. Both limbs test the VALUE — a cap
    that is merely ENGAGED has clipped nothing (v64 / P8.22) — and a leg missing either flag
    RAISES rather than defaulting into the answer (v64 / P8.26)."""
    return not (_pinned(leg) or _capped(leg))


def compare(leg_a, leg_b, headline_tol=HEADLINE_TOL, raw_tol=RAW_LEG_TOL):
    """Adjudicate a twin pair.

    Returns a verdict dict. The rule:
      * BOTH headlines informative  -> compare headlines at `headline_tol`.
      * EITHER headline pinned      -> the headline is not evidence. Compare the RAW
                                       price-warranted returns at `raw_tol`, and label the
                                       verdict so nobody reads it as a headline agreement.
    """
    for nm, lg in (("A", leg_a), ("B", leg_b)):
        if not isinstance(lg, dict) or "f1" not in lg:
            raise Raise("malformed_leg", f"leg {nm} has no f1")
        for k in ("pw6", "pwiv_ret"):
            if k not in lg:
                raise Raise("no_raw_legs",
                            f"leg {nm} has no {k!r}. The raw pre-floor figures are what make a "
                            f"pinned headline adjudicable; without them a floored pair cannot "
                            f"be judged at all.")
        # v64 / P8.26: both pin flags are demanded HERE, of every leg, before any routing.
        # `informative()` short-circuits -- a floor-pinned leg never reaches the cap limb --
        # so a leg missing `cap_bound` used to survive as far as the `why` block below and
        # raise there, or not, depending on the other leg. Which flag a leg must carry cannot
        # depend on what the leg it is being compared against happened to say.
        _pinned(lg)
        _capped(lg)

    a_inf, b_inf = informative(leg_a), informative(leg_b)
    d_head = abs(float(leg_a["f1"]) - float(leg_b["f1"]))

    if a_inf and b_inf:
        return dict(basis="HEADLINE", informative=True,
                    delta=round(d_head, 4), tolerance=headline_tol,
                    agree=d_head <= headline_tol,
                    verdict=("PASS" if d_head <= headline_tol else "FAIL"),
                    note="both headlines informative; compared directly")

    d6 = abs(float(leg_a["pw6"]) - float(leg_b["pw6"]))
    div = abs(float(leg_a["pwiv_ret"]) - float(leg_b["pwiv_ret"]))
    worst = max(d6, div)
    why = []
    if _pinned(leg_a) or _pinned(leg_b):
        why.append("floor-pinned")
    if _capped(leg_a) or _capped(leg_b):
        # v64 / P8.22: this said "cap-bound", which was true of a leg whose cap merely engaged
        # and clipped nothing. Reaching this line now means the E is AT the cap, and the note
        # says which of the two it is.
        why.append("cap-bound and pinned AT the cap")
    return dict(basis="RAW LEGS", informative=False,
                headline_delta=round(d_head, 4),
                delta=round(worst, 4), pw6_delta=round(d6, 4), pwiv_delta=round(div, 4),
                tolerance=raw_tol, agree=worst <= raw_tol,
                verdict=("PASS (raw)" if worst <= raw_tol else "FAIL (raw)"),
                note=f"headline is {' and '.join(why)} and therefore NOT EVIDENCE of agreement "
                     f"— a constant is not a measurement. Adjudicated on the raw "
                     f"price-warranted returns, which rule F7-floor already mandates printing.")


def report(v):
    """One-line human form, which must never let a raw-basis PASS read like a headline PASS."""
    if v["basis"] == "HEADLINE":
        return (f"{v['verdict']} · headline basis · |ΔF1| = {v['delta']:.2f} "
                f"(tol {v['tolerance']})")
    return (f"{v['verdict']} · RAW-LEG basis (headline uninformative: ΔF1 = "
            f"{v['headline_delta']:.2f} between two pinned constants) · worst raw leg Δ = "
            f"{v['delta']:.1%} (tol {v['tolerance']:.0%}) · Δpw6 {v['pw6_delta']:.1%} · "
            f"Δpwiv {v['pwiv_delta']:.1%}")
