"""Builds Fendr's brand guidelines page: design/brand/guidelines.html.

Run after build_palette.py and build_kit.py:   .venv\\Scripts\\python design\\brand\\tools\\build_guidelines.py
Every hex code on the page is read from tokens.json, and every logo, icon and image is the real kit file,
so the page can't drift from the kit the way an AI-drawn guidelines sheet did.
"""
import json
from pathlib import Path

BRAND = Path(__file__).resolve().parents[1]
T = json.loads((BRAND / "tokens.json").read_text(encoding="utf-8"))
K = json.loads((BRAND / "kit" / "kit.json").read_text(encoding="utf-8"))
S = T["scales"]

CORE = [  # name, hex, share, job
    ("Paper", S["ink"]["50"], "about 60%", "Pages, documents, the light background"),
    ("Ink", S["ink"]["950"], "about 30% with sand", "Text, the logo letter, icons, the dark site"),
    ("Sand", S["sand"]["300"], "", "Cards, panels, dividers"),
    ("Sage", S["sage"]["400"], "about 8%", "Brand accent on dark: the wordmark, highlights"),
    ("Sage 600", S["sage"]["600"], "", "Accent on light backgrounds"),
    ("Sage 800", S["sage"]["800"], "", "Brand text and links on light backgrounds"),
    ("Snag amber", S["snag"]["600"], "about 2%", "The logo's dot: the one caught payment. Also the \"fight\" decision"),
]
STATUS = [
    ("Refund, resolved", T["light"]["refund"], "↺"), ("Due soon", T["light"]["due-soon"], "◷"),
    ("Overdue, fraud routed", T["light"]["overdue"], "!"), ("Rule not yet verified", T["light"]["verify"], "?"),
]
LOGOS = [  # file, background, caption
    ("fendr-horizontal-light-sage.svg", S["ink"]["50"], "Horizontal, on light (main)"),
    ("fendr-horizontal-light.svg", S["ink"]["50"], "Horizontal, on light, all-ink wordmark (documents, print)"),
    ("fendr-horizontal-dark.svg", S["ink"]["950"], "Horizontal, on dark"),
    ("fendr-stacked-light-sage.svg", S["ink"]["50"], "Stacked, on light"),
    ("fendr-stacked-dark.svg", S["ink"]["950"], "Stacked, on dark"),
    ("fendr-mark-light.svg", "#ffffff", "Mark alone, on white"),
    ("fendr-mark-dark-tile.svg", S["ink"]["50"], "Mark on its ink tile"),
    ("fendr-horizontal-black.svg", "#ffffff", "One color: black"),
    ("fendr-horizontal-white.svg", S["ink"]["950"], "One color: white"),
    ("fendr-horizontal-sage-tile.svg", S["ink"]["50"], "Horizontal on its sage tile (CTA bands, stickers)"),
    ("fendr-stacked-sage-tile.svg", S["ink"]["50"], "Stacked on its sage tile"),
    ("fendr-mark-sage-tile.svg", S["ink"]["50"], "Mark on its sage tile (profile pictures)"),
]
APPLIED = [
    ("social/fendr-link-preview.png", "Link preview, 1200 × 630"), ("social/fendr-github-preview.png", "GitHub preview, 1280 × 640"),
    ("social/fendr-linkedin-post.png", "LinkedIn post, 1080 × 1080"), ("docs/fendr-case-study-cover.png", "Case-study cover, A4"),
    ("video/fendr-video-title.png", "Video title card, 1920 × 1080"), ("video/fendr-video-end.png", "Video end card, 1920 × 1080"),
    ("social/fendr-linkedin-banner.png", "LinkedIn banner, 1584 × 396"), ("app/fendr-app-icon-1024.png", "App icon, 1024 × 1024"),
]

cs = K["clear_space_e_height"] / K["horizontal_logo_height"]  # clear space as a share of logo height
LH = 90  # logo height in the clear-space diagram, px


def sw(name, hx, share, job):
    dark = name in ("Ink", "Sage 800", "Snag amber", "Sage 600")
    return (f'<div class="sw"><div class="chip" style="background:{hx};color:{"#F6F5F0" if dark else "#1C1C1C"}">'
            f'<b>{name}</b><span class="m">{hx.upper()}</span></div><p>{job}{" · <i>" + share + "</i>" if share else ""}</p></div>')


