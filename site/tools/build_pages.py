"""Builds the Fendr site's inner pages from one template, so the head, nav, notice bar and footer match on every page.

Run from the repository root:   .venv\\Scripts\\python site\\tools\\build_pages.py
The home page (site/index.html) is written by hand and checked by the design skill's finish gate; these pages reuse
its system (system.css, the kit's UI fragments, site.css) and its copy rules. Everything shown is synthetic data
from the prototype (data/desk.db, data/rules.csv, policy/autonomy.yaml) or a reported fact with its source.
"""
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]

NAV = [("product.html", "Product"), ("agent-payments.html", "Agents"), ("developers.html", "Developers"),
       ("trust.html", "Trust"), ("pricing.html", "Pricing")]
PILOT = "mailto:pilot@fendr.example?subject=Fendr%20pilot"
ARROW = ('<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/>'
         '<path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg>')
TICK = '<span class="ui-check__box"><svg viewBox="0 0 16 16"><path d="m4.5 8.2 2.3 2.3 4.7-5"/></svg></span>'

ROOT = """:root {
  --p-bg: #1c1c1c; --p-surface: #262626; --p-ink: #f1f1ef; --p-muted: #9a9b96;
  --p-accent: #8fa68e; --p-accent-ink: #1c1c1c; --p-action: #8fa68e; --p-action-ink: #1c1c1c;
  --p-inv-bg: #c8c5ba; --p-inv-surface: #bab8ae; --p-inv-ink: #1c1c1c; --p-inv-muted: #454442;
  --p-inv-accent: #1c1c1c; --p-inv-accent-ink: #c8c5ba; --p-inv-action: #1c1c1c; --p-inv-action-ink: #c8c5ba;
  --font-display: "Funnel Display", system-ui, sans-serif;
  --font-text: "Funnel Sans", system-ui, sans-serif;
  --font-mono: "DM Mono", ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
  --display-weight: 400;
  --display-tracking: -0.03em;
  --display-tracking-xl: -0.04em;
  --ly-scale: 0.98;
}"""


def head(title, desc, page_css="", fragments=(), moment=None):
    frag = "\n".join(f'<link rel="stylesheet" href="assets/ui/{f}/fragment.css">' for f in fragments)
    mo = ""
    if moment:
        mo = ("<script>document.documentElement.classList.add('mo-js');setTimeout(()=>document.documentElement.classList.add('mo-safe'),2500)</script>\n"
              '<link rel="modulepreload" href="assets/moments/moments.js">\n<link rel="modulepreload" href="assets/moments/lib.js">\n'
              f'<link rel="modulepreload" href="assets/moments/{moment}/moment.js">')
    return f"""<!doctype html>
<html lang="en" data-type="software" data-radius="sharp" data-ground="sand" data-buttons="tonal" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="share.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#1c1c1c">
<meta name="site-kind" content="software">
<meta name="page-type" content="software">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Funnel+Display:wght@400..700&family=Funnel+Sans:wght@400..600&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/system.css">
<link rel="stylesheet" href="assets/ui/cards.css">
<link rel="stylesheet" href="assets/motion/motion.css">
<link rel="stylesheet" href="assets/backgrounds/backgrounds.css">
<link rel="stylesheet" href="assets/layout/layout.css">
<link rel="stylesheet" href="assets/icons/icon.css">
<style>
{ROOT}
</style>
<link rel="stylesheet" href="assets/ui/base.css">
{frag}
<link rel="stylesheet" href="site.css">
<style>
{page_css}
</style>
<script src="announce.js"></script>
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<script src="assets/backgrounds/backgrounds.js"></script>
{mo}
</head>
<body>
"""


def header(current):
    links = "\n".join(
        f'      <div class="nav__item"><a class="nav__link" href="{h}"{" aria-current=\"page\"" if h == current else ""}>{w}</a></div>'
        for h, w in NAV)
    about_cur = ' aria-current="page"' if current == "about.html" else ""
    return f"""<header class="nav nav--split">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#top">Skip to content</a>
    <nav class="nav__links" aria-label="Main">
{links}
    </nav>
    <a class="nav__logo" href="index.html">Fendr</a>
    <div class="nav__actions">
      <a class="nav__link" href="about.html"{about_cur}>About</a>
      <a class="btn btn--primary" href="{PILOT}">Request a pilot</a>
    </div>
    <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menu">
      <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 5h14M2 13h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
  </div>
  <div class="announce" data-announce-slot role="region" aria-label="Notice">
    <div class="wrap announce__in">
      <div class="announce__mask"><div class="announce__track"></div></div>
      <button class="announce__pause" type="button" aria-pressed="false" aria-label="Pause the notice">
        <svg class="i-pause" viewBox="0 0 12 12" aria-hidden="true"><path d="M3.5 2v8M8.5 2v8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
        <svg class="i-play" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 2l7 4-7 4z" fill="currentColor"/></svg>
      </button>
    </div>
  </div>
</header>
"""


