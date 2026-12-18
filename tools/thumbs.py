"""Pick strong, sharp thumbnail frames for the videos.

  python tools/thumbs.py candidates reels-edit/event-recap      -> contact sheet of the sharpest moments
  python tools/thumbs.py set reels-edit/event-recap 12.4        -> make the thumbnail from that second

The old thumbnail is kept in _unused/old-thumbnails/ (never deleted).
"""
import json, os, subprocess, sys, shutil, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT.parent / "portfolio-content"
MEDIA = ROOT / "assets" / "media"
BACKUP = ROOT / "_unused" / "old-thumbnails"
SHEETS = ROOT / "_unused" / "thumb-sheets"
FONT = "C:/Windows/Fonts/arialbd.ttf"


def item(mid):
    m = (ROOT / "assets" / "media.js").read_text(encoding="utf-8")
    items = json.loads(m[m.index("["):m.rindex("]") + 1])
    return next(i for i in items if i["id"] == mid)


def sharpness(im):
    g = np.asarray(im.convert("L"), dtype=np.float32)
    lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(lap.var())


def cell(it):
    """Preview size that keeps the video's own shape."""
    if it["h"] > it["w"]:
        return round(480 * it["w"] / it["h"] / 2) * 2, 480
    return 420, round(420 * it["h"] / it["w"] / 2) * 2


def candidates(mid, step=0.5, n=12):
    it = item(mid)
    src = CONTENT / it["raw"]
    tmp = Path(tempfile.mkdtemp())
    cw, ch = cell(it)
    if it["dur"] > 60:
        step = it["dur"] / 120
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(src), "-vf",
                    f"fps={1/step},scale={cw}:{ch}", str(tmp / "f_%05d.png")], check=True)
    frames = sorted(tmp.glob("f_*.png"))
    scored = []
    for k, f in enumerate(frames):
        t = k * step + step / 2
        if t < 0.4 or t > it["dur"] - 0.4:
            continue
        im = Image.open(f)
        g = np.asarray(im.convert("L"), dtype=np.float32)
        if g.mean() < 25 or (g.mean() > 235 and not os.environ.get("ALLOW_WHITE")):  # black / white flash frames
            continue
        scored.append((sharpness(im), t, f))
    scored.sort(reverse=True)
    picked = []
    for s, t, f in scored:                            # sharpest, at least 1.5 s apart
        if all(abs(t - p[1]) >= 1.5 for p in picked):
            picked.append((s, t, f))
        if len(picked) == n:
            break
    picked.sort(key=lambda p: p[1])
    cols = 6 if it["h"] > it["w"] else 4
    rows = (len(picked) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cw + 10), rows * (ch + 30)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(FONT, 22)
    for k, (s, t, f) in enumerate(picked):
        x, y = (k % cols) * (cw + 10) + 5, (k // cols) * (ch + 30) + 26
        sheet.paste(Image.open(f), (x, y))
        d.text((x + 4, y - 24), f"{t:.1f}s  sharp {s:.0f}", font=font, fill=(255, 190, 120))
    SHEETS.mkdir(parents=True, exist_ok=True)
    out = SHEETS / (mid.replace("/", "__") + ".jpg")
    sheet.save(out, quality=85)
    shutil.rmtree(tmp, ignore_errors=True)
    print(out)


def set_thumb(mid, t):
    it = item(mid)
    src = CONTENT / it["raw"]
    tmp = Path(tempfile.mkdtemp()) / "f.png"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(t - 1, 0):.3f}", "-i", str(src),
                    "-ss", f"{min(t, 1):.3f}", "-frames:v", "1", str(tmp)], check=True)
    im = Image.open(tmp).convert("RGB")
    dst = MEDIA / f"{mid}.jpg"
    if dst.exists():                      # keep the size the site already uses
        W, H = Image.open(dst).size
    else:
        W, H = (720, 1280) if it["h"] > it["w"] else (1280, round(1280 * it["h"] / it["w"]))
    # cover-crop to the card shape, centred
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    BACKUP.mkdir(parents=True, exist_ok=True)
    bak = BACKUP / (mid.replace("/", "__") + ".jpg")
    if dst.exists() and not bak.exists():
        shutil.copy2(dst, bak)
    im.save(dst, quality=88, optimize=True, progressive=True)
    print("saved", dst, f"from {t}s")


def strip(mid, start, out_dir):
    """8 frames, 0.2 s apart, from `start` - to pick the exact best frame."""
    it = item(mid)
    out = Path(out_dir) / f"{mid.split('/')[-1]}-{start}.jpg"
    cw, ch = cell(it)
    cw, ch, tile = (216, 384, "8x1") if it["h"] > it["w"] else (cw, ch, "4x2")
    label = f"%{{eif\\:t+{start}\\:d}}.%{{eif\\:mod((t+{start})*10\\,10)\\:d}}"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(start), "-i", str(CONTENT / it["raw"]),
                    "-t", "1.6", "-vf", f"fps=5,scale={cw}:{ch},drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':"
                    f"text='{label}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={tile}",
                    "-frames:v", "1", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    cmd, mid = sys.argv[1], sys.argv[2]
    if cmd == "candidates":
        candidates(mid)
    elif cmd == "strip":
        strip(mid, float(sys.argv[3]), sys.argv[4])
    else:
        set_thumb(mid, float(sys.argv[3]))
