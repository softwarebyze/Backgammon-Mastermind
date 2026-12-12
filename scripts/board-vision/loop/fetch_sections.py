#!/usr/bin/env python3
"""Fetch exact video frames for board-vision labels.

Input is JSON Lines, one row per frame:

    {"source_id": "PPu38oxZNaE", "timestamp_in_video_s": 3600, "out": "/abs/frame.jpg"}

A row may carry `url` instead of a YouTube `source_id`. Each row downloads a
short section with yt-dlp and extracts one JPEG with ffmpeg. Existing outputs
are skipped, so the job is resumable. Downloaded media stays local: never
commit `out` files, clips or video.

Example:

    python3 scripts/board-vision/loop/fetch_sections.py \
        data/board-vision/manifests/pristine22.jsonl --jobs 2

    python3 scripts/board-vision/loop/fetch_sections.py manifest.jsonl \
        --only PPu38oxZNaE --dry-run
"""
import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time


def youtube_url(source_id):
    return "https://www.youtube.com/watch?v=" + source_id


def extract(row):
    if row.get("url"):
        return row["url"]
    return youtube_url(row["source_id"])


def run(cmd, timeout):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def fetch_one(row, args, yt_dlp, ffmpeg):
    out = os.path.abspath(os.path.expanduser(row["out"]))
    label = "%s@%ss" % (row.get("source_id", row.get("url", "?")),
                        row.get("timestamp_in_video_s", "?"))
    if os.path.exists(out) and os.path.getsize(out) > 0 and not args.force:
        return label, True, "exists", None

    os.makedirs(os.path.dirname(out), exist_ok=True)
    t = float(row["timestamp_in_video_s"])
    start, end = t - args.lead, t + args.tail
    section = "*%g-%g" % (start, end)
    timeout = max(60, int(args.timeout))

    tmpdir = tempfile.mkdtemp(prefix="bvf_")
    clip = os.path.join(tmpdir, "clip.%(ext)s")
    try:
        cmd = [
            yt_dlp, "--no-playlist", "--no-warnings", "--force-ipv4",
            "-f", "bv*[height=%d][vcodec^=avc1]/bv*[height=%d]/bv*[height<=%d]"
            % (args.height, args.height, args.height),
            "--download-sections", section,
        ]
        if args.force_keyframes:
            cmd.append("--force-keyframes-at-cuts")
        cmd += ["-o", clip, extract(row)]
        last = ""
        for attempt in range(args.retries + 1):
            try:
                r = run(cmd, timeout)
                last = (r.stderr or "").strip().splitlines()[-1:] or [""]
                last = last[0]
                if r.returncode == 0:
                    break
            except subprocess.TimeoutExpired:
                last = "yt-dlp timeout"
            if attempt < args.retries:
                time.sleep(args.retry_sleep * (attempt + 1))
        else:
            return label, False, "yt-dlp: " + last[:240], None

        matches = [f for f in os.listdir(tmpdir) if f.startswith("clip.")]
        if not matches:
            return label, False, "yt-dlp produced no clip: " + last[:240], None
        clip_path = os.path.join(tmpdir, matches[0])
        r = run([ffmpeg, "-y", "-loglevel", "error", "-ss", str(args.offset),
                 "-i", clip_path, "-frames:v", "1", "-q:v", "2", out], timeout)
        if r.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) == 0:
            return label, False, "ffmpeg: " + (r.stderr or "").strip()[-240:], None
        size = os.path.getsize(out)
        return label, True, "ok", size
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", help="JSONL rows with source_id/url, timestamp_in_video_s, out")
    ap.add_argument("--jobs", type=int, default=2, help="parallel downloads (default 2)")
    ap.add_argument("--height", type=int, default=1080, help="max video height (default 1080)")
    ap.add_argument("--lead", type=float, default=0.0, help="seconds before t to start (default 0)")
    ap.add_argument("--tail", type=float, default=2.0, help="seconds after t to end (default 2)")
    ap.add_argument("--offset", type=float, default=1.0, help="seconds into the clip to extract")
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--retry-sleep", type=float, default=3.0)
    ap.add_argument("--timeout", type=float, default=180.0, help="seconds per yt-dlp/ffmpeg call")
    ap.add_argument("--only", action="append", default=[], help="only these source_ids")
    ap.add_argument("--limit", type=int, default=0, help="stop after N rows (0 = all)")
    ap.add_argument("--force", action="store_true", help="re-fetch existing outputs")
    ap.add_argument("--force-keyframes", action="store_true", default=True,
                    help="force keyframes at cuts (default on)")
    ap.add_argument("--no-force-keyframes", dest="force_keyframes", action="store_false")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    yt_dlp = os.environ.get("YT_DLP") or shutil.which("yt-dlp")
    ffmpeg = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not yt_dlp or not ffmpeg:
        sys.exit("need yt-dlp and ffmpeg on PATH (or YT_DLP/FFMPEG)")

    rows = []
    with open(args.manifest) as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            if args.only and row.get("source_id") not in args.only:
                continue
            if not row.get("out") or "timestamp_in_video_s" not in row:
                sys.exit("row needs out and timestamp_in_video_s: %r" % (row,))
            rows.append(row)
    if args.limit:
        rows = rows[:args.limit]
    if args.dry_run:
        for row in rows:
            print("%s -> %s" % (extract(row), row["out"]))
        print("would fetch %d frames" % len(rows))
        return

    ok = failed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = [pool.submit(fetch_one, row, args, yt_dlp, ffmpeg) for row in rows]
        for fut in concurrent.futures.as_completed(futures):
            label, good, detail, size = fut.result()
            if good:
                ok += 1
                print("OK   %s %s%s" % (label, detail, "" if size is None else " %dB" % size),
                      flush=True)
            else:
                failed += 1
                print("FAIL %s %s" % (label, detail), flush=True)
    print("fetched %d, failed %d, total %d" % (ok, failed, len(rows)))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
