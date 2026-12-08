"""Draws design/brand/palette.html, the Fendr color board, from design/brand/tokens.json.

Run after build_palette.py:   .venv\\Scripts\\python design\\brand\\tools\\build_board.py
"""
import json
from pathlib import Path

BRAND = Path(__file__).resolve().parents[1]
T = json.loads((BRAND / "tokens.json").read_text(encoding="utf-8"))
S = {n: {int(k): v for k, v in steps.items()} for n, steps in T["scales"].items()}
L, D, RL, RD = T["light"], T["dark"], T["rails"]["light"], T["rails"]["dark"]
REPORT = json.loads((BRAND / "contrast_report.json").read_text(encoding="utf-8"))

NAMES = {"ink": "Ink and paper (neutrals)", "sand": "Sand", "sage": "Sage (brand accent)", "snag": "Snag amber (the spark)",
         "green": "Green: refunded, resolved", "ochre": "Ochre: due soon", "red": "Red: overdue, fraud, blocked",
         "violet": "Violet: verify flag"}
PINS = {"ink": [50, 950], "sand": [300], "sage": [400], "snag": [600], "green": [700], "ochre": [600], "red": [700], "violet": [700]}
RAIL_NAMES = {"upi": "UPI", "cards": "Cards", "autopay": "AutoPay", "enach": "eNACH", "agents": "AI agents"}


def ink_on(hexcode):
    h = hexcode.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#1c1c1c" if (0.299 * r + 0.587 * g + 0.114 * b) > 140 else "#f6f5f0"


def scales():
    out = []
    for name, steps in S.items():
        cells = "".join(
            f'<div class="sw{" pin" if int(k) in PINS[name] else ""}" style="background:{v};color:{ink_on(v)}"><b>{k}</b><span>{v}</span></div>'
            for k, v in steps.items())
        out.append(f'<div class="scale"><h3>{NAMES[name]}</h3><div class="row">{cells}</div></div>')
    return "\n".join(out)


def tag(roles, kind, icon, text):
    return (f'<span class="tag" style="color:{roles[kind]};background:{roles[kind + "-tint"]}">'
            f'<span aria-hidden="true">{icon}</span>{text}</span>')


def queue(roles, mode):
    rows = [
        ("C-0053", "UPI", "upi", "Tamarind Basket", "₹1,120", tag(roles, "due-soon", "◷", "Due in 2 days"), tag(roles, "refund", "↺", "Refund")),
        ("C-0077", "Cards", "cards", "Voltwick Electronics", "₹62,999", tag(roles, "verify", "?", "Verify rule"), tag(roles, "fight", "⚑", "Fight")),
        ("C-0065", "AI agents", "agents", "Tamarind Basket", "₹3,666", tag(roles, "ai-draft", "✦", "AI draft"), tag(roles, "refund", "↺", "Refund")),
        ("C-0091", "AutoPay", "autopay", "Saanjh Stream", "₹499", tag(roles, "overdue", "!", "Overdue"), tag(roles, "accept", "–", "Accept")),
        ("C-0102", "eNACH", "enach", "Goldleaf Savings Co.", "₹5,000", tag(roles, "overdue", "⛨", "Fraud: routed"), tag(roles, "accept", "–", "No decision")),
    ]
    rails = RL if mode == "light" else RD
    body = "".join(
        f'<tr><td class="mono">{c}</td><td><i class="dot" style="background:{rails[k]}"></i>{r}</td><td>{m}</td>'
        f'<td class="num mono">{a}</td><td>{d}</td><td>{v}</td></tr>' for c, r, k, m, a, d, v in rows)
    btn = f'<span class="btn" style="background:{roles["action"]};color:{roles["action-text"]}">Approve refund</span>'
    btn2 = f'<span class="btn ghost" style="color:{roles["text"]};border-color:{roles["line"]}">Open evidence</span>'
    return f"""<div class="mock" style="background:{roles['bg']};color:{roles['text']}">
  <div class="mock__bar" style="border-color:{roles['line']}"><b>fendr</b><span style="color:{roles['brand-text']}">Queue</span><span style="color:{roles['text-3']}">Approvals</span><span style="color:{roles['text-3']}">Rules</span><span class="sp"></span>{btn2}{btn}</div>
  <table style="background:{roles['surface']};border-color:{roles['line']}"><thead style="color:{roles['text-3']}"><tr><th>Case</th><th>Rail</th><th>Merchant</th><th class="num">Amount</th><th>Deadline or flag</th><th>Recommendation</th></tr></thead><tbody style="--line:{roles['line']}">{body}</tbody></table>
  <p class="cap" style="color:{roles['text-2']}">{'Light mode: the desk app, where ops teams work all day.' if mode == 'light' else 'Dark mode: the website today, and an optional dark mode for the desk.'} Every status has an icon and a word, never color alone.</p>
</div>"""


