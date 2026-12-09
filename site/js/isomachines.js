/* Fendr feature machines, calm isometric styles (2D canvas, no library).
   The same two machines as js/machines.js (intake hopper, sorter), drawn as quiet isometric drawings in
   five themes, so the look can be chosen side by side:
     line  - hairline drawing on near-white with a faint grid (the drawing style of Signifyd's feature art,
             with Fendr's own machines and colors; nothing is copied from their files)
     clay  - no outlines, soft shading and contact shadows
     ink   - bold ink outlines on paper
     sage  - one brand color in several shades
     night - dark ground, softly glowing payments
   One shape = one payment problem; its shape and color show the rail (circle UPI, tile card, ring AutoPay,
   diamond AI agent). Red is kept for fraud only. Draws only while on screen; one still frame with reduced
   motion. Usage: <div data-iso="intake|sorter" data-theme="line"><canvas></canvas></div> */
(function () {
  "use strict";
  const REDUCE = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const C30 = Math.cos(Math.PI / 6), TAU = Math.PI * 2;
  const rand = (a, b) => a + Math.random() * (b - a);
  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = (t) => t * t * (3 - 2 * t);
  const RAIL = { upi: "#1fa592", card: "#6688ee", autopay: "#c08d14", agent: "#9d86ef" };
  function pick(w) { let r = Math.random() * Object.values(w).reduce((a, b) => a + b, 0); for (const k in w) { r -= w[k]; if (r <= 0) return k; } return Object.keys(w)[0]; }
  function tone(hex, t) { // t > 0 toward white, t < 0 toward black
    const n = parseInt(hex.slice(1), 16), c = [n >> 16 & 255, n >> 8 & 255, n & 255];
    return `rgb(${c.map((v) => Math.round(t > 0 ? v + (255 - v) * t : v * (1 + t))).join(",")})`;
  }

  // ------------------------------------------------------------------ themes
  // face / tint: [top, left (faces +z), right (faces +x)]
  const THEMES = {
    line: { bg: "#fcfbf8", grid: "rgba(28,28,28,.05)", line: "#8d8c86", lw: 0.8, face: ["#ffffff", "#ffffff", "#f5f5f1"],
            tint: ["#eef2ea", "#e8ede3", "#dfe6d8"], slab: null, inner: "#f6f6f2", glass: "rgba(255,255,255,.5)", tube: "#ffffff",
            ball: "flat", shadow: 0, label: "#8d8c86", strong: "#55544f", belt: "#ffffff", mark: "#d6d4cc", red: "#d9553f", beam: "#8fa68e", cardInk: "#d9d7cf" },
    clay: { bg: "#f2efe8", grid: null, line: null, lw: 0, face: ["#ffffff", "#ece8df", "#dad5c9"],
            tint: ["#d6e0d2", "#c2cfbe", "#adbea9"], slab: ["#e8e4da", "#ddd8cc", "#d0cabd"], inner: "#e3dfd5", glass: "rgba(255,255,255,.42)", tube: "rgba(255,255,255,.75)",
            ball: "soft", shadow: 0.13, label: "#8a867c", strong: "#4f4c45", belt: "#d8d3c7", mark: "#c4beb0", red: "#d9553f", beam: "#8fa68e", cardInk: "#d6d2c8" },
    ink:  { bg: "#f6f5f0", grid: null, line: "#1c1c1c", lw: 1.25, face: ["#ffffff", "#f3f1eb", "#e3e0d7"],
            tint: ["#e2eadf", "#d4ded0", "#c3d0bf"], slab: ["#ecebe4", "#e2e0d8", "#d5d2c8"], inner: "#efede6", glass: "rgba(255,255,255,.45)", tube: "#ffffff",
            ball: "ink", shadow: 0, label: "#55544f", strong: "#1c1c1c", belt: "#ffffff", mark: "#bdbab0", red: "#c4402b", beam: "#617760", cardInk: "#c9c6bc" },
    sage: { bg: "#e9eee6", grid: "rgba(57,73,56,.06)", line: "#6f846e", lw: 0.8, face: ["#f6f8f4", "#e3eadf", "#cdd9ca"],
            tint: ["#bccbb8", "#a8baa4", "#93a990"], slab: ["#dde5d9", "#cfdacb", "#c0cebc"], inner: "#e1e8dd", glass: "rgba(255,255,255,.4)", tube: "rgba(255,255,255,.8)",
            ball: "soft", shadow: 0.08, label: "#617760", strong: "#394938", belt: "#f3f6f1", mark: "#bfccbb", red: "#c4402b", beam: "#617760", cardInk: "#cfd9cb" },
    night: { bg: "#1a1a19", grid: "rgba(246,245,240,.035)", line: "rgba(246,245,240,.3)", lw: 0.8, face: ["#2c2c2b", "#252524", "#202020"],
            tint: ["#33402f", "#2c3729", "#252f23"], slab: ["#222221", "#1e1e1d", "#1b1b1a"], inner: "#1f1f1e", glass: "rgba(255,255,255,.035)", tube: "rgba(255,255,255,.04)",
            ball: "glow", shadow: 0, label: "#8e8f8a", strong: "#e5e4df", belt: "#262625", mark: "#3a3a38", red: "#f07b66", beam: "#b1c4b0", cardInk: "#4a4a47" },
  };

  // ------------------------------------------------------------------ the drawing engine
  class Iso {
    constructor(host, theme) {
      this.host = host; this.t = THEMES[theme] || THEMES.line;
      this.cv = host.querySelector("canvas"); this.g = this.cv.getContext("2d");
      this.s = 40; this.ox = 0; this.oy = 0; this.extent = [];
      this.visible = false; this.raf = 0;
      new ResizeObserver(() => { this.fit(); if (!this.raf) this.draw(); }).observe(host);
      new IntersectionObserver((es) => { this.visible = es[0].isIntersecting; if (this.visible) this.play(); }, { threshold: 0.02 }).observe(host);
    }
    fit() {
      const dpr = Math.min(devicePixelRatio || 1, 2), W = Math.max(1, this.host.clientWidth), H = Math.max(1, this.host.clientHeight);
      this.cv.width = Math.round(W * dpr); this.cv.height = Math.round(H * dpr); this.W = W; this.H = H; this.dpr = dpr;
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      for (const [x, y, z] of this.extent) { const X = (x - z) * C30, Y = (x + z) * 0.5 - y; x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); }
      const pad = 0.07;
      this.s = Math.min((W * (1 - 2 * pad)) / (x1 - x0), (H * (1 - 2 * pad)) / (y1 - y0));
      this.ox = W / 2 - ((x0 + x1) / 2) * this.s; this.oy = H / 2 - ((y0 + y1) / 2) * this.s;
    }
    P(x, y, z) { return [this.ox + (x - z) * C30 * this.s, this.oy + ((x + z) * 0.5 - y) * this.s]; }
    path(pts, close = true) { const g = this.g; g.beginPath(); pts.forEach((p, i) => { const [X, Y] = this.P(p[0], p[1], p[2]); i ? g.lineTo(X, Y) : g.moveTo(X, Y); }); if (close) g.closePath(); }
    paint(fill, line = this.t.line, lw = this.t.lw) {
      const g = this.g;
      if (fill) { g.fillStyle = fill; g.fill(); }
      if (line) { g.strokeStyle = line; g.lineWidth = lw; g.lineJoin = "round"; g.lineCap = "round"; g.stroke(); }
    }
    quad(a, b, c, d, fill, line) { this.path([a, b, c, d]); this.paint(fill, line); }
    box(x0, y0, z0, x1, y1, z1, f = this.t.face, line) {
      this.quad([x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1], f[0], line);
      this.quad([x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1], f[2], line);
      this.quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], f[1], line);
    }
    foot(x0, z0, x1, z1, h) { // a soft contact shadow, falling right and back
      const t = this.t; if (!t.shadow) return;
      const k = Math.min(0.7, h * 0.32), g = this.g;
      g.save(); g.filter = `blur(${Math.max(2, this.s * 0.12)}px)`;
      this.path([[x0 + 0.05, 0, z0 + 0.05], [x1 + k, 0, z0 + 0.05], [x1 + k, 0, z1 + k * 0.3], [x0 + 0.05, 0, z1 + k * 0.3]]);
      g.fillStyle = `rgba(40,36,28,${t.shadow})`; g.fill(); g.restore();
    }
    el(x, y, z, r) { const [X, Y] = this.P(x, y, z); return [X, Y, r * this.s * 1.2247, r * this.s * 0.7071]; }
    cylinder(x, z, y0, y1, r, f = this.t.face) {
      const g = this.g, [cx, cy0, rx, ry] = this.el(x, y0, z, r), cy1 = cy0 - (y1 - y0) * this.s;
      const gr = g.createLinearGradient(cx - rx, 0, cx + rx, 0); gr.addColorStop(0, f[1]); gr.addColorStop(1, f[2]);
      g.beginPath(); g.moveTo(cx - rx, cy1); g.lineTo(cx - rx, cy0); g.ellipse(cx, cy0, rx, ry, 0, Math.PI, 0, true);
      g.lineTo(cx + rx, cy1); g.ellipse(cx, cy1, rx, ry, 0, 0, Math.PI, false); g.closePath(); this.paint(gr);
      g.beginPath(); g.ellipse(cx, cy1, rx, ry, 0, 0, TAU); this.paint(f[0]);
    }
    tube(pts, r, pass) { // pass 0: the tube body, pass 1: the glass over what travels inside
      const g = this.g, t = this.t, w = 2 * r * this.s;
      g.save(); g.lineCap = "round"; g.lineJoin = "round";
      this.path(pts, false);
      if (pass === 0) {
        if (t.line) { g.strokeStyle = t.line; g.lineWidth = w + 2 * t.lw; g.stroke(); }
        else { g.strokeStyle = t.face[2]; g.lineWidth = w + 2; g.stroke(); }
        g.strokeStyle = t.tube; g.lineWidth = w; g.stroke();
      } else {
        g.globalAlpha = 0.35; g.strokeStyle = t.tube; g.lineWidth = w; g.stroke();
        g.globalAlpha = 0.9; g.strokeStyle = t.ball === "glow" ? "rgba(255,255,255,.12)" : "rgba(255,255,255,.9)"; g.lineWidth = Math.max(1, w * 0.14);
        g.translate(-w * 0.18, -w * 0.18); this.path(pts, false); g.stroke();
      }
      g.restore();
    }
    text(str, x, y, z, o = {}) {
      const g = this.g, [X, Y] = this.P(x, y, z);
      g.save(); g.font = `${o.weight || 500} ${o.size || 11}px "DM Mono", ui-monospace, monospace`;
      g.fillStyle = o.color || this.t.label; g.textAlign = o.align || "center"; g.textBaseline = "middle";
      g.fillText(str, X + (o.dx || 0), Y + (o.dy || 0)); g.restore();
    }
    shape(kind, x, y, z, R, alpha = 1) {
      const g = this.g, t = this.t, [X, Y] = this.P(x, y, z), r = R * this.s, col = RAIL[kind];
      g.save(); g.globalAlpha = alpha;
      let fill = col;
      if (t.ball === "soft") { const gr = g.createRadialGradient(X - r * 0.35, Y - r * 0.4, r * 0.1, X, Y, r * 1.15); gr.addColorStop(0, tone(col, 0.5)); gr.addColorStop(1, tone(col, -0.1)); fill = gr; }
      if (t.ball === "glow") { g.shadowColor = col; g.shadowBlur = r * 1.8; }
      g.beginPath();
      if (kind === "card") g.roundRect(X - r * 1.05, Y - r * 0.72, r * 2.1, r * 1.44, r * 0.32);
      else if (kind === "agent") { g.moveTo(X, Y - r * 1.15); g.lineTo(X + r, Y); g.lineTo(X, Y + r * 1.15); g.lineTo(X - r, Y); g.closePath(); }
      else if (kind === "autopay") g.arc(X, Y, r * 0.76, 0, TAU);
      else g.arc(X, Y, r, 0, TAU);
      if (kind === "autopay") { g.lineWidth = r * 0.5; g.strokeStyle = fill; g.stroke(); } else { g.fillStyle = fill; g.fill(); }
      if (t.ball === "ink") {
        g.shadowBlur = 0; g.lineWidth = 1.1; g.strokeStyle = t.line;
        if (kind === "autopay") { g.beginPath(); g.arc(X, Y, r * 1.01, 0, TAU); g.stroke(); g.beginPath(); g.arc(X, Y, r * 0.51, 0, TAU); g.stroke(); } else g.stroke();
      }
      g.restore();
    }
    // a case card lying flat; (x, z) its center, y its underside. xmin hides the part still inside a machine.
    card(x, y, z, rail, o = {}) {
      const g = this.g, t = this.t, w = 0.45, d = 0.3, h = 0.07, top = y + h;
      const x0 = Math.max(x - w, o.xmin ?? -1e9), x1 = x + w; if (x1 <= x0) return;
      g.save(); g.globalAlpha = o.alpha ?? 1;
      this.box(x0, y, z - d, x1, top, z + d, t.face);
      const sx = x - w;
      if (sx >= x0 - 1e-6) { this.quad([sx, top, z - d], [sx + 0.13, top, z - d], [sx + 0.13, top, z + d], [sx, top, z + d], o.flag ? t.red : RAIL[rail], null); }
      g.strokeStyle = t.cardInk; g.lineWidth = Math.max(1, this.s * 0.025); g.lineCap = "round";
      [[0.17, 0.78], [0.32, 0.62], [0.47, 0.7]].forEach(([dz, len], i) => {
        const a = Math.max(sx + 0.24, x0 + 0.04), b = sx + 0.24 + len * 0.62; if (b <= a) return;
        this.path([[a, top, z - d + dz], [b, top, z - d + dz]], false); g.lineWidth = i ? Math.max(1, this.s * 0.022) : Math.max(1.2, this.s * 0.035); g.stroke();
      });
      if (o.flag) { // a small red pennant on a pin
        const [X, Y] = this.P(x1 - 0.12, top, z - d + 0.12), hgt = this.s * 0.45;
        g.strokeStyle = t.strong; g.lineWidth = 1.2; g.beginPath(); g.moveTo(X, Y); g.lineTo(X, Y - hgt * (o.flagUp ?? 1)); g.stroke();
        g.fillStyle = t.red; g.beginPath(); const fy = Y - hgt * (o.flagUp ?? 1);
        g.moveTo(X, fy); g.lineTo(X + this.s * 0.3, fy + this.s * 0.09); g.lineTo(X, fy + this.s * 0.18); g.closePath(); g.fill();
      }
      g.restore();
    }
    // an open tray: draw back first, then what is inside, then front
    trayBack(x0, z0, x1, z1, h, f = this.t.face) {
      this.quad([x0, 0.02, z0], [x1, 0.02, z0], [x1, 0.02, z1], [x0, 0.02, z1], this.t.inner, null);
      this.quad([x0, 0, z0], [x1, 0, z0], [x1, h, z0], [x0, h, z0], f[1]);
      this.quad([x0, 0, z0], [x0, 0, z1], [x0, h, z1], [x0, h, z0], f[2]);
    }
    trayFront(x0, z0, x1, z1, h, f = this.t.face, rim) {
      this.quad([x1, 0, z0], [x1, h, z0], [x1, h, z1], [x1, 0, z1], f[2]);
      this.quad([x0, 0, z1], [x1, 0, z1], [x1, h, z1], [x0, h, z1], f[1]);
      this.path([[x0, h, z0], [x1, h, z0], [x1, h, z1], [x0, h, z1]]);
      this.paint(null, rim || this.t.line || this.t.face[2], rim ? Math.max(1.4, this.t.lw * 1.6) : this.t.lw || 1);
    }
    belt(x0, x1, y, z0, z1, off) {
      const t = this.t, g = this.g;
      this.box(x0, y - 0.22, z0, x1, y, z1, [t.belt, t.face[1], t.face[2]]);
      g.save(); g.strokeStyle = t.mark; g.lineWidth = Math.max(1, this.s * 0.025); g.lineCap = "round";
      const gap = 0.32, len = x1 - x0;
      for (let k = 0; k < len / gap; k++) {
        const xm = x0 + ((k * gap + off) % len + len) % len;
        if (xm < x0 + 0.06 || xm > x1 - 0.06) continue;
        this.path([[xm, y, z0 + 0.08], [xm, y, z1 - 0.08]], false); g.stroke();
      }
      g.restore();
      for (const x of [x0 + 0.25, x1 - 0.25]) { // two feet
        this.box(x - 0.06, 0, z1 - 0.12, x + 0.06, y - 0.22, z1 - 0.02);
      }
    }
    grid() {
      const g = this.g; g.save(); g.strokeStyle = this.t.grid; g.lineWidth = 0.7;
      for (let k = -16; k <= 16; k += 0.5) { this.path([[k, 0, -16], [k, 0, 16]], false); g.stroke(); this.path([[-16, 0, k], [16, 0, k]], false); g.stroke(); }
      g.restore();
    }
    draw() {
      const g = this.g; g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      g.fillStyle = this.t.bg; g.fillRect(0, 0, this.W, this.H);
      if (this.t.grid) this.grid();
      if (this.render) this.render();
    }
    run(update, render) {
      this.update = update; this.render = render; this.fit();
      if (REDUCE) { for (let i = 0; i < 60 * 16; i++) update(1 / 60); this.draw(); return; }
      for (let i = 0; i < 60 * 6; i++) update(1 / 60); // start mid-flow, not empty
      this.draw(); this.play();
    }
    play() {
      if (REDUCE || this.raf || !this.update) return;
      let last = performance.now();
      const tick = (now) => {
        if (!this.visible) { this.raf = 0; return; }
        const dt = Math.min(0.05, (now - last) / 1000); last = now;
        this.update(dt); this.draw(); this.raf = requestAnimationFrame(tick);
      };
      this.raf = requestAnimationFrame(tick);
    }
  }

  function catmull(P, n) { // a smooth path through points, evenly resampled by length
    const out = [];
    for (let i = 0; i < P.length - 1; i++) {
      const p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(P.length - 1, i + 2)];
      for (let k = 0; k < n; k++) {
        const t = k / n, t2 = t * t, t3 = t2 * t;
        out.push([0, 1, 2].map((j) => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
      }
    }
    out.push(P[P.length - 1]);
    const L = [0]; for (let i = 1; i < out.length; i++) L.push(L[i - 1] + Math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1], out[i][2] - out[i - 1][2]));
    return { pts: out, len: L[L.length - 1], at(d) { d = clamp(d, 0, L[L.length - 1]); let i = 1; while (i < L.length - 1 && L[i] < d) i++; const u = (d - L[i - 1]) / (L[i] - L[i - 1] || 1); return [0, 1, 2].map((j) => lerp(out[i - 1][j], out[i][j], u)); } };
  }

  // A stack of cards in a tray that empties itself when full
  function stackIn(cx, cz, floor, max, onLand) {
    const S = { cards: [], fading: [], fade: 0 };
    S.top = () => floor + S.cards.length * 0.075;
    S.land = (rail, flag) => { S.cards.push({ rail, flag, dx: rand(-0.05, 0.05), dz: rand(-0.04, 0.04) }); onLand && onLand(); if (S.cards.length >= max) { S.fading = S.cards; S.cards = []; S.fade = 1; } };
    S.update = (dt) => { if (S.fade > 0) { S.fade = Math.max(0, S.fade - dt / 0.8); if (!S.fade) S.fading = []; } };
    S.draw = (iso) => {
      S.fading.forEach((c, i) => iso.card(cx + c.dx, floor + i * 0.075 + (1 - S.fade) * 0.4, cz + c.dz, c.rail, { alpha: S.fade, flag: c.flag, flagUp: 0 }));
      S.cards.forEach((c, i) => iso.card(cx + c.dx, floor + i * 0.075, cz + c.dz, c.rail, { flag: c.flag, flagUp: 0 }));
    };
    return S;
  }

  // ================================================================== machine 1: intake hopper
  function intake(iso) {
    const t = iso.t;
    const H = { x: -1.3, z: -0.7 }, yB = 2.05, yT = 3.45, rB = 0.28, rT = 1.2, BR = 0.17;
    const rWall = (y) => rB + ((rT - rB) * (y - yB)) / (yT - yB), yWall = (r) => yB + ((r - rB) * (yT - yB)) / (rT - rB);
    const PR = { x0: -2.0, x1: -0.65, z0: -1.4, z1: 0.0, y1: 1.45 };
    const BY = 0.7, BX0 = -0.65, BX1 = 2.75, BZ0 = -1.05, BZ1 = -0.35, BZ = -0.7, SPEED = 0.62;
    const TR = { x0: 2.95, x1: 4.05, z0: -1.3, z1: -0.1, h: 0.4 }, TX = (TR.x0 + TR.x1) / 2, TZ = (TR.z0 + TR.z1) / 2;
    const SRC = [-4.2, -1.4, 1.4, 4.2].map((u, i) => { // one row across the back of the picture
      const sx = (-5.4 + u) / 2, sz = (-5.4 - u) / 2, a = Math.atan2(sz - H.z, sx - H.x);
      const mx = H.x + Math.cos(a) * 0.55, mz = H.z + Math.sin(a) * 0.55;
      const path = catmull([[sx, 0.9, sz], [sx, 2.9, sz], [lerp(sx, mx, 0.5), 4.25, lerp(sz, mz, 0.5)], [mx, 4.15, mz], [mx, 3.8, mz]], 14);
      return { sx, sz, path, letter: "ABCD"[i] };
    });
    iso.extent = [];
    for (const s of SRC) iso.extent.push([s.sx - 0.4, 0, s.sz + 0.4], [s.sx + 0.4, 0, s.sz - 0.4], [s.sx, 3.4, s.sz]);
    iso.extent.push([H.x, 4.35, H.z], [PR.x0, 0, PR.z1], [BX1, 0, BZ1], [TR.x1, 0, TR.z1], [TR.x1, 0, TR.z0], [TR.x0, 0, TR.z1 + 0.6]);

    let queue = 112, beltOff = 0, spawnIn = 0.3, printGlow = 0;
    const balls = [], cards = [], pending = [];
    const stack = stackIn(TX, TZ, 0.03, 6, () => queue++);
    function spawn() {
      const src = SRC[(Math.random() * 4) | 0];
      balls.push({ src, rail: pick({ upi: 0.38, card: 0.3, autopay: 0.17, agent: 0.15 }), ph: "pipe", d: 0 });
    }
    function update(dt) {
      beltOff += SPEED * dt; stack.update(dt); printGlow = Math.max(0, printGlow - dt * 1.5);
      spawnIn -= dt; if (spawnIn <= 0) { if (balls.length + pending.length < 7) spawn(); spawnIn = rand(1.1, 1.9); }
      for (let i = balls.length - 1; i >= 0; i--) {
        const b = balls[i];
        if (b.ph === "pipe") {
          b.d += 1.7 * dt; b.p = b.src.path.at(b.d);
          if (b.d >= b.src.path.len) { b.ph = "fall"; b.vy = -0.6; b.p = b.p.slice(); }
        } else if (b.ph === "fall") {
          b.vy -= 7 * dt; b.p[1] += b.vy * dt;
          const dx = b.p[0] - H.x, dz = b.p[2] - H.z, r = Math.hypot(dx, dz);
          if (b.p[1] <= yWall(r) + BR) { b.ph = "spin"; b.a = Math.atan2(dz, dx); b.r0 = r; b.s = 0; b.dur = rand(2.3, 2.9); }
        } else if (b.ph === "spin") {
          b.s = Math.min(1, b.s + dt / b.dur);
          const r = lerp(b.r0, 0.04, Math.pow(b.s, 1.35)); b.a += (0.9 / Math.max(r, 0.3)) * dt * 2.1;
          b.p = [H.x + Math.cos(b.a) * r, Math.max(yWall(r + BR * 0.6) + BR * 0.8, yB), H.z + Math.sin(b.a) * r];
          if (b.s >= 1) { b.ph = "drop"; b.vy = -0.5; }
        } else {
          b.vy -= 7 * dt; b.p[1] += b.vy * dt;
          if (b.p[1] < PR.y1 + 0.1) { balls.splice(i, 1); pending.push(b.rail); }
        }
      }
      const last = cards[cards.length - 1];
      if (pending.length && (!last || last.ph !== "out" || last.x - 0.45 > BX0 + 0.35) && (!last || last.x - 0.45 > BX0 + 0.35 || last.ph === "fall")) {
        cards.push({ rail: pending.shift(), x: BX0 - 0.45, ph: "out" }); printGlow = 1;
      }
      for (let i = cards.length - 1; i >= 0; i--) {
        const c = cards[i];
        if (c.ph === "out") { c.x += SPEED * 1.2 * dt; if (c.x - 0.45 >= BX0) c.ph = "belt"; }
        else if (c.ph === "belt") { c.x += SPEED * dt; if (c.x > BX1 - 0.05) { c.ph = "fall"; c.y = BY; c.vy = 0.9; c.z = BZ; } }
        else {
          c.vy -= 6.5 * dt; c.y += c.vy * dt; const k = Math.min(1, dt * 4); c.x += (TX - c.x) * k; c.z += (TZ - c.z) * k;
          if (c.vy < 0 && c.y <= stack.top()) { stack.land(c.rail); cards.splice(i, 1); }
        }
      }
    }
    function render() {
      // the four providers at the back
      for (const s of SRC) {
        iso.foot(s.sx - 0.38, s.sz - 0.38, s.sx + 0.38, s.sz + 0.38, 0.9);
        iso.box(s.sx - 0.38, 0, s.sz - 0.38, s.sx + 0.38, 0.9, s.sz + 0.38, t.face);
        iso.text(s.letter, s.sx, 0.45, s.sz + 0.38, { color: t.strong, size: 12 });
      }
      // the printer, the neck and the funnel's inside
      iso.foot(PR.x0, PR.z0, PR.x1, PR.z1, PR.y1);
      iso.box(PR.x0, 0, PR.z0, PR.x1, PR.y1, PR.z1, t.tint);
      const [lx, ly] = iso.P(PR.x1, PR.y1 - 0.28, PR.z0 + 0.25);
      iso.g.fillStyle = printGlow > 0.02 ? tone(t.beam, 0.35 - printGlow * 0.35) : t.face[0];
      iso.g.beginPath(); iso.g.ellipse(lx + iso.s * 0.05, ly, iso.s * 0.06, iso.s * 0.1, 0, 0, TAU); iso.g.fill();
      iso.cylinder(H.x, H.z, PR.y1, yB, rB, t.face);
      const [cx, cy0, rx0, ry0] = iso.el(H.x, yB, H.z, rB), [, cy1, rx1, ry1] = iso.el(H.x, yT, H.z, rT), g = iso.g;
      g.beginPath(); g.ellipse(cx, cy1, rx1, ry1, 0, 0, TAU); iso.paint(t.inner);
      // pipes, and the payments travelling in them
      for (const s of SRC) {
        iso.tube(s.path.pts, 0.2, 0);
        for (const b of balls) if (b.src === s && b.ph === "pipe") iso.shape(b.rail, b.p[0], b.p[1], b.p[2], BR);
        iso.tube(s.path.pts, 0.2, 1);
      }
      // inside the funnel (back half first), then the glass front
      const inside = balls.filter((b) => b.ph !== "pipe").sort((a, b) => (a.p[0] + a.p[2]) - (b.p[0] + b.p[2]));
      for (const b of inside) iso.shape(b.rail, b.p[0], b.p[1], b.p[2], BR);
      g.beginPath(); g.moveTo(cx - rx1, cy1); g.lineTo(cx - rx0, cy0); g.ellipse(cx, cy0, rx0, ry0, 0, Math.PI, 0, true);
      g.lineTo(cx + rx1, cy1); g.ellipse(cx, cy1, rx1, ry1, 0, 0, Math.PI, false); g.closePath(); iso.paint(t.glass);
      g.save(); g.globalAlpha = 0.35; g.strokeStyle = t.line || t.face[2]; g.lineWidth = Math.max(0.6, t.lw * 0.8);
      for (let k = 1; k < 6; k++) { const a = (k / 6) * Math.PI; g.beginPath(); g.moveTo(cx + rx1 * Math.cos(a), cy1 + ry1 * Math.sin(a)); g.lineTo(cx + rx0 * Math.cos(a), cy0 + ry0 * Math.sin(a)); g.stroke(); }
      g.restore();
      g.beginPath(); g.ellipse(cx, cy1, rx1, ry1, 0, 0, TAU); iso.paint(null, t.line || t.face[2], Math.max(1.2, (t.lw || 1) * 1.5));
      // belt, cards, the queue tray
      iso.belt(BX0, BX1, BY, BZ0, BZ1, beltOff);
      for (const c of cards) if (c.ph !== "fall") iso.card(c.x, BY, BZ, c.rail, { xmin: BX0 });
      iso.trayBack(TR.x0, TR.z0, TR.x1, TR.z1, TR.h, t.tint);
      stack.draw(iso);
      for (const c of cards) if (c.ph === "fall") iso.card(c.x, c.y, c.z, c.rail);
      iso.trayFront(TR.x0, TR.z0, TR.x1, TR.z1, TR.h, t.tint);
      iso.text(`One queue · ${queue}`, TR.x0, 0, TR.z1, { align: "right", dx: -8, dy: 8, color: t.strong });
    }
    iso.run(update, render);
  }

  // ================================================================== machine 2: sorter
  function sorter(iso) {
    const t = iso.t;
    const BY = 0.7, BX0 = -4.4, BX1 = 3.3, BZ0 = -1.05, BZ1 = -0.35, BZ = -0.7, SPEED = 0.62, SX = -3.4;
    const BINS = [["failed", "Failed", -2.2], ["chargeback", "Chargeback", -0.75], ["mandate", "Mandate", 0.7], ["refund", "Refund late", 2.15]].map(([key, name, c]) => ({
      key, name, c, x0: c - 0.55, x1: c + 0.55, z0: 0.2, z1: 1.3, h: 0.5, push: { z: -1.42, t: 1 },
    }));
    for (const b of BINS) b.stack = stackIn(b.c, 0.75, 0.03, 5, () => b.n++), b.n = 0;
    const RK = { x0: 3.9, x1: 4.95, z0: -1.25, z1: -0.15, h: 0.4 }, RX = (RK.x0 + RK.x1) / 2, RZ = (RK.z0 + RK.z1) / 2;
    let riskN = 0; const risk = stackIn(RX, RZ, 0.03, 4, () => riskN++);
    iso.extent = [[-5.6, 0, -1.4], [-5.6, 1.3, -0.05], [SX, 2.6, -1.3], [BINS[0].x0 - 1.6, 0, 1.3], [4.95, 0, -1.25], [4.95, 0, -0.15], [RK.x0, 0, 0.6], [BINS[3].x1, 0, 1.3], [-0.8, 1, -2.0]];
    const TYPES = { failed: ["upi", "upi", "card"], chargeback: ["card", "card", "agent"], mandate: ["autopay"], refund: ["upi", "card"], fraud: ["card", "upi"] };
    const NAMES = { failed: "Failed payment", chargeback: "Chargeback", mandate: "Mandate complaint", refund: "Refund delayed", fraud: "Fraud claim → risk team" };
    let beltOff = 0, spawnIn = 0.2, glow = 0, reading = "", readT = 0;
    const cards = [];
    function update(dt) {
      beltOff += SPEED * dt; glow = Math.max(0, glow - dt * 1.6); readT -= dt;
      for (const b of BINS) b.stack.update(dt); risk.update(dt);
      spawnIn -= dt;
      const last = cards[cards.length - 1];
      if (spawnIn <= 0 && (!last || last.x - 0.45 > BX0 + 0.9)) {
        const type = pick({ failed: 0.27, chargeback: 0.26, mandate: 0.17, refund: 0.15, fraud: 0.15 }), rails = TYPES[type];
        cards.push({ type, rail: rails[(Math.random() * rails.length) | 0], x: BX0 - 0.45, y: BY, z: BZ, ph: "out" }); spawnIn = rand(1.7, 2.4);
      }
      for (const b of BINS) { const P = b.push; if (P.t < 1) { P.t = Math.min(1, P.t + dt / 1.1); const k = P.t < 0.4 ? ease(P.t / 0.4) : 1 - ease((P.t - 0.4) / 0.6); P.z = lerp(-1.42, -0.42, k); } }
      for (let i = cards.length - 1; i >= 0; i--) {
        const c = cards[i];
        if (c.ph === "out") { c.x += SPEED * 1.2 * dt; if (c.x - 0.45 >= BX0) c.ph = "belt"; }
        else if (c.ph === "belt") {
          c.x += SPEED * dt;
          if (!c.read && c.x >= SX) { c.read = true; glow = 1; reading = NAMES[c.type]; readT = 1.6; if (c.type === "fraud") { c.flag = true; c.flagUp = 0; } }
          if (c.flag && c.flagUp < 1) c.flagUp = Math.min(1, c.flagUp + dt * 3);
          const bin = BINS.find((b) => b.key === c.type);
          if (bin && c.x >= bin.c) { c.ph = "push"; c.bin = bin; bin.push.t = 0; }
          if (c.type === "fraud" && c.x >= BX1 - 0.1) { c.ph = "ramp"; c.u = 0; }
        } else if (c.ph === "push") {
          c.x += SPEED * 0.15 * dt; const front = c.bin.push.z + 0.07 + 0.3; if (c.z < front) c.z = front;
          if (c.z > BZ1 + 0.1) { c.ph = "fall"; c.vy = 0.5; }
        } else if (c.ph === "fall") {
          c.vy -= 6.5 * dt; c.y += c.vy * dt; const k = Math.min(1, dt * 4.5); c.z += (0.75 - c.z) * k; c.x += (c.bin.c - c.x) * k;
          if (c.vy < 0 && c.y <= c.bin.stack.top()) { c.bin.stack.land(c.rail); cards.splice(i, 1); }
        } else if (c.ph === "ramp") {
          c.u = Math.min(1, c.u + dt / 0.7); c.x = lerp(BX1 - 0.1, RK.x0 + 0.1, ease(c.u)); c.y = lerp(BY, RK.h + 0.05, ease(c.u)); c.z = lerp(BZ, RZ, ease(c.u));
          if (c.u >= 1) { c.ph = "drop"; c.vy = 0.3; }
        } else {
          c.vy -= 6.5 * dt; c.y += c.vy * dt; c.x += (RX - c.x) * Math.min(1, dt * 5);
          if (c.vy < 0 && c.y <= risk.top()) { risk.land(c.rail, true); cards.splice(i, 1); }
        }
      }
    }
    function render() {
      const g = iso.g;
      // the hatch cases come out of, the scanner's back leg, the pushers behind the belt
      iso.foot(-5.55, -1.35, -4.4, -0.05, 1.3); iso.box(-5.55, 0, -1.35, -4.4, 1.3, -0.05, t.tint);
      iso.box(SX - 0.09, 0, -1.32, SX + 0.09, 1.95, -1.18, t.face);
      for (const b of BINS) { iso.foot(b.c - 0.3, -2.0, b.c + 0.3, -1.45, 0.95); iso.box(b.c - 0.3, 0.45, -2.0, b.c + 0.3, 0.98, -1.45, t.face); iso.box(b.c - 0.05, 0.42, -1.9, b.c + 0.05, 0.45, -1.55, t.face); }
      iso.belt(BX0, BX1, BY, BZ0, BZ1, beltOff);
      for (const b of BINS) { // rod and plate
        iso.box(b.c - 0.04, 0.8, -1.45, b.c + 0.04, 0.88, b.push.z, t.face);
        iso.box(b.c - 0.4, BY + 0.02, b.push.z, b.c + 0.4, BY + 0.26, b.push.z + 0.07, t.tint);
      }
      for (const c of cards) if (c.ph === "out" || c.ph === "belt" || c.ph === "push") iso.card(c.x, BY, c.z, c.rail, { xmin: c.ph === "out" ? BX0 : undefined, flag: c.flag, flagUp: c.flagUp });
      // scanner: the reading light, then the front leg and the beam over the belt
      if (glow > 0.01) {
        g.save(); g.globalAlpha = glow * (t.ball === "glow" ? 0.4 : 0.28);
        iso.quad([SX, BY, -1.2], [SX, BY, -0.2], [SX, 1.85, -0.2], [SX, 1.85, -1.2], t.beam, null); g.restore();
      }
      iso.box(SX - 0.09, 0, -0.22, SX + 0.09, 1.95, -0.08, t.face);
      iso.box(SX - 0.14, 1.95, -1.32, SX + 0.14, 2.15, -0.08, t.tint);
      if (readT > 0) iso.text(reading, SX, 2.15, -0.7, { dy: -iso.s * 0.42, color: t.strong, size: 11 });
      // bins, with the cards falling into them
      for (const b of BINS) {
        iso.foot(b.x0, b.z0, b.x1, b.z1, b.h); iso.trayBack(b.x0, b.z0, b.x1, b.z1, b.h, t.face);
        b.stack.draw(iso);
        for (const c of cards) if (c.ph === "fall" && c.bin === b) iso.card(c.x, c.y, c.z, c.rail);
        iso.trayFront(b.x0, b.z0, b.x1, b.z1, b.h, t.face);
        iso.text(`${b.name} ${b.n}`, b.x0, 0, b.z1, { align: "right", dx: -7, dy: 6 });
      }
      // the ramp and the risk team's tray
      iso.quad([BX1, BY, BZ0], [RK.x0 + 0.1, RK.h, BZ0], [RK.x0 + 0.1, RK.h, BZ1], [BX1, BY, BZ1], t.face[0]);
      iso.trayBack(RK.x0, RK.z0, RK.x1, RK.z1, RK.h, t.face);
      risk.draw(iso);
      for (const c of cards) if (c.ph === "ramp" || c.ph === "drop") iso.card(c.x, c.y, c.z, c.rail, { flag: true, flagUp: 0 });
      iso.trayFront(RK.x0, RK.z0, RK.x1, RK.z1, RK.h, t.face, t.red);
      iso.text(`Risk team ${riskN}`, RK.x0, 0, RK.z1, { align: "right", dx: -7, dy: 6, color: t.red });
      iso.text("routed, never decided", RK.x0, 0, RK.z1, { align: "right", dx: -7, dy: 20, size: 10 });
    }
    iso.run(update, render);
  }

  const MACHINES = { intake, sorter };
  const all = [];
  window.__fendrIso = { all, step(sec) { for (const i of all) { for (let k = 0; k < sec * 60; k++) i.update(1 / 60); i.draw(); } } };
  for (const host of document.querySelectorAll("[data-iso]")) {
    try { const iso = new Iso(host, host.dataset.theme); MACHINES[host.dataset.iso](iso); all.push(iso); }
    catch (e) { console.warn("Fendr machine could not start:", e); }
  }
})();
