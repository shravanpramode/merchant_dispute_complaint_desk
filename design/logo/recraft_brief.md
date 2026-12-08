# Fendr logo and brand kit: a Recraft brief

Written 7 Dec 2026; Steps E and F rewritten 8 Dec 2026 for the finished logo. Recraft facts were checked on recraft.ai and its docs on that date; prices and features change, so recheck the pricing page before you pay.

Rough sketches of the six directions: open `design/logo/merchant_f_sketches.html` in a browser.

---

## 1. What Recraft can and can't give you

| You asked for | Recraft gives it? | How |
|---|---|---|
| Logo | Yes | **Logo Maker** (recraft.ai/logo): answer questions, pick from 24 styles or upload references, get 4 directions, refine, see them on mockups, download as **SVG** (a vector file that stays sharp at any size). |
| Colors | Yes, but Fendr's are already decided | They're fixed in `design/brand/fendr_brand_system.md`. Save them in Recraft as a palette from exact hex codes, and tell the Design Agent to use only those (Step E). |
| Typography | Partly, and Fendr's is already decided | Funnel Display, Funnel Sans and DM Mono, so tell the Design Agent not to pick new fonts. The font files themselves come from wherever the font lives (usually Google Fonts, which are free). Check each font's license before using it. |
| Icons | Yes | The Design Agent makes icons in the kit's style. You can ask for more later from the same saved **Design Kit**. |
| App icon, hero image, social post, merch | Yes | Part of the Design Agent's set of "around 12 assets". |

**Plan and ownership (the important part):**
- **Free plan:** Recraft owns the images, they're shown publicly in its gallery, and you can't use them commercially. **Don't make your final logo on the free plan.**
- **Paid plans:** you own what you make while subscribed, with commercial rights, and you keep them after you cancel.
- The Design Agent is for subscribers only and uses credits. Recraft says a full project "can add up".
- Prices from Recraft's docs: Basic is $12 a month for 1,000 credits. Pro is $20 a month for 2,000 credits.
- **My pick:** one month of **Pro at 2,000 credits ($20)**, because you want the Design Agent's full kit and not just a logo. Top-up credits (sold in packs of 200 or more) never expire, if you run short.
- Cancel from "Manage subscription" before the month renews. Download every file before then.

---

## 2. What's wrong with the two logos you have (and what's right)

Both are clean and would pass as a real company's logo. That's the problem: they could be any company's logo.

**Logo 1 (two slanted bars):**
- Good: simple, and works at 16 px.
- Weak: a forward slant says "fast". Fendr's promise isn't speed; it's "steady, on time, with proof".
- Weak: nothing in it says "merchant" or "dispute".

**Logo 2 (3D block F):**
- Weak: full 3D falls apart at small sizes (the browser tab, the WhatsApp picture, a PDF letterhead).
- Weak: it can't be printed in one color, such as a rubber stamp or a black-and-white invoice.
- Weak: isometric cubes read as crypto, storage or construction.

**Both:**
- Bright blue plus navy. Blue and purple are among the most common colors for Indian payment brands, so it blends in.
- The website today is charcoal, sand and sage green. Pick one direction for both: the logo follows the site, or the site changes to the logo's colors. I can switch the site either way, since the colors sit in one place in the code.

**What to keep:** the heavy, rounded, geometric shapes and the lowercase "fendr" wordmark. Those feel modern and calm.

**About "3D-like":** get depth from **one fold or one darker face**, not a full 3D object. It still looks crafted, and it still works flat and at 16 px.

---

## 3. Making "merchants" show up in the F

Fendr is for merchants' ops teams, not shoppers. The mark can say that in three ways (see the sketches):

1. **The F is a business.** In **Shop awning (2)** the top arm is a shopfront awning: the strongest "merchant" signal. Risk: it can read as a shop rather than software, so keep it geometric and pair it with a sharp wordmark.
2. **The F is a merchant's document.** In **Receipt F (3)** the F is cut from a receipt, with a torn edge and one folded corner. Receipts are a seller's proof, and proof is what Fendr assembles. It also gives your "3D but minimal" wish.
3. **The F tells the product's story.** A one-sentence explanation is the test. Each one fits in a sentence:
   - **Two rails, one desk (1):** "The two arms are UPI and cards; the upright is the desk where their problems meet."
   - **Fender (4):** a boat fender protects a ship's side at the dock; Fendr protects the merchant's side.
   - **The catch (5):** the lower arm catches the one payment that snagged.

