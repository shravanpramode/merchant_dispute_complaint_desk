"""Builds Fendr's finished brand kit from the Recraft files.

Run from the repository root:   .venv\\Scripts\\python design\\brand\\tools\\build_kit.py
Writes everything into design/brand/kit/ (logo, icons, illustrations, app, social, video, slides, docs).

What it does, in plain words:
- Logo: takes the shapes from the designer's file (design/logo/final/horizontal logo on dark.svg), puts a
  perfect circle where the amber dot is, and writes every version in the exact brand colors.
- Icons: removes the paper-colored box behind each Recraft icon, makes the lines one exact ink color
  (or "currentColor", so a web page can recolor them), and trims the empty space around them.
- Illustrations: turns the white background into Paper and pulls every orange or yellow toward the
  brand's Snag amber.
- Images with words on them (link previews, posts, video cards, cover, slides): laid out in HTML with the
  real logo file and the real fonts, then photographed at the exact pixel size by Microsoft Edge running
  without a window ("headless"). No AI lettering, so no spelling mistakes.
"""
import colorsys
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from svgpathtools import parse_path

ROOT = Path(__file__).resolve().parents[3]
BRAND = ROOT / "design" / "brand"
KIT = BRAND / "kit"
SRC = KIT / "from-recraft"
LOGO_SRC = ROOT / "design" / "logo" / "final" / "horizontal logo on dark.svg"
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

INK, PAPER, SAND = "#1C1C1C", "#F6F5F0", "#C8C5BA"
SAGE, SAGE600, SAGE800, AMBER = "#8FA68E", "#617760", "#394938", "#A8481A"
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" '
         'href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?'
         'family=Funnel+Display:wght@400..700&family=Funnel+Sans:wght@400..600&family=DM+Mono:wght@400;500'
         '&display=swap" rel="stylesheet">')


def out(*parts):
    p = KIT.joinpath(*parts)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


# ===================================================================== 1. logo geometry
src = LOGO_SRC.read_text(encoding="utf-8")
shapes = []  # (fill, d, bbox)
for m in re.finditer(r"<path([^>]*)>", src):
    a = m.group(1)
    fill = re.search(r'fill="([^"]+)"', a).group(1).upper()
    d = re.search(r' d="([^"]+)"', a).group(1)
    shapes.append((fill, d, parse_path(d).bbox()))
mark_paths = [s for s in shapes if s[0] == "#F9F9F7"]
word_paths = [s for s in shapes if s[0] == "#8FA68E"]
bars = sorted([s for s in mark_paths if (s[2][1] - s[2][0]) > 400], key=lambda s: s[2][2])  # top, middle
dot = [s for s in mark_paths if (s[2][1] - s[2][0]) < 400][0]
assert len(bars) == 2 and len(word_paths) == 5, "the logo file changed shape; check build_kit.py"
x0, x1, y0, y1 = dot[2]
DOT = ((x0 + x1) / 2, (y0 + y1) / 2, ((x1 - x0) + (y1 - y0)) / 4)  # center x, center y, radius


def bbox(items):
    xs0, xs1, ys0, ys1 = zip(*[b for _, _, b in items])
    return min(xs0), max(xs1), min(ys0), max(ys1)


MX0, MX1, MY0, MY1 = bbox(bars + [dot])
WX0, WX1, WY0, WY1 = bbox(word_paths)
E_H = [b for _, _, b in word_paths if 1850 < b[0] < 1900][0]  # the "e"
E_HEIGHT = E_H[3] - E_H[2]  # clear-space unit: the height of the wordmark's "e"


def mark_svg(letter, dot_color, dx=0, dy=0, scale=1):
    t = f' transform="translate({dx:.2f} {dy:.2f}) scale({scale:.5f})"' if (dx or dy or scale != 1) else ""
    cx, cy, r = DOT
    return (f'<g{t}><g fill="{letter}">' + "".join(f'<path d="{d}"/>' for _, d, _ in bars) +
            f'</g><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{dot_color}"/></g>')


