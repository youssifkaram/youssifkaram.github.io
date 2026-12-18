"""Home-page section covers (16:10): a tilted wall of each section's best thumbnails.

  python tools/make_covers.py      -> assets/covers/<section>.jpg
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
MEDIA, OUT = ROOT / "assets" / "media", ROOT / "assets" / "covers"
W, H = 1600, 1000
BG = (18, 13, 10)

SECTIONS = {
    # section: (tile width, tile aspect w/h, thumbnails in order: first ones land near the top)
    "reels-edit": (300, 9 / 16, [
        "reels-edit/elite-production-wisconsin", "reels-edit/if-you-want-your-home", "reels-edit/event-recap",
        "reels-edit/agent-intro-reel", "reels-edit/converto-remedia-talking-head", "reels-edit/the-combo",
        "reels-edit/new-construction-kitchen", "reels-edit/downtown-agent-reel", "reels-edit/ready-to-move-in",
        "reels-edit/giddy-s-catering", "reels-edit/city-living-reel", "reels-edit/bay-bridge-run",
        "reels-edit/results-driven-agent", "reels-edit/sukaza-ruby-home-tour", "reels-edit/home-interior-tour",
        "reels-edit/fixer-upper-to-forever-home", "reels-edit/brokerage-office-tour", "reels-edit/jad-agent-reel"]),
    "motion-graphics": (500, 16 / 9, [
        "motion-graphics/business-app-explainer", "motion-graphics/bayview-property-motion-graphics",
        "motion-graphics/mobily-wholesale-portfolio-2025", "video-editing-ai/mobily-x-osn-harry-potter",
        "motion-graphics/tameeni-august-campaign", "video-editing-ai/mobily-submarine-networks-2026",
        "motion-graphics/chery-service-center-app", "video-editing-ai/mobily-app-we-serve-you",
        "motion-graphics/kinetic-ui-animation", "motion-graphics/animated-outro"]),
    "video-editing-ai": (500, 16 / 9, [
        "video-editing-ai/zoi-ice-tea-knights", "video-editing-ai/event-screen-content",
        "video-editing-ai/mobily-x-osn-harry-potter", "video-editing-ai/corporate-event-film",
        "social-media-animation/dzrt-campaign", "video-editing-ai/al-wafai-lighting-new-cairo-showroom",
        "video-editing-ai/mobily-app-we-serve-you", "video-editing-ai/mobily-submarine-networks-2026"]),
    "social-media-animation": (330, 4 / 5, [
        "social-media-animation/al-wafai-lighting-riyadh", "social-media-animation/mobily-saudi-flag-day",
        "social-media-animation/dzrt-campaign", "social-media-animation/tameeni-watan",
        "social-media-animation/sobhy-kaber-3d-vfx", "social-media-animation/mobily-points-for-school",
        "social-media-animation/al-wafai-lighting-interiors"]),
}


def tile(mid, tw, th):
    im = Image.open(MEDIA / f"{mid}.jpg").convert("RGB")
    s = max(tw / im.width, th / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - tw) // 2, (im.height - th) // 2
    return im.crop((x, y, x + tw, y + th))


def cover(slug, tw, aspect, mids, angle=-9, gap=22):
    th = round(tw / aspect)
    CW, CH = 2600, 2200                        # big wall, rotated, then cut to the card
    wall = Image.new("RGB", (CW, CH), BG)
    mask_r = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask_r).rounded_rectangle((0, 0, tw - 1, th - 1), radius=max(14, tw // 18), fill=255)
    cols = CW // (tw + gap) + 1
    x0 = (CW - cols * (tw + gap) + gap) // 2
    cells = []
    for c in range(cols):
        y = -((c * 3) % 5) * th // 5 - th // 2       # staggered columns
        while y < CH:
            cells.append((x0 + c * (tw + gap), y))
            y += th + gap
    # the best thumbnails go nearest the top-centre of the card (the part not under the title)
    hx, hy = CW / 2, CH / 2 - H * 0.18
    centre = lambda p: ((p[0] + tw / 2 - hx) ** 2 + (p[1] + th / 2 - hy) ** 2)
    cells.sort(key=centre)
    placed, uses = [], {m: 0 for m in mids}
    near = 3.4 * max(tw, th) + gap
    for (x, y) in cells:
        close = {m for (px, py, m) in placed if abs(px - x) < near and abs(py - y) < near}
        free = [m for m in mids if m not in close]
        if not free:      # every thumbnail is already nearby: take the one placed farthest away
            dist = lambda m: min((px - x) ** 2 + (py - y) ** 2 for (px, py, mm) in placed if mm == m)
            free = [max(mids, key=dist)]
        m = min(free, key=lambda m: (uses[m], mids.index(m)))
        uses[m] += 1
        placed.append((x, y, m))
        wall.paste(tile(m, tw, th), (x, y), mask_r)
    wall = wall.rotate(angle, resample=Image.BICUBIC, fillcolor=BG)
    cx, cy = CW // 2, CH // 2
    img = wall.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2))
    img = ImageEnhance.Brightness(img).enhance(0.9)
    # soft vignette so the edges sink into the dark card
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse((-W * .25, -H * .45, W * 1.25, H * 1.25), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    img = Image.composite(img, Image.new("RGB", (W, H), BG), v)
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / f"{slug}.jpg", quality=86, optimize=True, progressive=True)
    print(OUT / f"{slug}.jpg")


if __name__ == "__main__":
    for slug, (tw, aspect, mids) in SECTIONS.items():
        cover(slug, tw, aspect, mids)
