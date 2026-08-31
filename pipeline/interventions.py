"""
pipeline/interventions.py — the exception handler, its log, and the promotion gate.

THE ARCHITECTURE, in one paragraph. Code runs first and does everything it can
deterministically. Where it cannot, it RAISES with a class and a stable code rather
than guessing. The handler routes that raise: if a promoted rule already covers the
code, apply it; otherwise escalate to an LLM resolver. Every resolution is written to
`interventions.json` as a first-class object. Periodically, resolutions that have
recurred with the same answer are PROMOTED into code — but only through a gate that
replays every fixture and refuses any promotion that changes an existing result.

WHY EACH PIECE EXISTS — all three are load-bearing, and none was obvious:

  1. THE LOG IS NOT OPTIONAL. Without it, the LLM's decision happens inside one run,
     against no counterfactual, and lands in the output looking like a computed
     number. That is precisely the invisible judgment surface that produced three
     consecutive acceptance failures (run-log entries #9, #11, #13). Logged, it can be
     diffed across two legs, replayed, and counted.

  2. STRUCTURAL vs JUDGMENT IS DECIDED AT THE RAISE SITE, AND ONLY STRUCTURAL IS EVER
     PROMOTED. Structural gaps are finite and converge — a missing tag, an odd
     calendar, an untagged quarter. Judgment does not: "is this charge one-time" is a
     fresh instance for every company. Promote a judgment heuristic because it was
     right five times and it is wrong on the sixth, in code, where nobody re-reads it.

  3. PROMOTION IS GATED BY FIXTURE REPLAY, BECAUSE THE INJECTION RATE IS MEASURED.
     Tabletop pair #2 found SIX defects inside TWENTY hand-drafted, reviewed fixes —
     30%. In this session alone I reached for three wrong instruments before the right
     one (share-count steps, then ratio matching, then filed dates for splits; a
     filename regex for exhibits). An ungated ratchet promotes those.

The gate's threshold is deliberately conservative: a code must recur with a CONSISTENT
resolution, and the replay must be clean. Everything else is reported, not promoted.
"""
import json, os, hashlib, datetime as _dt

_STATE = os.environ.get("STOCK_ANALYSIS_STATE") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "state")
LOG_PATH = os.path.join(_STATE, "interventions.json")
PROMOTED_PATH = os.path.join(_STATE, "promoted.json")
PROMOTION_THRESHOLD = 3          # distinct names showing the code, same resolution

RAISE = "interventions."


class Raise(Exception):
    """A named refusal, in the same shape as `sources.Raise`, `receptivity.Raise` and
    `envelope.Raise`. THIS MODULE ROUTES ON `.code`, so it is the last module in the package
    that may raise without one: `_code_of` would bucket its own uncoded raise by traceback
    site, which is a correct answer to the wrong question. It carries no `klass`, so
    `_klass_of` reads UNCLASSIFIED and limb (a) refuses it — a refusal about the log is not a
    resolution anybody may promote."""
    def __init__(self, code, detail=""):
        self.code, self.detail = RAISE + code, detail
        super().__init__(f"{self.code}: {detail}")


# v67 · P10.7. THE LAST TWO WALL-CLOCK READS IN pipeline/ OUTSIDE consensus.py WERE HERE, and
# P4.3's ten-site enumeration missed both: `ts=` on every logged intervention and
# `promoted_at=` on every promotion read `datetime.now(utc)` while neither function took, nor
# was passed, the analysis date. Every row a 2024 backtest wrote was stamped 2026.
# `pipeline/state/interventions.json` and `promoted.json` SHIP INSIDE THE PACKAGE and are
# byte-compared by C8, so the artefact was not reproducible from the same inputs — two runs of
# one backtest differed in the log by construction. Nothing reads either field back today
# (grep over pipeline/*.py finds no consumer), so no published number moved; it was a
# provenance and byte-identity defect and it is fixed at that weight.
#
# The shape follows `primitives.require_as_of`: REQUIRED, parsed, and refused by name rather
# than defaulted. `datetime` stays imported because it now PARSES the date the caller supplied
# instead of reading the clock — which is the whole distinction P4.3 drew.
def _as_of_str(as_of, where):
    """The analysis date as 'YYYY-MM-DD'. A date nobody supplied is not a date."""
    if as_of is None or as_of == "":
        raise Raise("as_of_required",
                    f"{where} was called with no as-of date, so the row it writes would be "
                    f"stamped with the wall clock. This skill analyses AS OF a stated date and "
                    f"these files SHIP and are byte-compared (C8): a 2024 backtest stamping "
                    f"2026 is an artefact that cannot be reproduced from its own inputs. Pass "
                    f"the analysis date ('YYYY-MM-DD' or a datetime.date).")
    try:
        return str(_dt.date.fromisoformat(str(as_of)[:10]))
    except ValueError:
        raise Raise("as_of_unparseable",
                    f"{where} was handed an as-of date it cannot parse ({as_of!r}) — pass "
                    f"'YYYY-MM-DD' or a datetime.date.") from None