def word_svg(color, dx=0, dy=0, scale=1):
    t = f' transform="translate({dx:.2f} {dy:.2f}) scale({scale:.5f})"' if (dx or dy or scale != 1) else ""
    return f'<g{t} fill="{color}">' + "".join(f'<path d="{d}"/>' for _, d, _ in word_paths) + "</g>"


def svg_doc(vb, body, bg=None, label="Fendr logo"):
    x, y, w, h = vb
    rect = f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}" '
            f'role="img" aria-label="{label}">{rect}{body}</svg>\n')


# color schemes: (letter, dot, wordmark, background)
SCHEMES = {
    "light-sage": (INK, AMBER, SAGE600, None),  # the main version on paper or white
    "light": (INK, AMBER, INK, None),          # on paper or white, all-ink wordmark: documents, invoices, print
    "dark": (PAPER, AMBER, SAGE, None),        # on ink, transparent file
    "dark-tile": (PAPER, AMBER, SAGE, INK),    # with its own ink background
    "sage-tile": (INK, AMBER, INK, SAGE),      # with its own sage background: profile pictures, stickers, CTA bands
    "black": (INK, INK, INK, None),            # one color: stamps, faxes, embossing
    "white": ("#FFFFFF", "#FFFFFF", "#FFFFFF", None),
}


def write_logos():
    pad = E_HEIGHT * 0.35  # small margin inside the file; the full clear-space rule is for layouts
    files = []
    for name, (letter, dotc, word, bg) in SCHEMES.items():
        p = E_HEIGHT if bg else pad
        # horizontal
        vb = (MX0 - p, min(MY0, WY0) - p, (WX1 - MX0) + 2 * p, max(MY1, WY1) - min(MY0, WY0) + 2 * p)
        files.append((f"fendr-horizontal-{name}.svg", svg_doc(vb, mark_svg(letter, dotc) + word_svg(word), bg)))
        # stacked: mark centered above the wordmark
        gap = E_HEIGHT * 0.45
        mw, ww = MX1 - MX0, WX1 - WX0
        dy = (MY1 + gap) - WY0
        dx = (MX0 + mw / 2) - (WX0 + ww / 2)
        sx0, sx1 = min(MX0, WX0 + dx), max(MX1, WX1 + dx)
        vb = (sx0 - p, MY0 - p, (sx1 - sx0) + 2 * p, (WY1 + dy) - MY0 + 2 * p)
        files.append((f"fendr-stacked-{name}.svg", svg_doc(vb, mark_svg(letter, dotc) + word_svg(word, dx, dy), bg)))
        # mark alone (square)
        side = max(MX1 - MX0, MY1 - MY0)
        cxm, cym = (MX0 + MX1) / 2, (MY0 + MY1) / 2
        p2 = side * (0.2 if bg else 0.04)
        vb = (cxm - side / 2 - p2, cym - side / 2 - p2, side + 2 * p2, side + 2 * p2)
        files.append((f"fendr-mark-{name}.svg", svg_doc(vb, mark_svg(letter, dotc), bg, "Fendr")))
        # wordmark alone
        vb = (WX0 - p, WY0 - p, ww + 2 * p, (WY1 - WY0) + 2 * p)
        files.append((f"fendr-wordmark-{name}.svg", svg_doc(vb, word_svg(word), bg, "Fendr")))
    for fname, body in files:
        out("logo", fname).write_text(body, encoding="utf-8")
    return [f for f, _ in files]


