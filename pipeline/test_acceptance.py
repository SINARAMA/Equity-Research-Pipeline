"""pipeline/test_acceptance.py — v56. Bound to the REAL engine, not a mock."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v37", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import acceptance as A

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")
def raises(fn, code, name):
    try:
        fn(); ok(False, name, "no raise")
    except A.Raise as e:
        ok(e.code == code, name, f"got {e.code}")

PR = dict(bear=0.25, base=0.50, bull=0.25)

print("\n-- bound to the REAL engine output, not a mock")
try:
    from f1_engine import f1_block
    live = True
except Exception as e:
    live = False; print("   (engine not importable here:", e, ")")
if live:
    r = f1_block(459.45, dict(bear=59.52, base=200.0, bull=300.0),
                 dict(bear=100.0, base=250.0, bull=340.0), 0.0, PR)
    for k in ("f1", "pw6", "pwiv_ret", "floor_pinned"):
        ok(k in r, f"engine emits {k!r} — the comparison needs no adapter")
    ok(r["f1"] == 0.0 and r["floor_manufactured"],
       "the WDC-shaped case still floors to 0.0 — THE SCORE IS UNCHANGED")
    r2 = f1_block(459.45, dict(bear=59.52, base=205.0, bull=308.0),
                  dict(bear=104.0, base=256.0, bull=349.0), 0.0, PR)
    v = A.compare(r, r2)
    ok(v["basis"] == "RAW LEGS", "two floored legs adjudicate on RAW legs, not the headline")
    ok(v["agree"], "and these two genuinely agree", A.report(v))

print("\n-- THE POINT: a secret disagreement under a matching headline is now CAUGHT")
# v64 / P8.26: this fixture carried no `cap_bound`, which the module used to read as False by
# default. compare() now demands the flag on every leg, so the fixture states it — a run whose
# cap did not bind says so, exactly as `f1_block()` emits it.
flo = lambda pw6, piv: dict(f1=0.0, floor_pinned=dict(hold=True, int=True),
                            cap_bound=False, e_uncapped=0.0, pw6=pw6, pwiv_ret=piv)
same = A.compare(flo(-0.426, -0.712), flo(-0.431, -0.706))
ok(same["verdict"] == "PASS (raw)", "legs that truly agree pass", A.report(same))
secret = A.compare(flo(-0.426, -0.712), flo(-0.200, -0.350))
ok(secret["verdict"] == "FAIL (raw)",
   "TWO LEGS BOTH AT 0.0 THAT SECRETLY DISAGREE BY 36pp NOW FAIL", A.report(secret))
ok(secret["headline_delta"] == 0.0,
   "…and their headline delta is exactly 0.00 — which is why the old test passed them")
ok(secret["delta"] > 0.30, "the raw delta is what carries the information",
   str(secret["delta"]))

print("\n-- informative pairs still use the headline")
inf = lambda f1, pw6: dict(f1=f1, floor_pinned=dict(hold=False, int=False),
                           pw6=pw6, pwiv_ret=pw6 + 0.02, cap_bound=False)
v = A.compare(inf(4.8, 0.10), inf(4.6, 0.09))
ok(v["basis"] == "HEADLINE" and v["verdict"] == "PASS", "close headlines pass", A.report(v))
v = A.compare(inf(4.8, 0.10), inf(2.5, -0.02))
ok(v["verdict"] == "FAIL", "the MUSA shape — 4.8 vs 2.5 — still fails", A.report(v))
ok(A.compare(inf(4.8, .1), inf(4.3, .1))["agree"], "exactly at tolerance passes")
ok(not A.compare(inf(4.8, .1), inf(4.2, .1))["agree"], "just beyond tolerance fails")

print("\n-- a CAP-bound headline is treated the same way as a floored one")
# v64 / P8.22: `e_uncapped` added. The cap is a gate, not a verdict — a leg is only PINNED at
# the cap where its UNCAPPED E reached it, and this fixture's did (6.4 clipped to 6.0).
cap = lambda pw6: dict(f1=6.0, cap_bound=True, e_uncapped=6.4,
                       floor_pinned=dict(hold=False, int=False),
                       pw6=pw6, pwiv_ret=pw6)
v = A.compare(cap(0.10), cap(0.45))
ok(v["basis"] == "RAW LEGS" and v["verdict"] == "FAIL (raw)",
   "v33's 6.0=6.0 cap pathology is caught by the same rule", A.report(v))
ok("cap-bound" in v["note"], "and the reason is named")

print("\n-- refusals")
raises(lambda: A.compare({"f1": 0.0}, flo(-0.4, -0.7)), "acceptance.no_raw_legs",
       "A LEG WITH NO RAW FIGURES CANNOT BE JUDGED — it raises rather than guessing")
raises(lambda: A.compare({"nope": 1}, flo(-0.4, -0.7)), "acceptance.malformed_leg",
       "a malformed leg raises")

print("\n-- the report must never let a raw PASS read like a headline PASS")
rep = A.report(same)
ok("RAW-LEG basis" in rep and "uninformative" in rep,
   "a raw-basis verdict says so, loudly")
ok("headline basis" in A.report(A.compare(inf(4.8, .1), inf(4.6, .1))),
   "and a headline verdict says that")

print("\n-- v60: F7-floor says ANY floored E leg, not BOTH")
_hold_only = {"f1": 5.0, "hold_subscore": 0.0, "int_subscore": 4.0,
              "floor_pinned": {"hold": True, "int": False},
              "cap_pinned": {}, "pw6": -0.128, "pwiv_ret": 0.40}
_int_only = {"f1": 5.0, "hold_subscore": 4.0, "int_subscore": 0.0,
             "floor_pinned": {"hold": False, "int": True},
             "cap_pinned": {}, "pw6": 0.40, "pwiv_ret": -0.128}
ok(not A.informative(_hold_only),
   "a leg floored on the HOLD leg alone is NOT informative — hold carries 60% of E, and "
   "`and` let two legs 52.8pp apart on pw6 report PASS on a headline of 0.00")
ok(not A.informative(_int_only), "and the same for the intrinsic leg alone")
ok(not A.informative({"floor_pinned": {"hold": True, "int": True}}), "both, as before")
ok(A.informative({"floor_pinned": {"hold": False, "int": False}, "cap_pinned": {},
                  "cap_bound": False}),
   "and neither is still informative — the fix must not make everything uninformative")

print("\n-- v64 / P8.22: the cap flag says the cap is ENGAGED, not that the score is AT it")
# `_capped` read rule 206's INPUT FLAG as a verdict, so two legs whose E never reached the cap
# were both called uninformative and routed to the raw test, and the report described two
# unclipped measurements as "two pinned constants". Against the live engine: E 3.00 vs 4.06
# under a 6.0 cap returned PASS (raw), worst raw leg delta 4.8% (tol 5%). It is now a HEADLINE
# comparison and |dF1| = 1.10 FAILS.
if live:
    _capleg = lambda m: f1_block(100.0, {"bear": 85 * m, "base": 95 * m, "bull": 105 * m},
                                 {"bear": 80 * m, "base": 95 * m, "bull": 110 * m}, 0.0, PR,
                                 cap_bound=True)
    _ca, _cb = _capleg(1.00), _capleg(1.05)
    ok(_ca["e_uncapped"] < 6.0 and _cb["e_uncapped"] < 6.0,
       "the engine's own cap-bound legs score 3.00 and 4.06 — the cap clipped NEITHER",
       f"{_ca['e_uncapped']:.2f} / {_cb['e_uncapped']:.2f}")
    ok(A.informative(_ca) and A.informative(_cb),
       "A CAP-BOUND LEG UNDER THE CAP IS INFORMATIVE — the flag is a gate, not a verdict")
    _cv = A.compare(_ca, _cb)
    ok(_cv["basis"] == "HEADLINE" and _cv["verdict"] == "FAIL",
       "and the pair is judged on the headline: dF1 = 1.10 FAILS where it returned PASS (raw)",
       A.report(_cv))
    ok("pinned constants" not in A.report(_cv),
       "the report no longer calls two unclipped measurements 'two pinned constants'")
_at_cap = dict(f1=6.0, cap_bound=True, e_uncapped=6.4,
               floor_pinned=dict(hold=False, int=False), pw6=0.10, pwiv_ret=0.10)
ok(not A.informative(_at_cap),
   "a leg whose UNCAPPED E reached the cap is still uninformative — v33's 6.0=6.0 stands")
_just_under = dict(f1=6.0, cap_bound=True, e_uncapped=5.96,
                   floor_pinned=dict(hold=False, int=False), pw6=0.10, pwiv_ret=0.10)
ok(A.informative(_just_under),
   "E 5.96 under a 6.0 cap is informative even though f1 ROUNDS to 6.0 — which is why the "
   "test is against e_uncapped and never against f1")
raises(lambda: A.informative(dict(f1=6.0, cap_bound=True,
                                  floor_pinned=dict(hold=False, int=False))),
       "acceptance.no_uncapped_e",
       "a leg claiming the cap engaged but publishing no e_uncapped RAISES — H7 says every "
       "entry records whether it BOUND, and f1 is the post-cap rounded number")

print("\n-- v64 / P8.26: a missing pin flag decides which tolerance judges the pair")
_srow_shape = {"f1": 4.2, "pw6": -0.128, "pwiv_ret": 0.40}
raises(lambda: A.compare(_srow_shape, dict(_srow_shape)), "acceptance.no_pin_flags",
       "THE _srow SHAPE — f1, pw6, pwiv_ret and no flags — RAISES instead of reading "
       "informative by default")
if live:
    from f1_engine import run as _run
    _si = dict(price=459.45, divs_window=0.30,
               g1_cells=dict(bear=78.66, base=158.76, bull=227.91),
               g2_cells=dict(bear=62.95, base=86.65, bull=109.13),
               weight_steps=[dict(against="G2", defect="year-1 not tied to guided cash figures")],
               probs=dict(bear=0.20, base=0.55, bull=0.25),
               ntm_today=dict(bear=9.65, base=16.84, bull=20.54),
               ntm_horizon=dict(bear=9.65, base=17.06, bull=20.54),
               current_mult=27.29, own_trough=3.68, pct75=7.45,
               eps_cut=0.434, full_scale=0.50, c=1/3,
               bull_choice=27.29, bull_named_argument=True,
               references=dict(floor=66.69, analogue=454.30, mib=218.47),
               cap_bound=False, recognition_share=0.95, with_sensitivities=True,
               band_locked_cells={
                   "lo_0.95": dict(g1=dict(bear=85.0, base=133.0, bull=181.0),
                                   g2=dict(bear=80.0, base=122.0, bull=159.0)),
                   "hi_1.25": dict(g1=dict(bear=75.0, base=118.0, bull=160.0),
                                   g2=dict(bear=72.0, base=109.0, bull=142.0))},
               # v70 / P11.32 made the growth-path row a THIRD mandatory sensitivity and
               # `sensitivities()` now RAISES on its absence. This fixture asked for the full
               # suite (`with_sensitivities=True`) and carried only the band cells, so it was
               # requesting a suite it had not supplied the inputs for. It states the re-locked
               # acceleration-path cells now, exactly as it already states the band ones — the
               # block's subject is unchanged: it is here to catch a FLAGLESS sensitivity row.
               growth_path_locked_cells={
                   # Both paths are kept above the rule-209 floor reference (66.69) on the
                   # locked bear, because a re-lock that drops under it triggers the adequacy
                   # rebuild and the engine then demands `bear_horizon_override` — a different
                   # refusal, and not the one this block is about.
                   "bear_path": dict(g1=dict(bear=76.0, base=150.0, bull=215.0),
                                     g2=dict(bear=61.0, base=84.0, bull=106.0)),
                   "bull_path": dict(g1=dict(bear=82.0, base=168.0, bull=240.0),
                                     g2=dict(bear=66.0, base=91.0, bull=115.0))})
    _rows = _run(_si)["sensitivities"]
    _row = list(_rows.values())[0]
    while isinstance(_row, dict) and "f1" not in _row:
        _row = list(_row.values())[0]
    ok(set(_row) == {"f1", "pw6", "pwiv_ret"},
       "the engine really does emit flagless sensitivity rows (f1_engine.py:421)", str(set(_row)))
    raises(lambda: A.compare(_row, dict(_row)), "acceptance.no_pin_flags",
           "and handing one to compare() raises rather than being adjudicated on a default")
raises(lambda: A.informative({"f1": 4.2, "pw6": 0.1, "pwiv_ret": 0.1, "cap_bound": False}),
       "acceptance.no_pin_flags", "informative() refuses the same leg for the same reason")
raises(lambda: A.informative({"floor_pinned": {"hold": False}, "cap_bound": False}),
       "acceptance.no_pin_flags",
       "a half-filled floor_pinned decides nothing — F7-floor is about ANY floored E leg")
raises(lambda: A.compare(dict(f1=4.2, pw6=0.1, pwiv_ret=0.1,
                              floor_pinned=dict(hold=False, int=False)),
                         inf(4.6, 0.09)),
       "acceptance.no_cap_flag",
       "a leg with no cap flag raises too — a cap that did not bind is stated, not inferred")
raises(lambda: A.compare(inf(4.6, 0.09),
                         dict(f1=0.0, pw6=-0.4, pwiv_ret=-0.7,
                              floor_pinned=dict(hold=True, int=True))),
       "acceptance.no_cap_flag",
       "and the demand does not depend on the OTHER leg: a floor-pinned leg short-circuits "
       "informative(), so this used to raise or not according to what its partner said")

# ---------------------------------------------------------------------------
# The SECOND LEG of pass 5, landed from PR #2. Both legs read the same corpus
# under lens L1 without seeing each other, so some checks below re-prove a defect
# the block above also proves, from different evidence. Neither is deleted: two
# independent reproductions of one defect are worth more than one.
# ---------------------------------------------------------------------------
print("\n-- v64 · P8.58: the verdict must be taken on the number the report PRINTS")
# The engine returns `f1=round(f1,1)`, so F1 lives on a 0.1 grid. Sweeping ONE hand-picked pair
# is what let this through for six releases: 92 of the 100 boundary pairs round inward and
# 4.8/4.3 (asserted above) is one of them. This sweeps all 101x101 ordered pairs.
_grid = [round(i * 0.1, 1) for i in range(101)]
_contradictions = []
for _a in _grid:
    for _b in _grid:
        _v = A.compare(inf(_a, .1), inf(_b, .1))
        if (_v["delta"] <= A.HEADLINE_TOL) != (_v["verdict"] == "PASS"):
            _contradictions.append((_a, _b, _v["delta"], _v["verdict"]))
ok(not _contradictions,
   "P8.58  no ordered pair on the engine's own 0.1 F1 grid is adjudicated against the delta "
   "its own report line prints — eight pairs printed 'FAIL … |ΔF1| = 0.50 (tol 0.5)'",
   f"{len(_contradictions)} contradictions, e.g. {_contradictions[:4]}")
for _a, _b in ((0.6, 1.1), (1.7, 2.2), (3.9, 4.4), (7.8, 8.3)):
    _v, _w = A.compare(inf(_a, .1), inf(_b, .1)), A.compare(inf(_b, .1), inf(_a, .1))
    ok(_v["verdict"] == "PASS" and _w["verdict"] == "PASS" and _v["delta"] == 0.5,
       f"P8.58  {_a}/{_b} and its mirror agree at exactly 0.50, both orders",
       f"{_v['verdict']} {_w['verdict']} {A.report(_v)}")
ok(A.compare(inf(4.8, .1), inf(4.2, .1))["verdict"] == "FAIL",
   "P8.58  and a genuine 0.60 gap still FAILS — the boundary did not move")
ok(A.HEADLINE_TOL == 0.5 and A.RAW_LEG_TOL == 0.05,
   "P8.58  THE TOLERANCES ARE UNCHANGED: 0.5 headline, 0.05 raw leg. The fix is to the "
   "comparison, not to the threshold")
# The raw limb had the identical split: -0.93 against -0.88 differences to 0.050000000000000044,
# prints "worst raw leg Δ = 5.0% (tol 5%)", and was adjudicated FAIL (raw).
_raw = A.compare(flo(-0.93, -0.93), flo(-0.88, -0.88))
ok(_raw["delta"] == 0.05 and _raw["verdict"] == "PASS (raw)",
   "P8.58  the RAW-LEG limb is compared on its printed delta too, so the two limbs cannot "
   "drift apart again", A.report(_raw))
ok(A.compare(flo(-0.93, -0.93), flo(-0.87, -0.87))["verdict"] == "FAIL (raw)",
   "P8.58  and a raw pair 6pp apart still fails")

# ---------------------------------------------------------------------------
# PASS 8 · LENS L4 (cross-rule contradiction) · THE OUTPUT SURFACE.
# P11.8-P11.17 are defects in the three files a leg writes its output FROM:
# references/memo.md, references/research.md and references/runlog-template.md.
# None of them is reachable through the engine — they are prose that instructs a
# run — so the checks below are corpus assertions, the same shape test_crossrules
# uses on SKILL.md. They are here and not there because C13 owns that file.
# ---------------------------------------------------------------------------
import re as _re4
_REFS = os.path.join(os.path.dirname(HERE), "references")
_doc = lambda n: open(os.path.join(_REFS, n), encoding="utf-8").read()

# THE CORRECTION NOTE QUOTES THE DEFECT. This corpus's authoring style keeps the superseded
# wording visible at the site that supersedes it — `*(P6.2, v61: read "…", superseded)*` — and
# three of the notes landed this pass quote the exact phrasing they retire, inside `~~ ~~`.
# A banned-phrase check that greps the raw file therefore matches its OWN FIX and can never go
# green. Every "must not appear" assertion below runs on the text with the correction notes and
# struck spans removed first, which is the same narrowing consistency.py's supersession window
# applies to C1. `_alive()` is the stripper; the sanity check under it proves it does not eat
# live instruction, because a stripper that removed everything would pass every ban vacuously.
# NOT DOTALL. In this corpus a paragraph is one physical line and every correction note lives
# inside its own paragraph, so a note may never span a newline. With `re.S` the span ran from a
# note opener on one line to the first `)*` several paragraphs below and deleted the live
# instruction in between — the origin-axis line vanished and its check raised. The stripper is
# line-local for the same reason consistency.py clips its supersession window to the line.
_NOTE = _re4.compile(r"\*\(.*?\)\*|~~.*?~~")
_alive = lambda t: _NOTE.sub(" ", t)
_MEMO, _RSCH, _RLOG = _doc("memo.md"), _doc("research.md"), _doc("runlog-template.md")
_MEMO_L, _RSCH_L, _RLOG_L = _alive(_MEMO), _alive(_RSCH), _alive(_RLOG)


def _probe(fn, label, empty):
    """A structural probe whose ANCHOR MAY BE ABSENT.

    `_line` and `_bullets` raise when the corpus does not have the shape the check is about —
    that is the honest behaviour for a missing input, and it is what makes the check
    non-vacuous. But an anchor that has moved is a FINDING, not a crash: it is recorded as a
    failed check so the remaining defects' checks still run and the suite reports one number.
    Only `AssertionError`, the helpers' own signal, is caught; anything else is a defect in
    this file and surfaces. The empty value returned is one every downstream check FAILS on —
    a positive `X in line` cannot pass against `""` — so nothing goes green by absence."""
    try:
        return fn()
    except AssertionError as e:
        ok(False, label, str(e))
        return empty


def _line(text, needle, label):
    """The one line carrying `needle`. Raises rather than returning a default: a corpus check
    that silently reads '' when its anchor moved is the vacuity C0 exists to forbid."""
    hits = [l for l in text.split("\n") if needle in l]
    if len(hits) != 1:
        raise AssertionError(f"{label}: expected exactly one line containing {needle!r}, "
                             f"found {len(hits)}")
    return hits[0]


def _bullets(text, heading, label):
    """The contiguous `- ` bullets directly under a bolded query-bank heading."""
    lines = text.split("\n")
    idx = [k for k, l in enumerate(lines) if l.startswith(heading)]
    if len(idx) != 1:
        raise AssertionError(f"{label}: heading {heading!r} appears {len(idx)} times")
    out = []
    for l in lines[idx[0] + 1:]:
        if not l.startswith("- "):
            break
        out.append(l)
    if not out:
        raise AssertionError(f"{label}: heading {heading!r} has no bullets")
    return out


print("\n-- v69 · P11.13/P11.14: the two dissolved-factor sites on the output surface")
ok("**Steelman the bull case.**" in _MEMO_L and "**Prose earns its place.**" in _MEMO_L
   and "**Origin axis" in _RSCH_L and "**Score line**" in _RLOG_L,
   "sanity: stripping the correction notes leaves LIVE INSTRUCTION standing in all three files "
   "— the stripper is a narrowing, not a delete, and a stripper that ate everything would pass "
   "every must-not-appear check below vacuously")
_judg = _probe(lambda: _line(_MEMO_L, "Say which numbers are judgment.", "P11.13"),
                "P11.13  the declare-your-judgment rule is still one findable line", "")
ok("Factors 3–7" not in _MEMO_L and "Factors 3-7" not in _MEMO_L,
   "P11.13  the memo's declare-your-judgment rule no longer names five factors dissolved in "
   "v33 — it identified no live object a memo prints", _judg[:200])
ok("Factor Q" in _judg,
   "P11.13  …and it names Q, the ONLY judged factor there is: E is computed end to end", _judg[:200])
ok("[none|E|Q|M|S]" not in _RLOG_L and "|M|S]" not in _RLOG_L,
   "P11.14  the pattern log no longer admits M or S as values of `factor running hot` — those "
   "counts are backtesting.md's evidence base for MOVING A WEIGHT")
ok("factor running hot: [none|E|Q] " in _RLOG_L,
   "P11.14  …and the live enumeration is exactly the two live factors")

print("\n-- v69 · P11.8: the analyst-view quarantine is a THIRD wall, and the query bank obeys it")
_after_lock = _probe(lambda: _bullets(_RSCH, "**After lock — price history and market:**",
                                      "P11.8"),
                     "P11.8  the after-lock query block is still findable", [])
ok(not any("analyst price target" in b for b in _after_lock),
   "P11.8  no analyst-target query survives in the AFTER-LOCK block — that block is Phase 2, "
   "three phases before both factors are scored", str([b[:50] for b in _after_lock]))
_after_score = _probe(lambda: _bullets(_RSCH, "**After SCORING", "P11.8"),
                      "P11.8  THERE IS AN AFTER-SCORING QUERY BLOCK AT ALL", [])
ok(any("analyst price target raised lowered" in b for b in _after_score),
   "P11.8  it is in an AFTER-SCORING block instead, which is where §1's quarantine puts "
   "targets, ratings and target-change headlines", str([b[:50] for b in _after_score]))
ok("**After SCORING" in _RSCH
   and _RSCH.index("**After lock — price history and market:**") < _RSCH.index("**After SCORING"),
   "P11.8  and the new block stands AFTER the lock block, so the file reads in run order")
ok("only after both factors are scored" in _RSCH_L,
   "P11.8  the quarantine itself is untouched — this fix moved the object, not the wall")
ok("IS NOT DECIDED HERE" in _RSCH and "P9.58" in _RSCH,
   "P11.8  rule 205's third receptivity read is EXEMPTED BY NAME and the two-of-three vote "
   "arithmetic is left to the owner on P9.58 — the fix refuses to price it")

print("\n-- v69 · P11.9: the leading-indicator cap is recorded in THREE states where entries "
      "are written")
_score_line = _probe(lambda: _line(_RLOG_L, "**Score line**", "P11.9"),
                     "P11.9  the score line is still one findable line", "")
ok("whether the **leading-indicator cap on E** bound" not in _RLOG_L,
   "P11.9  the binary record is gone: an entry that COULD NOT MEASURE and one that measured "
   "clean were written down identically, so H7's count could never falsify anything")
for _st in ("ONE OF THREE STATES", "explicitly did not bind", "`n/m`"):
    ok(_st in _score_line, f"P11.9  the score line carries the {_st!r} state")
ok("k of six measurable · j recorded n/m" in _score_line,
   "P11.9  …and the counting rule, so an `n/m` entry does not consume one of the six: 3 binds "
   "+ 1 clean + 2 n/m recorded as 3 of 6 where the rule requires 3 of 4 measurable")

print("\n-- v69 · P11.10: every OPEN hypothesis has a row in the log that counts it")
ok("current wording (v27)" not in _RLOG_L,
   "P11.10  the register heading no longer carries a version stamp predating three of its own "
   "rows")
_reg = [l for l in _RLOG.split("\n") if l.startswith("| **H") or l.startswith("| ~~H")]
_ids = {_re4.search(r"H[0-9]+(?:-old)?", l).group(0) for l in _reg}
ok({"H5", "H6", "H7"} <= _ids,
   "P11.10  H5, H6 and H7 — declared open and falsifiable by SKILL.md and scoring.md — now "
   "have rows; their thresholds could never advance past zero without one", str(sorted(_ids)))
for _h in ("H5", "H6", "H7"):
    _row = _probe(lambda: _line(_RLOG, f"| **{_h}**", f"P11.10/{_h}"),
                  f"P11.10  {_h} has a register row to count", "")
    ok(_row.count("|") == 7,
       f"P11.10  {_h}'s row fills all six columns of the register table", str(_row.count("|")))
_h5 = _probe(lambda: _line(_RLOG, "| **H5**", "P11.10/H5"),
             "P11.10  H5 has a register row", "")
ok("≥5 the same direction" in _h5 and "DELETED" in _h5,
   "P11.10  H5 carries its stated threshold — six entries, ≥5 the same direction deletes the "
   "receptivity axis, which is one rung of `c` and 0.2 of Factor E")
_h6 = _probe(lambda: _line(_RLOG, "| **H6**", "P11.10/H6"),
             "P11.10  H6 has a register row", "")
ok("differs by >0.5 on ≥2" in _h6 and "UNCAPPED" in _h6 and "EXCLUDED" in _h6,
   "P11.10  H6 carries its threshold AND the `old E` construction, cap excluded — the confound "
   "that made both legs measure the cap's bite instead of the dissolution")
_h7 = _probe(lambda: _line(_RLOG, "| **H7**", "P11.10/H7"),
             "P11.10  H7 has a register row", "")
ok("binds on ≥4" in _h7 and "of six measurable" in _h7 and "does not consume one of the six" in _h7,
   "P11.10  H7 carries the ≥4-of-six-MEASURABLE threshold and the n/m counting rule — the row "
   "that adjudicates 1.68 of the Investment Opportunity Score")

print("\n-- v69 · P11.11/P11.12: the entry header and the wall-clock marks")
_marks = _probe(lambda: _line(_RLOG_L, "**Marks (min):**", "P11.11"),
                "P11.11  the marks line is still one findable line", "")
for _dead in ("(budget 15)", "lock xx (30)", "delivery xx (50)", "Route: connected-folder"):
    ok(_dead not in _RLOG_L,
       f"P11.11  {_dead!r} is gone from the template", _marks[:160])
ok("route- and scope-dependent budget table" in _marks and "budget row:" in _marks,
   "P11.11  the marks line CITES SKILL.md's five-row table by name and makes the entry state "
   "which row it was scored against — a re-base against the wrong denominator is not a re-base",
   _marks[:200])
ok("Attachment: connected-folder / manual-attach" in _marks,
   "P11.11  and the connected-folder field is no longer also called `Route`, which is a "
   "different object from the header's route (a)/(b)/(c)")
_hdr = _probe(lambda: _line(_RLOG_L, "## Entry #N", "P11.12"),
              "P11.12  the entry header is still one findable line", "")
for _r in ("(a) agentic", "(b) supplied", "(c) public"):
    ok(_r in _hdr,
       f"P11.12  the entry header stamps {_r!r} — rule 1b-i names three routes", _hdr)
ok("route (c) public" in _RLOG_L,
   "P11.12  …and route (c) — the route the standing order runs its twin blind pair on — is "
   "now IN the file at all; it had zero occurrences, so both legs stamped a false route or "
   "omitted the stamp, after which rule 201 permits the comparison it forbids")

print("\n-- v69 · P11.16: the drawdown-episode origin axis lands every value in ONE branch")
_orig = _probe(lambda: _line(_RSCH_L, "**Origin axis — preference, not requirement.**",
                             "P11.16"),
               "P11.16  the origin axis is still one findable line", "")
ok("company worse by ≥10pp → company-specific; within ±10pp" not in _RSCH_L,
   "P11.16  the two overlapping limbs are gone: at a gap of exactly −10.0pp against a peer "
   "median of −6.0% both fired and both classifications were admissible")
ok("first that fires takes the episode" in _orig,
   "P11.16  the limbs are read in a stated order, first match taking the episode", _orig[:220])
for _limb in ("`g ≤ −10.0pp`", "`m ≤ −5.0%`", "market-regime"):
    ok(_limb in _orig, f"P11.16  the {_limb} limb is stated as a disjoint branch", _orig[:220])
# The stated rule is now total and exclusive, which is the property the register asked for.
# Encoded exactly as the line above reads it, and swept — including the register's own case.
def _origin(g, m, market_leg=True):
    if g <= -10.0: return "company-specific"
    if m <= -5.0: return "industry-wide"
    return "market-regime" if market_leg else None
_grid16 = [round(-20 + 0.5 * i, 1) for i in range(81)]
_bad = [(g, m) for g in _grid16 for m in _grid16 if _origin(g, m) is None]
ok(not _bad, "P11.16  no (gap, peer-median) pair on a 0.5pp grid falls outside the three limbs",
   str(_bad[:4]))
ok(_origin(-10.0, -6.0) == "company-specific",
   "P11.16  and the register's exact endpoint case resolves to ONE answer — the 10pp edge goes "
   "to the side holding the larger move, scoring.md §4's convention read the same way")

print("\n-- v69 · P11.17: the ~350-word bar and the v17 no-word-count doctrine are scoped apart")
ok("no word count is run at any point in the run" not in _MEMO_L,
   "P11.17  the v17 doctrine no longer reaches outside the memo — the run-log entry is written "
   "at delivery, inside the run, so the unscoped wording made one checklist row un-tickable")
_v17 = _probe(lambda: _line(_MEMO_L, "**No prose budgets", "P11.17"),
              "P11.17  the v17 doctrine is still one findable line", "")
ok("no word count is run on the memo at any point in the run" in _v17,
   "P11.17  it is scoped TO THE MEMO and NOT weakened — the count is still prohibited, over "
   "the whole run, everywhere v17 was written to govern", _v17[:200])
ok("3,000-word bar are removed" in _v17 and "written once, to the length its evidence requires"
   in _v17,
   "P11.17  …and the owner-set removal of the per-section budgets and the 3,000-word bar "
   "stands untouched")
_row17 = _probe(lambda: _line(_MEMO_L, "No length target applied", "P11.17"),
                "P11.17  the pre-delivery no-length-target row is still findable", "")
ok("no word count was run on any memo section" in _row17,
   "P11.17  the pre-delivery row a leg must tick names WHAT the count was not run on", _row17[:200])
_bar = _probe(lambda: _line(_RLOG_L, "words; the corrections list", "P11.17"),
              "P11.17  the template's entry-length bar is still findable", "")
ok("RUN-LOG ENTRY under ~350 words" in _bar and "does NOT reach the memo" in _bar,
   "P11.17  and the template's bar says, at the site, that it is the log entry's alone", _bar[:200])

print(f"\n  test_acceptance: {P}/{P+F}")
sys.exit(1 if F else 0)