# ------------------------------------------------------------------ the log

class InterventionLog:
    """Append-only record of every raise the handler saw and how it was resolved."""

    def __init__(self, path=LOG_PATH):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.rows = json.load(open(path)) if os.path.exists(path) else []

    def add(self, *, ticker, code, klass, concept, reason, resolution, resolver,
            as_of=None, rule_cited=None, check=None, note=None):
        # v61 · P5.8. `note` IS A SEPARATE COLUMN BECAUSE IT IS A SEPARATE THING. A resolver
        # returns `(resolution, note)`; the note explains the ATTEMPT and is written whether or
        # not there was an answer, and it must never be able to stand in for one.
        # v67 · P10.7. `ts` WAS `datetime.now(utc)` — the run's wall clock, on a skill whose
        # stated feature is as-of backtesting, in a file that ships. It is the ANALYSIS DATE
        # now, and it is required: `as_of=None` raises rather than quietly becoming today.
        row = dict(
            id=hashlib.sha1(f"{ticker}|{code}|{concept}".encode()).hexdigest()[:12],
            ts=_as_of_str(as_of, "InterventionLog.add"),
            ticker=ticker, check=check, code=code, klass=klass, concept=concept,
            reason=reason, resolution=resolution, resolver=resolver, rule_cited=rule_cited,
            note=note)
        self.rows.append(row)
        return row

    def save(self):
        json.dump(self.rows, open(self.path, "w"), indent=1)
        return self.path

    def by_code(self):
        out = {}
        for r in self.rows:
            out.setdefault(r["code"], []).append(r)
        return dict(sorted(out.items(), key=lambda kv: -len(kv[1])))


# ------------------------------------------------------------------ handler

class NullResolver:
    """Records the raise and resolves nothing. Used to build the corpus before any
    LLM is spent: you cannot ask good questions of an escalation you have not counted."""
    name = "null"

    def __call__(self, ctx):
        return None, "not attempted (corpus pass)"


class PromotedRules:
    """Resolutions that have earned their way into code-adjacent config."""

    def __init__(self, path=PROMOTED_PATH):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.rules = json.load(open(path)) if os.path.exists(path) else {}

    def get(self, code):
        return self.rules.get(code)

    def promote(self, code, resolution, evidence, as_of=None):
        # v67 · P10.7. `promoted_at` WAS THE WALL CLOCK, the second of the two reads P4.3's
        # enumeration missed. `promoted.json` ships and is byte-compared by C8, so a promotion
        # replayed from the same inputs produced a different file every time it ran. The
        # analysis date is REQUIRED here for the same reason it is required on the log: a
        # promotion is the most consequential row this package writes, and the date on it must
        # say when the RUN was, not when the file was written.
        self.rules[code] = dict(resolution=resolution, evidence=evidence,
                                promoted_at=_as_of_str(as_of, "PromotedRules.promote"))
        json.dump(self.rules, open(self.path, "w"), indent=1)


