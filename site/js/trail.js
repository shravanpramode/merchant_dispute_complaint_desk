/* "Paper trail": the generative drawing in the rails section of the Fendr site.
   Method from the algorithmic-art skill (philosophy first, then seeded code), written in plain canvas
   instead of p5.js so the site carries no 1 MB library. The philosophy: design/art/paper-trail.md.

   What it draws: payments run along five rails as fine ink strokes. A seeded few snag (a failed debit,
   a dispute), turn amber, leave their rail and settle into the case stack on the right, in arrival
   order. The stack clears from the bottom as cases are resolved, so the drawing never fills up.
   Same seed, same drawing. Under reduced motion, or off screen, it holds one still frame. */

const RAILS = 5;
const NAMES = ["UPI", "Cards", "AutoPay", "eNACH", "AI agents"];

function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* smooth 1D value noise, seeded: a gentle wander for each stroke around its rail */
function makeNoise(rand) {
  const table = Float32Array.from({ length: 512 }, () => rand() * 2 - 1);
  return (x) => {
    const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
    const a = table[i & 511], b = table[(i + 1) & 511];
    return a + (b - a) * u;
  };
}

function readColour(el, name, fallback) {
  const v = getComputedStyle(el).getPropertyValue(name).trim();
  return v || fallback;
}

