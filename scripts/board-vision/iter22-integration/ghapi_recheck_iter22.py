#!/usr/bin/env python3
"""Read-only GitHub recheck for iter22. GET requests only.

Uses the dynamic_credentials pattern from the iter21 script, credential
slot custom.github2 (per LOOP.md). No writes, no merge, no push.
Expected state from the iter21 checkpoint: PR #408 draft head
1807792bc18c220b8f46a4c341ad1c7f11e894e3, PR #397 head
62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f merged into the loop branch
in iter21 (merge 5bfbaef, full SHA resolved here from ancestry).
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, "/opt/hatch/skills/skill-creator/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response  # noqa: E402

OWNER = "softwarebyze"
REPO = "Backgammon-Mastermind"
CREDENTIAL = "custom.github2"
ALLOWED_HOSTS = ("api.github.com",)
EXPECTED_PR397_HEAD = "62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f"
EXPECTED_PR408_HEAD = "1807792bc18c220b8f46a4c341ad1c7f11e894e3"
OUT = Path(__file__).parent


def api(path: str):
    url = "https://api.github.com" + path
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "muse-github-skill"}
    req = urllib.request.Request(url, headers=headers, method="GET")
    add_surrogate_to_request(req, CREDENTIAL, allowed_hosts=ALLOWED_HOSTS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return read_json_response(resp)


def save(name: str, obj) -> None:
    (OUT / name).write_text(json.dumps(obj, indent=1) + "\n")


def pr_summary(pr, expected_head):
    return {
        "state": pr["state"], "draft": pr["draft"],
        "head_ref": pr["head"]["ref"], "head_sha": pr["head"]["sha"],
        "base_ref": pr["base"]["ref"], "base_sha": pr["base"]["sha"],
        "mergeable": pr.get("mergeable"),
        "mergeable_state": pr.get("mergeable_state"),
        "updated_at": pr.get("updated_at"),
        "head_matches_expected": pr["head"]["sha"] == expected_head,
    }


def main() -> int:
    base = f"/repos/{OWNER}/{REPO}"
    summary = {"expected": {"pr397_head": EXPECTED_PR397_HEAD,
                            "pr408_head": EXPECTED_PR408_HEAD}}

    pr397 = api(f"{base}/pulls/397")
    pr408 = api(f"{base}/pulls/408")
    for name, pr in (("pr397.json", pr397), ("pr408.json", pr408)):
        save(name, {k: pr.get(k) for k in
             ("number", "state", "draft", "title", "head", "base", "mergeable",
              "mergeable_state", "changed_files", "additions", "deletions",
              "updated_at")})
    summary["pr397"] = pr_summary(pr397, EXPECTED_PR397_HEAD)
    summary["pr408"] = pr_summary(pr408, EXPECTED_PR408_HEAD)
    pr397_head, pr408_head = pr397["head"]["sha"], pr408["head"]["sha"]

    for branch in ("feat/offline-board-import", "feat/board-vision-sim-loop", "main"):
        ref = api(f"{base}/git/refs/heads/{branch}")
        summary.setdefault("branch_tips", {})[branch] = ref["object"]["sha"]

    # Ancestry of current heads: is the PR397 head contained in the
    # loop head (iter21 merge), and has either side moved since?
    cmp_397_to_408 = api(f"{base}/compare/{pr397_head}...{pr408_head}")
    save("compare-pr397head-to-pr408head.json", {
        "status": cmp_397_to_408["status"],
        "ahead_by": cmp_397_to_408["ahead_by"],
        "behind_by": cmp_397_to_408["behind_by"],
        "merge_base_commit": cmp_397_to_408["merge_base_commit"]["sha"],
        "total_commits": cmp_397_to_408["total_commits"],
        "files_count": len(cmp_397_to_408.get("files", [])),
    })
    summary["pr397_head_to_pr408_head"] = {
        "status": cmp_397_to_408["status"],
        "ahead_by": cmp_397_to_408["ahead_by"],
        "behind_by": cmp_397_to_408["behind_by"],
        "merge_base": cmp_397_to_408["merge_base_commit"]["sha"],
        "pr397_head_contained_in_pr408_head":
            cmp_397_to_408["merge_base_commit"]["sha"] == pr397_head
            and cmp_397_to_408["behind_by"] == 0,
    }

    # Reverse compare: any commits on the base side not in the loop
    # head would mean the parallel reader track moved again.
    cmp_408_to_397 = api(f"{base}/compare/{pr408_head}...{pr397_head}")
    summary["pr408_head_to_pr397_head"] = {
        "status": cmp_408_to_397["status"],
        "ahead_by": cmp_408_to_397["ahead_by"],
        "behind_by": cmp_408_to_397["behind_by"],
        "merge_base": cmp_408_to_397["merge_base_commit"]["sha"],
        "base_side_commits_not_in_loop": [
            {"sha": c["sha"], "message": c["commit"]["message"].splitlines()[0]}
            for c in cmp_408_to_397["commits"]],
    }

    # Parents of the loop head and of the iter21 merge commit, to
    # confirm the merge shape the checkpoint records (5bfbaef).
    head_commit = api(f"{base}/git/commits/{pr408_head}")
    summary["pr408_head_commit"] = {
        "sha": pr408_head,
        "message_first_line": head_commit["message"].splitlines()[0],
        "parents": [p["sha"] for p in head_commit["parents"]],
    }
    # Walk first-parent ancestry a few steps to locate merge 5bfbaef.
    merges = []
    sha = pr408_head
    for _ in range(12):
        commit = api(f"{base}/git/commits/{sha}")
        parents = [p["sha"] for p in commit["parents"]]
        if len(parents) > 1:
            merges.append({"sha": sha, "parents": parents,
                           "message_first_line":
                               commit["message"].splitlines()[0]})
        if not parents:
            break
        sha = parents[0]
    summary["first_parent_merges_near_head"] = merges


    # PR397 reported base SHA vs current main tip.
    main_tip = summary["branch_tips"]["main"]
    if main_tip != pr397["base"]["sha"]:
        cmp_base_main = api(f"{base}/compare/{pr397['base']['sha']}...{main_tip}")
        summary["pr397_base_sha_to_main_tip"] = {
            "pr397_base_sha": pr397["base"]["sha"], "main_tip": main_tip,
            "status": cmp_base_main["status"],
            "ahead_by": cmp_base_main["ahead_by"],
            "behind_by": cmp_base_main["behind_by"],
            "merge_base": cmp_base_main["merge_base_commit"]["sha"],
            "commits": [{"sha": c["sha"],
                         "message": c["commit"]["message"].splitlines()[0]}
                        for c in cmp_base_main["commits"]],
        }

    save("ghapi-recheck-iter22.json", summary)
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
