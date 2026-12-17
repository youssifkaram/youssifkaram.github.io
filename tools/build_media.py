"""
Turns the raw videos in portfolio-content/ into web-ready files for the site.
Your original videos are only READ, never changed, moved or deleted.

Output, sorted by section and named after each video's title (from assets/data.js):

  assets/media/<section>/<title>.mp4          full video: H.264, max 1920 px, original fps kept (60 stays 60)
  assets/media/<section>/<title>.jpg          thumbnail
  assets/media/<section>/<title>-preview.mp4  4-second silent hover preview

A video that sits in several folders is made ONCE (in its first section's folder) and the site
shows it in every section it belongs to. It also writes:
  assets/media.js      the list the website reads
  MEDIA-REPORT.md      every video: original -> web file, sizes, and what fits on GitHub

Safe to run again: files that already exist are skipped. Nothing is ever deleted.

  python tools/build_media.py              process everything
  python tools/build_media.py --posters    thumbnails only (no video compression)
  python tools/build_media.py --scan       only rebuild media.js and the report
  python tools/build_media.py --only TEXT  process only videos whose file name contains TEXT
"""
import hashlib, json, re, subprocess, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]           # portfolio-website/
CONTENT = ROOT.parent / "portfolio-content"
OUT = ROOT / "assets" / "media"
MANIFEST = ROOT / "assets" / "media.js"
DATA = ROOT / "assets" / "data.js"
REPORT = ROOT / "MEDIA-REPORT.md"

FOLDER_TO_CAT = {
    "00 Showreel": "showreel",
    "01 Social Media Animation": "social-media-animation",
    "02 Reels Edit": "reels-edit",
    "03 Video Editing & AI": "video-editing-ai",
    "04 Motion Graphics - Animation": "motion-graphics",
}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".ts"}
GITHUB_FILE_LIMIT_MB = 100        # hard limit per file
GITHUB_SITE_BUDGET_MB = 950       # keep the whole site under ~1 GB
LONG_VIDEO_SEC = 10**9            # decided 2026-12-16: keep long videos on GitHub too (only >100 MB files go elsewhere)


def slug(text, n=50):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:n].strip("-") or "video"


def cat_for(folder):
    return FOLDER_TO_CAT.get(folder, slug(re.sub(r"^\d+\s*", "", folder)))


def titles_from_data():
    """Read the titles we wrote in data.js: "file name": { t: "Title" ..."""
    text = DATA.read_text(encoding="utf-8")
    return {k: t for k, t in re.findall(r'^\s*"(.+?)":\s*\{\s*t:\s*"(.+?)"', text, flags=re.M)}


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                        "-of", "json", str(p)], capture_output=True, text=True, encoding="utf-8")
    j = json.loads(r.stdout)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                                     "stream=index", "-of", "csv=p=0", str(p)],
                                    capture_output=True, text=True).stdout.strip())
    return dict(w=s["width"], h=s["height"], fps=round(float(num) / float(den), 3),
                dur=float(j["format"]["duration"]), audio=has_audio)


def ff(args):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])


def fit(w, h, box):
    s = min(1.0, box / max(w, h))
    return int(w * s) // 2 * 2, int(h * s) // 2 * 2


