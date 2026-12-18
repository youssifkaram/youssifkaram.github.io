"""Tab icon: orange rounded square with a dark "YK" monogram (brand colours, Barlow Condensed).
python tools/make_favicon.py -> favicon.ico + assets/icons/*.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT.parent / "showreel" / "assets" / "fonts" / "BarlowCondensed-ExtraBold.ttf"
ORANGE, DARK = (232, 137, 58), (18, 13, 10)

def icon(size, radius_ratio=0.22, full_bleed=False):
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if full_bleed:
        d.rectangle((0, 0, S, S), fill=ORANGE)
    else:
        d.rounded_rectangle((0, 0, S - 1, S - 1), int(S * radius_ratio), fill=ORANGE)
    font = ImageFont.truetype(str(FONT), 700)
    b = d.textbbox((0, 0), "YK", font=font)
    w, h = b[2] - b[0], b[3] - b[1]
    d.text(((S - w) / 2 - b[0], (S - h) / 2 - b[1]), "YK", font=font, fill=DARK)
    return im.resize((size, size), Image.LANCZOS)

out = ROOT / "assets" / "icons"
out.mkdir(parents=True, exist_ok=True)
icon(32).save(out / "favicon-32.png")
icon(192).save(out / "icon-192.png")
icon(512).save(out / "icon-512.png")
icon(180, full_bleed=True).convert("RGB").save(out / "apple-touch-icon.png")   # iPhone rounds the corners itself
icon(256).save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
print("done")
