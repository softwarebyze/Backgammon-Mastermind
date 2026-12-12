#!/usr/bin/env python3
"""Build metrics-base-iter13.json from per-frame port outputs. No em dashes.

Diff and overlap facts were read via ghapi on 2026-12-12 (branch heads,
commit patches, recursive git trees at 89c8567, b22a81f and loop head
1e17a40). They are recorded here as constants with their source SHAs.
Port numbers are computed from the jsonl files beside this script.
"""
import collections
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))


def agg(records):
    returned = [r for r in records if r["returned"]]
    out = dict(
        n=len(records),
        angled_gate_true=sum(r["angled_gate_init"] for r in records),
        returned=len(returned),
        rejects=dict(collections.Counter(
            r.get("reject") for r in records if not r["returned"])),
        init_err_mean_px=round(statistics.mean(
            r["init_err_px"] for r in records), 1) if records else None,
    )
    if returned:
        out.update(
            returned_init_err_mean_px=round(statistics.mean(
                r["init_err_px"] for r in returned), 1),
            returned_refined_err_mean_px=round(statistics.mean(
                r["refined_err_px"] for r in returned), 1),
            returned_refined_err_median_px=round(statistics.median(
                r["refined_err_px"] for r in returned), 1),
            improved=sum(r["refined_err_px"] < r["init_err_px"]
                         for r in returned),
            worsened=sum(r["refined_err_px"] > r["init_err_px"]
                         for r in returned),
            refined_under_25px=sum(r["refined_err_px"] < 25
                                   for r in returned),
            refined_under_50px=sum(r["refined_err_px"] < 50
                                   for r in returned),
            refined_catastrophic_gt100px=sum(
                r["refined_err_px"] > 100 for r in returned),
        )
    return out


def load(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        return []
    return [json.loads(line) for line in open(path)]


def main():
    real = load("per-frame-rimgrid-iter13.jsonl")
    sim = load("per-scene-rimgrid-sim-iter13.jsonl")
    metrics = dict(
        heads_checked_via_ghapi=dict(
            base_branch="feat/offline-board-import",
            base_head="b22a81f1841e60847ac8b89a82644cb0b43780fb",
            prior_base="89c8567c119a4e8e6ad5aea732f361943828e3b1",
            loop_branch="feat/board-vision-sim-loop",
            loop_head="1e17a4015abbe88f06c793f4d7bfba9c5387ed99",
            pr397_head="b22a81f1841e60847ac8b89a82644cb0b43780fb",
            pr408_base_ref="feat/offline-board-import",
            pr408_merge_base="89c8567c119a4e8e6ad5aea732f361943828e3b1",
            loop_ahead_of_b22=13, loop_behind_b22=3,
        ),
        base_delta_89_to_b22=dict(
            commits=[
                "7affea8e0984f859c609d1173dff5cb7d7423a3f fix: recover "
                "flat touching checkers and benchmark 18 tournament videos",
                "5a6e6298bdf978d887451c73583fc0b888c60473 fix: read "
                "checker stacks in tournament video screenshots",
                "b22a81f1841e60847ac8b89a82644cb0b43780fb fix: align "
                "angled board photos using checker rims and hinge edges",
            ],
            changed_files=21,
            b22_alone=dict(changed_files=10, additions=354, deletions=44),
        ),
        rebase_overlap=dict(
            loop_changed_files_vs_89=300,
            loop_all_added_under_scripts_board_vision=True,
            loop_modified_existing_files=0,
            base_changed_files_vs_89=21,
            overlap_files=[],
            textual_conflict_risk="low, zero file overlap by recursive "
            "tree blob comparison",
            semantic_risk="medium: base reader, calibration flags and "
            "broadcast path changed under loop docs and patch proposal",
        ),
        patch_proposal_iter12=dict(
            target_files=["src/lib/board-vision/types.ts",
                          "src/lib/board-vision/review-flags.ts (new)",
                          "src/lib/board-vision/review-flags.test.ts (new)"],
            board_observation_block_identical_89_and_b22=True,
            new_files_absent_at_b22=True,
            textual_apply="conceptually clean, context unchanged",
            semantic_breaks=[
                "types.ts BoardCalibration gained broadcast (5a6e629) "
                "and rimGrid (b22a81f); proposal does not touch it, so "
                "no hunk break, but ReaderInfo needs a rimGrid or "
                "geometric-reader story",
                "recognize.ts now has rimGrid spread 0.34, second-pass "
                "scanPoints retry and color mapping change; strip "
                "thresholds 0.47/0.79 do not describe this reader",
                "locate-board.ts completeRead gate accepts a refined "
                "crop only on a complete 15/15 conflict-free read; "
                "proposal decline and flag routing must be reconciled "
                "with that acceptance path, mandatory review retained",
            ],
        ),
        base_claims=dict(
            tilt_synthetic=dict(
                source="scripts/board-vision/tilt-results.md at b22a81f, "
                "PR #397 body",
                cases=1008, previous_exact=228, updated_exact=339,
                incorrect_draft=554, conflict=14, declined=101,
                label="synthetic stress, development-set regression "
                "set, not real accuracy; incorrect draft is the "
                "majority outcome",
            ),
            one_photo_mutations=dict(
                source="tilt-results.md and PR #397 body",
                development="7 to 56 of 60 exact",
                additional="54 of 60 exact",
                label="one private physical board photo, transformed; "
                "sensitivity only, n=1 board",
            ),
            broadcast_5a6e629=dict(
                source="broadcasts.md at 5a6e629, PR #397 body",
                label="40 labeled frames from 18 matches, 26 exact in "
                "each format, 3 of 80 reads wrong with both totals "
                "15; small labeled set, partly development",
            ),
        ),
        port_check_real=dict(
            label="standalone port of refineRimGrid plus angledPhoto "
            "only, no locateRails, no recognizeBoard completeRead "
            "gate, no downstream read; iter11 corner set n=20, dev 10 "
            "heldout 10, heldout is development-set for rim-grid "
            "after this look; manual corners approximate on some "
            "frames, corner px is not position accuracy",
            by_init={k: agg([r for r in real if r["init"] == k])
                     for k in ("manual", "shrink8", "topcut12",
                               "expand8")},
            perturbed_all=agg([r for r in real if r["init"] != "manual"]),
            perturbed_by_mode={m: agg([r for r in real
                                       if r["mode"] == m
                                       and r["init"] != "manual"])
                               for m in sorted({r["mode"] for r in real})},
            perturbed_by_split={s: agg([r for r in real
                                        if r["split"] == s
                                        and r["init"] != "manual"])
                                for s in ("dev", "heldout")},
        ),
        port_check_sim=dict(
            label="synthetic case-board renderer, fresh seeds 1300000+, "
            "n=12 per variant; flat rendered ellipses are not "
            "metallic rims; synthetic is not real accuracy",
            by_variant_init={
                v: {k: agg([r for r in sim if r["variant"] == v
                            and r["init"] == k])
                    for k in ("manual", "shrink8", "topcut12")}
                for v in sorted({r["variant"] for r in sim})},
        ),
    )
    out = os.path.join(HERE, "metrics-base-iter13.json")
    with open(out, "w") as f:
        json.dump(metrics, f, indent=1)
        f.write("\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
