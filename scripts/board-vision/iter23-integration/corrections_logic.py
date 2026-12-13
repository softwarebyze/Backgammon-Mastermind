"""Corrections-saved record prototype, iteration 23 integration.

Standalone pure logic, no repo imports, no network, no file IO.
Contract: a correction record is built locally only after mandatory
review completes, is stored on device only by default, and becomes
training data only through a separate explicit opt-in export. The
record never carries the photo, a photo URI, EXIF, location, or any
numeric confidence. Flags are stored as tiers shown to the user,
never as scores. Export is impossible without consent state
"opted_in" recorded with a timestamp and consent version; the
default consent state is "not_asked" and there is no code path from
record creation to upload.
"""
from __future__ import annotations

import copy
import math
import re

SCHEMA_VERSION = 1
CONSENT_VERSION = 1
ROUTES = ("accept_prefill", "warn_prefill", "manual_default")
PROVENANCE = ("auto", "manual")
FLAG_TIERS = ("priority-check", "needs-check", "unflagged", "bar-always-confirm")
SIDES = ("white", "black")
FORBIDDEN_KEYS = ("photo", "photo_uri", "uri", "exif", "location",
                  "latitude", "longitude", "confidence", "chosen_prob",
                  "margin", "score", "email", "name", "device_id")
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _counts_problems(counts, label):
    problems = []
    if not isinstance(counts, dict):
        return [f"{label}_not_object"]
    points = counts.get("points")
    if not isinstance(points, list) or len(points) != 24:
        problems.append(f"{label}_points_not_24")
        points = points if isinstance(points, list) else []
    if any(not _is_int(c) or abs(c) > 15 for c in points):
        problems.append(f"{label}_point_count_invalid")
    bar = counts.get("bar")
    if not isinstance(bar, dict) or any(
            not _is_int(bar.get(s)) or not 0 <= bar.get(s, -1) <= 15
            for s in SIDES):
        problems.append(f"{label}_bar_invalid")
        bar = bar if isinstance(bar, dict) else {}
    if not problems:
        for side in SIDES:
            on = sum(c for c in points if c > 0) if side == "white" \
                else sum(-c for c in points if c < 0)
            if on + bar[side] > 15:
                problems.append(f"{label}_{side}_over_15")
    return problems


def diff_counts(before, after):
    """Per-location before/after for locations the user changed."""
    diff = []
    for i in range(24):
        if before["points"][i] != after["points"][i]:
            diff.append({"place": f"point_{i + 1}",
                         "before": before["points"][i],
                         "after": after["points"][i]})
    for side in SIDES:
        if before["bar"][side] != after["bar"][side]:
            diff.append({"place": f"bar_{side}",
                         "before": before["bar"][side],
                         "after": after["bar"][side]})
    return diff


def build_record(*, record_id, created_at, confirmed_at, candidate_id,
                 weights_format, route, provenance, declined,
                 sign_ambiguous, sign_swapped, corners_normalized,
                 before, after, flags_shown, on_roll):
    """Build a local-only record. Raises ValueError on any problem;
    a record is never built from an incomplete review (caller passes
    confirmed_at only after mandatory review completion)."""
    record = {
        "schema_version": SCHEMA_VERSION,
        "record_id": record_id,
        "created_at": created_at,
        "confirmed_at": confirmed_at,
        "candidate_id": candidate_id,
        "weights_format": weights_format,
        "route": route,
        "provenance": provenance,
        "declined": declined,
        "sign_ambiguous": sign_ambiguous,
        "sign_swapped": sign_swapped,
        "corners_normalized": corners_normalized,
        "before": copy.deepcopy(before),
        "after": copy.deepcopy(after),
        "corrections": diff_counts(before, after) if
            not _counts_problems(before, "before") and
            not _counts_problems(after, "after") else [],
        "flags_shown": copy.deepcopy(flags_shown),
        "on_roll": on_roll,
        "consent": {"state": "not_asked", "consent_version": None,
                    "decided_at": None},
        "storage": "device_only",
        "upload": "never_by_default",
    }
    problems = validate_record(record)
    if problems:
        raise ValueError(",".join(problems))
    return record