# v66 / P9.46 · THE TWO DEFAULTS IN `handle` BOTH FAILED TOWARDS PROMOTION. (Written without
# the two literals on purpose: a comment that spells a defect out in the defect's own shape is
# matched by any checker that greps this source, which is the C13-on-its-own-comment mistake
# of v60.)
#
# The klass lookup DEFAULTED TO STRUCTURAL — the field limb (a) uses to REFUSE a promotion,
# defaulted to the one value that PERMITS it, against this module's own doctrine 2 four screens
# up, "STRUCTURAL vs JUDGMENT IS DECIDED AT THE RAISE SITE, AND ONLY STRUCTURAL IS EVER
# PROMOTED". An exception carrying no klass decided nothing, and the handler decided for it, in
# the direction that lets a resolver's guess into code-adjacent config.
#
# The code lookup DEFAULTED TO THE WORD `unclassified`, which is worse in combination: one
# SHARED BUCKET, so limb (b) — "the code appears on >= threshold DISTINCT names" — counted THREE
# UNRELATED ROOT CAUSES as one code recurring three times. Measured with a TypeError, a
# ZeroDivisionError and a KeyError on three names and one resolver: all three routed to code
# `unclassified`, klass `STRUCTURAL`, and promotion_report emitted
# {'code': 'unclassified', 'n': 3, 'names': ['AAA','BBB','CCC'], 'eligible': True,
#  'blocked_by': []}. Uncoded raises are reachable today from P9.17, P9.34 and P9.48.
#
# An uncoded raise is now bucketed by WHERE IT CAME FROM — its type and its raise site, read
# off the traceback — so three root causes are three codes and limb (b) can never see them as
# one; and its klass is UNCLASSIFIED, which limb (a) refuses. The raise is still LOGGED, in
# full: the log is the corpus, and a raise nobody classified is exactly the row worth counting.
UNCLASSIFIED = "UNCLASSIFIED"


def _klass_of(exc):
    """STRUCTURAL / JUDGMENT as decided AT THE RAISE SITE, or UNCLASSIFIED. Never guessed."""
    k = getattr(exc, "klass", None)
    return k if k else UNCLASSIFIED


def _code_of(exc):
    """The raise's stable code, or one naming the uncoded raise's type and site.

    `unclassified` alone was a bucket three different defects shared, which is the one thing a
    promotion threshold counted in DISTINCT NAMES must not be."""
    c = getattr(exc, "code", None)
    if c:
        return c
    tb = getattr(exc, "__traceback__", None)
    where = ""
    while tb is not None:                      # the innermost frame is the raise site
        where = f"{os.path.basename(tb.tb_frame.f_code.co_filename)}:{tb.tb_lineno}"
        tb = tb.tb_next
    return f"unclassified.{type(exc).__name__}" + (f"@{where}" if where else "")


class Handler:
    """Route a SourcingRaise: promoted rule first, LLM resolver second, log always."""

    def __init__(self, log=None, promoted=None, resolver=None):
        self.log = log or InterventionLog()
        self.promoted = promoted or PromotedRules()
        self.resolver = resolver or NullResolver()

    def handle(self, exc, *, ticker, check=None, as_of=None):
        # v67 · P10.7. The as-of date is resolved HERE, before the resolver is called, rather
        # than at the `log.add` below it: a run with no analysis date must not spend an LLM
        # escalation and then discover it has nowhere to record the answer.
        as_of = _as_of_str(as_of, "Handler.handle")
        code, klass = _code_of(exc), _klass_of(exc)
        concept = getattr(exc, "concept", None)
        reason = getattr(exc, "reason", str(exc))
        rule = self.promoted.get(code)
        if rule is not None:
            row = self.log.add(ticker=ticker, code=code, klass=klass, concept=concept,
                               reason=reason, resolution=rule["resolution"],
                               resolver="promoted", check=check, as_of=as_of)
            return rule["resolution"], row
        resolution, note = self.resolver(dict(ticker=ticker, code=code, klass=klass,
                                              concept=concept, reason=reason))
        # v61 · P5.8. THIS WAS `resolution or note`, WHICH LOGGED A FAILURE MESSAGE AS A
        # RESOLUTION. A resolver returning `(None, "LLM call timed out")` made `handle` return
        # None to the caller -- correctly, there was no answer -- while the LOG recorded
        # `resolution="LLM call timed out", resolver="llm"`, an answer-shaped string in the
        # answer column. `promotion_report` then read it as a resolution, agreed with itself
        # across three names because an outage says the same thing every time, and reported
        # `eligible=True, resolution='LLM call timed out'`. Combined with P5.7's unrun replay,
        # A RESOLVER OUTAGE PROMOTED ITS OWN ERROR STRING INTO CODE-ADJACENT CONFIG.
        # The absence of an answer is now recorded as the absence of an answer.
        row = self.log.add(ticker=ticker, code=code, klass=klass, concept=concept,
                           reason=reason, resolution=resolution,
                           resolver=self.resolver.name, check=check, note=note, as_of=as_of)
        return resolution, row


# ------------------------------------------------------------------ the gate

