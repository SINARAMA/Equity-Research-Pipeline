"""pipeline/test_interventions.py — v61. The promotion gate is the last thing between a
resolver's guess and code-adjacent config, so every limb of it is exercised here.

Each case below is pinned by a live defect: P5.7 (limb (d) accepted `fixtures` and never read
it) and P5.8 (`resolution or note` logged a resolver FAILURE MESSAGE in the answer column).
Together they promoted 'LLM call timed out' — three times, consistently, past a replay that was
never run."""
import sys, os, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import interventions as I

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")

def raises(fn, exc, name):
    try:
        fn(); ok(False, name, "no raise")
    except exc as e:
        ok(True, name, str(e)[:60])


# THE LOG AND THE PROMOTED RULES ARE FILES. They are written to a scratch directory here, never
# to `pipeline/state`: a test that promotes a rule into the real config is not a test.
TMP = tempfile.mkdtemp(prefix="test_interventions.")
def _log(name="interventions.json"):
    return I.InterventionLog(path=os.path.join(TMP, name))

def _rules(name="promoted.json"):
    return I.PromotedRules(path=os.path.join(TMP, name))


class TimedOut:
    """The resolver outage that produced P5.8. It answers nothing and SAYS SO — the note is a
    description of the attempt, and it was landing in the answer column."""
    name = "llm"
    def __call__(self, ctx):
        return None, "LLM call timed out"


class Answers:
    name = "llm"
    def __call__(self, ctx):
        return "read the FY tag from dei:DocumentFiscalYearFocus", "resolved from the filing"


class Boom(Exception):
    code, klass, concept, reason = "sources.no_tag", "STRUCTURAL", "capex", "no capex tag"


# The fixture pair P5.7 was measured on: one name, one check, PASS -> FAIL and 1.0 -> 9.9.
BEFORE = {"AAA": {"checks": [{"check": "coverage", "status": "PASS", "value": 1.0}]}}
AFTER = {"AAA": {"checks": [{"check": "coverage", "status": "FAIL", "value": 9.9}]}}
# Status held, value moved — the limb `replay_is_clean` grew after the LMT capex reordering.
MOVED = {"AAA": {"checks": [{"check": "coverage", "status": "PASS", "value": 9.9}]}}


print("\n-- the replay itself still reports what it always reported")
r = I.replay_is_clean(BEFORE, AFTER)
ok(r["clean"] is False and r["regressions"] == [("AAA", "coverage: PASS -> FAIL")],
   "replay_is_clean sees the PASS -> FAIL regression", str(r["regressions"]))
ok(I.replay_is_clean(BEFORE, MOVED)["value_moves"] == [("AAA", "coverage: 1.0 -> 9.9")],
   "and sees a VALUE MOVE under an unchanged status — the limb the status-only version lacked")
ok(I.replay_is_clean(BEFORE, BEFORE)["clean"] is True, "an unchanged replay is clean")


print("\n-- P5.7: limb (d) RUNS, so a dirty replay blocks the promotion")
lg = _log("p57.json")
for t in ("AAA", "BBB", "CCC"):                    # three names, one code, one resolution
    lg.add(ticker=t, code="sources.no_tag", klass="STRUCTURAL", concept="capex",
           reason="no capex tag", resolution="use us-gaap:PaymentsToAcquirePP&E",
           resolver="llm")
dirty = I.promotion_report(lg, fixtures=(BEFORE, AFTER))[0]
ok(dirty["eligible"] is False,
   "P5.7: a code that clears (a),(b),(c) is BLOCKED by a replay reporting "
   "coverage PASS -> FAIL — it used to report eligible=True with blocked_by=[]",
   str(dirty["blocked_by"]))
ok(any("PASS -> FAIL" in b for b in dirty["blocked_by"]),
   "P5.7: and the block SAYS WHICH CHECK ON WHICH NAME, not merely that something failed",
   str(dirty["blocked_by"]))
moved = I.promotion_report(lg, fixtures=(BEFORE, MOVED))[0]
ok(moved["eligible"] is False and any("VALUE MOVE" in b for b in moved["blocked_by"]),
   "P5.7: a VALUE MOVE blocks too — 'a promotion that silently moves a number on a name it "
   "was not aimed at' is the whole reason that limb exists", str(moved["blocked_by"]))
unrun = I.promotion_report(lg)[0]
ok(unrun["eligible"] is False,
   "P5.7: and NO fixtures at all blocks — an unevaluated limb is not a passed limb, which is "
   "this package's oldest lesson about checks that examined nothing", str(unrun["blocked_by"]))