def build(src, it, posters_only):
    base = OUT / it["id"]
    base.parent.mkdir(parents=True, exist_ok=True)
    full, poster, prev = base.with_suffix(".mp4"), base.with_suffix(".jpg"), Path(f"{base}-preview.mp4")
    fps = min(it["fps"], 60)                       # keep the original frame rate (60 stays 60)
    t = it["dur"] * 0.3
    if not poster.exists():
        pw, ph = fit(it["w"], it["h"], 1280)
        ff(["-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1", "-vf", f"scale={pw}:{ph}", "-q:v", "3", str(poster)])
    if posters_only:
        return
    if not full.exists():
        w, h = fit(it["w"], it["h"], 1920)
        audio = ["-c:a", "aac", "-b:a", "160k"] if it["audio"] else ["-an"]
        # the showreel is the most important video: near-lossless quality, original audio kept as is
        if "showreel" in it["cats"]:
            vq = ["-preset", "slower", "-crf", "17", "-maxrate", "16M", "-bufsize", "32M"]
            audio = ["-c:a", "copy"] if it["audio"] else ["-an"]
        else:
            vq = ["-preset", "slow", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M"]
        tmp = full.with_suffix(".part.mp4")
        # keep every original frame; only cap the rate if the source is above 60 fps
        rate = ["-r", "60"] if it["fps"] > 60.5 else ["-fps_mode", "passthrough"]
        ff(["-i", str(src), "-vf", f"scale={w}:{h}:flags=lanczos", *rate,
            "-c:v", "libx264", *vq,
            "-profile:v", "high", "-pix_fmt", "yuv420p", *audio, "-movflags", "+faststart", str(tmp)])
        tmp.replace(full)                          # only a finished file gets the real name
    if not prev.exists():
        lw, lh = fit(it["w"], it["h"], 720)
        ff(["-ss", f"{t:.2f}", "-t", "4", "-i", str(src), "-vf", f"scale={lw}:{lh}", "-r", f"{fps}", "-an",
            "-c:v", "libx264", "-preset", "slow", "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(prev)])


def mb(p):
    return p.stat().st_size / 1e6 if p.exists() else 0


def main():
    args = sys.argv[1:]
    scan_only, posters_only = "--scan" in args, "--posters" in args
    only = args[args.index("--only") + 1] if "--only" in args else None
    titles = titles_from_data()
    OUT.mkdir(parents=True, exist_ok=True)

    items, used = {}, set()
    for f in sorted(CONTENT.rglob("*")):
        if f.suffix.lower() not in VIDEO_EXT or not f.is_file() or ".part." in f.name:
            continue
        folder = f.relative_to(CONTENT).parts[0]
        key = hashlib.md5(f"{f.stat().st_size}:{f.name}".encode()).hexdigest()
        if key not in items:
            cat = cat_for(folder)
            name = slug(titles.get(f.name, f.stem))
            vid, n = f"{cat}/{name}", 2
            while vid in used:
                vid, n = f"{cat}/{name}-{n}", n + 1
            used.add(vid)
            items[key] = dict(id=vid, file=f.name, folders=[], cats=[], src=str(f),
                              raw="/".join(f.relative_to(CONTENT).parts))
        items[key]["folders"].append(folder)
        items[key]["cats"].append(cat_for(folder))

    todo = list(items.values())
    for i, it in enumerate(todo, 1):
        it.update(probe(it["src"]))
        if scan_only or (only and only.lower() not in it["file"].lower()):
            continue
        print(f"[{i}/{len(todo)}] {it['id']}  ({it['dur']:.0f}s, {it['w']}x{it['h']} @ {it['fps']:g}fps)", flush=True)
        try:
            build(Path(it["src"]), it, posters_only)
        except Exception as e:
            print("   FAILED:", e, flush=True)

    for it in todo:
        base = OUT / it["id"]
        it["ready"] = base.with_suffix(".mp4").exists()
        it["poster"] = base.with_suffix(".jpg").exists()
        it["loop"] = Path(f"{base}-preview.mp4").exists()
        it["mb"] = round(mb(base.with_suffix(".mp4")), 1)
        it["orig_mb"] = round(Path(it["src"]).stat().st_size / 1e6, 1)

    public = [{k: v for k, v in it.items() if k != "src"} for it in todo]
    MANIFEST.write_text("// AUTO-GENERATED by tools/build_media.py. Do not edit by hand.\nconst MEDIA = "
                        + json.dumps(public, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    write_report(todo)


def write_report(todo):
    total_all = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file()) / 1e6
    ready = [i for i in todo if i["ready"]]
    # suggest: long videos + anything over the per-file limit go to YouTube/Vimeo
    external = [i for i in ready if i["dur"] > LONG_VIDEO_SEC or i["mb"] > GITHUB_FILE_LIMIT_MB]
    github_mb = total_all - sum(i["mb"] for i in external)
    lines = ["# Media report", "",
             "Generated by `tools/build_media.py`. Original videos in `portfolio-content/` are untouched.", "",
             f"- Videos: **{len(todo)}** ({len(ready)} compressed)",
             f"- Original total: **{sum(i['orig_mb'] for i in todo) / 1000:.2f} GB**",
             f"- Web total (videos + thumbnails + previews): **{total_all:.0f} MB**",
             f"- Must go to YouTube/Vimeo (over GitHub's {GITHUB_FILE_LIMIT_MB} MB file limit): "
             f"**{len(external)}** videos, {sum(i['mb'] for i in external):.0f} MB",
             f"- Left on GitHub: **{github_mb:.0f} MB** of a ~{GITHUB_SITE_BUDGET_MB} MB budget "
             f"({'fits' if github_mb <= GITHUB_SITE_BUDGET_MB else 'TOO BIG, move more videos out'})", "",
             "| Section | Web file | Length | Size | fps | Original | Original size | Where |",
             "|---|---|---|---|---|---|---|---|"]
    for i in sorted(todo, key=lambda x: x["id"]):
        where = "YouTube/Vimeo" if i in external else ("GitHub" if i["ready"] else "not compressed yet")
        sec, name = i["id"].split("/", 1)
        lines.append(f"| {sec} | {name}.mp4 | {int(i['dur'] // 60)}:{int(i['dur'] % 60):02d} | {i['mb']} MB | "
                     f"{i['fps']:g} | {i['raw']} | {i['orig_mb']} MB | {where} |")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nWeb total {total_all:.0f} MB, GitHub part {github_mb:.0f} MB, {len(external)} suggested for YouTube/Vimeo")


if __name__ == "__main__":
    main()
