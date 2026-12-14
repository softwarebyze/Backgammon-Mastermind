#!/usr/bin/env python3
"""Fetch single frames from public YouTube videos for local
evaluation only. Frames land in iter11-corners/frames-local and
are never committed. Usage: fetch_iter11.py ID t1 t2 ...
No em dashes.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def fetch(vid, times):
    outdir = os.path.join(HERE, "frames-local", vid)
    os.makedirs(outdir, exist_ok=True)
    env = dict(os.environ,
               PATH=os.path.expanduser("~/.local/bin") + ":"
               + os.environ["PATH"])
    for t in times:
        dest = os.path.join(outdir, f"frame_{t:05d}s.jpg")
        if os.path.exists(dest):
            print(vid, t, "exists")
            continue
        sec = f"/tmp/iter11_{vid}_{t}.mp4"
        r = subprocess.run(
            ["uvx", "yt-dlp", "-f",
             "bv[height<=1080][ext=mp4]/bv[height<=1080]/b",
             "--download-sections", f"*{t}-{t + 2}",
             "--force-keyframes-at-cuts", "-o", sec,
             f"https://www.youtube.com/watch?v={vid}"],
            capture_output=True, text=True, env=env)
        if r.returncode != 0 or not os.path.exists(sec):
            print(vid, t, "FAIL",
                  r.stderr.strip().splitlines()[-1:])
            continue
        r2 = subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-ss", "1",
             "-i", sec, "-frames:v", "1", "-q:v", "2", dest],
            capture_output=True, text=True)
        os.remove(sec)
        print(vid, t, "ok" if os.path.exists(dest)
              else "ffmpeg fail " + r2.stderr[:200])


if __name__ == "__main__":
    fetch(sys.argv[1], [int(x) for x in sys.argv[2:]])