def app_icon_svg(fill_share, radius_share=0.0, size=1024):
    """The mark on an ink square. fill_share = how much of the square the mark's longest side takes."""
    side = max(MX1 - MX0, MY1 - MY0)
    s = size * fill_share / side
    cxm, cym = (MX0 + MX1) / 2, (MY0 + MY1) / 2
    dx, dy = size / 2 - cxm * s, size / 2 - cym * s
    r = size * radius_share
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" role="img" aria-label="Fendr">'
            f'<rect width="{size}" height="{size}" rx="{r:.1f}" fill="{INK}"/>{mark_svg(PAPER, AMBER, dx, dy, s)}</svg>\n')


# ===================================================================== 2. icons
ICONS = {  # final name: Recraft file (the 12 picked from 16; the other 4 were rejected drafts)
    "upi-complaint": "icon-of-a-chat-bubble-on-a-smartphone-.svg",
    "card-chargeback": "icon-of-a-rounded-rectangle-payment-card-with-a-ho (1).svg",
    "autopay-mandate": "icon-of-a-calendar-with-a-circular-repeat-arrow-.svg",
    "deadline-clock": "icon-of-a-clock--a-plain-circle-with-an-hour-hand-.svg",
    "evidence-pack": "icon-of-a-folder-with-stacked-papers-sticking-out-.svg",
    "approval": "icon-of-a-rubber-stamp-resting-above-a-short-horiz.svg",
    "refund": "icon-of-a-paper-receipt-with-a-zigzag-bottom-edge-.svg",
    "fight-dispute": "icon-of-a-flag-on-a-straight-pole-.svg",
    "fraud-routed": "icon-of-a-flat-open-inbox-tray-with-low-sides-seen (1).svg",
    "ai-agent": "icon-of-a-mouse-cursor-arrow-with-a-small-four-poi.svg",
    "rules-book": "icon-of-a-closed-rules-book-with-a-spine-and-a-boo.svg",
    "audit-log": "icon-of-a-list-of-three-lines-with-a-small-clock-t.svg",
}


def clean_icon(path, name):
    """Recraft draws each icon as dark shapes with paper-colored shapes on top for the holes, on a paper
    square. Here the same painting order becomes a mask (dark = show, paper = hide), so the holes and the
    background turn transparent, and the line color comes from one place."""
    s = path.read_text(encoding="utf-8")
    parts, ink_boxes = [], []
    for m in re.finditer(r'<path fill="(#[0-9A-Fa-f]{6})" d="([^"]+)"', s):
        fill, d = m.group(1).upper(), m.group(2)
        if fill == "#F6F5F0":
            parts.append(f'<path fill="#000" d="{d}"/>')
        else:
            parts.append(f'<path fill="#fff" d="{d}"/>')
            ink_boxes.append(parse_path(d).bbox())
    xs0, xs1, ys0, ys1 = zip(*ink_boxes)
    bx0, bx1, by0, by1 = min(xs0), max(xs1), min(ys0), max(ys1)
    side = max(bx1 - bx0, by1 - by0) * 1.08  # trim to the drawing, with a small margin
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    vx, vy = cx - side / 2, cy - side / 2
    mid = f"m-{name}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.1f} {vy:.1f} {side:.1f} {side:.1f}" '
            f'width="24" height="24" role="img" aria-label="{name.replace("-", " ")}">'
            f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="1024" height="1024">'
            f'<rect width="1024" height="1024" fill="#000"/>{"".join(parts)}</mask>'
            f'<rect width="1024" height="1024" fill="currentColor" mask="url(#{mid})"/></svg>\n')


def write_icons():
    for name, fname in ICONS.items():
        svg = clean_icon(SRC / "files" / fname, name)
        out("icons", f"icon-{name}.svg").write_text(svg, encoding="utf-8")
        # an ink-colored copy for tools that ignore currentColor (Slides, Figma imports, documents)
        out("icons", "ink", f"icon-{name}.svg").write_text(svg.replace("currentColor", INK), encoding="utf-8")