html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fendr brand guidelines</title><link rel="icon" href="kit/app/favicon.svg">
<link href="https://fonts.googleapis.com/css2?family=Funnel+Display:wght@400..700&family=Funnel+Sans:wght@400..600&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#F6F5F0;color:#1C1C1C;font:16px/1.55 'Funnel Sans',system-ui,sans-serif}}
main{{max-width:1120px;margin:0 auto;padding:56px 32px 96px}} h1,h2,h3{{font-family:'Funnel Display',system-ui,sans-serif;font-weight:600;letter-spacing:-.01em}}
h1{{font-size:44px;margin:24px 0 8px}} h2{{font-size:28px;margin:72px 0 6px;padding-top:24px;border-top:1.5px solid #1C1C1C}}
h3{{font-size:18px;margin:28px 0 10px}} p.lead{{color:#5B5954;max-width:720px;margin:4px 0 24px}} .m{{font-family:'DM Mono',ui-monospace,monospace;font-size:13px}}
.grid{{display:grid;gap:16px}} .g2{{grid-template-columns:repeat(2,1fr)}} .g3{{grid-template-columns:repeat(3,1fr)}} .g4{{grid-template-columns:repeat(4,1fr)}}
figure{{margin:0}} figcaption{{font-size:13px;color:#5B5954;margin-top:6px}}
.tile{{border:1px solid #D7D6D0;border-radius:4px;height:180px;display:flex;align-items:center;justify-content:center;padding:28px}}
.tile img{{max-width:100%;max-height:100%}}
.sw .chip{{border-radius:4px;height:112px;padding:12px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid #D7D6D0}}
.sw p{{font-size:13px;color:#5B5954;margin:6px 0 0}} .bar{{display:flex;height:28px;border-radius:4px;overflow:hidden;border:1px solid #D7D6D0;margin:8px 0 4px}}
.tag{{display:inline-flex;gap:8px;align-items:center;padding:4px 10px;border-radius:4px;font-size:14px;font-weight:500;margin:0 8px 8px 0}}
.cs{{display:inline-block;padding:{LH * cs:.0f}px;outline:1.5px dashed #617760;background:repeating-linear-gradient(45deg,#ebe9e4 0 6px,#F6F5F0 6px 12px)}}
.cs img{{height:{LH}px;display:block;background:#F6F5F0;outline:1px solid #C8C5BA}}
.icons{{grid-template-columns:repeat(6,1fr)}} .ic{{border:1px solid #D7D6D0;border-radius:4px;padding:14px;display:flex;flex-direction:column;align-items:center;gap:10px;color:#1C1C1C}}
.ic .row{{display:flex;align-items:flex-end;gap:12px}} .ic span{{font-size:12px;color:#5B5954;text-align:center}}
.do li,.dont li{{margin:4px 0}} .dont li::marker{{content:"✕  ";color:#B42318}} .do li::marker{{content:"✓  ";color:#1F7A4D}}
.shot img{{width:100%;border:1px solid #D7D6D0;border-radius:4px;display:block}}
.grid>*{{min-width:0}} @media (max-width:900px){{.g4,.g3{{grid-template-columns:repeat(2,1fr)}} .g2{{grid-template-columns:1fr}} .icons{{grid-template-columns:repeat(3,1fr)}}}}
.note{{background:#fff;border:1px solid #D7D6D0;border-radius:4px;padding:14px 18px;font-size:14px;color:#5B5954}}
</style></head><body><main>
<img src="kit/logo/fendr-horizontal-light-sage.svg" alt="Fendr" style="height:44px">
<h1>Brand guidelines</h1>
<p class="lead">How to use Fendr's logo, colors, type, icons and illustrations. Fendr is a prototype on synthetic data, with no production users.
The logo and illustrations were drafted with Recraft (an AI design tool), then cleaned and rebuilt in code; every color and size here is read from the kit's own files.</p>
<div class="note">Files: <span class="m">design/brand/kit/</span> · Rebuild: <span class="m">build_palette.py → build_kit.py → build_guidelines.py</span> in <span class="m">design/brand/tools/</span>. Never hand-edit the outputs.</div>

<h2>1. The logo</h2>
<p class="lead"><b>The name:</b> "fender" began in Middle English as a short form of "defender". Fendr defends the merchant.<br><b>The shape:</b> two swept bars over a round wheel, like a car's fenders. A fender rides over the wheel and takes what the road throws up, so the car keeps moving. Fendr takes the disputes and complaints, so the merchant's payments keep moving.<br><b>The details:</b> the two bars are the two payment rails, UPI and cards. The wheel is amber, the one brand color kept for the payment at stake.</p>
<div class="grid g3">{"".join(f'<figure><div class="tile" style="background:{bg}"><img src="kit/logo/{f}" alt=""></div><figcaption>{c} · <span class="m">{f}</span></figcaption></figure>' for f, bg, c in LOGOS)}</div>
<h3>Clear space and minimum size</h3>
<div class="grid g2"><div><div class="cs"><img src="kit/logo/fendr-horizontal-light-sage.svg" alt=""></div>
<p style="font-size:14px;color:#5B5954">Keep empty space on every side at least as tall as the wordmark's "e" (the striped band).</p></div>
<div><p style="margin-top:0"><b>Smallest sizes</b></p>
<p style="display:flex;align-items:center;gap:20px"><img src="kit/logo/fendr-mark-light.svg" style="height:16px"> <span class="m">Mark alone: 16 px tall (browser tab)</span></p>
<p style="display:flex;align-items:center;gap:20px"><img src="kit/logo/fendr-horizontal-light.svg" style="width:80px"> <span class="m">Full logo: 80 px wide</span></p>
<p style="font-size:14px;color:#5B5954">Below these sizes, use the mark alone. At small sizes the F in the mark and the F in "Fendr" sit close together, so leave the full clear space.</p></div></div>

<h2>2. Colors</h2>
<p class="lead">Ink, paper and sage, with one spark of amber. The identity lives in the calm neutrals; amber is rare on purpose, so it means something when it shows up.</p>
<div class="bar"><div style="flex:60;background:{S["ink"]["50"]}"></div><div style="flex:22;background:{S["ink"]["950"]}"></div><div style="flex:8;background:{S["sand"]["300"]}"></div><div style="flex:8;background:{S["sage"]["400"]}"></div><div style="flex:2;background:{S["snag"]["600"]}"></div></div>
<p class="m" style="color:#5B5954;margin:0 0 20px">Roughly: paper 60 · ink and sand 30 · sage 8 · amber 2</p>
<div class="grid g4">{"".join(sw(*c) for c in CORE)}</div>
<h3>Status colors (product screens only)</h3>
<p style="font-size:14px;color:#5B5954;margin-top:0">These carry meaning, so they are never used for decoration, and each always comes with a word and an icon.</p>
<div>{"".join(f'<span class="tag" style="color:{hx};background:{hx}14;border:1px solid {hx}55">{ic} {n} <span class="m">{hx.upper()}</span></span>' for n, hx, ic in STATUS)}</div>

<h2>3. Type</h2>
<div class="grid g3">
<div><p class="m" style="color:#5B5954">Headings · Funnel Display</p><p style="font:600 40px/1.1 'Funnel Display';margin:0">Dispute desk for Indian merchants</p></div>
<div><p class="m" style="color:#5B5954">Text · Funnel Sans</p><p style="margin:0">Each case opens with its deadline, the rule the deadline comes from, and an evidence pack.</p></div>
<div><p class="m" style="color:#5B5954">IDs and numbers · DM Mono</p><p class="m" style="font-size:16px;margin:0">C-0077 · ₹1,00,000 · 26 Nov 2026 · 14:30 IST</p></div></div>
<p style="font-size:14px;color:#5B5954">Money in Indian grouping (₹1,00,000). Dates as "26 Nov 2026", times in 24-hour IST. All three fonts are free on Google Fonts.</p>

<h2>4. Icons</h2>
<p class="lead">One line style, one color (they take the text color of the page). Shown at 48, 24 and 16 px.</p>
<div class="grid icons">{"".join(f'<div class="ic"><div class="row"><img src="kit/icons/ink/icon-{n}.svg" width="48" height="48" alt=""><img src="kit/icons/ink/icon-{n}.svg" width="24" height="24" alt=""><img src="kit/icons/ink/icon-{n}.svg" width="16" height="16" alt=""></div><span>{n.replace("-", " ")}</span></div>' for n in K["icons"])}</div>

<h2>5. Illustrations</h2>
<p class="lead">Fine ink lines on paper. Amber only on the one caught item.</p>
<div class="grid g4">{"".join(f'<figure class="shot"><img src="kit/illustrations/{n}.png" alt=""><figcaption class="m">{n}.png</figcaption></figure>' for n in K["illustrations"] if n.startswith("illus"))}</div>
<figure class="shot" style="margin-top:16px"><img src="kit/illustrations/hero-case-queue.png" alt=""><figcaption class="m">hero-case-queue.png: website hero, keep the headline on the empty left side</figcaption></figure>

<h2>6. In use</h2>
<div class="grid g4">{"".join(f'<figure class="shot"><img src="kit/{f}" alt=""><figcaption>{c}</figcaption></figure>' for f, c in APPLIED)}</div>

<h2>7. Do and don't</h2>
<div class="grid g2"><ul class="do">
<li>Use the files from <span class="m">kit/logo/</span>, as they are</li><li>Ink letter on light backgrounds, paper letter on dark ones</li>
<li>Keep the dot amber, except in one-color uses (stamps, faxes, embossing)</li><li>Say "prototype on synthetic data" wherever results could be implied</li>
<li>Pair every status color with a word and an icon</li></ul>
<ul class="dont"><li>Stretch, rotate, outline, add shadows or gradients to the logo</li><li>Recolor it, especially to blue or purple</li>
<li>Put it on a busy photo</li><li>Use green, ochre, red or violet as decoration</li>
<li>Imitate any bank's, card network's, NPCI's or payment provider's look</li><li>Add claims, customer numbers or testimonials</li></ul></div>
</main></body></html>
"""
(BRAND / "guidelines.html").write_text(html, encoding="utf-8")
print("wrote design/brand/guidelines.html")
