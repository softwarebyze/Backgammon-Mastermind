"""Synthetic checks for corrections_logic.py. Prototype only."""
import copy
import random

from corrections_logic import (build_record, diff_counts, export_payload,
                               set_consent, validate_record)

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL", name)


def counts(points=None, bar=None):
    return {"points": points or [0] * 24, "bar": bar or {"white": 0, "black": 0}}


def make(before=None, after=None, **kw):
    args = dict(
        record_id="rec-1", created_at="2026-12-13T06:00:00Z",
        confirmed_at="2026-12-13T06:01:00Z", candidate_id="v14",
        weights_format="float16", route="warn_prefill",
        provenance="manual", declined=True, sign_ambiguous=False,
        sign_swapped=False,
        corners_normalized=[[0.1, 0.1], [0.9, 0.1], [0.9, 0.9], [0.1, 0.9]],
        before=before or counts(), after=after or counts(),
        flags_shown=[{"place": "point_1", "tier": "priority-check"},
                     {"place": "bar_white", "tier": "bar-always-confirm"}],
        on_roll="white")
    args.update(kw)
    return build_record(**args)


# Basic build, diff, default consent, no export by default.
b = counts([2] + [0] * 23, {"white": 1, "black": 0})
a = counts([3] + [0] * 23, {"white": 0, "black": 0})
r = make(b, a)
check("diff two locations", r["corrections"] == [
    {"place": "point_1", "before": 2, "after": 3},
    {"place": "bar_white", "before": 1, "after": 0}])
check("default consent not_asked", r["consent"]["state"] == "not_asked")
check("no export by default", export_payload(r) is None)
check("device only", r["storage"] == "device_only" and
      r["upload"] == "never_by_default")
check("zero corrections allowed", make()["corrections"] == [])
check("diff empty", diff_counts(b, b) == [])

# Opt-in export strips identity; opt-out and revoke block export.
r_in = set_consent(r, True, "2026-12-13T06:02:00Z")
p = export_payload(r_in)
check("opt-in export exists", p is not None)
check("export strips id and times", "record_id" not in p and
      "created_at" not in p and p["confirmed_day"] == "2026-12-13")
check("export keeps before after flags", p["before"] == b and
      p["after"] == a and len(p["flags_shown"]) == 2)
check("opt-out blocks", export_payload(
    set_consent(r, False, "2026-12-13T06:02:00Z")) is None)
check("revoke blocks", export_payload(
    set_consent(r_in, False, "2026-12-13T06:03:00Z")) is None)
check("original untouched by consent copy",
      r["consent"]["state"] == "not_asked")

# Invalid records rejected.
for name, kw in [
        ("bad route", dict(route="auto_accept")),
        ("bad provenance", dict(provenance="cloud")),
        ("swap without ambiguity", dict(sign_swapped=True)),
        ("corner outside", dict(corners_normalized=[[0, 0], [1.1, 0],
                                                    [1, 1], [0, 1]])),
        ("bad timestamp", dict(confirmed_at="yesterday")),
        ("bad on_roll", dict(on_roll="red")),
        ("flag score tier", dict(flags_shown=[{"place": "point_1",
                                               "tier": "0.42"}])),
        ]:
    try:
        make(**kw)
        check(name, False)
    except ValueError:
        check(name, True)
for name, before, after in [
        ("over 15 after", counts(), counts([15, 1] + [0] * 22)),
        ("point over 15", counts([16] + [0] * 23), counts()),
        ("negative bar", counts(bar={"white": -1, "black": 0}), counts()),
        ("23 points", {"points": [0] * 23, "bar": {"white": 0, "black": 0}},
         counts()),
        ]:
    try:
        make(before, after)
        check(name, False)
    except ValueError:
        check(name, True)

# Tampered records fail validation and export.
for name, mutate in [
        ("photo key", lambda x: x.update(photo_uri="file:///x.jpg")),
        ("confidence key", lambda x: x["flags_shown"][0].update(confidence=0.9)),
        ("upload flipped", lambda x: x.update(upload="auto")),
        ("storage flipped", lambda x: x.update(storage="cloud")),
        ("corrections forged", lambda x: x.update(corrections=[])),
        ("consent forged", lambda x: x.update(consent={
            "state": "opted_in", "consent_version": None, "decided_at": None})),
        ]:
    t = copy.deepcopy(r_in)
    mutate(t)
    check(name + " invalid", bool(validate_record(t)))
    check(name + " no export", export_payload(t) is None)

# Random sweep: export only ever after complete opt-in.
rng = random.Random(23)
violations = 0
for _ in range(2000):
    pts_b = [rng.randint(-3, 3) for _ in range(24)]
    pts_a = [rng.randint(-3, 3) for _ in range(24)]
    # Scale down to keep totals valid.
    for pts in (pts_b, pts_a):
        while sum(c for c in pts if c > 0) > 15:
            i = rng.randrange(24)
            if pts[i] > 0:
                pts[i] -= 1
        while sum(-c for c in pts if c < 0) > 15:
            i = rng.randrange(24)
            if pts[i] < 0:
                pts[i] += 1
    rec = make(counts(pts_b), counts(pts_a),
               route=rng.choice(["accept_prefill", "warn_prefill",
                                 "manual_default"]))
    if export_payload(rec) is not None:
        violations += 1
    if rng.random() < 0.5:
        rec = set_consent(rec, rng.random() < 0.5, "2026-12-13T06:02:00Z")
        if (export_payload(rec) is not None) != (
                rec["consent"]["state"] == "opted_in"):
            violations += 1
check("2000-trial sweep zero export violations", violations == 0)

print(f"PASS {PASS} FAIL {FAIL}")
raise SystemExit(1 if FAIL else 0)