export function mountTrail(frame) {
  const canvas = frame.querySelector("canvas");
  const ctx = canvas.getContext("2d");
  const seed = Number(frame.dataset.seed || 1205);
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const pauseBtn = frame.querySelector(".art-pause");

  let W = 0, H = 0, dpr = 1, rand, noise, parts = [], stack = [], t = 0, running = false, paused = false, raf = 0;
  let ink, ground, snag;
  function colours() { // read again when the site switches between light and dark mode (theme.js)
    ink = readColour(frame, "--ink", "#1c1c1c");
    ground = readColour(frame, "--art-ground", "#c8c5ba");
    snag = readColour(frame, "--art-snag", "#b4531c");
  }
  colours();

  function railY(r) { return H * (0.14 + (r / (RAILS - 1)) * 0.72); }
  const stackX = () => W * 0.88;
  const slot = 11; // px per case in the stack
  const stackCap = () => Math.max(6, Math.floor((H * 0.8) / slot));

  function spawn(p, fresh) {
    p.r = Math.floor(rand() * RAILS);
    p.x = fresh ? rand() * (stackX() - 40) : -rand() * 60;
    p.v = 0.8 + rand() * 1.4;               // speed, px per frame at 60 fps
    p.k = rand() * 400;                      // its own place in the noise
    p.amp = 3 + rand() * 9;                  // how far it wanders off the rail
    p.state = 0;                             // 0 running, 1 snagged and leaving its rail
    p.life = 0;
    p.trail = [];                            // its last points: drawn fresh every frame, so nothing smears
    return p;
  }

  function reset() {
    const box = canvas.getBoundingClientRect();
    dpr = Math.min(2, window.devicePixelRatio || 1);
    W = Math.max(1, box.width); H = Math.max(1, box.height);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    rand = mulberry32(seed); noise = makeNoise(rand);
    const count = Math.round(Math.min(170, Math.max(60, W / 8)));
    parts = Array.from({ length: count }, () => spawn({}, true));
    stack = []; t = 0;
  }

  const TRAIL = 26;
  function step() {
    t += 1;
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = ground; ctx.fillRect(0, 0, W, H);

    // the rails: hairlines
    ctx.strokeStyle = ink; ctx.globalAlpha = 0.22; ctx.lineWidth = 1;
    for (let r = 0; r < RAILS; r++) { const y = Math.round(railY(r)) + 0.5; ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(stackX() - 28, y); ctx.stroke(); }
    ctx.globalAlpha = 1;
    // the rails' names and the stack's, drawn on the ground at the start of each line
    ctx.font = "500 13px " + (getComputedStyle(frame).fontFamily || "sans-serif");
    ctx.fillStyle = ink; ctx.textBaseline = "bottom";
    for (let r = 0; r < RAILS; r++) ctx.fillText(NAMES[r], 16, railY(r) - 8);
    ctx.textAlign = "right"; ctx.textBaseline = "top"; ctx.fillText("Case queue", W - 16, 16); ctx.textAlign = "left";

    // a snag about every 0.9 s: one payment in the middle of its run fails or is disputed
    const cap = stackCap();
    if (t % 54 === 0 && stack.length < cap) {
      const pick = parts.filter((p) => p.state === 0 && p.x > W * 0.3 && p.x < W * 0.62);
      if (pick.length) { const p = pick[Math.floor(rand() * pick.length)]; p.state = 1; p.life = 0; p.sx = p.x; p.sy = p.y; }
    }

    for (const p of parts) {
      if (p.state === 0) {
        p.x += p.v;
        p.y = railY(p.r) + noise(p.k + p.x * 0.006) * p.amp;
        if (p.x > stackX() - 30) { spawn(p, false); continue; }
      } else {
        // it leaves the rail on an eased arc toward the top of the stack
        p.life += 1 / 80;
        const e = 1 - Math.pow(1 - Math.min(1, p.life), 3);
        const tx = stackX() - 14, ty = H * 0.9 - stack.length * slot;
        p.x = p.sx + (tx - p.sx) * e;
        p.y = p.sy + (ty - p.sy) * e * e - Math.sin(e * Math.PI) * 26;
        if (p.life >= 1) { stack.push({ r: p.r }); spawn(p, false); continue; }
      }
      p.trail.push(p.x, p.y);
      if (p.trail.length > TRAIL * 2) p.trail.splice(0, 2);
      const n = p.trail.length / 2;
      if (n < 2) continue;
      ctx.beginPath(); ctx.moveTo(p.trail[0], p.trail[1]);
      for (let i = 1; i < n; i++) ctx.lineTo(p.trail[i * 2], p.trail[i * 2 + 1]);
      if (p.state === 1) { ctx.strokeStyle = snag; ctx.globalAlpha = 1; ctx.lineWidth = 2; }
      else { ctx.strokeStyle = ink; ctx.globalAlpha = 0.5; ctx.lineWidth = 1; }
      ctx.stroke();
      // the payment itself: a small dot at the head of its trail
      ctx.globalAlpha = p.state === 1 ? 1 : 0.85; ctx.fillStyle = p.state === 1 ? snag : ink;
      ctx.beginPath(); ctx.arc(p.x, p.y, p.state === 1 ? 3 : 1.6, 0, Math.PI * 2); ctx.fill();
    }
    ctx.globalAlpha = 1;

    // resolve: once the stack holds a few, the oldest case closes about once a second
    if (stack.length > 6 && t % 50 === 25) stack.shift();

    // the stack: one bar per open case, newest on top
    for (let i = 0; i < stack.length; i++) {
      const y = H * 0.9 - i * slot;
      const w = 30 + ((stack[i].r * 7) % 13);
      ctx.fillStyle = i === stack.length - 1 ? snag : ink;
      ctx.globalAlpha = i === stack.length - 1 ? 1 : 0.8;
      ctx.fillRect(stackX() - 14, y - 3, w, 6);
    }
    ctx.globalAlpha = 1;
  }

  function loop() {
    if (!running || paused) { raf = 0; return; }
    step();
    raf = requestAnimationFrame(loop);
  }
  function start() { if (!raf && !paused && !reduce) { running = true; raf = requestAnimationFrame(loop); } }
  function stop() { running = false; }

  function still() {
    // reduced motion and first paint: run the system forward quietly, then hold that frame
    for (let i = 0; i < 700; i++) step();
  }

  reset(); still();

  if (pauseBtn) {
    if (reduce) pauseBtn.hidden = true;
    pauseBtn.addEventListener("click", () => {
      paused = !paused;
      pauseBtn.setAttribute("aria-pressed", String(paused));
      pauseBtn.setAttribute("aria-label", paused ? "Play the drawing" : "Pause the drawing");
      frame.classList.toggle("is-paused", paused);
      if (!paused) start();
    });
  }

  new IntersectionObserver((entries) => {
    for (const e of entries) (e.isIntersecting ? start : stop)();
  }, { threshold: 0.1 }).observe(frame);

  window.addEventListener("fendr:theme", () => { colours(); if (!running || paused || reduce) { reset(); still(); } });

  let rt = 0;
  new ResizeObserver(() => { clearTimeout(rt); rt = setTimeout(() => { reset(); still(); }, 120); }).observe(canvas);
}

for (const f of document.querySelectorAll("[data-trail]")) mountTrail(f);