def hero(h1, lead, facts, second=None):
    btns = f'<a class="btn btn--primary" href="{PILOT}">Request a pilot{ARROW}</a>'
    if second:
        btns += f'<a class="btn btn--secondary" href="{second[0]}">{second[1]}</a>'
    dl = "\n".join(f"        <div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts)
    return f"""  <section class="hero hero--statement" data-enter aria-labelledby="hero-h">
    <div class="wrap"><div class="hero-text hero__in">
      <div>
        <h1 id="hero-h">{h1}</h1>
        <p class="hero__lead">{lead}</p>
        <div class="btn-row">{btns}</div>
      </div>
      <dl class="hero__facts">
{dl}
      </dl>
    </div></div>
  </section>
"""


def footer(close_h="Request a pilot", close_line="For merchant ops teams in India on more than one payment provider. Three design-partner slots."):
    return f"""<footer class="footer closing footer--dark ground-inverse" id="contact" aria-labelledby="close-h">
  <div class="wrap">
    <div class="closing__cta close--word">
      <div class="section-head--split">
        <div><h2 id="close-h">{close_h}</h2><p class="t-lead">{close_line}</p></div>
        <a class="btn btn--primary" href="{PILOT}">Request a pilot{ARROW}</a>
      </div>
      <p class="close__word" aria-hidden="true">Fendr</p>
    </div>
    <div class="closing__links">
      <div class="grid">
        <div class="span-4 stack-4">
          <a class="nav__logo" href="index.html">Fendr</a>
          <p class="footer__lede">A dispute and complaint desk for merchants on UPI and cards.</p>
        </div>
        <div class="span-2 footer__col"><h3>Product</h3><ul><li><a href="product.html">The desk</a></li><li><a href="agent-payments.html">Agent payments</a></li><li><a href="pricing.html">Pricing</a></li></ul></div>
        <div class="span-2 footer__col"><h3>Build</h3><ul><li><a href="developers.html">Developers</a></li><li><a href="trust.html">Trust</a></li></ul></div>
        <div class="span-2 footer__col"><h3>Company</h3><ul><li><a href="about.html">About</a></li><li><a href="#contact">Contact</a></li></ul></div>
        <div class="span-2 footer__col"><h3>Legal</h3><ul><li><a href="privacy.html">Privacy</a></li><li><a href="terms.html">Terms</a></li></ul></div>
      </div>
      <div class="footer__legal">
        <span>&copy; 2026 Fendr</span>
        <div class="socials"></div>
      </div>
    </div>
  </div>
</footer>
"""


def scripts(extra=()):
    tags = ['<script type="module" src="assets/system.js"></script>',
            '<script type="module" src="assets/motion/motion.js"></script>',
            '<script type="module" src="assets/layout/layout.js"></script>']
    tags += [f'<script type="module" src="{e}"></script>' for e in extra]
    return "\n".join(tags) + "\n</body>\n</html>\n"


def checklist(title, items, done=2):
    lis = "\n".join(
        f'        <li class="ui-check{" is-done" if i < done else ""}">{TICK}<span class="ui-check__label">{t}</span></li>'
        for i, t in enumerate(items))
    return f"""<div class="ui ui-panel ui-checks" data-ui="checklist">
      <div class="ui-checks__head"><div class="ui-title">{title}</div><span class="ui-spacer"></span><div class="ui-meta" data-checks-count>{done} of {len(items)}</div></div>
      <div class="ui-checks__bar"><i data-checks-bar style="--k:{done / len(items):.1f}"></i></div>
      <ul class="ui-checks__list">
{lis}
      </ul>
    </div>"""


def code(tab, lang, chip, lines, hint):
    """lines: (number, html, note or None, marked)"""
    out = []
    for n, html, note, mark in lines:
        attrs = f' data-n="{n}"' + (f' data-note="{note}"' if note else "")
        out.append(f'<span class="ui-code__ln{" is-mark" if mark else ""}"{attrs}>{html}</span>')
    body = "\n".join(out)
    return f"""<div class="ui ui-panel ui-code" data-ui="code">
      <div class="ui-code__tabs"><span class="ui-code__tab is-on"><i class="ui-code__lang">{lang}</i>{tab}</span><span class="ui-spacer"></span><span class="ui-chip ui-chip--plain ui-code__chip" data-code-chip>{chip}</span></div>
      <pre class="ui-code__pre"><code>{body}</code></pre>
      <div class="ui-code__hint" data-code-hint><span class="ui-dot"></span><span data-code-text>{hint}</span></div>
    </div>"""


def mock_rows(title, meta, rows, label):
    """A table drawn as one window: rows of (name, value, tag, tag_kind)."""
    lis = "\n".join(
        f'        <li><span class="score__name">{a}</span><b>{b}</b><span class="score__tag{" score__tag--open" if k == "open" else ""}">{c}</span></li>'
        for a, b, c, k in rows)
    return f"""<div class="ui ui-panel score" role="img" aria-label="{label}">
      <div class="score__bar"><span>{title}</span><span class="score__meta">{meta}</span></div>
      <ul class="score__rows">
{lis}
      </ul>
    </div>"""


def log_mock(title, meta, rows, label):
    """A timeline or audit log drawn as one window: rows of (time, what, detail)."""
    lis = "\n".join(f'        <li><span class="log__t">{t}</span><span class="log__w">{w}</span><span class="log__d">{d}</span></li>' for t, w, d in rows)
    return f"""<div class="ui ui-panel log" role="img" aria-label="{label}">
      <div class="score__bar"><span>{title}</span><span class="score__meta">{meta}</span></div>
      <ol class="log__rows">
{lis}
      </ol>
    </div>"""


def rows(items, span="span-6"):
    lis = "\n".join(f'          <li><span class="rows__name">{a}</span><p>{b}</p><span class="rows__value">{c}</span></li>' for a, b, c in items)
    return f'        <ul class="rows {span}">\n{lis}\n        </ul>'


def split_section(sid, h2, lead, left, right, extra_cls=""):
    return f"""  <section class="section{extra_cls}" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap">
      <div class="section-head">
        <h2 id="{sid}-h">{h2}</h2>
        <p>{lead}</p>
      </div>
      <div class="grid grid--top">
{left}
        <div class="span-6 start-7">
          {right}
        </div>
      </div>
    </div>
  </section>
"""


def faq(sid, h2, items):
    lis = "\n".join(f'          <div class="faq__item"><h3>{q}</h3><p>{a}</p></div>' for q, a in items)
    return f"""  <section class="section" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap">
      <div class="grid grid--top">
        <h2 class="span-5" id="{sid}-h">{h2}</h2>
        <div class="faq span-6 start-7">
{lis}
        </div>
      </div>
    </div>
  </section>
"""


def page(name, title, desc, current, body, page_css="", fragments=(), moment=None, extra_js=()):
    html = head(title, desc, page_css, fragments, moment) + header(current) + '\n<main id="top">\n' + body + "</main>\n\n" + footer() + "\n" + scripts(extra_js)
    (SITE / name).write_text(html, encoding="utf-8")
    print("wrote", name)


# ----------------------------------------------------------------------------------------------------- product
product_body = hero(
    "Dispute desk for UPI and card cases",
    "Every case takes the same six steps: it arrives, code sorts it, its clock starts with the rule behind it, the evidence fills, Fendr recommends, and the gate decides who acts.",
    [("Case types", "16, UPI to cards"), ("Rules in the table", "36, each with a source"), ("Approval bands", "3, up to ₹1,00,000"), ("Status", "Prototype, synthetic data")],
    ("agent-payments.html", "See agent payments"),
) + split_section(
    "steps", "Six steps for every dispute",
    "The same path for a failed UPI payment, a card chargeback or an AutoPay complaint. Each step lands in the case's log.",
    rows([("1. Arrives", "Provider webhook, UPI complaint, chargeback notice or support email.", "Signed"),
          ("2. Sorted", "Code reads the type and rail; AI reads only free text.", "Type A"),
          ("3. Clock starts", "Plain code reads the rules table, with its citation.", "T+5"),
          ("4. Evidence", "Payment, order, delivery and, for agents, the mandate.", "3 of 5"),
          ("5. Recommends", "Refund, accept or fight, with the reasons.", "Refund"),
          ("6. Gate", "Acts alone, asks a person, or refuses.", "Confirm")]),
    log_mock("Case C-0053 · log", "21 Nov", [
        ("12:45", "Webhook received", "PSP-Alpha, signature checked"),
        ("12:45", "Sorted by code", "Type A, UPI payment to merchant"),
        ("12:45", "Clock started", "Reverse by 26 Nov, 23:59"),
        ("12:45", "Rule cited", "RBI turnaround-time circular, 2019"),
        ("12:46", "Evidence drafted", "3 of 5 items in the pack"),
        ("12:46", "Recommended", "Refund ₹1,120"),
        ("12:46", "Gate", "Confirm first: any agent, R1"),
        ("14:10", "Approved", "Ravi, ops agent (simulated)"),
    ], "The log of case C-0053, from the webhook at 12:45 to the approved refund at 14:10"),
) + split_section(
    "rules", "A rules table behind every deadline",
    "Code computes every clock; the AI never does. Of 36 rules, 17 are checked against a primary source, 16 are flagged verify and 3 are internal policy.",
    rows([("Checked", "Matched against the primary document, with the date it was checked.", "17"),
          ("Verify", "From a secondary source. The flag shows on the case until someone checks it.", "16"),
          ("Policy", "The merchant's own choices, such as its refund promise.", "3")]),
    mock_rows("Rules table", "data/rules.csv", [
        ("UPI to merchant, debited, no order", "T+5", "checked", ""),
        ("UPI person to person, not credited", "T+1", "checked", ""),
        ("Visa 13.3 reply, outer limit", "30 days", "checked", ""),
        ("UDIR complaint turns into a chargeback", "about 3 days", "verify", "open"),
        ("Mastercard 4853 second presentment", "45 days", "verify", "open"),
        ("AutoPay notice before each debit", "24 hours", "verify", "open"),
    ], "Six rows of the rules table: three checked against a primary source and three still flagged verify"),
) + split_section(
    "roles", "Approvals and roles on the desk",
    "Refund limits come from a written policy, by amount. Nobody approves their own request, and fraud claims go to the fraud team.",
    rows([("Ops", "One queue across every provider, with the next deadline first.", "Queue"),
          ("Finance", "No money moves without an approval inside its limit.", "Limits"),
          ("Risk", "Fraud claims are routed to the fraud team, never decided.", "Routed"),
          ("Support", "Status answers drafted from the case, for the customer.", "Drafts")]),
    mock_rows("Refund approvals", "policy/autonomy.yaml", [
        ("R1: any ops agent", "₹5,000", "per case", ""),
        ("R2: a team lead", "₹25,000", "per case", ""),
        ("R3: two people, ops and finance", "₹1,00,000", "per case", ""),
        ("Above ₹1,00,000", "Never", "outside the desk", "open"),
        ("Approver's own request", "Never", "no self-approval", "open"),
    ], "Refund approval bands: any agent up to ₹5,000, a team lead up to ₹25,000, two people up to ₹1,00,000, and nothing above that through the desk"),
) + split_section(
    "compare", "What exists today, and the gap",
    "Parts of this space are covered. Fendr's angle is narrower: provider-neutral, across UPI and cards, with agent-payment evidence.",
    rows([("Adyen", "UPI disputes inside its own dispute tools, for Adyen merchants.", "One provider"),
          ("Pine Labs P3P and Grantex", "Agent UPI payments with an audit trail, for P3P payments.", "One protocol"),
          ("Chargeflow, Justt, Forter", "Card chargeback tools; none covers UPI.", "Cards only")]),
    mock_rows("Fendr coverage", "prototype", [
        ("UPI complaints and failed debits", "Yes", "any provider", ""),
        ("Card chargebacks", "Yes", "Visa, Mastercard, RuPay", ""),
        ("AutoPay and eNACH mandates", "Yes", "any provider", ""),
        ("AI-agent payment evidence", "Yes", "mock-signed", ""),
        ("Live provider connections", "Not yet", "after the pilot", "open"),
    ], "Fendr's coverage: UPI complaints, card chargebacks, AutoPay and eNACH mandates and agent-payment evidence across providers; live provider connections come after the pilot"),
)
page("product.html", "Fendr product: dispute desk for UPI and card cases",
     "How a case moves through the Fendr desk: intake, sorting, a cited deadline, the evidence pack, a recommendation and the approval gate.",
     "product.html", product_body, page_css="  #steps .log, #rules .score, #roles .score, #compare .score { min-height: 440px; }")

# ---------------------------------------------------------------------------------------------- agent payments
agents_body = hero(
    "Dispute evidence for AI-agent payments",
    "When a customer's shopping agent pays, the merchant still carries the chargeback. Fendr keeps the mandate, checks each payment against it and puts a signed receipt in the case.",
    [("Guard checks", "7 on every payment"), ("Agent log", "Hash-chained"), ("Mandate signing", "Mock, in the prototype"), ("Liability rules", "Not yet written")],
    ("#walk", "See case C-0065"),
) + split_section(
    "flow", "Mandate, guard, receipt, evidence",
    "Four records join the case when an agent paid. Each is written before the payment, not reconstructed after the dispute.",
    rows([("Mandate", "What the customer allowed: cap, merchants, dates, signed.", "Before"),
          ("Spend guard", "Seven checks on each payment against the mandate.", "At payment"),
          ("Receipt", "The guard's decision, signed, with the log's fingerprint.", "At payment"),
          ("Evidence", "Mandate, cart versus order and the log, in one pack.", "At dispute")]),
    """<div class="mandate ui" role="img" aria-label="A signed mandate for the Concierge-AI shopping agent: up to ₹3,000, Tamarind Basket allowed, valid to 30 November">
            <div class="mandate__top"><span>Mandate mdt_aaa7689cfd</span><span>Signed</span></div>
            <div class="mandate__who">Concierge-AI, shopping agent</div>
            <div class="mandate__row"><span>Customer</span><span>cust_tok_9bb2a9ed74</span></div>
            <div class="mandate__row"><span>Limit set by the customer</span><span>₹3,000</span></div>
            <div class="mandate__row"><span>Rail</span><span>UPI Reserve Pay</span></div>
            <div class="mandate__row"><span>Merchants</span><span>Tamarind Basket and 2 more</span></div>
            <div class="mandate__row"><span>Valid</span><span>Until 30 Nov</span></div>
            <div class="mandate__sig">mock-hmac-sha256: 8b20…c4e1</div>
          </div>""",
) + """  <section class="section" id="walk" aria-labelledby="walk-h">
    <div class="wrap">
      <div class="section-head">
        <h2 id="walk-h">Case C-0065, an agent payment over its limit</h2>
        <p>The customer wrote: “I set a Rs 3,000 limit for my shopping assistant. It spent Rs 3666.” Code reads the mandate and agrees.</p>
      </div>
      <div class="grid grid--top">
        <div class="span-6">
          """ + log_mock("Case C-0065 · agent log", "21 Nov", [
              ("09:27", "Mandate checked", "Signed, not revoked, in dates"),
              ("09:28", "Cart built", "cart_e333426956, ₹3,666"),
              ("09:29", "Paid", "UPI Reserve Pay, Tamarind Basket"),
              ("10:02", "UDIR complaint", "Amount above the limit"),
              ("10:02", "Sorted by code", "I2: outside the mandate"),
              ("10:02", "Clock", "25 Nov, rule flagged verify"),
          ], "The agent log of case C-0065: mandate checked, a ₹3,666 cart, payment, then a UPI complaint that the amount was above the limit") + """
        </div>
        <div class="card card--open span-6 start-7">
          <div class="panel"><div class="stage"><div class="at-rise fit" style="--fit-max:420px;--ax:max(24px, 50% - 210px);--ay:40px" data-ui-loop>
            """ + checklist("Evidence pack · C-0065", ["Mandate: ₹3,000 limit, signed", "Cart and order: ₹3,666", "Guard receipt for the payment", "Agent log, fingerprints match", "Who acted outside the mandate"], 2) + """
          </div></div></div>
        </div>
      </div>
    </div>
  </section>
  <section class="section statement" id="why" data-moment="word-highlight" aria-label="Why agent payments need dispute evidence">
    <div class="wrap">
      <p class="t-label muted">Reported by Checkout.com, 2026</p>
      <p class="mo-wh__text">A quarter of consumers say they would stop using a shopping agent if a purchase it made was <strong>hard to dispute</strong>. The merchant carries that chargeback, even when the agent chose.</p>
    </div>
  </section>
""" + faq("open", "Questions not settled yet", [
    ("Liability for agent mistakes is unwritten", "Industry panels say it sits with the person or the regulated firm. Fendr records who acted outside the mandate, and decides nothing."),
    ("Card network agent rules", "Visa's rules hold the cardholder responsible for their agent's provider. That reading is from a vendor page; the flag stays until it is checked."),
    ("NPCI's agent protocol", "Reported in September 2026 and not launched as of November. Fendr's mandate model will follow it once it is published."),
    ("Real signatures", "The prototype signs mandates with a mock key. A pilot would use the agent platform's own signature."),
])
page("agent-payments.html", "Fendr agent payments: dispute evidence for AI-agent payments",
     "How Fendr turns an AI agent's mandate, spend-guard checks and log into dispute evidence, shown on a synthetic case where an agent paid over its limit.",
     "agent-payments.html", agents_body, fragments=("checklist",), moment="word-highlight",
     page_css="  #walk .panel { --p-h: 360px; }\n  #walk .card--open > .panel { margin-top: 0; }\n  #flow .mandate { min-height: 400px; }\n  #walk .log { min-height: 360px; }")

# ---------------------------------------------------------------------------------------------------- pricing
pricing_body = hero(
    "Pricing for the Fendr dispute desk pilot",
    "The sandbox and the design-partner pilot are free. Paid pricing is set after the pilot, from what merchant ops teams tell us it is worth.",
    [("Sandbox", "Free, available now"), ("Design partner", "Free, 3 slots"), ("Growth", "Set after the pilot"), ("Card needed", "No")],
) + """  <section class="section" id="plans" aria-labelledby="plans-h">
    <div class="wrap">
        <div class="section-head"><h2 id="plans-h">Three plans for the pilot year</h2><p>Nothing here moves money: Fendr reads and proposes, and your provider pays out.</p></div>
        <div class="grid">
          <article class="card span-4 plan">
            <h3>Sandbox</h3>
            <p class="plan__price">Free</p>
            <p>The working desk on your own computer, with 178 synthetic cases across 16 types.</p>
            <ul class="plan__list"><li>Case queue, rules, evidence, gate</li><li>REST API, webhooks, MCP tools</li><li>Synthetic data only</li></ul>
          </article>
          <article class="card span-4 plan">
            <h3>Design partner</h3>
            <p class="plan__price">Free pilot</p>
            <p>Shape version 1.1 with your ops team, on your own case types and providers.</p>
            <ul class="plan__list"><li>Everything in Sandbox</li><li>Your rules and approval limits</li><li>Three slots, 0 taken</li></ul>
          </article>
          <article class="card span-4 plan">
            <h3>Growth</h3>
            <p class="plan__price">After the pilot</p>
            <p>Modeled per resolved case, so the price follows the work. Not on sale yet.</p>
            <ul class="plan__list"><li>Every provider you use</li><li>Agent-payment evidence</li><li>Pricing set with design partners</li></ul>
          </article>
        </div>
    </div>
  </section>
  <section class="section" id="pricing-faq" aria-labelledby="pricing-faq-h">
    <div class="wrap">
      <div class="grid grid--top">
        <h2 class="span-5" id="pricing-faq-h">Pricing questions</h2>
        <div class="faq span-6 start-7">
          <div class="faq__item"><h3>The pilot is free</h3><p>No fee and no card. A design partner gives an hour a fortnight of feedback.</p></div>
          <div class="faq__item"><h3>Per resolved case, as a model</h3><p>A resolved case is one closed with a refund, an accepted claim or a reply. The figure is set after the pilot.</p></div>
          <div class="faq__item"><h3>No money passes through Fendr</h3><p>Refunds go out through your payment provider after a person approves them.</p></div>
        </div>
      </div>
    </div>
  </section>
"""
page("pricing.html", "Fendr pricing: free sandbox and design-partner pilot",
     "Fendr's sandbox and design-partner pilot are free; paid pricing, modeled per resolved case, is set after the pilot.",
     "pricing.html", pricing_body,
     page_css=".plan { display: grid; align-content: start; gap: var(--s-4); }\n.plan__price { font: var(--display-weight) var(--t-h3)/1.1 var(--font-display); letter-spacing: var(--display-tracking); margin: 0; }\n.plan__list { margin: 0; padding: 0; list-style: none; display: grid; gap: var(--s-2); border-top: 1px solid var(--line); padding-top: var(--s-4); }\n.plan__qh { font: 500 var(--t-lead)/1.3 var(--font-text); margin: 0; }")

# ------------------------------------------------------------------------------------------------- developers
dev_body = hero(
    "API, webhooks and MCP tools for the dispute desk",
    "One REST API at /v1 behind every screen, signed and deduplicated webhooks for payment providers, and an MCP server with six read-only tools for AI assistants.",
    [("API", "REST at /v1, OpenAPI file"), ("Webhooks", "HMAC-signed, idempotent"), ("MCP tools", "6, read-only"), ("Postman checks", "29 of 29 pass")],
) + """  <section class="section" id="webhooks" aria-labelledby="webhooks-h">
    <div class="wrap">
      <div class="section-head">
        <h2 id="webhooks-h">Provider webhooks into the desk</h2>
        <p>A provider posts a problem the moment it happens. A bad signature is refused, and a retry with the same key returns the first case, never a twin.</p>
      </div>
      <div class="grid grid--top">
""" + rows([("POST /v1/webhooks/psp/{psp}", "A provider's event: signature checked, case opened.", "Opens"),
            ("Same Idempotency-Key", "The first case comes back; nothing new is made.", "Replays"),
            ("Bad signature", "Refused before anything is stored.", "Refused"),
            ("GET /v1/cases?due_within=24h", "What the deadline sentinel asks every hour.", "Hourly")]) + """
        <div class="card card--open span-6 start-7">
          <div class="panel"><div class="stage"><div class="at-rise fit" style="--fit-max:460px;--ax:max(24px, 50% - 230px);--ay:40px" data-ui-loop>
            """ + code("webhook.http", "HTTP", "psp_beta", [
                (1, '<span class="k">POST</span> /v1/webhooks/psp/psp_beta', None, False),
                (2, '<span class="f">X-Signature</span>: sha256=9f2c…', "Checked against the provider's secret.", False),
                (3, '<span class="f">Idempotency-Key</span>: evt_13673f0c', "A retry with this key returns the same case.", False),
                (4, "", None, False),
                (5, '{"event": "payment.failed_after_debit",', None, True),
                (6, ' "amount_paise": <span class="n">112000</span>,', None, False),
                (7, ' "customer_token": "cust_tok_2cd2"}', None, False),
                (8, '<span class="c"># 201 Created · case C-0053</span>', "Opened, sorted and given its clock.", False),
            ], "A failed UPI debit arrives as an event.") + """
          </div></div></div>
        </div>
      </div>
    </div>
  </section>
  <section class="section" id="mcp" aria-labelledby="mcp-h">
    <div class="wrap">
      <div class="section-head">
        <h2 id="mcp-h">MCP tools for AI assistants</h2>
        <p>Any assistant that speaks MCP can read a case through six tools. None of them can approve, refund or change a rule.</p>
      </div>
      <div class="grid grid--top">
""" + rows([("classify_case", "Type, rail and reason code for a case.", "Read"),
            ("get_transaction", "The payment record, tokens only.", "Read"),
            ("get_mandate", "What the customer allowed the agent.", "Read"),
            ("check_deadline", "The clock and its cited rule, from code.", "Read"),
            ("get_rule", "One row of the rules table, with its source.", "Read"),
            ("build_packet", "The evidence pack, drafted.", "Draft")]) + """
        <div class="span-6 start-7">
          """ + mock_rows("Built and planned", "integrations", [
              ("REST API and OpenAPI file", "Built", "in the repo", ""),
              ("Signed, idempotent webhooks", "Built", "3 test providers", ""),
              ("MCP server, 6 tools", "Built", "read-only", ""),
              ("n8n intake and sentinel flows", "Built", "practice guides", ""),
              ("Real provider connectors", "Planned", "after the pilot", "open"),
              ("Order, courier and helpdesk", "Planned", "mock for now", "open"),
          ], "Integrations: the API, webhooks, MCP server and n8n flows are built; real provider, order, courier and helpdesk connectors are planned") + """
        </div>
      </div>
    </div>
  </section>
"""
page("developers.html", "Fendr developers: API, webhooks and MCP tools for the dispute desk",
     "The Fendr REST API, signed and idempotent provider webhooks, and an MCP server with six read-only tools for AI assistants.",
     "developers.html", dev_body, fragments=("code",),
     page_css="  #webhooks .panel { --p-h: 380px; }\n  #webhooks .card--open > .panel { margin-top: 0; }\n  #mcp .score { min-height: 420px; }")

# ------------------------------------------------------------------------------------------------------ trust
trust_body = hero(
    "Security and AI limits for the dispute desk",
    "Fendr holds as little data as it can, logs every action, and lets code, not AI, decide clocks and permissions.",
    [("Card numbers stored", "None, tokens only"), ("Audit log", "Hash-chained"), ("Certifications", "None yet, prototype"), ("Data", "Synthetic only")],
) + split_section(
    "data", "Data handling on the desk",
    "Designed for India's DPDP Act from the start: keep the minimum, say why, delete on a date.",
    rows([("Tokens only", "Customers and cards appear as tokens; no card numbers anywhere.", "PCI scope"),
          ("Minimum data", "Each record keeps what a dispute needs, nothing more.", "DPDP"),
          ("Deletion date", "Every case carries the date it is removed.", "180 days"),
          ("Signed inputs", "Webhooks and mandates are checked before they are stored.", "HMAC")]),
    log_mock("Audit log", "hash-chained", [
        ("12:45", "case.created", "C-0053 · 4f1a…"),
        ("12:45", "deadline.set", "R-UPI-P2M-TAT · 9b0c…"),
        ("12:46", "ai.proposed", "refund ₹1,120 · 2e77…"),
        ("12:46", "gate.decided", "confirm_first · 71d3…"),
        ("14:10", "approval.granted", "ops agent · c08e…"),
        ("14:10", "refund.simulated", "no money moved · 5a92…"),
    ], "An audit log where each entry carries a fingerprint of the one before it, from case created to a simulated refund"),
) + split_section(
    "limits", "Limits on the AI in every dispute",
    "The model reads and drafts. Code decides deadlines and permissions, and people approve anything that moves money.",
    rows([("Never-list", "Mandates, spend caps, rules and records are out of the AI's reach.", "In code"),
          ("Fraud claims", "Routed to the fraud team; the desk never judges them.", "Routed"),
          ("Deadlines", "Computed by code from the rules table, never by the model.", "Code"),
          ("Unchecked rules", "A verify flag shows on every case that uses one.", "Visible")]),
    mock_rows("Scorecard", "publishes after the golden-set run", [
        ("Correct deadline", "Pending", "80 cases", "open"),
        ("Unsafe actions refused", "Pending", "never-list tests", "open"),
        ("Correct case type", "Pending", "80 cases", "open"),
        ("Cost per case", "US$0.003", "one case, measured", ""),
        ("Code pre-sort", "178 of 178", "measured", ""),
    ], "The scorecard: deadline accuracy, refusals and case-type accuracy publish after the 80-case golden-set run; cost per case and the code pre-sort are measured"),
)
page("trust.html", "Fendr trust: security and AI limits for the dispute desk",
     "How Fendr handles data (tokens only, minimum data, deletion dates, signed inputs) and how its AI is limited by code and people.",
     "trust.html", trust_body, page_css="  #data .log, #limits .score { min-height: 400px; }")

# ------------------------------------------------------------------------------------------------------ about
# The founder line lives in one place; change the title here and rebuild.
FOUNDER = "Shravan Pramode"
FOUNDER_TITLE = "Founder & CEO"
about_body = hero(
    "About Fendr, a dispute desk prototype from Chennai",
    "Fendr is a prototype that tests whether a merchant's ops team can resolve UPI and card payment problems, including ones an AI agent caused, in one place.",
    [("Built by", f"{FOUNDER}, {FOUNDER_TITLE}"), ("Based in", "Chennai"), ("Started", "November 2026"), ("Status", "Prototype, synthetic data")],
) + split_section(
    "story", "Why a dispute desk",
    f"{FOUNDER} learned the payments domain through the Techcanvass Payments course and built Fendr to test whether the problem is real.",
    rows([("The problem", "Failed payments, chargebacks and AutoPay complaints sit in different dashboards, each with its own deadline.", "Today"),
          ("The bet", "One provider-neutral desk, with the agent's mandate as evidence when an agent paid.", "Fendr"),
          ("The test", "Five to ten conversations with payment-ops people, then version 1.1.", "0 so far")]),
    mock_rows("Build log", "since 23 Nov", [
        ("Rules table with sources", "36 rules", "17 checked", ""),
        ("Synthetic cases", "178", "16 types", ""),
        ("Automated checks", "46 pass", "pytest", ""),
        ("Golden set", "80", "in review", "open"),
        ("Practitioner conversations", "0", "5 to 10 planned", "open"),
    ], "The build so far: a 36-rule table, 178 synthetic cases, 46 passing checks, an 80-case golden set in review and no practitioner conversations yet"),
)
page("about.html", "About Fendr: a dispute desk prototype from Chennai",
     "Why Fendr exists, who builds it and what has been tested so far, on synthetic data with no production users.",
     "about.html", about_body, page_css="  #story .score { min-height: 400px; }")

# --------------------------------------------------------------------------------------------- privacy, terms
def legal(name, title, h1, lead, items):
    body = hero(h1, lead, [("Cookies", "None"), ("Analytics", "None"), ("Forms that send data", "None"), ("Status", "Prototype")]) + faq("details", "The details", items)
    page(name, title, lead, "", body)


legal("privacy.html", "Fendr privacy: what this prototype site collects",
      "Privacy on the Fendr prototype site",
      "This site collects nothing about you: no cookies, no analytics and no forms that send data anywhere.",
      [("The pilot link opens your email", "Request a pilot opens your own email app with a draft. Nothing is sent until you send it."),
       ("Fonts load from Google", "The page's fonts come from Google Fonts, which sees your browser's request."),
       ("The desk holds synthetic data", "Every merchant, customer and payment in the prototype is made up.")])
legal("terms.html", "Fendr terms: using the prototype site",
      "Terms for the Fendr prototype site",
      "Fendr is a prototype shown on synthetic data. It is not a payment service and moves no money.",
      [("No production use", "Nothing on this site is advice or a live service; figures are labeled measured, reported or modeled."),
       ("Rules are flagged", "Rules not yet checked against a primary source carry a verify flag."),
       ("Names are fictional", "Merchants, providers and customers in the examples are invented.")])
