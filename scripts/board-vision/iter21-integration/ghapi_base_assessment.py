#!/usr/bin/env python3
"""Read-only GitHub assessment for iter21 part B. GET requests only.

Uses the same dynamic_credentials pattern as ~/workspace/push-via-api.py,
with credential slot custom.github2 (per LOOP.md and iter15 results).
No writes, no merge, no push.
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
LOOP_BASE = "66dff2f8c8c035234d704252d919cbfc4b130d0e"
EXPECTED_PR408_HEAD = "3abf3ceabe0b208d61fcb6d43bc1d7ba14d2da59"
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


def main() -> int:
    base = f"/repos/{OWNER}/{REPO}"
    summary = {}

    pr397 = api(f"{base}/pulls/397")
    pr408 = api(f"{base}/pulls/408")
    save("pr397.json", {k: pr397.get(k) for k in
         ("number", "state", "draft", "title", "head", "base", "mergeable",
          "mergeable_state", "changed_files", "additions", "deletions", "updated_at")})
    save("pr408.json", {k: pr408.get(k) for k in
         ("number", "state", "draft", "title", "head", "base", "mergeable",
          "mergeable_state", "changed_files", "additions", "deletions", "updated_at")})
    pr397_head = pr397["head"]["sha"]
    pr408_head = pr408["head"]["sha"]
    summary["pr397"] = {"state": pr397["state"], "draft": pr397["draft"],
                        "head_ref": pr397["head"]["ref"], "head_sha": pr397_head,
                        "base_ref": pr397["base"]["ref"], "base_sha": pr397["base"]["sha"]}
    summary["pr408"] = {"state": pr408["state"], "draft": pr408["draft"],
                        "head_ref": pr408["head"]["ref"], "head_sha": pr408_head,
                        "base_ref": pr408["base"]["ref"], "base_sha": pr408["base"]["sha"],
                        "mergeable": pr408.get("mergeable"),
                        "mergeable_state": pr408.get("mergeable_state"),
                        "head_matches_expected": pr408_head == EXPECTED_PR408_HEAD}

    # Branch tips directly.
    for branch in ("feat/offline-board-import", "feat/board-vision-sim-loop"):
        ref = api(f"{base}/git/refs/heads/{branch}")
        summary.setdefault("branch_tips", {})[branch] = ref["object"]["sha"]

    # Ancestry: compare loop base against current PR397 head.
    cmp_base_to_397 = api(f"{base}/compare/{LOOP_BASE}...{pr397_head}")
    save("compare-loopbase-to-pr397head.json", {
        "status": cmp_base_to_397["status"],
        "ahead_by": cmp_base_to_397["ahead_by"],
        "behind_by": cmp_base_to_397["behind_by"],
        "merge_base_commit": cmp_base_to_397["merge_base_commit"]["sha"],
        "total_commits": cmp_base_to_397["total_commits"],
        "commits": [{"sha": c["sha"], "message_first_line": c["commit"]["message"].splitlines()[0],
                     "parents": [p["sha"] for p in c["parents"]]}
                    for c in cmp_base_to_397["commits"]],
        "files": [{"filename": f["filename"], "status": f["status"],
                   "additions": f["additions"], "deletions": f["deletions"]}
                  for f in cmp_base_to_397.get("files", [])],
    })
    summary["loop_base_to_pr397_head"] = {
        "loop_base": LOOP_BASE, "status": cmp_base_to_397["status"],
        "ahead_by": cmp_base_to_397["ahead_by"], "behind_by": cmp_base_to_397["behind_by"],
        "merge_base": cmp_base_to_397["merge_base_commit"]["sha"],
        "pr397_head_is_descendant_of_loop_base":
            cmp_base_to_397["merge_base_commit"]["sha"] == LOOP_BASE
            and cmp_base_to_397["behind_by"] == 0,
        "commits": [{"sha": c["sha"], "message": c["commit"]["message"].splitlines()[0]}
                    for c in cmp_base_to_397["commits"]],
        "files": [{"filename": f["filename"], "status": f["status"],
                   "additions": f["additions"], "deletions": f["deletions"]}
                  for f in cmp_base_to_397.get("files", [])],
    }

    # Loop branch divergence from loop base and from PR397 head (merge preview).
    cmp_base_to_loop = api(f"{base}/compare/{LOOP_BASE}...{pr408_head}")
    summary["loop_base_to_loop_head"] = {
        "status": cmp_base_to_loop["status"], "ahead_by": cmp_base_to_loop["ahead_by"],
        "behind_by": cmp_base_to_loop["behind_by"],
        "merge_base": cmp_base_to_loop["merge_base_commit"]["sha"],
        "files_count": len(cmp_base_to_loop.get("files", [])),
        "files_outside_scripts_board_vision": [
            f["filename"] for f in cmp_base_to_loop.get("files", [])
            if not f["filename"].startswith("scripts/board-vision/")],
    }
    cmp_397_to_loop = api(f"{base}/compare/{pr397_head}...{pr408_head}")
    save("compare-pr397head-to-loophead.json", {
        "status": cmp_397_to_loop["status"], "ahead_by": cmp_397_to_loop["ahead_by"],
        "behind_by": cmp_397_to_loop["behind_by"],
        "merge_base_commit": cmp_397_to_loop["merge_base_commit"]["sha"],
        "files_count": len(cmp_397_to_loop.get("files", [])),
    })
    summary["pr397_head_to_loop_head"] = {
        "status": cmp_397_to_loop["status"], "ahead_by": cmp_397_to_loop["ahead_by"],
        "behind_by": cmp_397_to_loop["behind_by"],
        "merge_base": cmp_397_to_loop["merge_base_commit"]["sha"],
    }

    # Overlap: files changed on base side since loop base vs files on loop side.
    base_files = {f["filename"] for f in cmp_base_to_397.get("files", [])}
    loop_files = {f["filename"] for f in cmp_base_to_loop.get("files", [])}
    summary["file_overlap_base_delta_vs_loop_delta"] = sorted(base_files & loop_files)
    summary["base_delta_under_scripts_board_vision"] = sorted(
        f for f in base_files if f.startswith("scripts/board-vision/"))

    # Tree identity check (iter15 method): recursive trees, truncation flags.
    trees = {}
    for label, sha in (("pr397_head", pr397_head), ("loop_head", pr408_head),
                       ("loop_base", LOOP_BASE)):
        commit = api(f"{base}/git/commits/{sha}")
        tree = api(f"{base}/git/trees/{commit['tree']['sha']}?recursive=1")
        blobs = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}
        trees[label] = blobs
        summary.setdefault("trees", {})[label] = {
            "commit": sha, "tree_sha": commit["tree"]["sha"],
            "blob_count": len(blobs), "truncated": tree.get("truncated", False)}
    base_tree, head397_tree, loop_tree = trees["loop_base"], trees["pr397_head"], trees["loop_head"]
    summary["tree_analysis"] = {
        "pr397_changed_vs_loop_base": sorted(
            p for p in set(base_tree) | set(head397_tree)
            if base_tree.get(p) != head397_tree.get(p)),
        "loop_added_vs_loop_base_count": len(set(loop_tree) - set(base_tree)),
        "loop_modified_vs_loop_base": sorted(
            p for p in set(loop_tree) & set(base_tree) if loop_tree[p] != base_tree[p]),
        "loop_deleted_vs_loop_base": sorted(set(base_tree) - set(loop_tree)),
        "overlap_pr397_changed_and_loop_added_or_modified": sorted(
            {p for p in set(base_tree) | set(head397_tree)
             if base_tree.get(p) != head397_tree.get(p)}
            & ({p for p in set(loop_tree) - set(base_tree)}
               | {p for p in set(loop_tree) & set(base_tree)
                  if loop_tree[p] != base_tree[p]})),
    }

    save("base-assessment.json", summary)
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