def rails_chart(mode):
    rails = RL if mode == "light" else RD
    bg = "#ffffff" if mode == "light" else "#262626"
    fg = "#1c1c1c" if mode == "light" else "#f1f1ef"
    sub = "#5b5954" if mode == "light" else "#9a9b96"
    data = {"upi": 64, "cards": 38, "autopay": 29, "enach": 12, "agents": 7}  # synthetic, for the color check only
    bars = "".join(
        f'<div class="bar"><span class="bl" style="color:{fg}">{RAIL_NAMES[k]}</span><span class="bt"><i style="width:{v * 1.4}%;background:{rails[k]}"></i></span><span class="bv" style="color:{sub}">{v}</span></div>'
        for k, v in data.items())
    return f'<div class="chart" style="background:{bg};color:{fg}"><b>Open cases by rail</b><span class="cap" style="color:{sub}">sample numbers, to show the colors</span>{bars}</div>'


def deadline_band():
    parts = [("On track", "more than 3 days", S["ink"][300], "#1c1c1c"), ("Due soon", "3 days or less", S["ochre"][300], "#1c1c1c"),
             ("Due today", "24 hours or less", S["snag"][400], "#1c1c1c"), ("Overdue", "past the deadline", S["red"][700], "#ffffff")]
    return '<div class="band">' + "".join(
        f'<div style="background:{b};color:{c}"><b>{t}</b><span>{d}</span></div>' for t, d, b, c in parts) + "</div>"


def ratio():
    parts = [("Paper and white", 60, S["ink"][50], "#1c1c1c"), ("Ink and sand", 30, S["ink"][950], "#f6f5f0"),
             ("Sage", 8, S["sage"][400], "#1c1c1c"), ("Snag", 2, S["snag"][600], "#ffffff")]
    return '<div class="ratio">' + "".join(
        f'<div style="flex:{w};background:{b};color:{c}" title="{t} {w}%"><span>{t if w > 5 else ""} {w}%</span></div>' for t, w, b, c in parts) + "</div>"


def logos():
    F = ('<svg viewBox="0 0 120 120" width="96" height="96"><path d="M30 18 H82 L92 28 V36 H52 V52 H78 V68 H52 V96 '
         'l-5.5 7 l-5.5 -7 l-5.5 7 l-5.5 -7 Z" fill="{a}"/><path d="M82 18 V28 H92 Z" fill="{b}"/></svg>')
    combos = [("On paper", S["ink"][50], S["ink"][950], S["sage"][600]), ("On ink", S["ink"][950], S["ink"][50], S["sage"][400]),
              ("On sand", S["sand"][300], S["ink"][950], S["sage"][700]), ("One color, black", "#ffffff", "#000000", "#000000"),
              ("One color, white", "#000000", "#ffffff", "#ffffff")]
    return '<div class="logos">' + "".join(
        f'<div style="background:{bg}"><div>{F.format(a=a, b=b)}</div><span style="color:{ink_on(bg)}">{t}</span></div>'
        for t, bg, a, b in combos) + "</div>"


def report_table():
    rows = "".join(f"<tr><td>{m}</td><td>{l}</td><td><i class='chip' style='background:{fg}'></i>{fg} on <i class='chip' style='background:{bg}'></i>{bg}</td><td class='num'>{r}:1</td><td>{n}:1</td><td>{ok}</td></tr>"
                   for m, l, fg, bg, r, n, ok in REPORT)
    return f"<table class='rep'><thead><tr><th>Mode</th><th>Pair</th><th>Colors</th><th class='num'>Contrast</th><th>Needs</th><th>Result</th></tr></thead><tbody>{rows}</tbody></table>"