# ===================================================================== 3. illustrations
ILLUS = {  # final name: (Recraft file, background is light?)
    "illus-receipt-trail": ("files-3a-3c/fine-ink-line-drawing--like-a-careful-technical-sk (3).png", True),
    "illus-evidence-pack": ("files/fine-ink-line-drawing--like-a-careful-technical-sk (1).png", True),
    "illus-deadline": ("files-3a-3c/fine-ink-line-drawing--like-a-careful-technical-sk.png", True),
    "illus-agent-mandate": ("files/fine-ink-line-drawing--like-a-careful-technical-sk.png", True),
    "hero-case-queue": ("files/calm-abstract-hero-visual--flat-vector--a-queue-of.png", False),
}


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def fix_illustration(path, light):
    im = Image.open(path).convert("RGB")
    px = im.load()
    W, H = im.size
    pr, pg, pb = hexrgb(PAPER)
    ah, as_, av = colorsys.rgb_to_hsv(*[c / 255 for c in hexrgb(AMBER)])
    s_floor = 0.18 if light else 0.40  # the hero's cream lines are slightly saturated; leave them alone
    warm = []
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            if light:  # white paper -> brand Paper (multiply keeps ink black and lines crisp)
                r, g, b = r * pr // 255, g * pg // 255, b * pb // 255
                px[x, y] = (r, g, b)
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s > s_floor and v > 0.45 and 0.0 <= h <= 0.16:  # bright orange to yellow (dark ink lines stay ink)
                warm.append((x, y, s, v))
    if warm:
        ref_s = sorted(w[2] for w in warm)[int(len(warm) * 0.9)]
        ref_v = sorted(w[3] for w in warm)[len(warm) // 2]
        for x, y, s, v in warm:
            k = min(1.0, s / ref_s)  # 1 = solid color, less = an edge blended with the background
            ns, nv = as_ * k, min(1.0, v * av / ref_v) if k > 0.85 else v + (av - v) * k
            r, g, b = colorsys.hsv_to_rgb(ah, ns, max(0.0, min(1.0, nv)))
            px[x, y] = (round(r * 255), round(g * 255), round(b * 255))
    return im


def write_illustrations():
    for name, (rel, light) in ILLUS.items():
        fix_illustration(SRC / rel, light).save(out("illustrations", f"{name}.png"), optimize=True)


# ===================================================================== 4. HTML -> exact-size PNG (Edge, headless)
def shoot(html, png, w, h, transparent=False):
    tmp = Path(tempfile.mkdtemp(prefix="fendr-kit-"))
    page = KIT / "_render" / (png.stem + ".html")
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(html, encoding="utf-8")
    cmd = [str(EDGE), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
           "--no-first-run", f"--user-data-dir={tmp}", f"--window-size={w},{h}", "--virtual-time-budget=10000",
           f"--screenshot={png}", page.as_uri()]
    if transparent:
        cmd.insert(3, "--default-background-color=00000000")
    subprocess.run(cmd, check=True, capture_output=True, timeout=120)
    shutil.rmtree(tmp, ignore_errors=True)
    got = Image.open(png).size
    if got != (w, h):  # Edge sometimes adds a few pixels; crop to the exact size
        Image.open(png).crop((0, 0, w, h)).save(png)


def rel(p):  # path of a kit file as seen from design/brand/kit/_render/
    return "../" + p.relative_to(KIT).as_posix()


def page(w, h, bg, body, extra_css=""):
    return f"""<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>
*{{margin:0;box-sizing:border-box}} html,body{{width:{w}px;height:{h}px;overflow:hidden;background:{bg}}}
body{{font-family:'Funnel Sans',system-ui,sans-serif;position:relative;-webkit-font-smoothing:antialiased}}
.d{{font-family:'Funnel Display',system-ui,sans-serif}} .m{{font-family:'DM Mono',ui-monospace,monospace}}
{extra_css}</style></head><body>{body}</body></html>"""


def write_images():
    L = lambda n: rel(KIT / "logo" / n)
    I = lambda n: rel(KIT / "illustrations" / n)
    tag_dark = f'<span class="m" style="color:{SAGE};font-size:22px;letter-spacing:.04em">PROTOTYPE ON SYNTHETIC DATA</span>'
    jobs = [
        # name, folder, w, h, bg, body
        ("fendr-link-preview", "social", 1200, 630, INK,
         f'<img src="{L("fendr-horizontal-dark.svg")}" style="position:absolute;left:96px;top:150px;height:132px">'
         f'<div class="d" style="position:absolute;left:100px;top:338px;color:{PAPER};font-size:60px;font-weight:500;'
         f'letter-spacing:-.01em">Dispute desk for Indian merchants</div>'
         f'<div style="position:absolute;left:100px;top:448px">{tag_dark}</div>'),
        ("fendr-github-preview", "social", 1280, 640, INK,
         f'<img src="{L("fendr-horizontal-dark.svg")}" style="position:absolute;left:110px;top:150px;height:132px">'
         f'<div class="d" style="position:absolute;left:114px;top:338px;color:{PAPER};font-size:56px;font-weight:500;'
         f'letter-spacing:-.01em">UPI and card disputes in one desk.</div>'
         f'<div style="position:absolute;left:114px;top:438px">{tag_dark}</div>'),
        ("fendr-linkedin-banner", "social", 1584, 396, PAPER,
         f'<svg width="1584" height="396" style="position:absolute;inset:0" fill="none" stroke="{INK}" stroke-width="1.5">'
         f'<line x1="0" y1="172" x2="1010" y2="172" opacity=".35"/><line x1="0" y1="228" x2="1010" y2="228" opacity=".35"/>'
         + "".join(f'<rect x="{x}" y="{y}" width="34" height="44" rx="2" fill="{PAPER}" opacity=".55"/>'
                   for x, y in [(380, 128), (520, 184), (660, 128), (930, 184)])
         + f'<rect x="800" y="128" width="34" height="44" rx="2" fill="{AMBER}" stroke="{AMBER}"/></svg>'
         f'<img src="{L("fendr-horizontal-light-sage.svg")}" style="position:absolute;right:96px;top:150px;height:96px">'),
        ("fendr-linkedin-post", "social", 1080, 1080, PAPER,
         f'<div style="position:absolute;left:88px;right:88px;top:96px;border-top:1.5px solid {INK}"></div>'
         f'<div class="d" style="position:absolute;left:88px;right:120px;top:150px;color:{INK};font-size:76px;'
         f'line-height:1.08;font-weight:500;letter-spacing:-.015em">One desk for UPI complaints, card chargebacks and AutoPay disputes</div>'
         f'<img src="{I("illus-receipt-trail.png")}" style="position:absolute;left:580px;top:510px;width:440px">'
         f'<div class="m" style="position:absolute;left:88px;bottom:110px;color:{SAGE800};font-size:22px;letter-spacing:.04em">PROTOTYPE ON SYNTHETIC DATA</div>'
         f'<img src="{L("fendr-horizontal-light-sage.svg")}" style="position:absolute;right:88px;bottom:98px;height:54px">'
         f'<div style="position:absolute;left:88px;right:88px;bottom:72px;border-top:1.5px solid {INK}"></div>'),
        ("fendr-video-title", "video", 1920, 1080, INK,
         f'<img src="{L("fendr-horizontal-dark.svg")}" style="position:absolute;left:50%;top:50%;height:230px;transform:translate(-50%,-50%)">'),
        ("fendr-video-end", "video", 1920, 1080, INK,
         f'<img src="{L("fendr-horizontal-dark.svg")}" style="position:absolute;left:50%;top:330px;height:120px;transform:translateX(-50%)">'
         f'<div class="d" style="position:absolute;left:0;right:0;top:560px;text-align:center;color:{PAPER};font-size:60px;font-weight:500">'
         f'Built on synthetic data. No production users.</div>'),
        ("fendr-case-study-cover", "docs", 1240, 1754, PAPER,
         f'<img src="{L("fendr-horizontal-light-sage.svg")}" style="position:absolute;left:120px;top:140px;height:100px">'
         f'<img src="{I("illus-evidence-pack.png")}" style="position:absolute;left:560px;top:520px;width:560px">'
         f'<div style="position:absolute;left:120px;top:1300px;width:620px;border-top:4px solid {SAGE600}"></div>'
         f'<div class="d" style="position:absolute;left:116px;top:1340px;color:{INK};font-size:118px;font-weight:600;letter-spacing:-.02em">Fendr: case study</div>'
         f'<div class="m" style="position:absolute;left:120px;bottom:120px;color:{SAGE800};font-size:24px;letter-spacing:.04em">PROTOTYPE ON SYNTHETIC DATA</div>'),
        ("fendr-slide-title-bg", "slides", 1920, 1080, INK,
         f'<img src="{L("fendr-horizontal-dark.svg")}" style="position:absolute;left:120px;top:96px;height:84px">'
         f'<div style="position:absolute;left:120px;right:120px;bottom:120px;border-top:1.5px solid #3a3a39"></div>'),
        ("fendr-slide-content-bg", "slides", 1920, 1080, PAPER,
         f'<img src="{L("fendr-horizontal-light-sage.svg")}" style="position:absolute;right:120px;top:80px;height:56px">'
         f'<div style="position:absolute;left:120px;right:120px;bottom:96px;border-top:1.5px solid {SAND}"></div>'),
    ]
    made = []
    for name, folder, w, h, bg, body in jobs:
        png = out(folder, f"{name}.png")
        shoot(page(w, h, bg, body), png, w, h)
        made.append(png)
    # app icon and browser-tab icons, from SVG
    out("app", "fendr-app-icon.svg").write_text(app_icon_svg(0.60), encoding="utf-8")
    out("app", "favicon.svg").write_text(app_icon_svg(0.80, 0.18), encoding="utf-8")
    icon = out("app", "fendr-app-icon-1024.png")
    shoot(page(1024, 1024, INK, f'<img src="{rel(KIT / "app" / "fendr-app-icon.svg")}" style="width:1024px;height:1024px">'), icon, 1024, 1024)
    fav = out("app", "favicon-512.png")
    shoot(page(512, 512, "transparent", f'<img src="{rel(KIT / "app" / "favicon.svg")}" style="width:512px;height:512px">'),
          fav, 512, 512, transparent=True)
    big = Image.open(fav).convert("RGBA")
    for s in (16, 32, 48, 180, 192):
        big.resize((s, s), Image.LANCZOS).save(out("app", f"favicon-{s}.png"))
    big.save(out("app", "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    shutil.rmtree(KIT / "_render", ignore_errors=True)
    return made


if __name__ == "__main__":
    logos = write_logos()
    write_icons()
    write_illustrations()
    imgs = write_images()
    (KIT / "kit.json").write_text(json.dumps({  # numbers the guidelines page needs
        "clear_space_e_height": round(E_HEIGHT, 1),
        "horizontal_logo_height": round(max(MY1, WY1) - min(MY0, WY0), 1),
        "horizontal_logo_width": round(WX1 - MX0, 1),
        "icons": list(ICONS), "illustrations": list(ILLUS)}, indent=2), encoding="utf-8")
    print(f"logo files: {len(logos)}   icons: {len(ICONS)}   illustrations: {len(ILLUS)}   images: {len(imgs)}")
    print(f"dot: center ({DOT[0]:.1f}, {DOT[1]:.1f}), radius {DOT[2]:.1f};  clear space unit (e height): {E_HEIGHT:.0f}")
    for p in sorted(KIT.rglob("*.png")):
        if "from-recraft" not in p.parts:
            print(f"  {p.relative_to(KIT).as_posix():45} {Image.open(p).size}")
