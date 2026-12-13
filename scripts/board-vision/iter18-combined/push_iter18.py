#!/usr/bin/env python3
"""Push text files to feat/board-vision-sim-loop via GitHub git-database API.
Usage: push_iter18.py <manifest.json> <commit message>
Manifest: list of {"local": path, "repo": path}. Parent is current remote head;
verifies remote head tree, builds new tree on it, commits, PATCHes ref (plural refs).
"""
import base64, json, sys, urllib.request
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

REPO = "softwarebyze/Backgammon-Mastermind"
BRANCH = "feat/board-vision-sim-loop"

def api(method, path, body=None):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "muse-github-skill",
                 "Content-Type": "application/json"},
        method=method)
    add_surrogate_to_request(req, "custom.github2", allowed_hosts=["api.github.com"])
    with urllib.request.urlopen(req, timeout=60) as r:
        return read_json_response(r)

def main():
    manifest = json.load(open(sys.argv[1]))
    message = sys.argv[2]
    ref = api("GET", f"/repos/{REPO}/git/ref/heads/{BRANCH}")
    head = ref["object"]["sha"]
    commit = api("GET", f"/repos/{REPO}/git/commits/{head}")
    base_tree = commit["tree"]["sha"]
    print("remote head", head, "tree", base_tree)
    entries = []
    for item in manifest:
        data = open(item["local"], "rb").read()
        assert b"\xe2\x80\x94" not in data, f"em dash in {item['local']}"
        blob = api("POST", f"/repos/{REPO}/git/blobs",
                   {"content": base64.b64encode(data).decode(), "encoding": "base64"})
        entries.append({"path": item["repo"], "mode": "100644",
                        "type": "blob", "sha": blob["sha"]})
        print("blob", item["repo"], len(data))
    tree = api("POST", f"/repos/{REPO}/git/trees",
               {"base_tree": base_tree, "tree": entries})
    new_commit = api("POST", f"/repos/{REPO}/git/commits",
                     {"message": message, "tree": tree["sha"], "parents": [head]})
    api("PATCH", f"/repos/{REPO}/git/refs/heads/{BRANCH}",
        {"sha": new_commit["sha"]})
    print("pushed", new_commit["sha"])

if __name__ == "__main__":
    main()