**Avoid** these clichés, which every payments or legal brand already uses: shield, padlock, shopping cart, shopping bag, coins, rupee sign, handshake, gavel, scales of justice, checkmark, speed lines.

**My recommendation:** try **Receipt F (3)** and **Two rails (1)** first, then **Shop awning (2)**.
- Receipt F says "merchant" and "evidence" at once, and gives the fold you wanted.
- Two rails has the best one-line story.
- **The catch (5)** reads like a letter "P" at small sizes (you can see it in the sketches), so it's lower on the list.

---

## 4. Step by step in Recraft

### Step A: Logo Maker (quick round, about 30 minutes)

1. Go to recraft.ai/logo after subscribing.
2. **Brand name:** `fendr`
3. **Description** (paste as is):
   > Fendr is a dispute and complaint desk for merchants' payment-operations teams in India. It puts UPI complaints, card chargebacks and AutoPay disputes from every payment provider into one queue, each with its legal deadline and an evidence pack. It is for merchants only, not for shoppers. Personality: calm, precise, trustworthy, firmly on the merchant's side. B2B software.
4. **Logo type:** symbol plus wordmark (Recraft may call it "combination" or "icon and text").
5. **Feel:** pick the closest to professional, minimal and trustworthy. Avoid playful or futuristic.
6. **Style:** a geometric or minimal style from the 24. Or upload references:
   - Logo 1, the sketch sheet, and one shot of the website, so the colors match.
7. Review the 4 directions, refine the best, and use the free mockups to see it on a business card, an office sign and an app icon.
8. Don't download yet. Go to Step B for more control.

### Step B: Studio canvas (focused round, about 1 to 2 hours)

1. Open Recraft Studio, then a new project, then an image frame.
2. **Model:** a vector model. **Style:** type "logo" in the style search. The docs name **Geometric Logo** and **Sharp Drawn Logo**; start with Geometric Logo.
3. **Make the symbol alone first, with no text.** AI lettering can wobble. Set the wordmark separately in Step C.
4. Paste one prompt at a time. Generate, then use **Vary** on the best one.

**Prompt 1: Receipt F**
> minimal geometric logo symbol, a bold letter F cut from a single paper receipt strip, short zigzag torn edge at the bottom of the upright, the top-right corner of the top arm folded over to show a slightly darker underside for a subtle 3D depth, flat vector, solid fills, charcoal #1C1C1C with sage green #8FA68E on the fold, rounded inner corners, centered, plenty of empty space around it, no text, no gradients, no shadows, readable at 16 pixels

**Prompt 2: Two rails, one desk**
> minimal geometric logo symbol, a bold letter F made of one upright bar and two horizontal bars like two payment lanes joining it, the lower bar shorter and ending in a small separate square in sage green #8FA68E as if one item was pulled out of the flow, charcoal #1C1C1C, soft rounded corners, flat vector, no text, no gradients, no speed lines, readable at 16 pixels

**Prompt 3: Shop awning**
> minimal geometric logo symbol, a bold letter F whose top arm is a small shop awning with three soft scallops along its lower edge in sage green #8FA68E, the upright is a shopfront pillar and the lower arm a shop counter in charcoal #1C1C1C, modern software brand, flat vector, no text, no gradients, no shopping bag, no cart, readable at 16 pixels

**Prompt 4: Fender**
> minimal geometric logo symbol, a bold letter F with a rounded capsule-shaped bumper standing beside its upright on the left, like a boat fender protecting a hull, bumper in sage green #8FA68E, F in charcoal #1C1C1C, calm and protective, flat vector, no text, no gradients, no shield, readable at 16 pixels

**Prompt 5: Your Logo 1, upright with one fold**
> minimal geometric logo symbol, a bold upright letter F made of rounded heavy bars, not slanted, each arm has a thin folded underside in a darker shade to give gentle depth like folded paper, charcoal #1C1C1C with sage green #8FA68E folds, flat vector, no text, no gradients, readable at 16 pixels

**To try a blue version anyway:**
- Swap the colors for deep ink blue `#1E2A5A` with sage `#8FA68E`, or charcoal with a teal like `#1F7A6D`.
- Compare them side by side before deciding.

**Add to any prompt if results drift:** `no shield, no padlock, no coins, no rupee sign, no checkmark, no handshake, no isometric cube, no glossy 3D, no gradient`. If Recraft shows a separate "negative prompt" box, put these there instead.

### Step C: The wordmark

