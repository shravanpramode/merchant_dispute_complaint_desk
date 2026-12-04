# Paper trail: the generative drawing on the Fendr site

Made with the method of the `algorithmic-art` skill: write the idea down first, then express it as seeded code.
The code is `site/js/trail.js`. It uses plain canvas instead of p5.js, so the site doesn't carry a 1 MB library
for one drawing. The method is the same: a seeded generator, a noise field and particles.

## The idea

Money moves in lines. Most payments cross their rail and are gone before anyone sees them, the way a receipt is
forgotten. The drawing gives those lines no weight: thin ink strokes that drift a little around their rail and
leave the frame.

A few payments snag: a debit with no order, a chargeback, a mandate debit the customer didn't expect. Only these
take colour, in the amber the desk uses for "fight". Each one leaves its rail on an eased arc and settles into the
stack on the right, in the order it arrived. That stack is the case queue. It never fills up, because cases close
from the bottom about as fast as new ones arrive. The point is the one the product makes: you don't watch the
thousands of payments that work, you hold the few that don't, in order, until they're resolved.

## How the code expresses it

- **Seeded.** `mulberry32(seed)` drives every random choice, so seed 1205 always draws the same picture. The
  seed sits on the element (`data-seed`).
- **Noise, not jitter.** Each stroke reads its height from one smooth noise curve at its own offset, so it wanders
  like a pen line and never shakes.
- **Five rails.** UPI, cards, AutoPay, eNACH and AI agents, labelled in live HTML over the canvas, not baked
  into it.
- **The snag.** About once every 0.9 seconds, code picks one payment in the middle of its run. It turns amber,
  thickens and arcs into the stack.
- **Resolution.** Once the stack holds a few cases, the oldest closes about once a second, so the stack stays
  short.
- **Crisp trails.** Each stroke keeps its last 26 points and is redrawn every frame. There's no fading wash, so
  nothing smears into grey.
- **Calm by default.** Under reduced motion, or when the drawing is off screen, it holds one still frame. A
  pause button sits in its corner.
