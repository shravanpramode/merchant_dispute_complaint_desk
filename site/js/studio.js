/* Fendr feature machines in the "Studio" style: the hairline drawing of style A on near-white, with style D's
   sage kept to accents (LED strips, screens, panels). Modern parts: bevelled corners, soft gradients, glass,
   slim legs. Ten machines, one per feature (docs/website_sections.md, section 10). Drawn in plain canvas code.
   A shape = one payment problem; its shape and color show the rail (circle UPI, tile card, ring AutoPay,
   diamond AI agent). Status colors keep their meaning: amber fight, green refund, violet verify, red fraud or
   never. Hover: the machine lifts, runs faster, its lights brighten and it tilts with the pointer. Draws only
   while on screen; one still frame with reduced motion. Usage: <div data-studio="intake"><canvas></canvas></div> */
(function () {
  "use strict";
  const REDUCE = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const C30 = Math.cos(Math.PI / 6), TAU = Math.PI * 2;
  const rand = (a, b) => a + Math.random() * (b - a);
  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = (t) => t * t * (3 - 2 * t);
  function pick(w) { let r = Math.random() * Object.values(w).reduce((a, b) => a + b, 0); for (const k in w) { r -= w[k]; if (r <= 0) return k; } return Object.keys(w)[0]; }
  const rgb = (hex) => { const n = parseInt(hex.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
  const tone = (hex, t) => `rgb(${rgb(hex).map((v) => Math.round(t > 0 ? v + (255 - v) * t : v * (1 + t))).join(",")})`;
  const rgba = (hex, a) => `rgba(${rgb(hex).join(",")},${a})`;

  const RAIL = { upi: "#1fa592", card: "#6688ee", autopay: "#c08d14", agent: "#9d86ef" };
  const ST = { fight: "#b8551f", refund: "#1f7a4d", verify: "#5b3fb0", red: "#b42318", ochre: "#9a6a00", plain: "#aeb3ab" };
  // [light, dark] gradient pairs for each face: W white parts, G sage-tinted parts, D dark parts (screens, heads)
  const S = {
    bg0: "#fdfdfb", bg1: "#eff1ec", grid: "rgba(97,119,96,.075)", line: "#959d93", lw: 0.8,
    W: { top: ["#ffffff", "#f3f5f0"], left: ["#fdfdfb", "#eef0ea"], right: ["#eef0ea", "#e0e4dc"], bevel: ["#ffffff", "#e8ebe4"] },
    G: { top: ["#f2f6f0", "#e2eadf"], left: ["#eaf0e7", "#dae4d6"], right: ["#d9e3d5", "#c8d4c4"], bevel: ["#eef4ec", "#d4dfd0"] },
    D: { top: ["#4c544c", "#394039"], left: ["#3d443d", "#2d322d"], right: ["#313731", "#242824"], bevel: ["#4a514a", "#323832"] },
    inner: ["#f1f3ee", "#e3e7df"], led: "#8fa68e", ledOff: "#cfd8cc", label: "#7d877b", strong: "#38433a",
    belt: ["#f6f7f3", "#e5e8e1"], slat: "#d2d8ce", screen: ["#323a32", "#1d221d"], screenInk: "#c3d8c0", shadow: "rgba(57,73,56,.09)",
  };

  // ------------------------------------------------------------------ the drawing engine
  class Iso {
    constructor(host) {
      this.host = host; this.cv = host.querySelector("canvas"); this.g = this.cv.getContext("2d");
      this.s = 40; this.ox = 0; this.oy = 0; this.mx = 0; this.my = 0; this.extent = [];
      this.hover = 0; this.hoverT = 0; this.px = 0; this.py = 0; this.tpx = 0; this.tpy = 0; this.time = 0;
      this.visible = false; this.raf = 0;
      new ResizeObserver(() => { this.fit(); if (!this.raf) this.draw(); }).observe(host);
      new IntersectionObserver((es) => { this.visible = es[0].isIntersecting; if (this.visible) this.play(); }, { threshold: 0.02 }).observe(host);
      host.addEventListener("pointerenter", () => { this.hoverT = 1; });
      host.addEventListener("pointerleave", () => { this.hoverT = 0; this.tpx = 0; this.tpy = 0; });
      host.addEventListener("pointermove", (e) => { const b = host.getBoundingClientRect(); this.tpx = (e.clientX - b.left) / b.width - 0.5; this.tpy = (e.clientY - b.top) / b.height - 0.5; });
    }
    get led() { return 0.45 + 0.55 * this.hover; }
    fit() {
      const dpr = Math.min(devicePixelRatio || 1, 2), W = Math.max(1, this.host.clientWidth), H = Math.max(1, this.host.clientHeight);
      this.cv.width = Math.round(W * dpr); this.cv.height = Math.round(H * dpr); this.W = W; this.H = H; this.dpr = dpr;
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      for (const [x, y, z] of this.extent) { const X = (x - z) * C30, Y = (x + z) * 0.5 - y; x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); }
      const pad = 0.07;
      this.s = Math.min((W * (1 - 2 * pad)) / (x1 - x0), (H * (1 - 2 * pad)) / (y1 - y0));
      this.ox = W / 2 - ((x0 + x1) / 2) * this.s; this.oy = H / 2 - ((y0 + y1) / 2) * this.s;
    }
    P(x, y, z) { return [this.ox + this.mx + (x - z) * C30 * this.s, this.oy + this.my + ((x + z) * 0.5 - y) * this.s]; }
    trace(sp, close = true) { const g = this.g; g.beginPath(); sp.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); if (close) g.closePath(); }
    grad(sp, cols, dir) {
      const k = dir === "h" ? 0 : 1; let a = 1e9, b = -1e9; for (const p of sp) { a = Math.min(a, p[k]); b = Math.max(b, p[k]); }
      const gr = dir === "h" ? this.g.createLinearGradient(a, 0, b + 0.01, 0) : this.g.createLinearGradient(0, a, 0, b + 0.01);
      gr.addColorStop(0, cols[0]); gr.addColorStop(1, cols[1]); return gr;
    }
    face(pts, fill, o = {}) {
      const g = this.g, sp = pts.map((p) => this.P(p[0], p[1], p[2])); this.trace(sp);
      if (fill) { g.fillStyle = Array.isArray(fill) ? this.grad(sp, fill, o.dir) : fill; g.fill(); }
      if (o.line !== false) { g.strokeStyle = o.line || S.line; g.lineWidth = o.lw || S.lw; g.lineJoin = "round"; g.stroke(); }
    }
    line(a, b, color = S.line, lw = S.lw) { const g = this.g, A = this.P(...a), B = this.P(...b); g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.strokeStyle = color; g.lineWidth = lw; g.lineCap = "round"; g.stroke(); }
    shadow(x0, z0, x1, z1, h) {
      const g = this.g, k = Math.min(0.7, h * 0.3);
      g.save(); g.filter = `blur(${Math.max(2, this.s * 0.1)}px)`;
      this.trace([[x0 + 0.05, 0, z0 + 0.05], [x1 + k, 0, z0 + 0.05], [x1 + k, 0, z1 + k * 0.3], [x0 + 0.05, 0, z1 + k * 0.3]].map((p) => this.P(...p)));
      g.fillStyle = S.shadow; g.fill(); g.restore();
    }
    // a box with bevelled front edges and a bevelled front corner: the basic modern part
    cbox(x0, y0, z0, x1, y1, z1, pal = S.W, c = 0.1) {
      c = Math.max(0.005, Math.min(c, (x1 - x0) * 0.3, (z1 - z0) * 0.3, (y1 - y0) * 0.45));
      const T = [x1 - c, y1, z1 - c], R1 = [x1, y1 - c, z1 - c], L1 = [x1 - c, y1 - c, z1];
      this.face([[x1, y0, z0], [x1, y1 - c, z0], R1, [x1, y0, z1 - c]], pal.right);
      this.face([[x0, y0, z1], [x1 - c, y0, z1], L1, [x0, y1 - c, z1]], pal.left);
      this.face([[x1, y0, z1 - c], R1, L1, [x1 - c, y0, z1]], pal.bevel, { dir: "h" });
      this.face([[x1 - c, y1, z0], [x1, y1 - c, z0], R1, T], pal.bevel);
      this.face([[x0, y1, z1 - c], T, L1, [x0, y1 - c, z1]], pal.bevel);
      this.face([T, R1, L1], pal.bevel);
      this.face([[x0, y1, z0], [x1 - c, y1, z0], T, [x0, y1, z1 - c]], pal.top);
    }
    // a strip light along two points; on = 0..1
    strip(a, b, on, color = S.led) {
      const g = this.g; g.save();
      if (on > 0.05) { g.shadowColor = color; g.shadowBlur = 10 * on; }
      this.line(a, b, on > 0.05 ? tone(color, 0.35 * (1 - on)) : S.ledOff, Math.max(1.6, this.s * 0.045));
      g.restore();
    }
    dot(x, y, z, r, color, on = 1) {
      const g = this.g, [X, Y] = this.P(x, y, z); g.save();
      if (on > 0.05) { g.shadowColor = color; g.shadowBlur = 10 * on; }
      g.fillStyle = on > 0.05 ? color : S.ledOff; g.beginPath(); g.arc(X, Y, Math.max(1.6, r * this.s), 0, TAU); g.fill(); g.restore();
    }
    // a small screen on a box's left face (the plane z = const)
    screen(x0, x1, y0, y1, z, text, o = {}) {
      this.face([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], S.screen, { line: "#2a302a" });
      if (text != null) this.text(String(text), (x0 + x1) / 2, (y0 + y1) / 2, z, { color: o.color || S.screenInk, size: o.size || 10, weight: 500 });
    }
    vents(x, z0, z1, y0, y1, n = 3) { for (let i = 0; i < n; i++) { const y = lerp(y0, y1, (i + 0.5) / n); this.line([x, y, z0], [x, y, z1], "#c9cfc5", Math.max(1, this.s * 0.03)); } }
    el(x, y, z, r) { const [X, Y] = this.P(x, y, z); return [X, Y, r * this.s * 1.2247, r * this.s * 0.7071]; }
    cyl(x, z, y0, y1, r, pal = S.W) {
      const g = this.g, [cx, cy0, rx, ry] = this.el(x, y0, z, r), cy1 = cy0 - (y1 - y0) * this.s;
      const gr = g.createLinearGradient(cx - rx, 0, cx + rx, 0);
      gr.addColorStop(0, pal.left[1]); gr.addColorStop(0.32, pal.top[0]); gr.addColorStop(1, pal.right[1]);
      g.beginPath(); g.moveTo(cx - rx, cy1); g.lineTo(cx - rx, cy0); g.ellipse(cx, cy0, rx, ry, 0, Math.PI, 0, true);
      g.lineTo(cx + rx, cy1); g.ellipse(cx, cy1, rx, ry, 0, 0, Math.PI, false); g.closePath();
      g.fillStyle = gr; g.fill(); g.strokeStyle = S.line; g.lineWidth = S.lw; g.stroke();
      g.beginPath(); g.ellipse(cx, cy1, rx, ry, 0, 0, TAU); g.fillStyle = this.grad([[0, cy1 - ry], [0, cy1 + ry]], pal.top); g.fill(); g.stroke();
    }
    tube(pts, r, pass) { // glass tube: pass 0 the body, pass 1 the glass over what travels inside
      const g = this.g, w = 2 * r * this.s, sp = pts.map((p) => this.P(p[0], p[1], p[2]));
      g.save(); g.lineCap = "round"; g.lineJoin = "round"; this.trace(sp, false);
      if (pass === 0) {
        g.strokeStyle = S.line; g.lineWidth = w + 2 * S.lw; g.stroke();
        g.strokeStyle = "#fbfcfa"; g.lineWidth = w; g.stroke();
        g.strokeStyle = "rgba(143,166,142,.10)"; g.lineWidth = w * 0.55; g.stroke();
      } else {
        g.globalAlpha = 0.3; g.strokeStyle = "#ffffff"; g.lineWidth = w; g.stroke();
        g.globalAlpha = 1; g.strokeStyle = "rgba(255,255,255,.95)"; g.lineWidth = Math.max(1, w * 0.13);
        g.translate(-w * 0.2, -w * 0.2); this.trace(sp, false); g.stroke();
      }
      g.restore();
    }
    channel(pts, r) { // an open track that balls roll along
      const g = this.g, w = 2 * r * this.s, sp = pts.map((p) => this.P(p[0], p[1], p[2]));
      g.save(); g.lineCap = "round"; g.lineJoin = "round"; this.trace(sp, false);
      g.strokeStyle = S.line; g.lineWidth = w + 2 * S.lw; g.stroke();
      g.strokeStyle = "#f7f8f5"; g.lineWidth = w; g.stroke();
      g.strokeStyle = "#e1e6dd"; g.lineWidth = w * 0.38; g.stroke();
      g.restore();
    }
    text(str, x, y, z, o = {}) {
      const g = this.g, [X, Y] = this.P(x, y, z);
      g.save(); g.font = `${o.weight || 500} ${o.size || 10.5}px "DM Mono", ui-monospace, monospace`;
      g.globalAlpha = o.alpha ?? 1; g.fillStyle = o.color || S.label; g.textAlign = o.align || "center"; g.textBaseline = "middle";
      g.fillText(str, X + (o.dx || 0), Y + (o.dy || 0)); g.restore();
    }
    // a payment: the rail sets the shape and color; color overrides for status balls
    shape(kind, x, y, z, R, o = {}) {
      const g = this.g, [X, Y] = this.P(x, y, z), r = R * this.s, col = o.color || RAIL[kind] || ST.plain;
      if (!Number.isFinite(X + Y + r)) { if (!this.warned) { this.warned = 1; console.warn("bad shape", kind, x, y, z, R); } return; }
      g.save(); g.globalAlpha = o.alpha ?? 1;
      const gr = g.createRadialGradient(X - r * 0.35, Y - r * 0.42, r * 0.08, X, Y, r * 1.15);
      gr.addColorStop(0, tone(col, 0.55)); gr.addColorStop(0.55, col); gr.addColorStop(1, tone(col, -0.18));
      if (o.glow) { g.shadowColor = col; g.shadowBlur = r * 2 * o.glow; }
      g.beginPath();
      if (kind === "card") g.roundRect(X - r * 1.05, Y - r * 0.72, r * 2.1, r * 1.44, r * 0.32);
      else if (kind === "agent") { g.moveTo(X, Y - r * 1.15); g.lineTo(X + r, Y); g.lineTo(X, Y + r * 1.15); g.lineTo(X - r, Y); g.closePath(); }
      else if (kind === "autopay") g.arc(X, Y, r * 0.76, 0, TAU);
      else g.arc(X, Y, r, 0, TAU);
      if (kind === "autopay") { g.lineWidth = r * 0.5; g.strokeStyle = gr; g.stroke(); } else { g.fillStyle = gr; g.fill(); }
      g.restore();
    }
    // a case card lying flat; (x, z) its center, y its underside
    card(x, y, z, rail, o = {}) {
      const g = this.g, w = o.w || 0.45, d = o.d || 0.3, h = 0.07, top = y + h;
      const x0 = Math.max(x - w, o.xmin ?? -1e9), x1 = x + w; if (x1 <= x0) return;
      g.save(); g.globalAlpha = o.alpha ?? 1;
      this.cbox(x0, y, z - d, x1, top, z + d, o.pal || S.W, 0.025);
      const sx = x - w;
      if (sx >= x0 - 1e-6) this.face([[sx, top, z - d], [sx + 0.12, top, z - d], [sx + 0.12, top, z + d], [sx, top, z + d]], o.stripe || RAIL[rail] || ST.plain, { line: false });
      [[0.16, 0.8], [0.3, 0.62], [0.44, 0.7]].forEach(([dz, len], i) => {
        if (dz > 2 * d - 0.08) return;
        const a = Math.max(sx + 0.22, x0 + 0.04), b = Math.min(sx + 0.22 + len * (2 * w - 0.4), x1 - 0.08); if (b <= a) return;
        this.line([a, top, z - d + dz], [b, top, z - d + dz], i ? "#dfe3dc" : "#cfd5cb", Math.max(1, this.s * (i ? 0.022 : 0.034)));
      });
      if (o.mark) this.face([[x + 0.05, top, z - 0.02], [x + 0.36, top, z - 0.02], [x + 0.36, top, z + 0.22], [x + 0.05, top, z + 0.22]], [tone(S.led, 0.2), S.led], { line: false });
      if (o.verify) this.face([[x + 0.18, top, z - 0.24], [x + 0.36, top, z - 0.24], [x + 0.36, top, z - 0.1], [x + 0.18, top, z - 0.1]], ST.verify, { line: false });
      if (o.flag) {
        const [X, Y] = this.P(x1 - 0.12, top, z - d + 0.12), hgt = this.s * 0.45 * (o.flagUp ?? 1);
        g.strokeStyle = S.strong; g.lineWidth = 1.2; g.beginPath(); g.moveTo(X, Y); g.lineTo(X, Y - hgt); g.stroke();
        if (hgt > 2) { g.fillStyle = ST.red; g.beginPath(); g.moveTo(X, Y - hgt); g.lineTo(X + this.s * 0.3, Y - hgt + this.s * 0.09); g.lineTo(X, Y - hgt + this.s * 0.18); g.closePath(); g.fill(); }
      }
      g.restore();
    }
    // an open bin: back, then contents, then front
    binBack(x0, z0, x1, z1, h, pal = S.W) {
      this.shadow(x0, z0, x1, z1, h);
      this.face([[x0, 0.02, z0], [x1, 0.02, z0], [x1, 0.02, z1], [x0, 0.02, z1]], S.inner, { line: false });
      this.face([[x0, 0, z0], [x1, 0, z0], [x1, h, z0], [x0, h, z0]], [pal.left[1], pal.left[0]]);
      this.face([[x0, 0, z0], [x0, 0, z1], [x0, h, z1], [x0, h, z0]], [pal.right[1], pal.right[0]]);
    }
    binFront(x0, z0, x1, z1, h, pal = S.W, o = {}) {
      this.face([[x1, 0, z0], [x1, h, z0], [x1, h, z1], [x1, 0, z1]], pal.right);
      this.face([[x0, 0, z1], [x1, 0, z1], [x1, h, z1], [x0, h, z1]], pal.left);
      const g = this.g; g.save();
      this.trace([[x0, h, z1], [x1, h, z1], [x1, h, z0]].map((p) => this.P(...p)), false);
      g.strokeStyle = "#ffffff"; g.lineWidth = Math.max(1.5, this.s * 0.05); g.stroke(); g.restore();
      this.trace([[x0, h, z0], [x1, h, z0], [x1, h, z1], [x0, h, z1]].map((p) => this.P(...p))); g.strokeStyle = o.rim || S.line; g.lineWidth = o.rim ? 1.6 : S.lw; g.stroke();
      if (o.strip !== false) this.strip([x0 + 0.15, h * 0.35, z1], [x0 + 0.15 + (x1 - x0) * 0.3, h * 0.35, z1], o.on ?? this.led, o.rim || S.led);
    }
    belt(x0, x1, y, z0, z1, off) {
      for (const x of [x0 + 0.3, x1 - 0.3]) { this.cyl(x, z1 - 0.06, 0, y - 0.22, 0.045); this.cyl(x, z0 + 0.1, 0, y - 0.22, 0.045); }
      this.cbox(x0, y - 0.24, z0 - 0.06, x1, y - 0.03, z1 + 0.06, S.W, 0.05);
      this.face([[x0 + 0.04, y, z0], [x1 - 0.04, y, z0], [x1 - 0.04, y, z1], [x0 + 0.04, y, z1]], S.belt, { dir: "h" });
      const len = x1 - x0 - 0.1, gap = 0.26;
      for (let k = 0; k < len / gap; k++) {
        const xm = x0 + 0.05 + ((k * gap + off) % len + len) % len;
        this.line([xm, y, z0 + 0.05], [xm, y, z1 - 0.05], S.slat, Math.max(1, this.s * 0.022));
      }
      this.strip([x0 + 0.2, y - 0.135, z1 + 0.06], [x1 - 0.2, y - 0.135, z1 + 0.06], this.led * 0.8);
    }
    grid() {
      const g = this.g; g.save(); g.strokeStyle = S.grid; g.lineWidth = 0.7;
      const sx = this.mx, sy = this.my; this.mx *= 0.35; this.my *= 0.35;
      for (let k = -18; k <= 18; k += 0.5) {
        this.trace([this.P(k, 0, -18), this.P(k, 0, 18)], false); g.stroke();
        this.trace([this.P(-18, 0, k), this.P(18, 0, k)], false); g.stroke();
      }
      this.mx = sx; this.my = sy; g.restore();
    }
    draw() {
      const g = this.g; g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      const bg = g.createRadialGradient(this.W * 0.5, this.H * 0.42, 0, this.W * 0.5, this.H * 0.5, Math.max(this.W, this.H) * 0.75);
      bg.addColorStop(0, S.bg0); bg.addColorStop(1, S.bg1); g.fillStyle = bg; g.fillRect(0, 0, this.W, this.H);
      this.grid(); if (this.render) this.render();
    }
    run(update, render) {
      this.update = update; this.render = render; this.fit();
      if (REDUCE) { for (let i = 0; i < 60 * 12; i++) { this.time += 1 / 60; update(1 / 60); } this.draw(); return; }
      for (let i = 0; i < 60 * 4; i++) { this.time += 1 / 60; update(1 / 60); } // start mid-flow
      this.draw(); this.play();
    }
    play() {
      if (REDUCE || this.raf || !this.update) return;
      let last = performance.now();
      const tick = (now) => {
        if (!this.visible) { this.raf = 0; return; }
        const raw = Math.min(0.05, (now - last) / 1000); last = now;
        const k = 1 - Math.exp(-6 * raw);
        this.hover += (this.hoverT - this.hover) * k; this.px += (this.tpx - this.px) * k; this.py += (this.tpy - this.py) * k;
        this.mx = -this.px * 14; this.my = -this.py * 9;
        const dt = raw * (1 + 0.55 * this.hover); this.time += dt;
        this.update(dt); this.draw(); this.raf = requestAnimationFrame(tick);
      };
      this.raf = requestAnimationFrame(tick);
    }
  }

  function catmull(P, n) { // a smooth path through points, measured by length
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
  function stackIn(cx, cz, floor, max, onLand, step = 0.075) { // cards stacking in a bin, emptied when full
    const K = { items: [], fading: [], fade: 0 };
    K.top = () => floor + K.items.length * step;
    K.land = (item) => { K.items.push(Object.assign({ dx: rand(-0.05, 0.05), dz: rand(-0.04, 0.04) }, item)); onLand && onLand(item); if (K.items.length >= max) { K.fading = K.items; K.items = []; K.fade = 1; } };
    K.update = (dt) => { if (K.fade > 0) { K.fade = Math.max(0, K.fade - dt / 0.7); if (!K.fade) K.fading = []; } };
    K.draw = (m, fn) => {
      K.fading.forEach((c, i) => fn(cx + c.dx, floor + i * step + (1 - K.fade) * 0.35, cz + c.dz, c, K.fade));
      K.items.forEach((c, i) => fn(cx + c.dx, floor + i * step, cz + c.dz, c, 1));
    };
    return K;
  }
  const railPick = () => pick({ upi: 0.38, card: 0.3, autopay: 0.17, agent: 0.15 });

  // ================================================================== 1. intake hopper
  function intake(m) {
    const H = { x: -2.4, z: -0.45 }, yB = 2.0, yT = 3.3, rB = 0.26, rT = 1.08, BR = 0.15;
    const yW = (r) => yB + ((r - rB) * (yT - yB)) / (rT - rB);
    const PR = { x0: -3.1, x1: -1.7, z0: -1.15, z1: 0.25, y1: 1.38 };
    const BY = 0.66, BX0 = PR.x1, BX1 = 2.1, BZ0 = -0.8, BZ1 = -0.1, BZ = -0.45, SP = 1.35;
    const TR = { x0: 2.3, x1: 3.45, z0: -1.05, z1: 0.1, h: 0.4 }, TX = (TR.x0 + TR.x1) / 2, TZ = (TR.z0 + TR.z1) / 2;
    const SRC = [-2.4, -1.1, 0.2, 1.5].map((sx, i) => {
      const sz = -3.4, a = lerp(-2.3, -1.15, i / 3), mx = H.x + Math.cos(a) * 0.56, mz = H.z + Math.sin(a) * 0.56;
      const path = catmull([[sx, 1.3, sz], [sx, 2.8, sz], [lerp(sx, mx, 0.35), 3.95, lerp(sz, mz, 0.35)], [lerp(sx, mx, 0.82), 4.05, lerp(sz, mz, 0.82)], [mx, 3.72, mz]], 12);
      return { sx, sz, path, letter: "ABCD"[i], blink: 0 };
    });
    m.extent = [];
    for (const s of SRC) m.extent.push([s.sx - 0.45, 0, s.sz + 0.45], [s.sx + 0.45, 0, s.sz - 0.45], [s.sx, 4.1, s.sz]);
    m.extent.push([H.x - rT, yT, H.z + rT], [H.x, 4.2, H.z - 1], [PR.x0, 0, PR.z1], [TR.x1, 0, TR.z1], [TR.x1, 0, TR.z0], [TR.x0, 0, TR.z1 + 0.5]);
    let queue = 112, off = 0, spawnIn = 0.2, glow = 0;
    const balls = [], cards = [], pending = [];
    const stack = stackIn(TX, TZ, 0.03, 8, () => queue++);
    function update(dt) {
      off += SP * dt; stack.update(dt); glow = Math.max(0, glow - dt * 2.5);
      for (const s of SRC) s.blink = Math.max(0, s.blink - dt * 3);
      spawnIn -= dt; if (spawnIn <= 0) { if (balls.length + pending.length < 11) { const s = SRC[(Math.random() * 4) | 0]; balls.push({ s, rail: railPick(), ph: "pipe", d: 0 }); s.blink = 1; } spawnIn = rand(0.38, 0.65); }
      for (let i = balls.length - 1; i >= 0; i--) {
        const b = balls[i];
        if (b.ph === "pipe") { b.d += 3.4 * dt; b.p = b.s.path.at(b.d); if (b.d >= b.s.path.len) { b.ph = "fall"; b.vy = -1; b.p = b.p.slice(); } }
        else if (b.ph === "fall") {
          b.vy -= 9 * dt; b.p[1] += b.vy * dt; const r = Math.hypot(b.p[0] - H.x, b.p[2] - H.z);
          if (b.p[1] <= yW(r) + BR) { b.ph = "spin"; b.a = Math.atan2(b.p[2] - H.z, b.p[0] - H.x); b.r0 = r; b.s2 = 0; b.dur = rand(1.0, 1.3); }
        } else if (b.ph === "spin") {
          b.s2 = Math.min(1, b.s2 + dt / b.dur); const r = lerp(b.r0, 0.04, Math.pow(b.s2, 1.3)); b.a += (1.1 / Math.max(r, 0.28)) * dt * 3;
          b.p = [H.x + Math.cos(b.a) * r, Math.max(yW(r + BR * 0.6) + BR * 0.8, yB), H.z + Math.sin(b.a) * r];
          if (b.s2 >= 1) { b.ph = "drop"; b.vy = -1; }
        } else { b.vy -= 9 * dt; b.p[1] += b.vy * dt; if (b.p[1] < PR.y1 + 0.1) { balls.splice(i, 1); pending.push(b.rail); } }
      }
      const last = cards[cards.length - 1];
      if (pending.length && (!last || last.ph === "fall" || last.x - 0.45 > BX0 + 0.28)) { cards.push({ rail: pending.shift(), x: BX0 - 0.45, ph: "out" }); glow = 1; }
      for (let i = cards.length - 1; i >= 0; i--) {
        const c = cards[i];
        if (c.ph === "out") { c.x += SP * 1.4 * dt; if (c.x - 0.45 >= BX0) c.ph = "belt"; }
        else if (c.ph === "belt") { c.x += SP * dt; if (c.x > BX1 - 0.05) { c.ph = "fall"; c.y = BY; c.vy = 1.1; c.z = BZ; } }
        else { c.vy -= 9 * dt; c.y += c.vy * dt; const k = Math.min(1, dt * 6); c.x += (TX - c.x) * k; c.z += (TZ - c.z) * k; if (c.vy < 0 && c.y <= stack.top()) { stack.land({ rail: c.rail }); cards.splice(i, 1); } }
      }
    }
    function render() {
      for (const s of SRC) { // provider units
        m.shadow(s.sx - 0.42, s.sz - 0.42, s.sx + 0.42, s.sz + 0.42, 1.2);
        m.cbox(s.sx - 0.42, 0, s.sz - 0.42, s.sx + 0.42, 1.2, s.sz + 0.42, S.W, 0.12);
        m.screen(s.sx - 0.28, s.sx + 0.22, 0.62, 0.98, s.sz + 0.42, "PSP " + s.letter, { size: 8.5 });
        m.strip([s.sx + 0.42, 0.28, s.sz - 0.3], [s.sx + 0.42, 0.28, s.sz + 0.22], Math.max(m.led * 0.6, s.blink));
        m.cyl(s.sx, s.sz, 1.2, 1.34, 0.25, S.G);
      }
      m.shadow(PR.x0, PR.z0, PR.x1, PR.z1, PR.y1);
      m.cbox(PR.x0, 0, PR.z0, PR.x1, PR.y1, PR.z1, S.G, 0.14);
      m.screen(PR.x0 + 0.22, PR.x1 - 0.32, 0.72, 1.12, PR.z1, queue, { size: 10 });
      m.vents(PR.x1, PR.z0 + 0.2, PR.z0 + 0.6, 0.25, 0.55, 3);
      m.face([[PR.x1, BY - 0.04, BZ0 + 0.05], [PR.x1, BY + 0.12, BZ0 + 0.05], [PR.x1, BY + 0.12, BZ1 - 0.05], [PR.x1, BY - 0.04, BZ1 - 0.05]], S.screen, { line: false });
      m.dot(PR.x1 - 0.3, PR.y1 - 0.2, PR.z1, 0.06, S.led, Math.max(0.3, glow));
      m.cyl(H.x, H.z, PR.y1, PR.y1 + 0.16, 0.42, S.W); m.cyl(H.x, H.z, PR.y1 + 0.16, yB, rB, S.W);
      const g = m.g, [cx, cy0, rx0, ry0] = m.el(H.x, yB, H.z, rB), [, cy1, rx1, ry1] = m.el(H.x, yT, H.z, rT);
      g.beginPath(); g.ellipse(cx, cy1, rx1, ry1, 0, 0, TAU); g.fillStyle = m.grad([[0, cy1 - ry1], [0, cy1 + ry1]], S.inner); g.fill();
      for (const s of SRC) { m.tube(s.path.pts, 0.17, 0); for (const b of balls) if (b.s === s && b.ph === "pipe") m.shape(b.rail, b.p[0], b.p[1], b.p[2], BR); m.tube(s.path.pts, 0.17, 1); }
      for (const b of balls.filter((b) => b.ph !== "pipe").sort((a, b) => a.p[0] + a.p[2] - (b.p[0] + b.p[2]))) m.shape(b.rail, b.p[0], b.p[1], b.p[2], BR);
      const gl = g.createLinearGradient(cx - rx1, 0, cx + rx1, 0); gl.addColorStop(0, "rgba(255,255,255,.72)"); gl.addColorStop(0.4, "rgba(255,255,255,.35)"); gl.addColorStop(1, "rgba(214,224,211,.55)");
      g.beginPath(); g.moveTo(cx - rx1, cy1); g.lineTo(cx - rx0, cy0); g.ellipse(cx, cy0, rx0, ry0, 0, Math.PI, 0, true);
      g.lineTo(cx + rx1, cy1); g.ellipse(cx, cy1, rx1, ry1, 0, 0, Math.PI, false); g.closePath(); g.fillStyle = gl; g.fill(); g.strokeStyle = S.line; g.lineWidth = S.lw; g.stroke();
      g.beginPath(); g.ellipse(cx, cy1, rx1, ry1, 0, 0, TAU); g.strokeStyle = "#ffffff"; g.lineWidth = Math.max(2, m.s * 0.07); g.stroke(); g.strokeStyle = S.line; g.lineWidth = S.lw; g.stroke();
      const yl = 2.95, rl = rB + ((rT - rB) * (yl - yB)) / (yT - yB), [lx, ly, lrx, lry] = m.el(H.x, yl, H.z, rl);
      g.save(); g.shadowColor = S.led; g.shadowBlur = 8 * m.led; g.beginPath(); g.ellipse(lx, ly, lrx, lry, 0, 0.15, Math.PI - 0.15); g.strokeStyle = tone(S.led, 0.3 * (1 - m.led)); g.lineWidth = Math.max(1.5, m.s * 0.04); g.stroke(); g.restore();
      m.belt(BX0, BX1, BY, BZ0, BZ1, off);
      for (const c of cards) if (c.ph !== "fall") m.card(c.x, BY, BZ, c.rail, { xmin: BX0 });
      m.binBack(TR.x0, TR.z0, TR.x1, TR.z1, TR.h, S.G);
      stack.draw(m, (x, y, z, c, a) => m.card(x, y, z, c.rail, { alpha: a }));
      for (const c of cards) if (c.ph === "fall") m.card(c.x, c.y, c.z, c.rail);
      m.binFront(TR.x0, TR.z0, TR.x1, TR.z1, TR.h, S.G);
      m.text("One queue", TR.x0, 0, TR.z1, { align: "right", dx: -8, dy: 8, color: S.strong });
    }
    m.run(update, render);
  }

  // ================================================================== 2. sorter
  function sorter(m) {
    const BY = 0.66, BX0 = -4.4, BX1 = 3.3, BZ0 = -1.05, BZ1 = -0.35, BZ = -0.7, SP = 1.45, SX = -3.35;
    const BINS = [["failed", "Failed", -2.2], ["chargeback", "Chargeback", -0.75], ["mandate", "Mandate", 0.7], ["refund", "Refund late", 2.15]].map(([key, name, c]) => ({ key, name, c, x0: c - 0.55, x1: c + 0.55, z0: 0.2, z1: 1.3, h: 0.5, pz: -1.42, pt: 1, n: 0, on: 0 }));
    for (const b of BINS) b.stack = stackIn(b.c, 0.75, 0.03, 5, () => { b.n++; b.on = 1; });
    const RK = { x0: 3.9, x1: 4.95, z0: -1.25, z1: -0.15, h: 0.4 }, RX = (RK.x0 + RK.x1) / 2, RZ = (RK.z0 + RK.z1) / 2;
    let riskN = 0, riskOn = 0; const risk = stackIn(RX, RZ, 0.03, 4, () => { riskN++; riskOn = 1; });
    m.extent = [[-5.6, 0, -1.4], [-5.6, 1.3, -0.05], [SX, 2.7, -1.3], [BINS[0].x0 - 1.5, 0, 1.3], [4.95, 0, -1.25], [4.95, 0, -0.15], [RK.x0, 0, 0.6], [BINS[3].x1, 0, 1.3], [-0.8, 1, -2.0]];
    const TYPES = { failed: ["upi", "upi", "card"], chargeback: ["card", "card", "agent"], mandate: ["autopay"], refund: ["upi", "card"], fraud: ["card", "upi"] };
    const NAMES = { failed: "Failed payment", chargeback: "Chargeback", mandate: "Mandate complaint", refund: "Refund delayed", fraud: "Fraud claim → risk team" };
    let off = 0, spawnIn = 0, glow = 0, reading = "", readT = 0;
    const cards = [];
    function update(dt) {
      off += SP * dt; glow = Math.max(0, glow - dt * 2.4); readT -= dt; riskOn = Math.max(0, riskOn - dt * 2);
      for (const b of BINS) { b.stack.update(dt); b.on = Math.max(0, b.on - dt * 2); } risk.update(dt);
      spawnIn -= dt; const last = cards[cards.length - 1];
      if (spawnIn <= 0 && (!last || last.x - 0.45 > BX0 + 0.75)) {
        const type = pick({ failed: 0.27, chargeback: 0.26, mandate: 0.17, refund: 0.15, fraud: 0.15 }), rails = TYPES[type];
        cards.push({ type, rail: rails[(Math.random() * rails.length) | 0], x: BX0 - 0.45, y: BY, z: BZ, ph: "out" }); spawnIn = rand(0.75, 1.05);
      }
      for (const b of BINS) if (b.pt < 1) { b.pt = Math.min(1, b.pt + dt / 0.6); const k = b.pt < 0.4 ? ease(b.pt / 0.4) : 1 - ease((b.pt - 0.4) / 0.6); b.pz = lerp(-1.42, -0.42, k); }
      for (let i = cards.length - 1; i >= 0; i--) {
        const c = cards[i];
        if (c.ph === "out") { c.x += SP * 1.4 * dt; if (c.x - 0.45 >= BX0) c.ph = "belt"; }
        else if (c.ph === "belt") {
          c.x += SP * dt;
          if (!c.read && c.x >= SX) { c.read = true; glow = 1; reading = NAMES[c.type]; readT = 1.1; if (c.type === "fraud") { c.flag = true; c.flagUp = 0; } }
          if (c.flag && c.flagUp < 1) c.flagUp = Math.min(1, c.flagUp + dt * 4);
          const bin = BINS.find((b) => b.key === c.type);
          if (bin && c.x >= bin.c) { c.ph = "push"; c.bin = bin; bin.pt = 0; }
          if (c.type === "fraud" && c.x >= BX1 - 0.1) { c.ph = "ramp"; c.u = 0; }
        } else if (c.ph === "push") {
          c.x += SP * 0.12 * dt; const front = c.bin.pz + 0.37; if (c.z < front) c.z = front;
          if (c.z > BZ1 + 0.1) { c.ph = "fall"; c.vy = 0.8; }
        } else if (c.ph === "fall") {
          c.vy -= 9 * dt; c.y += c.vy * dt; const k = Math.min(1, dt * 6); c.z += (0.75 - c.z) * k; c.x += (c.bin.c - c.x) * k;
          if (c.vy < 0 && c.y <= c.bin.stack.top()) { c.bin.stack.land({ rail: c.rail }); cards.splice(i, 1); }
        } else if (c.ph === "ramp") {
          c.u = Math.min(1, c.u + dt / 0.45); c.x = lerp(BX1 - 0.1, RK.x0 + 0.1, ease(c.u)); c.y = lerp(BY, RK.h + 0.05, ease(c.u)); c.z = lerp(BZ, RZ, ease(c.u));
          if (c.u >= 1) { c.ph = "drop"; c.vy = 0.4; }
        } else { c.vy -= 9 * dt; c.y += c.vy * dt; c.x += (RX - c.x) * Math.min(1, dt * 6); if (c.vy < 0 && c.y <= risk.top()) { risk.land({ rail: c.rail }); cards.splice(i, 1); } }
      }
    }
    function render() {
      m.shadow(-5.55, -1.35, -4.4, -0.05, 1.3); m.cbox(-5.55, 0, -1.35, -4.4, 1.3, -0.05, S.G, 0.14);
      m.screen(-5.35, -4.75, 0.7, 1.05, -0.05, "IN", { size: 9 });
      m.cbox(SX - 0.09, 0, -1.34, SX + 0.09, 1.95, -1.16, S.W, 0.04);
      for (const b of BINS) { m.shadow(b.c - 0.3, -2.0, b.c + 0.3, -1.45, 0.95); m.cbox(b.c - 0.3, 0.42, -2.0, b.c + 0.3, 1.0, -1.45, S.W, 0.08); m.cyl(b.c, -1.72, 0, 0.42, 0.06); m.strip([b.c + 0.3, 0.6, -1.9], [b.c + 0.3, 0.6, -1.55], b.pt < 1 ? 1 : m.led * 0.5); }
      m.belt(BX0, BX1, BY, BZ0, BZ1, off);
      for (const b of BINS) { m.cbox(b.c - 0.04, 0.78, -1.45, b.c + 0.04, 0.86, b.pz, S.W, 0.02); m.cbox(b.c - 0.4, BY + 0.02, b.pz, b.c + 0.4, BY + 0.26, b.pz + 0.07, S.G, 0.03); }
      for (const c of cards) if (c.ph === "out" || c.ph === "belt" || c.ph === "push") m.card(c.x, BY, c.z, c.rail, { xmin: c.ph === "out" ? BX0 : undefined, flag: c.flag, flagUp: c.flagUp });
      if (glow > 0.01) { m.g.save(); m.g.globalAlpha = glow * 0.3; m.face([[SX, BY, -1.15], [SX, BY, -0.25], [SX, 1.85, -0.25], [SX, 1.85, -1.15]], [tone(S.led, 0.4), S.led], { line: false }); m.g.restore(); }
      m.cbox(SX - 0.09, 0, -0.24, SX + 0.09, 1.95, -0.06, S.W, 0.04);
      m.cbox(SX - 0.16, 1.95, -1.34, SX + 0.16, 2.2, -0.06, S.D, 0.06);
      m.strip([SX + 0.16, 2.02, -1.2], [SX + 0.16, 2.02, -0.2], Math.max(glow, m.led * 0.4));
      if (readT > 0) m.text(reading, SX, 2.2, -0.7, { dy: -m.s * 0.45, color: S.strong, alpha: clamp(readT * 3, 0, 1) });
      for (const b of BINS) {
        m.binBack(b.x0, b.z0, b.x1, b.z1, b.h);
        b.stack.draw(m, (x, y, z, c, a) => m.card(x, y, z, c.rail, { alpha: a }));
        for (const c of cards) if (c.ph === "fall" && c.bin === b) m.card(c.x, c.y, c.z, c.rail);
        m.binFront(b.x0, b.z0, b.x1, b.z1, b.h, S.W, { on: Math.max(b.on, m.led * 0.4) });
        m.text(`${b.name} ${b.n}`, b.x0, 0, b.z1, { align: "right", dx: -7, dy: 6 });
      }
      m.face([[BX1, BY, BZ0], [RK.x0 + 0.1, RK.h, BZ0], [RK.x0 + 0.1, RK.h, BZ1], [BX1, BY, BZ1]], S.W.top);
      m.binBack(RK.x0, RK.z0, RK.x1, RK.z1, RK.h);
      risk.draw(m, (x, y, z, c, a) => m.card(x, y, z, c.rail, { alpha: a, flag: true, flagUp: 0 }));
      for (const c of cards) if (c.ph === "ramp" || c.ph === "drop") m.card(c.x, c.y, c.z, c.rail, { flag: true, flagUp: 0 });
      m.binFront(RK.x0, RK.z0, RK.x1, RK.z1, RK.h, S.W, { rim: ST.red, on: Math.max(riskOn, 0.3) });
      m.text(`Risk team ${riskN}`, RK.x0, 0, RK.z1, { align: "right", dx: -7, dy: 6, color: ST.red });
      m.text("routed, never decided", RK.x0, 0, RK.z1, { align: "right", dx: -7, dy: 20, size: 9.5 });
    }
    m.run(update, render);
  }

  // ================================================================== 3. deadline stamp press
  function press(m) {
    const BY = 0.66, BX0 = -3.3, BX1 = 2.5, BZ0 = -0.8, BZ1 = -0.1, BZ = -0.45, SP = 1.3, PX = -0.3;
    const TR = { x0: 2.7, x1: 3.85, z0: -1.0, z1: 0.1, h: 0.4 }, TX = (TR.x0 + TR.x1) / 2, TZ = (TR.z0 + TR.z1) / 2;
    const RULES = [["RBI TAT · T+5", false, "upi"], ["RBI TAT · T+1", false, "upi"], ["Visa 13.3 · reply by", true, "card"], ["Mastercard 4853", true, "card"], ["UDIR · T+1", true, "upi"], ["AutoPay notice · 24 h", true, "autopay"]];
    m.extent = [[-4.5, 0, -1.4], [-4.5, 1.3, 0], [PX, 3.0, -1.8], [TR.x1, 0, TR.z1], [TR.x1, 0, TR.z0], [TR.x0, 0, 0.6], [PX - 1, 0, 0.8], [PX + 0.5, 0, -1.9]];
    let off = 0, spawnIn = 0, pt = 1, headY = 1.8, shown = null, showT = 0, clocks = 0, verify = 0;
    const cards = [], stack = stackIn(TX, TZ, 0.03, 8, (c) => { clocks++; if (c.verify) verify++; });
    function update(dt) {
      off += SP * dt; stack.update(dt); showT -= dt;
      spawnIn -= dt; const last = cards[cards.length - 1];
      if (spawnIn <= 0 && (!last || last.x - 0.45 > BX0 + 0.7)) { const r = RULES[(Math.random() * RULES.length) | 0]; cards.push({ rule: r, rail: r[2], x: BX0 - 0.45, ph: "out" }); spawnIn = rand(0.75, 1.0); }
      if (pt < 1) { pt = Math.min(1, pt + dt / 0.36); const k = pt < 0.38 ? ease(pt / 0.38) : 1 - ease((pt - 0.38) / 0.62); headY = lerp(1.8, BY + 0.08, k); }
      for (let i = cards.length - 1; i >= 0; i--) {
        const c = cards[i];
        if (c.ph === "out") { c.x += SP * 1.4 * dt; if (c.x - 0.45 >= BX0) c.ph = "belt"; }
        else if (c.ph === "belt") {
          c.x += SP * dt;
          if (!c.hit && c.x >= PX - 0.12 && pt >= 1) { c.hit = true; pt = 0; }
          if (c.hit && !c.mark && pt >= 0.38) { c.mark = true; c.verify = c.rule[1]; shown = c.rule; showT = 1.2; }
          if (c.x > BX1 - 0.05) { c.ph = "fall"; c.y = BY; c.vy = 1.1; c.z = BZ; }
        } else { c.vy -= 9 * dt; c.y += c.vy * dt; const k = Math.min(1, dt * 6); c.x += (TX - c.x) * k; c.z += (TZ - c.z) * k; if (c.vy < 0 && c.y <= stack.top()) { stack.land({ rail: c.rail, mark: c.mark, verify: c.verify }); cards.splice(i, 1); } }
      }
    }
    function render() {
      m.shadow(-4.45, -1.25, -3.3, 0.05, 1.3); m.cbox(-4.45, 0, -1.25, -3.3, 1.3, 0.05, S.G, 0.14); m.screen(-4.25, -3.65, 0.7, 1.05, 0.05, "IN", { size: 9 });
      m.shadow(PX - 0.42, -1.95, PX + 0.42, -1.15, 2.6);
      m.cbox(PX - 0.42, 0, -1.95, PX + 0.42, 2.55, -1.15, S.W, 0.14);
      m.screen(PX - 0.3, PX + 0.22, 1.25, 1.75, -1.15, "T+", { size: 10 });
      m.strip([PX + 0.42, 0.4, -1.8], [PX + 0.42, 2.2, -1.8], m.led * 0.7);
      m.belt(BX0, BX1, BY, BZ0, BZ1, off);
      for (const c of cards) if (c.ph !== "fall") m.card(c.x, BY, BZ, c.rail, { xmin: c.ph === "out" ? BX0 : undefined, mark: c.mark, verify: c.verify });
      m.cbox(PX - 0.36, 2.2, -1.7, PX + 0.36, 2.55, -0.12, S.W, 0.1);
      m.cyl(PX, BZ, headY + 0.3, 2.2, 0.07);
      m.cbox(PX - 0.34, headY, BZ - 0.32, PX + 0.34, headY + 0.32, BZ + 0.32, S.D, 0.08);
      m.strip([PX - 0.25, headY + 0.1, BZ + 0.32], [PX + 0.22, headY + 0.1, BZ + 0.32], pt < 1 ? 1 : m.led * 0.5);
      if (showT > 0 && shown) {
        m.text(shown[0], PX, 2.55, -0.9, { dy: -m.s * 0.42, color: S.strong, alpha: clamp(showT * 3, 0, 1) });
        if (shown[1]) m.text("verify: not yet checked against the source", PX, 2.55, -0.9, { dy: -m.s * 0.42 + 14, size: 9.5, color: ST.verify, alpha: clamp(showT * 3, 0, 1) });
      }
      m.binBack(TR.x0, TR.z0, TR.x1, TR.z1, TR.h);
      stack.draw(m, (x, y, z, c, a) => m.card(x, y, z, c.rail, { alpha: a, mark: c.mark, verify: c.verify }));
      for (const c of cards) if (c.ph === "fall") m.card(c.x, c.y, c.z, c.rail, { mark: c.mark, verify: c.verify });
      m.binFront(TR.x0, TR.z0, TR.x1, TR.z1, TR.h);
      m.text(`Clocks started ${clocks}`, TR.x0, 0, TR.z1, { align: "right", dx: -8, dy: 6, color: S.strong });
      m.text(`verify ${verify}`, TR.x0, 0, TR.z1, { align: "right", dx: -8, dy: 20, color: ST.verify });
    }
    m.run(update, render);
  }

  // ================================================================== 4. evidence assembler
  function assembler(m) {
    const BY = 0.62, BX0 = -3.6, BX1 = 3.0, BZ0 = -0.95, BZ1 = -0.05, BZ = -0.5, SP = 1.05;
    const PARTS = [["Order", "#ffffff"], ["Delivery", "#8fa68e"], ["Payment", RAIL.card], ["Mandate", RAIL.autopay], ["Agent log", RAIL.agent]];
    const STX = [-2.4, -1.2, 0, 1.2, 2.4];
    const TR = { x0: 3.2, x1: 4.45, z0: -1.1, z1: 0.15, h: 0.42 }, TX = (TR.x0 + TR.x1) / 2, TZ = (TR.z0 + TR.z1) / 2;
    m.extent = [[-4.7, 0, -1.3], [-3.6, 2.9, -1.6], [3.3, 2.9, -1.6], [TR.x1, 0, TR.z1], [TR.x1, 0, TR.z0], [TR.x0, 0, 0.6], [-3.6, 0, 0.3]];
    let off = 0, packs = 0; const folders = [], falling = [], hop = STX.map(() => 0);
    const stack = stackIn(TX, TZ, 0.03, 4, () => packs++, 0.2);
    function update(dt) {
      off += SP * dt; stack.update(dt); for (let i = 0; i < 5; i++) hop[i] = Math.max(0, hop[i] - dt * 3);
      const last = folders[folders.length - 1];
      if (!last || last.x > BX0 + 1.75) folders.push({ x: BX0 - 0.1, parts: [], done: [], ph: "belt" });
      for (let i = folders.length - 1; i >= 0; i--) {
        const f = folders[i];
        if (f.ph === "belt") {
          f.x += SP * dt;
          STX.forEach((sx, k) => { if (!f.done[k] && f.x >= sx - 0.02) { f.done[k] = true; hop[k] = 1; falling.push({ k, f, y: 1.6, vy: -0.5 }); } });
          if (f.x > BX1 - 0.1 && f.parts.length >= 5) { f.ph = "fall"; f.y = BY; f.vy = 1; f.z = BZ; }
        } else { f.vy -= 9 * dt; f.y += f.vy * dt; const k = Math.min(1, dt * 6); f.x += (TX - f.x) * k; f.z += (TZ - f.z) * k; if (f.vy < 0 && f.y <= stack.top()) { stack.land({}); folders.splice(i, 1); } }
      }
      for (let i = falling.length - 1; i >= 0; i--) { const p = falling[i]; p.vy -= 9 * dt; p.y += p.vy * dt; const top = BY + 0.08 + p.f.parts.length * 0.04; if (p.y <= top) { p.f.parts.push(p.k); falling.splice(i, 1); } }
    }
    const tile = (x, y, z, k, a = 1) => { m.g.save(); m.g.globalAlpha = a; m.cbox(x - 0.36, y, z - 0.25, x + 0.36, y + 0.035, z + 0.25, { top: [tone(PARTS[k][1], 0.55), tone(PARTS[k][1], 0.25)], left: S.W.left, right: S.W.right, bevel: S.W.bevel }, 0.02); m.g.restore(); };
    const folder = (x, y, z, parts, a = 1) => {
      m.g.save(); m.g.globalAlpha = a;
      m.cbox(x - 0.5, y, z - 0.36, x + 0.5, y + 0.07, z + 0.36, S.G, 0.03);
      m.face([[x - 0.5, y + 0.07, z - 0.36], [x - 0.5, y + 0.25, z - 0.36], [x - 0.12, y + 0.25, z - 0.36], [x - 0.12, y + 0.07, z - 0.36]], S.G.left);
      parts.forEach((k, i) => tile(x + 0.02, y + 0.08 + i * 0.04, z, k));
      m.g.restore();
    };
    function render() {
      m.shadow(-4.7, -1.15, -3.6, 0.1, 1.2); m.cbox(-4.7, 0, -1.15, -3.6, 1.2, 0.1, S.G, 0.14); m.screen(-4.5, -3.9, 0.65, 1.0, 0.1, "PACK", { size: 8.5 });
      for (const x of [-3.4, 3.0]) { m.shadow(x - 0.12, -1.75, x + 0.12, -1.45, 2.6); m.cbox(x - 0.12, 0, -1.75, x + 0.12, 2.6, -1.45, S.W, 0.04); }
      m.cbox(-3.5, 2.45, -1.78, 3.1, 2.72, -1.42, S.W, 0.08);
      m.strip([-3.3, 2.58, -1.42], [2.9, 2.58, -1.42], m.led * 0.6);
      m.belt(BX0, BX1, BY, BZ0, BZ1, off);
      for (const f of folders) if (f.ph === "belt") folder(f.x, BY, BZ, f.parts);
      for (const p of falling) tile(p.f.x, p.y, BZ, p.k);
      STX.forEach((sx, k) => {
        m.cbox(sx - 0.05, 2.0, -1.42, sx + 0.05, 2.45, BZ, S.W, 0.02);
        m.cbox(sx - 0.3, 1.62 + hop[k] * 0.06, BZ - 0.3, sx + 0.3, 2.05, BZ + 0.3, S.W, 0.08);
        m.face([[sx - 0.22, 1.8, BZ + 0.3], [sx + 0.18, 1.8, BZ + 0.3], [sx + 0.18, 1.88, BZ + 0.3], [sx - 0.22, 1.88, BZ + 0.3]], [tone(PARTS[k][1], 0.3), PARTS[k][1]], { line: false });
        m.text(PARTS[k][0], sx, 2.72, -1.6, { dy: -12, color: S.strong });
      });
      for (const f of folders) if (f.ph === "belt" && f.x > BX0 + 0.2) m.text(`${f.parts.length} of 5`, f.x - 0.5, BY - 0.24, BZ + 0.36, { dy: 10, align: "right", color: f.parts.length === 5 ? ST.refund : S.label });
      m.binBack(TR.x0, TR.z0, TR.x1, TR.z1, TR.h, S.G);
      stack.draw(m, (x, y, z, c, a) => folder(x, y, z, [0, 1, 2, 3, 4], a));
      for (const f of folders) if (f.ph === "fall") folder(f.x, f.y, f.z, f.parts);
      m.binFront(TR.x0, TR.z0, TR.x1, TR.z1, TR.h, S.G);
      m.text(`Evidence packs ${packs}`, TR.x0, 0, TR.z1, { align: "right", dx: -8, dy: 6, color: S.strong });
    }
    m.run(update, render);
  }

  // ================================================================== 5. fender switch: fight, refund or accept
  function fender(m) {
    const FX = -0.7, FZ = -0.4, Y = 0.55;
    const feed = [[-4.4, 0.75, FZ], [-3.0, 0.66, FZ], [-1.6, Y, FZ], [FX, Y, FZ]];
    const LANES = {
      fight: { color: ST.fight, name: "Fight", pts: [[FX, Y, FZ], [0.2, 0.52, -1.1], [1.2, 0.46, -2.0], [2.0, 0.42, -2.5]], bin: [2.1, -3.15, 3.2, -2.05] },
      refund: { color: ST.refund, name: "Refund", pts: [[FX, Y, FZ], [0.6, 0.5, FZ], [2.0, 0.44, FZ], [2.7, 0.42, FZ]], bin: [2.8, -0.95, 3.9, 0.15] },
      accept: { color: "#6f766d", name: "Accept", pts: [[FX, Y, FZ], [0.1, 0.52, 0.4], [1.0, 0.46, 1.3], [1.7, 0.42, 1.75]], bin: [1.75, 1.3, 2.85, 2.4] },
    };
    const PATH = {};
    for (const k in LANES) {
      const lane = LANES[k], b = lane.bin, cx = (b[0] + b[2]) / 2, cz = (b[1] + b[3]) / 2;
      const pre = k === "fight" ? [[-1.9, Y, FZ], [FX - 0.35, 0.95, FZ], [FX, 1.25, FZ - 0.15], [FX + 0.35, 0.85, FZ - 0.5]] : feed.slice(2);
      PATH[k] = catmull([...feed.slice(0, 2), ...pre, ...lane.pts.slice(1), [cx, 0.3, cz]], 10);
      lane.track = catmull(lane.pts, 10); lane.n = 0; lane.on = 0;
    }
    const feedTrack = catmull(feed, 10);
    m.extent = [[-4.6, 0, FZ - 0.3], [-4.6, 1.2, FZ], [FX - 0.35, 2.0, FZ], [3.2, 0, -3.15], [3.9, 0, 0.15], [1.75, 0, 2.4], [2.85, 0, 2.4], [2.1, 0, -2.0]];
    const COL = { fight: ST.fight, refund: ST.refund, accept: ST.plain };
    let spawnIn = 0, hit = 0; const balls = [];
    function update(dt) {
      hit = Math.max(0, hit - dt * 3); for (const k in LANES) LANES[k].on = Math.max(0, LANES[k].on - dt * 2.5);
      spawnIn -= dt; if (spawnIn <= 0) { balls.push({ k: pick({ fight: 0.35, refund: 0.4, accept: 0.25 }), d: 0 }); spawnIn = rand(0.5, 0.75); }
      for (let i = balls.length - 1; i >= 0; i--) {
        const b = balls[i], P = PATH[b.k]; b.d += 2.8 * dt; b.p = P.at(b.d);
        if (b.k === "fight" && !b.hit && b.p[1] > 1.15) { b.hit = true; hit = 1; }
        if (b.d >= P.len) { LANES[b.k].n++; LANES[b.k].on = 1; balls.splice(i, 1); }
      }
    }
    function render() {
      m.shadow(-4.9, FZ - 0.5, -4.1, FZ + 0.4, 1.3); m.cbox(-4.95, 0, FZ - 0.45, -4.15, 1.3, FZ + 0.35, S.G, 0.12); m.screen(-4.8, -4.35, 0.75, 1.05, FZ + 0.35, "IN", { size: 9 });
      const lanes = [LANES.fight, null, LANES.refund, LANES.accept];
      for (const L of lanes) { if (!L) { m.channel(feedTrack.pts, 0.16); continue; } m.channel(L.track.pts, 0.16); }
      for (const k of ["fight", "refund", "accept"]) { const b = LANES[k].bin; m.binBack(b[0], b[1], b[2], b[3], 0.42); }
      for (const b of balls) m.shape("upi", b.p[0], b.p[1], b.p[2], 0.15, { color: COL[b.k] });
      for (const k of ["fight", "refund", "accept"]) {
        const L = LANES[k], b = L.bin; m.binFront(b[0], b[1], b[2], b[3], 0.42, S.W, { rim: L.color, on: Math.max(L.on, 0.25) });
        m.text(`${L.name} ${L.n}`, b[0], 0, b[3], { align: "right", dx: -7, dy: 6, color: L.color });
      }
      // the fender: two curved guards over the fork, like the logo, with its amber dot
      const g = m.g;
      for (const [dx, w] of [[-0.25, 0.13], [0.05, 0.1]]) {
        const arc = []; for (let i = 0; i <= 24; i++) { const th = (i / 24) * Math.PI; arc.push([FX - 0.35 + dx, 0.5 + 0.95 * Math.sin(th) + (dx < 0 ? 0.12 : 0), FZ + 0.95 * Math.cos(th)]); }
        const sp = arc.map((p) => m.P(...p)); g.save(); g.lineCap = "round"; m.trace(sp, false);
        g.strokeStyle = S.line; g.lineWidth = w * 2 * m.s + 2; g.stroke();
        const gr = g.createLinearGradient(sp[0][0], 0, sp[24][0], 0); gr.addColorStop(0, "#ffffff"); gr.addColorStop(1, dx < 0 ? "#dce5d8" : "#f1f4ef");
        g.strokeStyle = gr; g.lineWidth = w * 2 * m.s; g.stroke(); g.restore();
        m.cyl(arc[0][0], arc[0][2], 0, arc[0][1], 0.05); m.cyl(arc[24][0], arc[24][2], 0, arc[24][1], 0.05);
      }
      m.shape("upi", FX - 0.6, 1.72, FZ, 0.11, { color: "#a8481a", glow: 0.4 + hit });
    }
    m.run(update, render);
  }

  // ================================================================== 6. autonomy gate: alone, ask first, never
  function gate(m) {
    const GX = 0.3, BY = 0.6, BX0 = -3.3, BX1 = 2.8;
    const LANES = [
      { z: -1.75, name: "Acts alone", color: ST.refund, items: ["Draft evidence pack", "Compute deadline", "Answer a status question"] },
      { z: -0.35, name: "Asks first", color: ST.ochre, items: ["Refund ₹1,120", "Submit dispute reply", "Contact customer"] },
      { z: 1.05, name: "Never", color: ST.red, items: ["Raise a spend cap", "Delete records", "Edit a rule"] },
    ];
    m.extent = [[BX0 - 1.9, 0, 1.45], [BX0, 0, -2.15], [GX, 2.9, -2.2], [BX1, 0, -2.15], [BX1, 0, 1.45], [GX + 0.5, 0, 1.9]];
    let off = 0, turn = 0, turnT = 1, stampY = 1.9, stampT = 1, okT = 0;
    const items = [];
    LANES.forEach((L, i) => { L.spawnIn = 0.4 + i * 0.5; L.on = 0; });
    function update(dt) {
      off += 1.2 * dt; okT -= dt;
      LANES.forEach((L, li) => {
        L.on = Math.max(0, L.on - dt * 2); L.spawnIn -= dt;
        const last = items.filter((it) => it.l === li).pop();
        if (L.spawnIn <= 0 && (!last || last.x > BX0 + 1.3)) { items.push({ l: li, x: BX0 + 0.45, ph: "go", a: 1, label: L.items[(Math.random() * 3) | 0], rail: ["upi", "card", "agent"][(Math.random() * 3) | 0] }); L.spawnIn = rand(1.3, 1.9); }
      });
      if (turnT < 1) { turnT = Math.min(1, turnT + dt / 0.45); turn += (dt / 0.45) * (TAU / 3); }
      if (stampT < 1) { stampT = Math.min(1, stampT + dt / 0.5); const k = stampT < 0.45 ? ease(stampT / 0.45) : 1 - ease((stampT - 0.45) / 0.55); stampY = lerp(1.9, BY + 0.12, k); }
      for (let i = items.length - 1; i >= 0; i--) {
        const it = items[i], L = LANES[it.l];
        if (it.ph === "go") {
          const ahead = items.find((o) => o !== it && o.l === it.l && o.x > it.x && o.x - it.x < 1.05 && o.ph !== "fade");
          if (!ahead) it.x += 1.2 * dt;
          if (it.l === 1 && !it.ok && it.x >= GX - 0.62) { it.x = GX - 0.62; it.ph = "wait"; it.t = 0; }
          if (it.l === 2 && it.x >= GX - 0.6) { it.ph = "bounce"; it.t = 0; L.on = 1; }
          if (it.l === 0 && Math.abs(it.x - GX) < 0.05) L.on = 1;
          if (it.x > BX1 - 0.4) { it.ph = "fade"; }
        } else if (it.ph === "wait") {
          it.t += dt;
          if (it.t > 0.25 && stampT >= 1 && !it.stamped) { stampT = 0; it.stamped = true; }
          if (it.stamped && stampT > 0.5 && !it.ok) { it.ok = true; okT = 0.9; L.on = 1; turnT = 0; }
          if (it.ok && turnT >= 1) it.ph = "go";
        } else if (it.ph === "bounce") {
          it.t += dt; it.x = GX - 0.6 - Math.sin(Math.min(1, it.t / 0.35) * Math.PI / 2) * 0.35; if (it.t > 0.35) it.a = Math.max(0, it.a - dt * 2.2); if (it.a <= 0) items.splice(i, 1);
        } else { it.x += 1.2 * dt; it.a = Math.max(0, it.a - dt * 2.5); if (it.a <= 0) items.splice(i, 1); }
      }
    }
    function render() {
      m.cbox(GX - 0.16, 2.12, -2.2, GX + 0.16, 2.4, 1.5, S.W, 0.08);
      LANES.forEach((L, li) => {
        const z0 = L.z - 0.35, z1 = L.z + 0.35;
        m.cbox(GX - 0.08, 0, z0 - 0.18, GX + 0.08, 2.12, z0 - 0.06, S.W, 0.03);
        m.belt(BX0, BX1, BY, z0, z1, off);
        if (li === 2) { m.shadow(GX - 0.14, z0 - 0.05, GX + 0.14, z1 + 0.05, 1.5); m.cbox(GX - 0.14, BY, z0 - 0.05, GX + 0.14, 1.45, z1 + 0.05, S.W, 0.06); m.strip([GX - 0.14 + 0.02, 1.1, z1 + 0.05], [GX - 0.14 + 0.02, 1.1, z1 + 0.05], 0); m.strip([GX - 0.1, 1.2, z1 + 0.05], [GX + 0.1, 1.2, z1 + 0.05], Math.max(L.on, 0.3), ST.red); }
        for (const it of items) if (it.l === li) {
          m.card(it.x, BY, L.z, it.rail, { alpha: it.a, stripe: L.color, w: 0.36, d: 0.26 });
          if (it.ph === "wait" || it.ph === "bounce" || (li === 0 && Math.abs(it.x - GX) < 0.5)) it.showLabel = true;
        }
        if (li === 0) m.dot(GX, 2.12, L.z, 0.06, ST.refund, Math.max(L.on, 0.35));
        if (li === 1) { // turnstile with three arms, and the approval stamp above it
          const zp = z0 - 0.02; m.cyl(GX, zp, 0, 1.0, 0.06);
          for (let a = 0; a < 3; a++) { const th = turn + (a * TAU) / 3; m.line([GX, 0.95, zp], [GX + Math.sin(th) * 0.66, 0.95, zp + Math.cos(th) * 0.66], S.strong, Math.max(2, m.s * 0.05)); }
          m.cyl(GX - 0.62, L.z, stampY + 0.25, 2.12, 0.04);
          m.cbox(GX - 0.82, stampY, L.z - 0.2, GX - 0.42, stampY + 0.25, L.z + 0.2, S.D, 0.05);
          m.dot(GX, 2.12, L.z, 0.06, ST.ochre, Math.max(L.on, 0.35));
          if (okT > 0) m.text("Approved by a person", GX - 0.62, 2.4, L.z, { dy: -12, color: ST.refund, alpha: clamp(okT * 3, 0, 1) });
        }
        m.cbox(GX - 0.08, 0, z1 + 0.06, GX + 0.08, 2.12, z1 + 0.18, S.W, 0.03);
      });
      LANES.forEach((L) => m.text(L.name, BX0, 0, L.z + 0.35, { align: "right", dx: -8, dy: 6, color: L.color }));
      for (const it of items) if (it.showLabel && it.a > 0.2 && (it.ph !== "go" || Math.abs(it.x - GX) < 0.8)) m.text(it.label, it.x, BY + 0.1, LANES[it.l].z, { dx: -m.s * 0.9, dy: -m.s * 0.25, align: "right", size: 9.5, color: S.strong, alpha: it.a });
    }
    m.run(update, render);
  }

  // ================================================================== 7. agent spend guard
  function guard(m) {
    const CX = 0.2, Y = 0.55, Z = -0.4, X0 = -3.9, X1 = 2.6;
    const CHECKS = ["agent ID", "signature", "expiry", "merchant allowlist", "price cap", "daily limit", "duplicate"];
    const EV = { x0: 1.2, x1: 2.3, z0: -2.7, z1: -1.7 }, HD = { x0: -0.6, x1: 0.4, z0: 0.7, z1: 1.7 }, PD = { x0: 2.75, x1: 3.8, z0: -0.95, z1: 0.15 };
    m.extent = [[X0 - 0.8, 0, Z + 0.5], [X0, 1.6, Z], [CX, 2.9, Z], [EV.x1, 0, EV.z0], [PD.x1, 0, PD.z1], [HD.x0, 0, HD.z1], [CX + 0.8, 0, -2.0], [PD.x1, 0, PD.z0]];
    const track = catmull([[X0, Y, Z], [X1, Y, Z]], 4);
    let run = null, n = 0, lights = CHECKS.map(() => 0), evidence = 0, paid = 0, held = 0, msg = "", msgT = 0;
    const receipts = [];
    function start() { n++; const over = n % 3 === 0; run = { x: X0 + 0.2, ph: "carry", over, rail: over ? "upi" : ["upi", "card"][n % 2], t: 0, agentA: 1 }; lights = CHECKS.map(() => 0); }
    start();
    function update(dt) {
      msgT -= dt;
      for (let i = receipts.length - 1; i >= 0; i--) { const r = receipts[i]; r.t += dt; if (r.t > 0.9) { evidence++; receipts.splice(i, 1); } }
      const r = run; r.t += dt;
      if (r.ph === "carry") { r.x += 2.2 * dt; if (r.x >= CX - 0.75) { r.x = CX - 0.75; r.ph = "check"; r.t = 0; } }
      else if (r.ph === "check") {
        const k = Math.floor(r.t / 0.11);
        for (let i = 0; i < 7; i++) if (i <= k) lights[i] = r.over && i === 4 ? -1 : 1;
        if (r.over && k >= 4) { r.ph = "held"; r.t = 0; msg = "Over the price cap: ₹3,666 against ₹3,000. Held."; msgT = 1.6; receipts.push({ t: 0, held: true }); }
        else if (k >= 7) { r.ph = "pass"; r.t = 0; msg = "7 of 7 checks pass. Receipt signed."; msgT = 1.2; receipts.push({ t: 0 }); }
      } else if (r.ph === "pass") { r.x += 2.4 * dt; r.agentA = Math.max(0, r.agentA - dt * 3); if (r.x > (PD.x0 + PD.x1) / 2) { paid++; r.ph = "done"; r.t = 0; } }
      else if (r.ph === "held") { r.hz = Math.min(1, r.t / 0.55); r.agentA = Math.max(0, r.agentA - dt * 3); if (r.t > 0.7) { held++; r.ph = "done"; r.t = 0; } }
      else if (r.t > 0.35) start();
    }
    function render() {
      m.shadow(X0 - 0.8, Z - 0.45, X0 + 0.1, Z + 0.45, 1.3); m.cbox(X0 - 0.85, 0, Z - 0.45, X0 + 0.05, 1.3, Z + 0.45, S.G, 0.12); m.screen(X0 - 0.7, X0 - 0.2, 0.75, 1.05, Z + 0.45, "AGENT", { size: 8 });
      m.binBack(EV.x0, EV.z0, EV.x1, EV.z1, 0.4, S.G);
      for (let i = 0; i < Math.min(evidence, 6); i++) m.card((EV.x0 + EV.x1) / 2, 0.03 + i * 0.075, (EV.z0 + EV.z1) / 2, "agent", { stripe: i % 3 === 2 ? ST.red : S.led });
      m.binFront(EV.x0, EV.z0, EV.x1, EV.z1, 0.4, S.G);
      m.text(`Evidence ${evidence}`, EV.x1, 0.4, EV.z0, { dx: 10, dy: -8, align: "left", color: S.strong });
      m.shadow(CX + 0.3, -1.9, CX + 1.0, -1.3, 1.0); m.cbox(CX + 0.3, 0, -1.9, CX + 1.0, 1.0, -1.3, S.W, 0.1);
      for (const rc of receipts) { const u = clamp(rc.t / 0.9, 0, 1); m.card(lerp(CX + 0.65, (EV.x0 + EV.x1) / 2, ease(u)), lerp(1.0, 0.5, u), lerp(-1.6, (EV.z0 + EV.z1) / 2, ease(u)), "agent", { w: 0.3, d: 0.22, stripe: rc.held ? ST.red : S.led }); }
      m.cbox(CX - 0.1, 0, Z - 0.92, CX + 0.1, 2.25, Z - 0.72, S.W, 0.04);
      m.channel(track.pts, 0.15);
      m.binBack(PD.x0, PD.z0, PD.x1, PD.z1, 0.4);
      const r = run;
      if (r.ph !== "done") {
        const bx = r.ph === "held" ? lerp(CX - 0.75, (HD.x0 + HD.x1) / 2, ease(r.hz || 0)) : r.x, bz = r.ph === "held" ? lerp(Z, (HD.z0 + HD.z1) / 2, ease(r.hz || 0)) : Z, by = r.ph === "held" ? lerp(Y + 0.15, 0.2, ease(r.hz || 0)) : Y + 0.15;
        m.shape(r.rail, bx, by, bz, 0.16);
        if (r.agentA > 0.02) { m.shape("agent", r.x, Y + 0.65, Z, 0.17, { alpha: r.agentA }); m.line([r.x, Y + 0.48, Z], [r.x, Y + 0.3, Z], RAIL.agent, 1.2); }
      }
      m.binFront(PD.x0, PD.z0, PD.x1, PD.z1, 0.4);
      m.text(`Paid ${paid}`, PD.x0, 0, PD.z1, { align: "right", dx: -7, dy: 6, color: ST.refund });
      m.cbox(CX - 0.1, 0, Z + 0.72, CX + 0.1, 2.25, Z + 0.92, S.W, 0.04);
      m.cbox(CX - 0.18, 2.25, Z - 0.95, CX + 0.18, 2.5, Z + 0.95, S.W, 0.08);
      lights.forEach((v, i) => m.dot(CX + 0.18, 2.37, Z - 0.75 + i * 0.25, 0.055, v < 0 ? ST.red : ST.refund, v === 0 ? 0 : 1));
      m.binBack(HD.x0, HD.z0, HD.x1, HD.z1, 0.45);
      m.binFront(HD.x0, HD.z0, HD.x1, HD.z1, 0.45, S.W, { rim: ST.red, on: 0.3 });
      m.text(`Held ${held}`, HD.x0, 0, HD.z1, { align: "right", dx: -7, dy: 6, color: ST.red });
      if (msgT > 0) m.text(msg, CX, 2.5, Z, { dy: -m.s * 0.5, color: run.over ? ST.red : S.strong, alpha: clamp(msgT * 3, 0, 1) });
      else if (run.ph === "check") m.text(`checking: ${CHECKS[clamp(Math.floor(run.t / 0.11), 0, 6)]}`, CX, 2.5, Z, { dy: -m.s * 0.5 });
    }
    m.run(update, render);
  }

  // ================================================================== 8. audit log chain
  function chain(m) {
    const Z = -0.3, Y = 0.5, STEP = 0.9, X0 = -3.2, MAX = 7;
    m.extent = [[X0 - 1.8, 0, Z + 0.7], [X0 + STEP * MAX, 0, Z - 0.7], [X0 - 0.5, 2.6, Z - 1.0], [X0 + STEP * MAX, 2.6, Z - 1.0], [X0 - 0.6, 0, Z - 0.8], [X0 + STEP * MAX, 0, Z + 0.9]];
    const hex = () => Math.random().toString(16).slice(2, 6);
    let links = [], shift = 0, addIn = 0.3, n = 0, edit = null, fadeAll = 0, armX = X0;
    function update(dt) {
      addIn -= dt; shift = Math.max(0, shift - dt * 2.4);
      if (fadeAll > 0) { fadeAll -= dt; if (fadeAll <= 0) { links = []; edit = null; n = 0; addIn = 0.4; } return; }
      for (const l of links) { l.y = Math.max(Y, l.y - dt * 4.5); }
      if (edit) { edit.t += dt; if (edit.t > 2.6) fadeAll = 0.6; return; }
      if (addIn <= 0) {
        if (links.length >= MAX) { links.shift(); shift = 1; }
        links.push({ h: hex(), y: Y + 1.2, a: 1 }); n++; addIn = 0.7;
        if (n === 11) edit = { i: 3, t: 0, h: hex() };
      }
      armX += (X0 + (links.length - 1 + shift) * STEP - armX) * Math.min(1, dt * 8);
    }
    function render() {
      const a = fadeAll > 0 ? fadeAll / 0.6 : 1;
      m.shadow(X0 - 0.6, Z - 0.5, X0 + STEP * MAX - 0.2, Z + 0.5, 0.4);
      m.cbox(X0 - 0.6, 0, Z - 0.5, X0 + STEP * MAX - 0.2, 0.42, Z + 0.5, S.W, 0.08);
      m.strip([X0 - 0.4, 0.2, Z + 0.5], [X0 + STEP * MAX - 0.6, 0.2, Z + 0.5], m.led * 0.6);
      for (const x of [X0 - 0.4, X0 + STEP * MAX - 0.4]) m.cbox(x - 0.08, 0, Z - 1.0, x + 0.08, 2.15, Z - 0.84, S.W, 0.03);
      m.cbox(X0 - 0.5, 1.95, Z - 1.02, X0 + STEP * MAX - 0.3, 2.15, Z - 0.82, S.W, 0.06);
      m.cbox(armX - 0.06, 1.95, Z - 0.82, armX + 0.06, 2.05, Z, S.W, 0.02);
      m.cbox(armX - 0.17, 1.45, Z - 0.17, armX + 0.17, 1.95, Z + 0.17, S.D, 0.05);
      m.strip([armX - 0.12, 1.55, Z + 0.17], [armX + 0.1, 1.55, Z + 0.17], Math.max(m.led * 0.5, addIn > 0.5 ? 1 : 0));
      m.g.save(); m.g.globalAlpha = a;
      links.forEach((l, i) => {
        const broken = edit && i > edit.i ? Math.min(1, edit.t / 0.4) * 0.28 : 0;
        const x = X0 + (i + shift) * STEP + broken, isEd = edit && i === edit.i;
        if (i > 0) { const px = X0 + (i - 1 + shift) * STEP + (edit && i - 1 > edit.i ? broken : 0); if (!(edit && i === edit.i + 1)) m.cbox(px + 0.32, Y + 0.12, Z - 0.06, x - 0.32, Y + 0.22, Z + 0.06, S.G, 0.02); }
        m.cbox(x - 0.32, l.y, Z - 0.28, x + 0.32, l.y + 0.34, Z + 0.28, isEd && edit.t > 0.2 ? { top: ["#fbeee6", "#f3d9c9"], left: S.W.left, right: S.W.right, bevel: S.W.bevel } : S.G, 0.07);
        m.text(isEd && edit.t > 0.2 ? edit.h : l.h, x, l.y + 0.34, Z, { size: 9.5, color: isEd && edit.t > 0.2 ? ST.red : S.strong });
      });
      if (edit && edit.t > 0.4) {
        const x = X0 + (edit.i + shift) * STEP + 0.45, [X, Yy] = m.P(x, Y + 0.17, Z), g = m.g;
        g.strokeStyle = ST.red; g.lineWidth = 1.6; g.beginPath(); g.moveTo(X - 4, Yy - 10); g.lineTo(X + 3, Yy - 3); g.lineTo(X - 3, Yy + 3); g.lineTo(X + 4, Yy + 10); g.stroke();
        m.text("Link edited: the next hash no longer matches", x, 2.15, Z - 0.9, { dy: -14, color: ST.red });
      }
      m.g.restore();
      m.text(`Links ${links.length ? n : 0}`, X0 - 0.6, 0, Z + 0.5, { align: "right", dx: -6, dy: 6, color: S.strong });
    }
    m.run(update, render);
  }

  // ================================================================== 9. eval bench
  function bench(m) {
    const Y = 0.6, Z = -0.4, BX0 = -1.3, BX1 = 2.6, DX = -1.9, CK = 0.9;
    const TP = { x0: 2.85, x1: 3.95, z0: -0.95, z1: 0.15 };
    m.extent = [[-5.8, 0, Z + 0.5], [-4.6, 0, Z - 0.6], [DX, 2.1, Z], [CK, 2.7, Z], [TP.x1, 0, TP.z1], [TP.x1, 0, TP.z0], [CK, 0, -2.1], [TP.x0, 0, 0.7]];
    let off = 0, spawnIn = 0, pass = 0, fail = 0, caseN = 0, mark = null, markT = 0, scan = 0;
    const balls = [], chips = [], stack = stackIn((TP.x0 + TP.x1) / 2, (TP.z0 + TP.z1) / 2, 0.03, 8, null);
    const rack = []; for (let i = 0; i < 12; i++) rack.push(railPick());
    const feed = catmull([[-3.6, 0.62, Z], [-2.6, 1.3, Z]], 6);
    function update(dt) {
      off += 1.3 * dt; markT -= dt; scan = Math.max(0, scan - dt * 2.5); stack.update(dt);
      spawnIn -= dt; if (spawnIn <= 0) { balls.push({ rail: rack[caseN % 12], d: 0 }); caseN++; spawnIn = rand(0.7, 0.9); }
      for (let i = balls.length - 1; i >= 0; i--) { const b = balls[i]; b.d += 2.2 * dt; b.p = feed.at(b.d); if (b.d >= feed.len) { balls.splice(i, 1); chips.push({ x: BX0 - 0.4, rail: b.rail, ok: Math.random() < 0.9, ph: "belt" }); } }
      for (let i = chips.length - 1; i >= 0; i--) {
        const c = chips[i];
        if (c.ph === "belt") { c.x += 1.3 * dt; if (!c.checked && c.x >= CK) { c.checked = true; scan = 1; mark = c.ok; markT = 0.7; c.ok ? pass++ : fail++; if (pass + fail >= 60) { pass = c.ok ? 1 : 0; fail = c.ok ? 0 : 1; } } if (c.x > BX1 - 0.05) { c.ph = "fall"; c.y = Y; c.vy = 1; c.z = Z; } }
        else { c.vy -= 9 * dt; c.y += c.vy * dt; const k = Math.min(1, dt * 6); c.x += ((TP.x0 + TP.x1) / 2 - c.x) * k; c.z += ((TP.z0 + TP.z1) / 2 - c.z) * k; if (c.vy < 0 && c.y <= stack.top()) { stack.land({ rail: c.rail, ok: c.ok }); chips.splice(i, 1); } }
      }
    }
    function render() {
      m.binBack(-4.5, Z - 0.55, -3.5, Z + 0.45, 0.3, S.G);
      rack.forEach((r, i) => { const col = i % 4, row = (i / 4) | 0; m.shape(r, -4.35 + col * 0.24, 0.16 + (i >= 12 ? 0 : 0), Z - 0.38 + row * 0.3, 0.1); });
      m.binFront(-4.5, Z - 0.55, -3.5, Z + 0.45, 0.3, S.G, { strip: false });
      m.text("Test cases", -4.5, 0, Z + 0.45, { align: "right", dx: -6, dy: 6, color: S.strong });
      m.channel(feed.pts, 0.13);
      for (const b of balls) m.shape(b.rail, b.p[0], b.p[1], b.p[2], 0.12);
      m.shadow(DX - 0.7, Z - 0.7, DX + 0.6, Z + 0.6, 1.8); m.cbox(DX - 0.7, 0, Z - 0.7, DX + 0.6, 1.8, Z + 0.6, S.G, 0.16);
      m.screen(DX - 0.5, DX + 0.3, 0.95, 1.45, Z + 0.6, "DESK", { size: 9.5 }); m.vents(DX + 0.6, Z - 0.5, Z - 0.1, 0.3, 0.7);
      m.shadow(CK - 0.3, -2.1, CK + 0.3, -1.45, 1.2); m.cbox(CK - 0.32, 0, -2.1, CK + 0.32, 1.25, -1.45, S.W, 0.1);
      for (let i = 0; i < 4; i++) m.card(CK, 1.25 + i * 0.07, -1.78, "upi", { w: 0.28, d: 0.26, stripe: S.led });
      m.text("Answer key", CK + 0.32, 0.6, -1.45, { align: "left", dx: 6, color: S.label });
      m.belt(BX0, BX1, Y, Z - 0.35, Z + 0.35, off);
      for (const c of chips) if (c.ph === "belt") m.card(c.x, Y, Z, c.rail, { xmin: BX0, w: 0.32, d: 0.26 });
      m.cbox(CK - 0.08, 0, Z - 0.62, CK + 0.08, 1.9, Z - 0.48, S.W, 0.03); m.cbox(CK - 0.08, 0, Z + 0.48, CK + 0.08, 1.9, Z + 0.62, S.W, 0.03);
      m.cbox(CK - 0.16, 1.9, Z - 0.65, CK + 0.16, 2.12, Z + 0.65, S.D, 0.06);
      m.strip([CK + 0.16, 1.98, Z - 0.5], [CK + 0.16, 1.98, Z + 0.5], Math.max(scan, m.led * 0.4));
      if (markT > 0) m.text(mark ? "✓ matches the answer key" : "✕ does not match", CK, 2.12, Z, { dy: -14, size: 11, color: mark ? ST.refund : ST.red, alpha: clamp(markT * 3, 0, 1) });
      m.binBack(TP.x0, TP.z0, TP.x1, TP.z1, 0.4);
      stack.draw(m, (x, y, z, c, a) => m.card(x, y, z, c.rail, { alpha: a, w: 0.32, d: 0.26, stripe: c.ok ? ST.refund : ST.red }));
      for (const c of chips) if (c.ph === "fall") m.card(c.x, c.y, c.z, c.rail, { w: 0.32, d: 0.26, stripe: c.ok ? ST.refund : ST.red });
      m.binFront(TP.x0, TP.z0, TP.x1, TP.z1, 0.4);
      m.text(`✓ ${pass}   ✕ ${fail}`, TP.x0, 0, TP.z1, { align: "right", dx: -8, dy: 6, color: S.strong });
      m.text("this run, synthetic cases", TP.x0, 0, TP.z1, { align: "right", dx: -8, dy: 20, size: 9.5 });
    }
    m.run(update, render);
  }

  // ================================================================== 10. rules-change alert
  function watch(m) {
    const DOCS = ["RBI TAT circular", "NPCI UDIR rules", "Visa dispute rules"];
    const DX0 = -3.3, DX1 = -1.7, DZ = -1.2;
    const SHELF = { x0: 0.6, x1: 3.9, z0: -0.4, z1: 0.9 };
    const CARDS = []; for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) CARDS.push({ x: SHELF.x0 + 0.62 + c * 1.05, z: SHELF.z0 + 0.32 + r * 0.66, rail: ["upi", "card", "autopay"][(r + c) % 3], on: 0 });
    m.extent = [[DX0 - 0.3, 0, DZ + 0.6], [DX0, 2.7, DZ - 0.4], [DX1, 2.6, DZ - 0.4], [0.2, 2.9, -1.6], [SHELF.x1, 0, SHELF.z1], [SHELF.x1, 0, SHELF.z0], [SHELF.x0, 0, SHELF.z1 + 0.4]];
    let t = 0, cycle = 0, hit = [], swing = 0, alert = 0;
    function newCycle() { cycle++; const a = (Math.random() * 6) | 0; let b = (a + 1 + ((Math.random() * 4) | 0)) % 6; hit = [a, b]; }
    newCycle();
    function update(dt) {
      t += dt;
      const T = t % 4.6;
      if (T < dt) newCycle();
      alert = T > 1.5 && T < 4.0 ? 1 : Math.max(0, alert - dt * 2);
      swing = T > 1.75 && T < 3.0 ? Math.sin((T - 1.75) * 16) * (1 - (T - 1.75) / 1.25) : 0;
      CARDS.forEach((c, i) => { const target = hit.includes(i) && T > 2.2 && T < 4.2 ? 1 : 0; c.on += (target - c.on) * Math.min(1, dt * 6); });
    }
    function render() {
      const T = t % 4.6, g = m.g;
      // the watched page on a stand
      m.shadow(DX0, DZ - 0.5, DX1, DZ + 0.3, 1.2);
      m.cbox(DX0 + 0.3, 0, DZ - 0.3, DX1 - 0.3, 0.5, DZ + 0.3, S.W, 0.06);
      const top = 2.5, bot = 0.6, lean = 0.4;
      m.face([[DX0, bot, DZ + 0.1], [DX1, bot, DZ + 0.1], [DX1, top, DZ + 0.1 - lean], [DX0, top, DZ + 0.1 - lean]], ["#ffffff", "#f1f3ee"]);
      for (let i = 0; i < 7; i++) {
        const u = (i + 1) / 8.5, y = lerp(top - 0.12, bot, u), z = DZ + 0.1 - lean * (y - bot) / (top - bot), changed = i === 3 && T > 1.5 && T < 4.2;
        const len = i === 0 ? 0.55 : [0.9, 0.75, 0.85, 0.6, 0.8, 0.7][i - 1];
        if (changed) m.face([[DX0 + 0.12, y - 0.07, z], [DX0 + 0.12 + 1.35 * 0.9, y - 0.07, z], [DX0 + 0.12 + 1.35 * 0.9, y + 0.07, z], [DX0 + 0.12, y + 0.07, z]], rgba(ST.verify, 0.18), { line: false });
        m.line([DX0 + 0.15, y, z], [DX0 + 0.15 + 1.3 * (changed ? 0.45 : len), y, z], i === 0 ? S.strong : changed ? ST.verify : "#cdd3c9", Math.max(1, m.s * (i === 0 ? 0.05 : 0.03)));
      }
      m.text(DOCS[cycle % 3], (DX0 + DX1) / 2, top, DZ - 0.3, { dy: -12, color: S.strong });
      // the watcher: a lens on a post, looking at the page
      m.cyl(-0.9, -1.8, 0, 1.9, 0.05);
      m.cbox(-1.15, 1.9, -2.05, -0.65, 2.25, -1.55, S.W, 0.08);
      m.dot(-0.65, 2.08, -1.62, 0.06, alert ? ST.verify : S.led, alert ? 1 : 0.5 + 0.5 * Math.sin(t * 4));
      m.text(alert ? "source changed" : "watching", -0.9, 2.25, -1.8, { dy: -14, color: alert ? ST.verify : S.label });
      // the bell
      const [bx, byy] = m.P(0.25, 2.55, -1.55); m.cyl(0.25, -1.55, 0, 2.2, 0.05);
      g.save(); g.translate(bx, byy); g.rotate(swing * 0.35); const r = m.s * 0.32;
      const gb = g.createLinearGradient(-r, 0, r, 0); gb.addColorStop(0, "#f6efe0"); gb.addColorStop(0.4, "#e7d6b0"); gb.addColorStop(1, "#c9ac6e");
      g.beginPath(); g.moveTo(-r * 0.2, -r * 0.6); g.quadraticCurveTo(-r * 0.75, -r * 0.55, -r * 0.8, r * 0.45); g.lineTo(-r, r * 0.62); g.lineTo(r, r * 0.62); g.lineTo(r * 0.8, r * 0.45); g.quadraticCurveTo(r * 0.75, -r * 0.55, r * 0.2, -r * 0.6); g.closePath();
      g.fillStyle = gb; g.fill(); g.strokeStyle = S.line; g.lineWidth = S.lw; g.stroke();
      g.beginPath(); g.arc(0, r * 0.75, r * 0.14, 0, TAU); g.fillStyle = "#c9ac6e"; g.fill(); g.restore();
      if (Math.abs(swing) > 0.05) { g.save(); g.strokeStyle = rgba("#c9ac6e", 0.8); g.lineWidth = 1.4; for (const k of [1, 1.6]) { g.beginPath(); g.arc(bx, byy, r * k * 1.3, -0.6, 0.6); g.stroke(); g.beginPath(); g.arc(bx, byy, r * k * 1.3, Math.PI - 0.6, Math.PI + 0.6); g.stroke(); } g.restore(); }
      // the shelf of open cases; the ones that use the changed rule light up
      m.shadow(SHELF.x0, SHELF.z0, SHELF.x1, SHELF.z1, 0.5);
      m.cbox(SHELF.x0, 0, SHELF.z0, SHELF.x1, 0.5, SHELF.z1, S.W, 0.08);
      if (T > 2.0 && T < 4.2) {
        const u = clamp((T - 2.0) / 0.4, 0, 1), from = m.P(DX1, 1.6, DZ - 0.1);
        g.save(); g.setLineDash([4, 4]); g.strokeStyle = rgba(ST.verify, 0.7 * clamp((4.2 - T) * 3, 0, 1)); g.lineWidth = 1.2;
        for (const i of hit) { const c = CARDS[i], to = m.P(c.x, 0.6, c.z); g.beginPath(); g.moveTo(from[0], from[1]); g.lineTo(lerp(from[0], to[0], u), lerp(from[1], to[1], u)); g.stroke(); }
        g.restore();
      }
      CARDS.forEach((c) => {
        if (c.on > 0.02) { g.save(); const [X, Y] = m.P(c.x, 0.55, c.z); const gr = g.createRadialGradient(X, Y, 0, X, Y, m.s * 0.8); gr.addColorStop(0, rgba(ST.verify, 0.28 * c.on)); gr.addColorStop(1, rgba(ST.verify, 0)); g.fillStyle = gr; g.fillRect(X - m.s, Y - m.s, m.s * 2, m.s * 2); g.restore(); }
        m.card(c.x, 0.5, c.z, c.rail, { verify: c.on > 0.5 });
      });
      m.text(T > 2.3 && T < 4.2 ? "2 cases use this rule: flagged verify" : "Open cases", SHELF.x0, 0, SHELF.z1, { align: "right", dx: -8, dy: 6, color: T > 2.3 && T < 4.2 ? ST.verify : S.strong });
    }
    m.run(update, render);
  }

  const MACHINES = { intake, sorter, press, assembler, fender, gate, guard, chain, bench, watch };
  const all = [];
  window.__fendrStudio = { all, step(sec) { for (const i of all) { for (let k = 0; k < sec * 60; k++) { i.time += 1 / 60; i.update(1 / 60); } i.draw(); } } };
  function boot() {
    for (const host of document.querySelectorAll("[data-studio]")) {
      try { const m = new Iso(host); MACHINES[host.dataset.studio](m); all.push(m); }
      catch (e) { console.warn("Fendr machine could not start:", host.dataset.studio, e); }
    }
  }
  boot();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => all.forEach((m) => { if (!m.raf) m.draw(); }));
})();
