"""Builds Fendr's color scales and checks them.

Run from the repository root:   .venv\\Scripts\\python design\\brand\\tools\\build_palette.py
Writes design/brand/tokens.css and design/brand/tokens.json, and prints a contrast report.

How the scales are made: each brand color is converted to OKLCH (a color space where equal steps
in lightness look equally different to the eye). Eleven steps (50 to 950) are laid out on one
lightness ladder, keeping the brand color's hue, and the brand color itself is pinned to its
nearest step so the exact hex lives in the scale. Colors outside what a screen can show are
pulled back by lowering their chroma (saturation), never by shifting the hue.
"""
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- color math (sRGB <-> OKLab/OKLCH)
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def rgb_to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02x}" for c in rgb)


def rgb_to_oklch(rgb):
    r, g, b = (_lin(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360


def oklch_to_rgb(L, C, H):
    A, B = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    b = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return [_gam(c) if c >= 0 else -_gam(-c) for c in (r, g, b)]


def in_gamut(rgb):
    return all(-1e-4 <= c <= 1 + 1e-4 for c in rgb)


def oklch_hex(L, C, H):
    while C > 0 and not in_gamut(oklch_to_rgb(L, C, H)):
        C -= 0.002
    return rgb_to_hex(oklch_to_rgb(L, max(C, 0), H))


def luminance(h):
    r, g, b = (_lin(c) for c in hex_to_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------------------------------------------------------------- the brand anchors
STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
LADDER = [0.97, 0.935, 0.875, 0.80, 0.71, 0.625, 0.545, 0.465, 0.385, 0.305, 0.225]
TAPER = [0.18, 0.30, 0.55, 0.80, 0.95, 1.0, 1.0, 0.92, 0.80, 0.66, 0.52]  # chroma, light and dark ends quieter

# name: (anchor hex, step it is pinned to, chroma override or None)
SCALES = {
    "ink":   ("#1c1c1c", 950, 0.008),   # warm charcoal: text, logo, primary buttons in the product
    "sand":  ("#c8c5ba", 300, None),    # paper and sand: backgrounds, cards, the inverse band
    "sage":  ("#8fa68e", 400, None),    # the brand accent
    "snag":  ("#a8481a", 600, None),    # the spark: a caught payment, the "fight" decision
    "green": ("#1f7a4d", 700, None),    # status: refunded, resolved, on track
    "ochre": ("#9a6a00", 600, None),    # status: due soon, needs attention
    "red":   ("#b42318", 700, None),    # status: overdue, fraud routed, blocked
    "violet": ("#5b3fb0", 700, None),   # flag: rule not yet checked against its source ("verify")
}


def scale(anchor, pin, c_override):
    L0, C0, H = rgb_to_oklch(hex_to_rgb(anchor))
    C = c_override if c_override is not None else C0
    out = {}
    for step, L, t in zip(STEPS, LADDER, TAPER):
        out[step] = oklch_hex(L, C * t if c_override is None else C, H)
    out[pin] = anchor  # the exact brand hex lives in its scale
    return out


ramps = {name: scale(*spec) for name, spec in SCALES.items()}
ramps["ink"][50] = "#f6f5f0"   # paper: the product's page color (warm, low glare)
ramps["sand"][50] = "#f4f3ef"  # light card on the dark site

# ---------------------------------------------------------------- roles (what each color is for)
R = ramps
LIGHT = {  # the desk app: ops teams work in it all day, so light and calm is the default
    "bg": R["ink"][50], "surface": "#ffffff", "surface-2": R["sand"][100], "line": R["sand"][200],
    "text": R["ink"][950], "text-2": R["ink"][700], "text-3": R["ink"][600],
    "action": R["ink"][950], "action-text": "#ffffff",
    "brand": R["sage"][400], "brand-text": R["sage"][800], "brand-tint": R["sage"][100],
    "focus": R["sage"][600],
    "fight": R["snag"][600], "fight-tint": R["snag"][50],
    "refund": R["green"][700], "refund-tint": R["green"][50],
    "accept": R["ink"][700], "accept-tint": R["sand"][100],
    "due-soon": R["ochre"][700], "due-soon-tint": R["ochre"][50],
    "overdue": R["red"][700], "overdue-tint": R["red"][50],
    "verify": R["violet"][700], "verify-tint": R["violet"][50],
    "ai-draft": R["sage"][800], "ai-draft-tint": R["sage"][50],
}
DARK = {  # the marketing site today, and the desk's optional dark mode
    "bg": R["ink"][950], "surface": "#262626", "surface-2": "#2f2f2e", "line": "#3a3a39",
    "text": "#f1f1ef", "text-2": "#c9c9c4", "text-3": "#9a9b96",
    "action": R["sage"][400], "action-text": R["ink"][950],
    "brand": R["sage"][400], "brand-text": R["sage"][300], "brand-tint": "#2a332a",
    "focus": R["sage"][300],
    "fight": R["snag"][300], "fight-tint": "#3a261b",
    "refund": R["green"][300], "refund-tint": "#1c3226",
    "accept": "#c9c9c4", "accept-tint": "#2f2f2e",
    "due-soon": R["ochre"][300], "due-soon-tint": "#352b14",
    "overdue": R["red"][300], "overdue-tint": "#3d1f1c",
    "verify": R["violet"][300], "verify-tint": "#2b2540",
    "ai-draft": R["sage"][300], "ai-draft-tint": "#2a332a",
}
# payment rails in charts: one fixed order, never reshuffled. Checked with the dataviz skill's validator
# (lightness band, chroma, color-blind separation, normal-vision separation, 3:1 on the surface): all pass
# in both modes for bars and lines. For scatter-type charts, where every pair matters, use only the first three.
RAILS_LIGHT = {"upi": "#0f8a7a", "cards": "#3d63d6", "autopay": "#b07d0b", "enach": "#c0577f", "agents": "#7655d6"}
RAILS_DARK = {"upi": "#1fa592", "cards": "#6688ee", "autopay": "#c08d14", "enach": "#d66e96", "agents": "#9d86ef"}


# ---------------------------------------------------------------- write tokens
def css():
    lines = ["/* Fendr color tokens. Generated by design/brand/tools/build_palette.py: edit the script, not this file. */",
             ":root {"]
    for name, steps in ramps.items():
        lines += [f"  --{name}-{s}: {h};" for s, h in steps.items()]
    lines += [f"  --rail-{k}: {v};" for k, v in RAILS_LIGHT.items()]
    lines += [f"  --{k}: {v};" for k, v in LIGHT.items()]
    lines.append("}")
    lines.append('[data-theme="dark"] {')
    lines += [f"  --rail-{k}: {v};" for k, v in RAILS_DARK.items()]
    lines += [f"  --{k}: {v};" for k, v in DARK.items()]
    lines.append("}")
    return "\n".join(lines) + "\n"


(OUT / "tokens.css").write_text(css(), encoding="utf-8")
(OUT / "tokens.json").write_text(json.dumps(
    {"scales": ramps, "light": LIGHT, "dark": DARK, "rails": {"light": RAILS_LIGHT, "dark": RAILS_DARK}},
    indent=2), encoding="utf-8")

# ---------------------------------------------------------------- the contrast report
PAIRS = [  # (label, foreground role, background role, minimum)
    ("Body text", "text", "bg", 7), ("Body text on cards", "text", "surface", 7),
    ("Secondary text", "text-2", "surface", 4.5), ("Hint text", "text-3", "surface", 4.5),
    ("Primary button label", "action-text", "action", 4.5), ("Brand text and links", "brand-text", "surface", 4.5),
    ("Focus ring vs page", "focus", "bg", 3), ("Brand mark vs page", "brand", "bg", 1.0),
    ("Fight tag", "fight", "fight-tint", 4.5), ("Refund tag", "refund", "refund-tint", 4.5),
    ("Accept tag", "accept", "accept-tint", 4.5), ("Due-soon tag", "due-soon", "due-soon-tint", 4.5),
    ("Overdue tag", "overdue", "overdue-tint", 4.5), ("Verify flag", "verify", "verify-tint", 4.5),
    ("AI-draft tag", "ai-draft", "ai-draft-tint", 4.5),
]
report = []
for mode, roles in (("light", LIGHT), ("dark", DARK)):
    for label, fg, bg, need in PAIRS:
        r = contrast(roles[fg], roles[bg])
        ok = "pass" if r >= need else "FAIL"
        if label == "Brand mark vs page":
            ok = "info"  # a decorative accent, not text; reported so the guide can say how it is used
        report.append((mode, label, roles[fg], roles[bg], round(r, 2), need, ok))
        print(f"{mode:5}  {label:24} {roles[fg]} on {roles[bg]}  {r:5.2f}:1  (needs {need})  {ok}")
(OUT / "contrast_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print("\nwrote tokens.css, tokens.json, contrast_report.json")
for n, s in ramps.items():
    print(f"{n:6} " + " ".join(s.values()))