html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Fendr color system</title>
<style>
body {{ margin:0; padding:48px; background:#f6f5f0; color:#1c1c1c; font:16px/1.5 system-ui, sans-serif; }}
h1 {{ font-weight:500; font-size:40px; letter-spacing:-.02em; margin:0 0 8px; }} h2 {{ font-weight:500; font-size:26px; margin:64px 0 8px; }}
h3 {{ font-weight:500; font-size:15px; margin:0 0 8px; }} p.lead {{ max-width:760px; color:#45443f; margin:0 0 24px; }}
.core {{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; }} .core div {{ height:180px; border-radius:6px; padding:20px; display:flex; flex-direction:column; justify-content:flex-end; border:1px solid #d8d6d0; }}
.core b {{ font-size:20px; font-weight:500; }} .core span {{ font:13px ui-monospace, monospace; }}
.scale {{ margin:20px 0; }} .row {{ display:grid; grid-template-columns:repeat(11,1fr); border-radius:6px; overflow:hidden; }}
.sw {{ height:72px; padding:8px; display:flex; flex-direction:column; justify-content:space-between; font-size:12px; }} .sw span {{ font:11px ui-monospace, monospace; }}
.sw.pin {{ box-shadow: inset 0 0 0 3px currentColor; }}
.mock {{ border-radius:8px; padding:20px; margin:16px 0; border:1px solid #d8d6d0; }} .mock__bar {{ display:flex; gap:20px; align-items:center; padding-bottom:16px; border-bottom:1px solid; margin-bottom:16px; }}
.mock__bar .sp {{ flex:1; }} .btn {{ padding:9px 14px; border-radius:4px; font-size:14px; font-weight:500; }} .btn.ghost {{ border:1px solid; }}
table {{ width:100%; border-collapse:collapse; border-radius:6px; font-size:14px; }} th {{ text-align:left; font-weight:500; padding:10px 12px; font-size:12px; text-transform:uppercase; letter-spacing:.04em; }}
td {{ padding:12px; border-top:1px solid var(--line); }} .num {{ text-align:right; }} .mono {{ font-family:ui-monospace, monospace; font-variant-numeric:tabular-nums; }}
.dot {{ display:inline-block; width:10px; height:10px; border-radius:2px; margin-right:8px; vertical-align:-1px; }}
.tag {{ display:inline-flex; gap:6px; align-items:center; padding:3px 9px; border-radius:4px; font-size:13px; font-weight:500; }}
.cap {{ font-size:13px; margin:12px 0 0; display:block; }}
.charts {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; }} .chart {{ border-radius:8px; padding:20px; display:grid; gap:10px; }}
.bar {{ display:grid; grid-template-columns:90px 1fr 32px; align-items:center; gap:12px; font-size:14px; }} .bt i {{ display:block; height:14px; border-radius:0 4px 4px 0; }}
.band, .ratio {{ display:flex; border-radius:6px; overflow:hidden; }} .ratio {{ border:1px solid #a3a19c; }} .band div {{ flex:1; padding:16px; display:grid; }} .band span {{ font-size:13px; }}
.ratio div {{ height:64px; display:flex; align-items:flex-end; padding:8px; font-size:13px; }}
.logos {{ display:grid; grid-template-columns:repeat(5,1fr); gap:12px; }} .logos > div {{ border-radius:6px; height:180px; display:grid; place-items:center; grid-template-rows:1fr auto; padding:12px; border:1px solid #d8d6d0; font-size:13px; }}
.rep td, .rep th {{ padding:6px 10px; font-size:13px; border-top:1px solid #d8d6d0; }} .chip {{ display:inline-block; width:12px; height:12px; border-radius:2px; margin:0 6px -2px 0; border:1px solid #0002; }}
</style></head><body>
<h1>Fendr color system</h1>
<p class="lead">Ink, paper and sage, with one spark of amber. Generated from design/brand/tokens.json by design/brand/tools/build_board.py; the reasons are in design/brand/fendr_brand_system.md. Outlined swatches are the exact brand colors.</p>

<h2>The four brand colors</h2>
<div class="core">
<div style="background:{S['ink'][950]};color:#f6f5f0"><b>Ink</b><span>{S['ink'][950]} · text, logo, product buttons</span></div>
<div style="background:{S['ink'][50]}"><b>Paper</b><span>{S['ink'][50]} · pages, documents</span></div>
<div style="background:{S['sage'][400]}"><b>Sage</b><span>{S['sage'][400]} · the brand accent</span></div>
<div style="background:{S['snag'][600]};color:#fff"><b>Snag</b><span>{S['snag'][600]} · the spark, used rarely</span></div>
</div>
<h3 style="margin-top:24px">How much of each (the 60-30-8-2 rule)</h3>
{ratio()}

<h2>Color scales (the bands)</h2>
<p class="lead">Eleven steps per color, from 50 (lightest) to 950 (darkest). Pick steps by role, never by eye: the roles below say which step goes where.</p>
{scales()}

<h2>In the product</h2>
{queue(L, 'light')}
{queue(D, 'dark')}

<h2>Deadline band</h2>
<p class="lead">How a case's clock is shown, from calm to urgent. The clock itself is computed by code from the rules table.</p>
{deadline_band()}

<h2>Payment rails in charts</h2>
<p class="lead">One fixed order: UPI, Cards, AutoPay, eNACH, AI agents. Checked for color blindness in both modes. Scatter-type charts use the first three only.</p>
<div class="charts">{rails_chart('light')}{rails_chart('dark')}</div>

<h2>The logo in color</h2>
<p class="lead">Shown with the rough "Receipt F" sketch as a stand-in until the Recraft logo is final. The rule is what matters: ink or paper for the letter, sage for the fold, and a one-color version that works anywhere.</p>
{logos()}

<h2>Contrast checks (measured)</h2>
<p class="lead">Every text color against its background, by WCAG contrast ratio. 4.5:1 is the minimum for normal text; body text is held to 7:1.</p>
{report_table()}
</body></html>
"""
(BRAND / "palette.html").write_text(html, encoding="utf-8")
print("wrote palette.html")