1. Put the text in quotes, which Recraft turns into lettering:
   > wordmark "fendr" in lowercase, heavy geometric sans serif with round letter shapes, tight but even letter spacing, charcoal #1C1C1C, flat vector, no symbol
2. Or skip AI lettering: type "fendr" in **Funnel Display** (the website's heading font, free on Google Fonts). That way the logo and the site share one voice. I can do this part for you in code.
3. Put the symbol to the left of the wordmark. The symbol's height should match the "f" and "d" ascenders.

### Step D: Judge before you download (5 tests)

1. **16-pixel test:** shrink it to the size of a browser-tab icon. Is it still clearly an F?
2. **One-color test:** all black on white, then all white on charcoal. Does it survive?
3. **Two-second test:** could a stranger describe it in one short phrase ("an F cut from a receipt")?
4. **Look-alike test:** run it through Google Lens or a reverse image search. If a real company's logo looks close, drop it.
5. **One-sentence test:** can you explain why it looks that way in one sentence?

### Step E: Full brand kit with the Design Agent

**What a "complete brand kit" means for Fendr, and who makes each part:**

| Part | Status | Who makes it |
|---|---|---|
| Logo files (8 versions) | Done in Recraft | You. I check them before Step E (see E1) |
| Colors | Done: `design/brand/fendr_brand_system.md`, `tokens.css` | Already made in code. Recraft must only *use* them |
| Typography | Done: Funnel Display, Funnel Sans, DM Mono | Already decided. Recraft must only *use* them |
| App icon, 12 icons, 4 illustrations, hero visual, social images, slide and cover templates, video cards, guidelines sheet | To make | Recraft Design Agent (this step) |
| Favicon set (16, 32, 48, 180, 512 px), link-preview image with exact text, the brand guidelines web page | To make | Me, in code, from your files (no credits) |

The Design Agent is good at pictures and weak at exact text, because AI lettering can wobble. So for assets with words on them, the prompt tells it to leave the space empty if it can't spell the words exactly. I can then add the real text with the real fonts in code.

**Credits:** I don't know the Design Agent's exact price per run. Note your balance before E3 and after the first run. If one run uses more than about 300 credits, stop and tell me.

#### E1. Get ready (10 minutes)

1. **Put the tweaked logo files in `design/logo/final/` and tell me.** I'll check the six fixes (no stray specks, true-circle dot, thicker tips, transparent and light versions, mono in `#1C1C1C`) before you spend credits on a kit built on them.
2. **Save the palette in Recraft** (Palette, then add colors by hex code), in this order:
   `#1C1C1C`, `#F6F5F0`, `#C8C5BA`, `#8FA68E`, `#617760`, `#394938`, `#A8481A`
   Leave out the status colors (green, ochre, red, violet). They are for product screens only.
3. Have three files ready to upload: the horizontal logo on dark, the horizontal logo on light (transparent), and the icon on its own.

#### E2. Start the Design Agent

1. Open Recraft Studio, then the chat panel (the Design Agent).
2. Upload the three files from E1.
3. Paste the whole master prompt below in one message, without editing.

#### E3. The master prompt (paste all of it)

```
Create a complete brand kit for my product, Fendr. Use the uploaded logo files exactly as they are. Do not redraw, restyle, recolor or reinterpret the logo in any asset.

ABOUT FENDR
Fendr is B2B software: a dispute desk for the payment-operations, risk and support teams of Indian merchants. It puts UPI complaints, card chargebacks and AutoPay mandate disputes from every payment provider into one case queue. Each case opens with its deadline, the rule the deadline comes from, and an evidence pack. It also handles payments made by AI shopping agents, by turning the shopper's mandate into evidence. Users are ops people who work a case queue for hours a day. Buyers are heads of payments and finance leads. It is for merchants, not shoppers.
Personality: calm, precise, steady, auditable, firmly on the merchant's side. It should feel like a well-kept ledger, not a consumer payments app.
Fendr is a prototype. Never show customer counts, results, savings, ratings, testimonials, awards or partner logos.

THE LOGO (fixed, do not change)
An F made of two stacked horizontal bars with angled ends and a solid circle below them. The two bars are two payment rails (UPI and cards). The dot is the one payment that got caught. The wordmark is "Fendr" in a bold, rounded geometric sans.
- On dark backgrounds: mark #F6F5F0, wordmark #8FA68E, on #1C1C1C.
- On light backgrounds: mark #1C1C1C, wordmark #617760, on #F6F5F0.
- One color: all #1C1C1C, or all #FFFFFF.
- Clear space on every side: at least the height of the wordmark's "e".
- Minimum size: 16 px tall for the mark alone, 80 px wide for mark plus wordmark.
- Never stretch, rotate, outline, add shadows or gradients, put it on a busy image, or recolor it.

COLORS (fixed, use only these)
- Paper #F6F5F0: main light background, about 60% of any layout.
- Ink #1C1C1C: text, logo, icons, dark backgrounds, about 30% together with sand.
- Sand #C8C5BA: cards, panels, dividers.
- Sage #8FA68E: brand accent on dark backgrounds. On light backgrounds use sage #617760 for accents and #394938 for text. About 8% of any layout.
- Snag amber #A8481A: the spark. Use it only for the one caught payment or the "fight a dispute" idea, at most one amber element per asset, about 2%.
- Status colors exist in the product (green #1F7A4D refund, ochre #9A6A00 due soon, red #B42318 overdue, violet #5B3FB0 rule not yet verified). Do not use them in brand assets, except inside a product-screen mockup with a word next to each color.
Do not use: blue or purple as a brand color, gradients, neon, glow, an orange-and-green pairing, or saffron, white and green together.

TYPOGRAPHY (fixed)
- Headings: Funnel Display.
- Body text: Funnel Sans.
- Case IDs, amounts, dates and numbers: DM Mono.
- Money in the Indian format (₹1,00,000). Dates like "26 Nov 2026".
- Short, plain sentences. No hype words like "revolutionary", "first", "best" or "AI-powered magic".

STYLE RULES
- Flat vector. Small corner radius (2 to 6 px), thin ink lines, generous empty space. Paper texture only if barely visible.
- Illustrations: fine ink line drawings on paper, like a careful technical sketch, with amber only on the one caught item.
- No photos, no people, no faces, no hands, no stock-style 3D, no glossy or isometric effects.
- No clichés: shields, padlocks, coins, rupee-sign icons, shopping carts or bags, handshakes, gavels, scales of justice, big checkmarks, robots, speed lines, globes, circuit boards, rockets.
- Do not use or imitate any real company's logo, brand, colors or interface: no card networks, banks, NPCI or UPI marks, payment providers, marketplaces or AI companies. Any merchant name shown must be fictional (for example "Kirana Mart" or "Pixel Threads").

ASSETS I NEED (12)
1. App icon, 1024 x 1024: the mark in #F6F5F0, centered on a #1C1C1C square, filling about 60% of it.
2. A set of 12 line icons in one consistent style: 24 x 24 grid, 1.5 px stroke, rounded line ends, ink #1C1C1C, no fills, no color. Subjects: UPI complaint (a chat bubble on a phone), card chargeback (a card with a return arrow), AutoPay mandate (a calendar with a repeat arrow), deadline clock, evidence pack (a folder with stacked papers), approval (a rubber stamp), refund (a return arrow with a receipt), fight a dispute (a flag), fraud routed to a team (an arrow into an inbox tray), AI shopping agent (a cursor with a small four-point spark, not a robot), rules book, audit log (a list with a time stamp).
3. Four square spot illustrations in the ink-line style: (a) a trail of paper receipts, one caught and marked in amber; (b) an evidence pack being put together from an order, a delivery slip and a payment record; (c) a calendar page with a clock counting down to a deadline; (d) a signed mandate card passing from a shopper's AI agent (a cursor with a spark) to a merchant's counter.
4. Website hero visual, 16:9, on #1C1C1C: a calm, abstract queue of document cards moving along two rails, one card marked in amber. Keep the left half empty for a headline. No text.
5. Link-preview image, 1200 x 630, on #1C1C1C: the logo, and the line "Dispute desk for Indian merchants".
6. GitHub social preview, 1280 x 640, on #1C1C1C: the logo, and the line "UPI and card disputes in one desk. Prototype on synthetic data."
7. LinkedIn page banner, 1584 x 396, on #F6F5F0: the logo on the right third, a quiet ink-line rail pattern, and the left part kept calm and empty.
8. LinkedIn post, 1080 x 1080, on #F6F5F0: the line "One desk for UPI complaints, card chargebacks and AutoPay disputes", and a small label "Prototype on synthetic data".
9. Slide templates, 16:9: a title slide on #1C1C1C and a content slide on #F6F5F0, showing logo placement, a heading, body text and a small footer.
10. Case-study cover, A4 portrait, on #F6F5F0: the title "Fendr: case study" and the logo, in ink and sage.
11. Demo video cards, 1920 x 1080, on #1C1C1C: a title card with the logo, and an end card with the line "Built on synthetic data. No production users."
12. Brand guidelines sheet: all logo versions, clear space, minimum sizes, the color palette with hex codes and shares, type samples, the icon set, and a short list of do's and don'ts.

TEXT RULES
Write every line of text exactly as I quoted it, with the same spelling, capitals and punctuation. If you cannot render a line exactly, leave its space empty instead. Do not add any text, slogans or claims of your own. Ask me before adding assets I did not list.
```

#### E4. While it works

1. If it shows several directions, pick the one that looks most like **ink on paper**: calm, plenty of space, the least decoration.
2. Confirm the asset list, and let it build.
3. If it stops before all 12, send:
   ```
   Continue with the remaining assets from my list, in the same style: [names of the missing ones].
   ```
4. If the logo or colors drift, send:
   ```
   Use the uploaded logo file exactly, with no changes. Use only the hex codes from my COLORS section, and replace any other color. Keep everything else.
   ```
5. If the text comes out misspelled, send:
   ```
   Remove all text from assets 5 to 11 and leave the text areas empty. I will add the text myself.
   ```
   I'll then set the real text in code with the right fonts.

#### E5. Check every asset before saving (the kit checklist)

- [ ] The logo is the uploaded one, not redrawn, and it isn't stretched or recolored.
- [ ] Only the kit colors appear. At most one amber element per asset. No blue, purple, gradients or glow.
- [ ] The text is spelled exactly as written, or left empty.
- [ ] No people, faces, robots, shields, padlocks, coins, carts or other clichés.
- [ ] Nothing looks like a real bank's, card network's, NPCI's or payment provider's brand.
- [ ] Nothing claims customers, results or awards. The "Prototype on synthetic data" lines are present.
- [ ] Each icon is still clear at 24 px, and all 12 have the same line weight.
- [ ] The app icon is still clearly an F at 32 px.

#### E6. Save it

Save the result as a **Design Kit** named `Fendr v1`. Later icons and posts can then match it. For example:
```
Using the Fendr v1 kit, make line icons in the same style for: [new subjects].
```

### Step F: Download list (do all of this before the month ends)

Put everything in `design/logo/final/` (logo) and `design/brand/kit/` (everything else), then tell me.

- [ ] **Logo, 8 versions as SVG:** horizontal, stacked, icon and wordmark, each in color on dark, color on light (transparent), all black and all white
- [ ] **Logo PNGs:** icon at 1024 and 512 px; horizontal at 2000 px wide
- [ ] **App icon:** PNG at 1024 px
- [ ] **12 icons:** SVG, one file each, named like `icon-upi-complaint.svg`
- [ ] **4 illustrations:** SVG if offered, otherwise PNG at 2000 px
- [ ] **Hero visual:** PNG at 2560 x 1440
- [ ] **Link preview, GitHub preview, LinkedIn banner and post:** PNG at the sizes in the prompt
- [ ] **Slide templates, case-study cover, video cards:** PNG, plus PDF if offered
- [ ] **Brand guidelines sheet:** PDF or PNG
- [ ] **Screenshot of the saved Design Kit page,** so you have a record after the subscription ends

**What I'll do with them (no credits):**
- Check every file against the E5 checklist.
- Make the favicon set (16, 32, 48, 180 and 512 px, plus SVG).
- Set exact text on any image that came back without it.
- Put the logo into the website (nav, footer, browser-tab icon and the missing link-preview image `share.jpg`).
- Build a brand guidelines page next to the color board.

---

## 5. Is this the right move?

Yes, with a time limit.
- For a portfolio prototype, $20 and one or two evenings is the right size. A designer would cost far more, and people judge the product, the scorecard and the reasoning, not the logo.
- Give it a cap: **two sessions**. If nothing beats "good enough" after that, ship the best one. The 5–10 conversations with payment-ops people matter more for the project.

Three cautions:
1. **Honesty:** in the case study, say the logo was made with Recraft (AI). It fits your "AI-native PM" story anyway.
2. **AI logos and legal protection:** in some countries, purely AI-generated images may get little or no copyright protection. A trademark is a separate thing. None of this matters for a portfolio; get advice before a real launch.
3. **The name:** a packaging startup already uses the name FENDR. "Vendr" (a software company) and "Fender" (guitars) sound close. That's fine for a portfolio prototype. Before any real launch, search India's trademark registry.