def promotion_report(log, fixtures=None, threshold=PROMOTION_THRESHOLD):
    """What is eligible, what is blocked, and why — the whole gate in one table.

    Eligibility, all four required:
      (a) klass is STRUCTURAL on every occurrence          — judgment never promotes
      (b) the code appears on >= threshold DISTINCT names  — one name is an anecdote
      (c) every recorded resolution agrees                 — disagreement is a defect
      (d) fixture replay is clean                          — see replay_is_clean()

    `fixtures` is the `(before, after)` pair limb (d) replays. IT IS NOT OPTIONAL IN EFFECT:
    omitted, every code is blocked, because a gate limb that did not run has not passed.
    """
    # v61 · P5.7. LIMB (d) WAS DOCUMENTED, IMPLEMENTED IN `replay_is_clean`, AND NEVER RUN:
    # this function took `fixtures` and did not read it -- `'fixtures' not in
    # promotion_report.__code__.co_names` -- so the gate the module's whole docstring is about
    # ("PROMOTION IS GATED BY FIXTURE REPLAY, BECAUSE THE INJECTION RATE IS MEASURED") was three
    # limbs, not four. Measured: three names, one code, one consistent resolution, and a replay
    # reporting `regressions=[('AAA', 'coverage: PASS -> FAIL')]` gave `eligible=True,
    # blocked_by=[]`. The strongest limb was the one that never executed.
    #
    # AND AN UNEVALUATED LIMB IS NOT A PASSED LIMB. `fixtures=None` now BLOCKS rather than
    # skipping: this package's oldest lesson is that a check which examined nothing must not
    # report PASS, and a promotion is exactly where that matters most.
    # v66 / P9.42 · P5.7 CLOSED THE `fixtures=None` DOOR AND LEFT THE ONE BESIDE IT OPEN.
    # `fixtures=({}, {})` is the same state wearing the right argument shape: `replay_is_clean`
    # computed `clean = not regressions and not value_moves` over a ZERO-LENGTH LOOP and
    # returned clean=True, blind=False, so the strongest limb reported a pass having compared
    # nothing. Measured: fixtures=None gave eligible=False with P5.7's message; fixtures=({},{})
    # gave eligible=True, blocked_by=[]. AND a fully blind replay — every fixture unvalued, the
    # state the VALUE limb was added for after the LMT capex reordering — reported blind=True
    # and NEVER ENTERED `blocks`: unvalued=[('AAA','coverage')], blind=True, eligible=True.
    # The replay now declares its DENOMINATOR (`compared`, name/check pairs actually compared)
    # and both states block. This module's own sentence, twelve lines up: an unevaluated limb
    # is not a passed one.
    replay = None
    if fixtures is None:
        replay_blocks = ["NO FIXTURE REPLAY SUPPLIED — limb (d) cannot be evaluated, and an "
                         "unevaluated limb is not a passed one"]
    elif len(fixtures) != 2:
        replay_blocks = [f"fixtures must be (before, after); got {len(fixtures)} element(s)"]
    else:
        replay = replay_is_clean(fixtures[0], fixtures[1])
        replay_blocks = [f"replay REGRESSION on {t}: {what}"
                         for t, what in replay["regressions"]] + \
                        [f"replay VALUE MOVE on {t}: {what}"
                         for t, what in replay["value_moves"]]
        if not replay["compared"]:
            replay_blocks.append(
                f"REPLAY COMPARED NOTHING — {len(fixtures[0])} name(s) in the BEFORE fixtures "
                f"and {replay['compared']} check(s) compared. An empty replay is not a clean "
                f"one; supply the fixture corpus limb (d) is meant to run over")
        if replay["blind"]:
            replay_blocks.append(
                f"REPLAY IS BLIND on {len(replay['unvalued'])} check(s) "
                f"({replay['unvalued'][:3]}): they record a status and no value, so the VALUE "
                f"limb — the one the LMT capex reordering slipped past — could not run on them")
    out = []
    for code, rows in log.by_code().items():
        names = sorted({r["ticker"] for r in rows})
        klasses = {r["klass"] for r in rows}
        # v61 · P5.8. `r["resolution"] is not None` is the second half of the resolver-failure
        # fix, and it does not depend on the resolver's NAME: a row with no answer is excluded
        # from the eligibility set whoever failed to produce it, so limb (c) can no longer
        # "agree" three times about an outage.
        resolutions = {r["resolution"] for r in rows
                       if r["resolver"] not in ("null",) and r["resolution"] is not None}
        blocks = []
        if "JUDGMENT" in klasses:
            blocks.append("JUDGMENT — never promotable by construction")
        # v66 / P9.46: limb (a) tested for JUDGMENT and let everything else through, which is
        # why `handle`'s default of STRUCTURAL for a raise that named no class was enough to
        # promote it. Only STRUCTURAL promotes; anything else, including a class nobody
        # decided, is refused here as well as at the raise site.
        for k in sorted(klasses - {"STRUCTURAL", "JUDGMENT"}):
            blocks.append(f"klass {k!r} — only STRUCTURAL is ever promoted, and "
                          f"{'no class was decided at the raise site' if k == UNCLASSIFIED else 'this one was not'}")
        if len(names) < threshold:
            blocks.append(f"only {len(names)} distinct name(s), threshold {threshold}")
        if not resolutions:
            blocks.append("no resolution recorded yet (corpus pass only)")
        elif len(resolutions) > 1:
            blocks.append(f"{len(resolutions)} DIFFERENT resolutions recorded — "
                          f"the code is too coarse or the answer is judgment")
        blocks += replay_blocks
        out.append(dict(code=code, n=len(rows), names=names, klass="/".join(sorted(klasses)),
                        eligible=not blocks, blocked_by=blocks,
                        replay_blind=(replay["blind"] if replay else None),
                        resolution=list(resolutions)[0] if len(resolutions) == 1 else None))
    return out


