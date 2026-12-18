"""Wide 16:9 thumbnail for the vertical Bayview video: three app screens side by side."""
import subprocess, tempfile, sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import thumbs

MID = "motion-graphics/bayview-property-motion-graphics"
TIMES = [20.7, 13.0, 69.0]          # listing card | "Real estate. Reimagined" | Bayview logo
it = thumbs.item(MID)
src = thumbs.CONTENT / it["raw"]
tmp = Path(tempfile.mkdtemp())
frames = []
for k, t in enumerate(TIMES):
    f = tmp / f"{k}.png"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t - 1), "-i", str(src), "-ss", "1",
                    "-frames:v", "1", str(f)], check=True)
    frames.append(Image.open(f).convert("RGB"))

W, H = 1280, 720
bg = frames[1].resize((W, round(W * frames[1].height / frames[1].width))).crop((0, 300, W, 300 + H))
bg = bg.filter(ImageFilter.GaussianBlur(40))
out = bg.copy()
ph = 610                                   # screen height
for k, fr in enumerate(frames):
    h = ph if k == 1 else round(ph * 0.88)
    w = round(h * fr.width / fr.height)
    scr = fr.resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=28, fill=255)
    cx = W // 2 + (k - 1) * 360
    x, y = cx - w // 2, (H - h) // 2
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((x + 6, y + 18, x + w + 6, y + h + 18), radius=28, fill=120)
    out.paste((20, 30, 70), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    out.paste(scr, (x, y), mask)
out = out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=50, threshold=2))
dst = thumbs.MEDIA / f"{MID}.jpg"
bak = thumbs.BACKUP / (MID.replace("/", "__") + ".jpg")
if not bak.exists():
    import shutil; shutil.copy2(dst, bak)
out.save(dst, quality=88, optimize=True, progressive=True)
print("saved", dst, out.size)
