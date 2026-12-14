import subprocess, os, sys
# usage: fetch.py ID t1 t2 ...
vid=sys.argv[1]; times=[int(x) for x in sys.argv[2:]]
outdir=f"/home/hatch/workspace/board-vision-sim-loop/data/{vid}"
os.makedirs(outdir, exist_ok=True)
env=dict(os.environ, PATH=os.path.expanduser("~/.local/bin")+":"+os.environ["PATH"])
for t in times:
    dest=f"{outdir}/frame_{t:05d}s.jpg"
    if os.path.exists(dest):
        print(vid,t,"exists"); continue
    sec=f"/tmp/{vid}_{t}.mp4"
    r=subprocess.run(["uvx","yt-dlp","-f","bv[height<=1080][ext=mp4]/bv[height<=1080]/b",
      "--download-sections",f"*{t}-{t+2}","--force-keyframes-at-cuts","-o",sec,
      f"https://www.youtube.com/watch?v={vid}"],capture_output=True,text=True,env=env)
    if r.returncode!=0 or not os.path.exists(sec):
        print(vid,t,"FAIL",r.stderr.strip().splitlines()[-1:] ); continue
    r2=subprocess.run(["ffmpeg","-y","-loglevel","error","-ss","1","-i",sec,"-frames:v","1","-q:v","2",dest],capture_output=True,text=True)
    os.remove(sec)
    print(vid,t,"ok" if os.path.exists(dest) else "ffmpeg fail "+r2.stderr[:200])
