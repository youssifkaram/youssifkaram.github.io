"""Builds the showreel thumbnail (21:9, safe for a 16:9 crop) from real frames of the work.
python tools/make_showreel_thumb.py  ->  assets/media/showreel/showreel-2026.jpg
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / "assets" / "media"
FONTS = ROOT.parent / "showreel" / "assets" / "fonts"
OUT = M / "showreel" / "showreel-2026.jpg"

W, H = 2520, 1080                       # 21:9 ; the centre 1920 px is also safe for 16:9 on phones
BG, ORANGE, CREAM, MUTED = (18, 13, 10), (232, 137, 58), (244, 236, 228), (168, 152, 138)
F = lambda name, size: ImageFont.truetype(str(FONTS / name), size)


def glow(img):
    g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).ellipse((1150, -250, 2650, 1250), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(260))
    layer = Image.new("RGB", (W, H), (120, 62, 20))
    return Image.composite(layer, img, g.point(lambda v: int(v * 0.55)))


def card(path, size, radius=26, tilt=0):
    im = ImageOps.fit(Image.open(path).convert("RGB"), size, Image.LANCZOS)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
    c = Image.new("RGBA", size)
    c.paste(im, (0, 0), mask)
    ImageDraw.Draw(c).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, outline=(255, 220, 190, 70), width=3)
    return c.rotate(tilt, Image.BICUBIC, expand=True)


def place(base, c, center, shadow=True):
    x, y = center[0] - c.width // 2, center[1] - c.height // 2
    if shadow:
        sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
        a = c.getchannel("A").point(lambda v: int(v * 0.75))
        sh.paste((0, 0, 0, 255), (x + 18, y + 34), a)
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)))
    base.alpha_composite(c, (x, y))


def selection_box(d, box, color, handle=16):
    x0, y0, x1, y1 = box
    d.rectangle(box, outline=color, width=4)
    for hx, hy in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
        d.rectangle((hx - handle // 2, hy - handle // 2, hx + handle // 2, hy + handle // 2), fill=BG, outline=color, width=4)


def main():
    img = glow(Image.new("RGB", (W, H), BG)).convert("RGBA")

    # ---- right: fanned cards of real work (one per section) ----
    place(img, card(M / "video-editing-ai/zoi-ice-tea-knights.jpg", (860, 484), tilt=3), (1850, 460))
    place(img, card(M / "motion-graphics/business-app-explainer.jpg", (590, 332), tilt=-4), (1980, 805))
    place(img, card(M / "reels-edit/converto-remedia-talking-head.jpg", (320, 569), tilt=-7), (1560, 610))
    place(img, card(M / "social-media-animation/mobily-saudi-flag-day.jpg", (280, 498), tilt=6), (2200, 400))

    d = ImageDraw.Draw(img)

    # ---- left: title in the reel's selection-box style ----
    X = 330
    d.text((X, 300), "YOUSEF KARAM", font=F("BarlowCondensed-SemiBold.ttf", 44), fill=ORANGE, spacing=0)
    title_font = F("BarlowCondensed-ExtraBold.ttf", 196)
    tb = d.textbbox((X, 360), "SHOWREEL", font=title_font)
    selection_box(d, (tb[0] - 26, tb[1] - 22, tb[2] + 26, tb[3] + 26), ORANGE)
    d.text((X, 360), "SHOWREEL", font=title_font, fill=CREAM)
    d.text((X, tb[3] + 50), "2026", font=F("BarlowCondensed-ExtraBold.ttf", 140), fill=ORANGE)
    d.text((X + 2, tb[3] + 215), "Reels  ·  Motion Graphics  ·  Video Editing & AI  ·  Social Media",
           font=F("Barlow-Medium.ttf", 30), fill=MUTED)

    print("title box right edge:", tb[2] + 26)
    img.convert("RGB").save(OUT, quality=90, optimize=True, progressive=True)
    print("saved", OUT, img.size)


if __name__ == "__main__":
    main()
