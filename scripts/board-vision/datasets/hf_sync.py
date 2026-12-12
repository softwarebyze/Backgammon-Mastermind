#!/usr/bin/env python3
"""Push/pull the synthetic board-vision dataset to a Hugging Face dataset repo.

Only synthetic renders are uploaded. Broadcast frames are copyrighted and stay
local: their reproduction unit is datasets/pristine22.jsonl plus the fetcher.

Auth: set HF_TOKEN, or run `huggingface-cli login` once.

Usage:
  python datasets/hf_sync.py push --repo zackebenfeld/backgammon-board-vision
  python datasets/hf_sync.py pull --repo zackebenfeld/backgammon-board-vision
  python datasets/hf_sync.py info --repo zackebenfeld/backgammon-board-vision

Pushes are versioned by the synthetic dataset name (datasets/synth-v1.json ->
synth/synth-v1 inside the repo).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DEFAULT_DATA = os.path.join(REPO, "data", "board-vision")
DEFAULT_REPO = "zackebenfeld/backgammon-board-vision"


def load_hf():
    try:
        from huggingface_hub import HfApi, snapshot_download
    except ImportError:
        sys.exit("huggingface_hub is not installed: pip install huggingface_hub")
    return HfApi, snapshot_download


def config_name(path):
    cfg = json.load(open(path))
    return cfg["name"]


def cmd_push(args):
    HfApi, _ = load_hf()
    name = args.name or config_name(os.path.join(HERE, "synth-v1.json"))
    folder = os.path.join(args.data_root, "synth", name)
    record = os.path.join(folder, "dataset.json")
    if not os.path.exists(record):
        sys.exit(f"missing {record}; run materialize.py synth first")
    meta = json.load(open(record))
    if args.dry_run:
        print(f"would upload {folder} -> {args.repo} synth/{name}")
        return
    api = HfApi()
    api.create_repo(args.repo, repo_type="dataset", private=args.private, exist_ok=True)
    api.upload_folder(
        folder_path=folder,
        path_in_repo=f"synth/{name}",
        repo_id=args.repo,
        repo_type="dataset",
        commit_message=f"synth {name}: {meta.get('renderer_sha256', '?')[:12]} "
                       f"{ {k: v['count'] for k, v in meta.get('splits', {}).items()} }",
    )
    print(f"pushed {folder} -> datasets/{args.repo}/synth/{name}")


def cmd_pull(args):
    _, snapshot_download = load_hf()
    name = args.name or config_name(os.path.join(HERE, "synth-v1.json"))
    if args.dry_run:
        print(f"would download {args.repo} synth/{name} -> {args.data_root}")
        return
    path = snapshot_download(
        repo_id=args.repo,
        repo_type="dataset",
        allow_patterns=[f"synth/{name}/**"],
        local_dir=args.data_root,
    )
    print(f"pulled to {path}")
    record = os.path.join(args.data_root, "synth", name, "dataset.json")
    if os.path.exists(record):
        print(json.dumps(json.load(open(record)), indent=2, sort_keys=True)[:2000])


def cmd_info(args):
    HfApi, _ = load_hf()
    info = HfApi().dataset_info(args.repo)
    print(f"{info.id}  private={info.private}  sha={info.sha}")
    for s in info.siblings or []:
        print(" ", s.rfilename)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("push", cmd_push), ("pull", cmd_pull), ("info", cmd_info)):
        p = sub.add_parser(name)
        p.add_argument("--repo", default=DEFAULT_REPO)
        p.add_argument("--name", help="synthetic dataset name (default from synth-v1.json)")
        p.add_argument("--data-root", default=DEFAULT_DATA)
        p.add_argument("--private", action="store_true", default=True)
        p.add_argument("--dry-run", action="store_true")
        p.set_defaults(func=fn)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