clean = I.promotion_report(lg, fixtures=(BEFORE, BEFORE))[0]
ok(clean["eligible"] is True and clean["resolution"] == "use us-gaap:PaymentsToAcquirePP&E",
   "and a CLEAN replay still promotes — the gate got a fourth limb, not a veto",
   str(clean["blocked_by"]))


print("\n-- P5.8: a resolver that failed did not resolve anything")
lg2 = _log("p58.json")
h = I.Handler(log=lg2, promoted=_rules("p58.rules.json"), resolver=TimedOut())
res, row = h.handle(Boom(), ticker="AAA", check="capex")
ok(res is None, "handle still returns None to the caller — that half was always right")
ok(row["resolution"] is None,
   "P5.8: the LOG records resolution=None where the resolver failed — `resolution or note` "
   "used to write 'LLM call timed out' into the answer column", repr(row["resolution"]))
ok("note" in row and row["note"] == "LLM call timed out",
   "P5.8: and the note is kept, in its own field, where it describes the ATTEMPT",
   repr(row.get("note")))
for t in ("BBB", "CCC"):
    h.handle(Boom(), ticker=t)
outage = I.promotion_report(lg2, fixtures=(BEFORE, BEFORE))[0]
ok(outage["eligible"] is False and outage["resolution"] is None,
   "P5.8: THREE NAMES OF ONE OUTAGE PROMOTE NOTHING — an outage says the same thing every "
   "time, so limb (c) 'agreed' with itself and reported eligible=True, resolution='LLM call "
   "timed out' into code-adjacent config", f"{outage['eligible']} {outage['resolution']!r}")
ok(any("no resolution recorded" in b for b in outage["blocked_by"]),
   "P5.8: and it is blocked as WHAT IT IS — nothing was resolved", str(outage["blocked_by"]))

lg3 = _log("p58b.json")
h3 = I.Handler(log=lg3, promoted=_rules("p58b.rules.json"), resolver=Answers())
for t in ("AAA", "BBB", "CCC"):
    got, row3 = h3.handle(Boom(), ticker=t)
ok(row3["resolution"] == "read the FY tag from dei:DocumentFiscalYearFocus"
   and "note" in row3 and row3["note"] == "resolved from the filing",
   "a resolver that ANSWERED still logs its answer, and its note beside it")
good = I.promotion_report(lg3, fixtures=(BEFORE, BEFORE))[0]
ok(good["eligible"] is True,
   "and three consistent real resolutions with a clean replay are still eligible — the fix "
   "distinguishes silence from an answer, it does not refuse every answer",
   str(good["blocked_by"]))

raises(lambda: lg3.add("AAA", "sources.no_tag", "STRUCTURAL", "capex", "r", "res", "llm"),
       TypeError,
       "the log's columns are KEYWORD-ONLY: `resolution` and `note` are adjacent strings, and "
       "P5.8 is exactly what one landing in the other's column costs")


print("\n-- the other three limbs are untouched")
lg4 = _log("limbs.json")
lg4.add(ticker="AAA", code="j.1", klass="JUDGMENT", concept="one-time charge", reason="r",
        resolution="exclude it", resolver="llm")
for t in ("BBB", "CCC"):
    lg4.add(ticker=t, code="j.1", klass="STRUCTURAL", concept="one-time charge", reason="r",
            resolution="exclude it", resolver="llm")
j = I.promotion_report(lg4, fixtures=(BEFORE, BEFORE))[0]
ok(j["eligible"] is False and any("JUDGMENT" in b for b in j["blocked_by"]),
   "(a) one JUDGMENT occurrence poisons the code — judgment never promotes")
lg5 = _log("thin.json")
lg5.add(ticker="AAA", code="t.1", klass="STRUCTURAL", concept="c", reason="r",
        resolution="x", resolver="llm")
ok(any("threshold" in b for b in
       I.promotion_report(lg5, fixtures=(BEFORE, BEFORE))[0]["blocked_by"]),
   "(b) one name is an anecdote")
lg6 = _log("split.json")
for t, res in (("AAA", "x"), ("BBB", "y"), ("CCC", "z")):
    lg6.add(ticker=t, code="s.1", klass="STRUCTURAL", concept="c", reason="r",
            resolution=res, resolver="llm")
ok(any("DIFFERENT resolutions" in b for b in
       I.promotion_report(lg6, fixtures=(BEFORE, BEFORE))[0]["blocked_by"]),
   "(c) three different answers to one code means the code is too coarse")

shutil.rmtree(TMP, ignore_errors=True)
ok(not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "state", "p58.json")),
   "and nothing was written to pipeline/state — the real log is not a test fixture")

print(f"\n  test_interventions: {P}/{P+F}")
sys.exit(1 if F else 0)