def validate_record(record):
    problems = []
    if not isinstance(record, dict):
        return ["record_not_object"]
    if record.get("schema_version") != SCHEMA_VERSION:
        problems.append("schema_version")
    if not isinstance(record.get("record_id"), str) or not record["record_id"]:
        problems.append("record_id")
    for key in ("created_at", "confirmed_at"):
        if not isinstance(record.get(key), str) or not _ISO.match(record[key]):
            problems.append(key)
    if record.get("route") not in ROUTES:
        problems.append("route")
    if record.get("provenance") not in PROVENANCE:
        problems.append("provenance")
    for key in ("declined", "sign_ambiguous", "sign_swapped"):
        if not isinstance(record.get(key), bool):
            problems.append(key)
    if record.get("sign_swapped") and not record.get("sign_ambiguous"):
        problems.append("swap_without_ambiguity")
    corners = record.get("corners_normalized")
    if (not isinstance(corners, list) or len(corners) != 4 or any(
            not isinstance(c, list) or len(c) != 2 or
            any(not isinstance(v, (int, float)) or isinstance(v, bool) or
                not math.isfinite(v) or not 0.0 <= v <= 1.0 for v in c)
            for c in corners)):
        problems.append("corners_normalized")
    problems += _counts_problems(record.get("before"), "before")
    problems += _counts_problems(record.get("after"), "after")
    if not problems and record.get("corrections") != diff_counts(
            record["before"], record["after"]):
        problems.append("corrections_mismatch")
    flags = record.get("flags_shown")
    if not isinstance(flags, list) or any(
            not isinstance(f, dict) or f.get("tier") not in FLAG_TIERS or
            not isinstance(f.get("place"), str) for f in flags):
        problems.append("flags_shown")
    if record.get("on_roll") not in SIDES:
        problems.append("on_roll")
    consent = record.get("consent")
    if not isinstance(consent, dict) or consent.get("state") not in (
            "not_asked", "opted_in", "opted_out"):
        problems.append("consent_state")
    elif consent["state"] == "opted_in" and (
            consent.get("consent_version") != CONSENT_VERSION or
            not isinstance(consent.get("decided_at"), str) or
            not _ISO.match(consent["decided_at"])):
        problems.append("consent_opt_in_incomplete")
    if record.get("storage") != "device_only":
        problems.append("storage")
    if record.get("upload") != "never_by_default":
        problems.append("upload")

    def scan(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in FORBIDDEN_KEYS:
                    problems.append(f"forbidden_key_{k}")
                scan(v)
        elif isinstance(obj, list):
            for v in obj:
                scan(v)
    scan(record)
    return problems


def set_consent(record, opted_in, decided_at):
    """Return a copy with an explicit consent decision. Revoking
    (opted_out) is always allowed and blocks future export."""
    if not isinstance(decided_at, str) or not _ISO.match(decided_at):
        raise ValueError("decided_at")
    out = copy.deepcopy(record)
    out["consent"] = {
        "state": "opted_in" if opted_in else "opted_out",
        "consent_version": CONSENT_VERSION if opted_in else None,
        "decided_at": decided_at,
    }
    problems = validate_record(out)
    if problems:
        raise ValueError(",".join(problems))
    return out


def export_payload(record):
    """The only export path. Returns None unless consent is a
    complete opt-in; payload excludes record_id and timestamps
    beyond the day, so training data carries no device identity."""
    if validate_record(record):
        return None
    if record["consent"]["state"] != "opted_in":
        return None
    payload = copy.deepcopy(record)
    payload.pop("record_id")
    payload["confirmed_day"] = payload.pop("confirmed_at")[:10]
    payload.pop("created_at")
    payload["storage"] = "device_only"
    return payload