def _valkey(c):
    """A comparable summary of what a check RESOLVED, not merely whether it passed."""
    v = c.get("value", c.get("values"))
    if v is None:
        return None
    if isinstance(v, float):
        return round(v, 6)
    if isinstance(v, dict):
        return tuple(sorted((k, round(x, 6) if isinstance(x, float) else x)
                            for k, x in v.items()))
    if isinstance(v, (list, tuple)):
        return tuple(round(x, 6) if isinstance(x, float) else x for x in v)
    return v


def replay_is_clean(fixture_before, fixture_after, require_values=True):
    """The final gate limb. A promotion may only ADD passes; if any check that passed
    before now fails, OR ANY PREVIOUSLY-RESOLVED VALUE MOVES, the promotion is refused.

    THE VALUE LIMB EXISTS BECAUSE THE STATUS-ONLY VERSION HAD A HOLE AND THE HOLE WAS
    FOUND BY RUNNING IT. The staleness reordering swapped LMT's capex tag onto a basis
    ~30% broader in 2009-2011. The replay recorded LMT `coverage` as a GAIN, because the
    check passes either way. Only the resolver's RISK section saw it; the gate could not.
    A promotion that silently moves a number on a name it was not aimed at is precisely
    what this machinery exists to stop, and the status-only limb would have let it through.

    `require_values` reports fixtures that carry no recorded value at all, so the gap
    cannot quietly reappear as fixtures are regenerated.
    """
    regressions, gains, value_moves, unvalued = [], [], [], []
    compared = 0
    for t, before in fixture_before.items():
        after = fixture_after.get(t)
        if after is None:
            regressions.append((t, "name missing from replay"))
            continue
        b = {c["check"]: c for c in before["checks"]}
        a = {c["check"]: c for c in after["checks"]}
        for k, cb in b.items():
            compared += 1
            ca = a.get(k)
            sb, sa = cb.get("status"), (ca or {}).get("status")
            if sb == "PASS" and sa != "PASS":
                regressions.append((t, f"{k}: PASS -> {sa}"))
                continue
            if sb == "RAISE" and sa == "PASS":
                gains.append((t, k))
            vb, va = _valkey(cb), _valkey(ca or {})
            if vb is None:
                if require_values and sb == "PASS":
                    unvalued.append((t, k))
            elif va != vb:
                value_moves.append((t, f"{k}: {vb!r} -> {va!r}"))
    # v66 / P9.42: `clean` was `not regressions and not value_moves` — both true of a replay
    # that compared NOTHING, so `replay_is_clean({}, {})` returned clean=True, blind=False and
    # limb (d) reported a pass on a zero-length loop. `compared` is the denominator this limb
    # never declared, and a replay that compared nothing is not clean; it did not run.
    return dict(clean=bool(compared) and not regressions and not value_moves,
                compared=compared,
                regressions=regressions, gains=gains,
                value_moves=value_moves, unvalued=unvalued,
                blind=bool(unvalued))
