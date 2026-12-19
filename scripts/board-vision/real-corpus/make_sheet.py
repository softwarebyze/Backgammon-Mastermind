import os, subprocess, sys, tempfile, glob, shutil
from PIL import Image, ImageDraw

def sheet(video, out, step, cols=5, rows=4, width=320, start=None, count=None):
    tmp = tempfile.mkdtemp()
    try:
        cmd = ["ffmpeg","-y","-loglevel","error"]
        if start is not None: cmd += ["-ss", str(start)]
        cmd += ["-i", video, "-vf", f"fps=1/{step},scale={width}:-2"]
        if count: cmd += ["-frames:v", str(count)]
        cmd += [os.path.join(tmp, "f_%05d.jpg")]
        subprocess.run(cmd, check=True)
        files = sorted(glob.glob(os.path.join(tmp, "f_*.jpg")))
        tiles = []
        for i, f in enumerate(files[:cols*rows]):
            img = Image.open(f).convert("RGB")
            t = (start or 0) + i * step
            d = ImageDraw.Draw(img)
            s = f"{int(t)//60}:{int(t)%60:02d}"
            d.rectangle([0,0,70,18], fill=(0,0,0))
            d.text((4,2), s, fill=(255,255,0))
            tiles.append(img)
        if not tiles: raise SystemExit("no frames")
        w, h = tiles[0].size
        canvas = Image.new("RGB", (cols*w, rows*h), (20,20,20))
        for i, t in enumerate(tiles):
            canvas.paste(t, ((i%cols)*w, (i//cols)*h))
        canvas.save(out, quality=82)
        print(out, len(tiles), "tiles", w, h)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    sheet(sys.argv[1], sys.argv[2], float(sys.argv[3]),
          int(sys.argv[4]) if len(sys.argv)>4 else 5,
          int(sys.argv[5]) if len(sys.argv)>5 else 4,
          int(sys.argv[6]) if len(sys.argv)>6 else 320)
