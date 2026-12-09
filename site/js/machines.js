/* Fendr feature machines: small lit 3D machines that show what each part of the desk does.
   One ball = one payment problem. Its shape says the rail (sphere = UPI, tile = card, ring = AutoPay,
   spark = AI agent); its color is that rail's color from the brand tokens. Status colors keep their
   meaning: red = fraud routed. Everything is drawn in code with Three.js (r149, MIT, in assets/vendor).
   Each machine renders only while it is on screen. With reduced motion, it shows one still frame.

   Machine 1, "intake": four provider pipes pour problems into one hopper; each comes out as a case card
   on one conveyor, into one queue.
   Machine 2, "sorter": a scanner reads each case card; pushers sort it into its bin; fraud claims ride to
   the end and drop to the risk team, because Fendr routes them and never decides them. */
(function () {
  "use strict";
  if (!window.THREE) return;
  const T = THREE;
  T.ColorManagement.legacyMode = false;
  const REDUCE = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const TAU = Math.PI * 2;
  const rand = (a, b) => a + Math.random() * (b - a);
  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = (t) => t * t * (3 - 2 * t);

  // ------------------------------------------------------------------ palette (brand tokens, dark ground)
  const C = { paper: 0xefece4, sand: 0xc8c5ba, sage: 0x8fa68e, sage6: 0x617760, metal: 0x3d3d3b,
              plinth: 0x2b2b2a, ink: 0x1c1c1c, red: 0xe05040 };
  const RAIL = {
    upi: { color: 0x1fa592, css: "#1fa592", name: "UPI" },
    card: { color: 0x6688ee, css: "#6688ee", name: "Card" },
    autopay: { color: 0xc08d14, css: "#c08d14", name: "AutoPay" },
    agent: { color: 0x9d86ef, css: "#9d86ef", name: "AI agent" },
  };
  function pick(weights) { // {key: weight}
    let r = Math.random() * Object.values(weights).reduce((a, b) => a + b, 0);
    for (const k in weights) { r -= weights[k]; if (r <= 0) return k; }
    return Object.keys(weights)[0];
  }

  const std = (color, o) => new T.MeshStandardMaterial(Object.assign({ color, roughness: 0.55, metalness: 0.05 }, o || {}));
  // Two looks share the same machines: "detail" (dark ground, glass and metal, live labels) and "calm"
  // (light ground, matte clay colors, slower, no floating labels). M and RAILMAT point at the look being built.
  function makeMats(calm) {
    if (calm) return {
      paper: std(0xffffff, { roughness: 0.9 }), paperDS: std(0xffffff, { roughness: 0.9, side: T.DoubleSide }),
      sand: std(0xdcd6ca, { roughness: 0.92 }), metal: std(0xb5afa2, { roughness: 0.85 }), ink: std(0xa39d90, { roughness: 0.9 }),
      sage: std(0xa9bca6, { roughness: 0.85 }), sage6: std(0x8fa68e, { roughness: 0.85 }), plinth: std(0xd9d4c8, { roughness: 0.95 }),
      glass: new T.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.15, transparent: true, opacity: 0.28, side: T.DoubleSide, depthWrite: false }),
      red: std(0xe0705c, { roughness: 0.8 }),
    };
    return {
    paper: std(C.paper, { roughness: 0.62 }),
    paperDS: std(C.paper, { roughness: 0.62, side: T.DoubleSide }),
    sand: std(C.sand, { roughness: 0.7 }),
    metal: std(C.metal, { roughness: 0.32, metalness: 0.65 }),
    ink: std(0x252524, { roughness: 0.45, metalness: 0.3 }),
    sage: std(C.sage, { roughness: 0.42 }),
    sage6: std(C.sage6, { roughness: 0.42 }),
    plinth: std(C.plinth, { roughness: 0.9 }),
    glass: new T.MeshPhysicalMaterial({ color: 0xdfeadf, roughness: 0.08, metalness: 0, transparent: true, opacity: 0.2,
                                        side: T.DoubleSide, depthWrite: false, clearcoat: 1, clearcoatRoughness: 0.1 }),
    red: std(C.red, { roughness: 0.4, emissive: 0x5a120a, emissiveIntensity: 0.6 }),
    };
  }
  function makeRailMats(calm) {
    const o = {};
    for (const k in RAIL) o[k] = calm ? std(RAIL[k].color, { roughness: 0.7 })
      : new T.MeshPhysicalMaterial({ color: RAIL[k].color, roughness: 0.28, metalness: 0.05, clearcoat: 0.8, clearcoatRoughness: 0.2 });
    return o;
  }
  const LOOKS = { detail: { M: makeMats(false), R: makeRailMats(false) } };
  let STYLE = "detail", M = LOOKS.detail.M, RAILMAT = LOOKS.detail.R;
  function useLook(style) {
    STYLE = style === "calm" ? "calm" : "detail";
    if (!LOOKS[STYLE]) LOOKS[STYLE] = { M: makeMats(true), R: makeRailMats(true) };
    M = LOOKS[STYLE].M; RAILMAT = LOOKS[STYLE].R;
  }
  const lamp = (color) => new T.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.15, roughness: 0.3 });

  // ------------------------------------------------------------------ geometry helpers
  function mesh(geo, mat, cast = true, recv = true) { const m = new T.Mesh(geo, mat); m.castShadow = cast; m.receiveShadow = recv; return m; }
  function box(w, h, d, mat) { return mesh(new T.BoxGeometry(w, h, d), mat); }
  function cyl(rt, rb, h, mat, seg = 32, open = false) { return mesh(new T.CylinderGeometry(rt, rb, h, seg, 1, open), mat); }
  function roundedRect(w, d, r) {
    const s = new T.Shape(), x = -w / 2, y = -d / 2;
    s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
    s.lineTo(x + w, y + d - r); s.quadraticCurveTo(x + w, y + d, x + w - r, y + d);
    s.lineTo(x + r, y + d); s.quadraticCurveTo(x, y + d, x, y + d - r);
    s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
    return s;
  }
  function slab(w, d, h, r, mat) { // a rounded slab, top face at y = 0
    const g = new T.ExtrudeGeometry(roundedRect(w, d, r), { depth: h, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 3, curveSegments: 10 });
    g.rotateX(-Math.PI / 2); g.translate(0, -h - 0.05, 0);
    return mesh(g, mat, false, true);
  }
  function tray(w, d, h, wall, mat, rimMat) { // an open box, floor at y = 0
    const g = new T.Group();
    const f = box(w, wall, d, mat); f.position.y = wall / 2; g.add(f);
    const sides = [[w, h, wall, 0, d / 2 - wall / 2], [w, h, wall, 0, -d / 2 + wall / 2], [wall, h, d, w / 2 - wall / 2, 0], [wall, h, d, -w / 2 + wall / 2, 0]];
    for (const [a, b, c, x, z] of sides) { const s = box(a, b, c, mat); s.position.set(x, h / 2, z); g.add(s); }
    if (rimMat) {
      for (const [a, b, c, x, z] of sides) { const s = box(a + 0.02, 0.05, c + 0.02, rimMat); s.position.set(x, h, z); g.add(s); }
    }
    return g;
  }
  function tubeBetween(a, b, r, mat) {
    return mesh(new T.TubeGeometry(new T.LineCurve3(a, b), 1, r, 10, false), mat);
  }
  function orient(obj, dir) { obj.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), dir.clone().normalize()); }

  // The shapes: one per rail
  const SHAPES = {
    upi: new T.SphereGeometry(0.3, 32, 20),
    card: new T.BoxGeometry(0.58, 0.16, 0.4),
    autopay: new T.TorusGeometry(0.23, 0.095, 16, 32),
    agent: new T.OctahedronGeometry(0.33),
  };
  const BALL_R = 0.3;

  // The case card: paper, with the rail's stripe and a few printed lines on top
  const CARD = { w: 0.92, h: 0.07, d: 0.64 };
  const CARD_GEO = new T.BoxGeometry(CARD.w, CARD.h, CARD.d);
  const cardTops = {};
  function cardTop(rail, style) {
    const key = rail + style;
    if (cardTops[key]) return cardTops[key];
    const cv = document.createElement("canvas"); cv.width = 256; cv.height = 180;
    const g = cv.getContext("2d");
    g.fillStyle = "#f6f5f0"; g.fillRect(0, 0, 256, 180);
    g.fillStyle = RAIL[rail].css; g.fillRect(0, 0, 22, 180);
    g.beginPath(); g.arc(58, 42, 14, 0, TAU); g.fill();
    g.fillStyle = "#1c1c1c"; g.fillRect(84, 32, 120, 16);
    g.fillStyle = "#c8c5ba"; g.fillRect(44, 78, 180, 11); g.fillRect(44, 104, 150, 11); g.fillRect(44, 130, 104, 11);
    g.fillStyle = "#617760"; g.fillRect(184, 126, 44, 22);
    const t = new T.CanvasTexture(cv); t.encoding = T.sRGBEncoding; t.anisotropy = 4;
    const side = std(style === "calm" ? 0xf1eee7 : 0xe7e4db, { roughness: 0.7 });
    const top = new T.MeshStandardMaterial({ map: t, roughness: 0.65 });
    return (cardTops[key] = [side, side, top, side, side, side]);
  }
  function makeCard(rail, style) { const m = mesh(CARD_GEO, cardTop(rail, style)); return m; }

  // A conveyor belt along x, top surface at y = by. Returns {group, update(dt)}.
  function conveyor(x0, x1, by, z, width, speed) {
    const g = new T.Group(), len = x1 - x0, cx = (x0 + x1) / 2;
    const cv = document.createElement("canvas"); cv.width = 128; cv.height = 32;
    const calmBelt = STYLE === "calm";
    const c2 = cv.getContext("2d"); c2.fillStyle = calmBelt ? "#e2ded4" : "#2f2f2d"; c2.fillRect(0, 0, 128, 32);
    c2.fillStyle = calmBelt ? "#d3cec2" : "#3d3d3a"; for (let i = 0; i < 4; i++) c2.fillRect(i * 32, 0, 14, 32);
    const tex = new T.CanvasTexture(cv); tex.encoding = T.sRGBEncoding; tex.wrapS = tex.wrapT = T.RepeatWrapping;
    tex.repeat.set(len / 1.0, 1);
    const top = new T.MeshStandardMaterial({ map: tex, roughness: 0.85 });
    const belt = mesh(new T.BoxGeometry(len, 0.05, width), [M.ink, M.ink, top, M.ink, M.ink, M.ink]);
    belt.position.set(cx, by - 0.025, z); g.add(belt);
    const frame = box(len + 0.1, 0.26, width + 0.16, M.metal); frame.position.set(cx, by - 0.18, z); g.add(frame);
    for (const s of [-1, 1]) { const rail = box(len, 0.08, 0.06, M.sand); rail.position.set(cx, by + 0.03, z + s * (width / 2 + 0.06)); g.add(rail); }
    const rollers = [];
    for (const x of [x0, x1]) {
      const geo = new T.CylinderGeometry(0.17, 0.17, width + 0.2, 20); geo.rotateX(Math.PI / 2);
      const r = mesh(geo, M.metal); r.position.set(x, by - 0.17, z); g.add(r); rollers.push(r);
      const cap = mesh(new T.CylinderGeometry(0.07, 0.07, width + 0.3, 10).rotateX(Math.PI / 2), M.sage6); cap.position.copy(r.position); g.add(cap);
    }
    const legs = Math.max(2, Math.round(len / 2.4));
    for (let i = 0; i <= legs; i++) for (const s of [-1, 1]) {
      const l = box(0.09, by - 0.3, 0.09, M.metal); l.position.set(x0 + 0.25 + (len - 0.5) * i / legs, (by - 0.3) / 2, z + s * (width / 2 - 0.02)); g.add(l);
    }
    return { group: g, update(dt) { tex.offset.x -= (speed * dt) / 1.0; for (const r of rollers) r.rotation.z -= (speed * dt) / 0.17; } };
  }

  // ------------------------------------------------------------------ the stage: renderer, camera, lights, labels
  class Stage {
    constructor(host, bounds) {
      this.host = host; this.bounds = bounds;
      this.canvas = host.querySelector("canvas");
      this.layer = host.querySelector(".mach__labels");
      const r = (this.renderer = new T.WebGLRenderer({ canvas: this.canvas, antialias: true, alpha: true }));
      r.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
      r.outputEncoding = T.sRGBEncoding; r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = STYLE === "calm" ? 0.9 : 1.08; this.calm = STYLE === "calm"; this.pace = this.calm ? 0.62 : 1;
      r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap;
      this.scene = new T.Scene();
      this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0.1, 120);
      this.target = new T.Vector3(0, 1.6, 0);
      this.offset = new T.Vector3(11, 9.2, 13.5);
      this.par = { x: 0, y: 0, tx: 0, ty: 0 };
      this.labels = [];
      const s = this.scene;
      s.add(this.calm ? new T.HemisphereLight(0xffffff, 0xb9b3a6, 0.95) : new T.HemisphereLight(0xf6f5f0, 0x1c1c1c, 0.75));
      const key = new T.DirectionalLight(0xfff1e2, this.calm ? 1.7 : 2.0); key.position.set(8, 15, 10); key.castShadow = true;
      key.shadow.mapSize.set(2048, 2048);
      Object.assign(key.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 50 });
      key.shadow.bias = -0.0005; key.shadow.normalBias = 0.03; s.add(key);
      const rim = new T.DirectionalLight(0xbcd4ff, this.calm ? 0.25 : 0.6); rim.position.set(-10, 7, -8); s.add(rim);
      const fill = new T.DirectionalLight(0xffffff, 0.28); fill.position.set(-4, 3, 10); s.add(fill);
      this.visible = false; this.raf = 0;
      new ResizeObserver(() => { this.fit(); if (REDUCE || !this.raf) this.draw(); }).observe(host);
      new IntersectionObserver((es) => { this.visible = es[0].isIntersecting; if (this.visible) this.play(); }, { threshold: 0.05 }).observe(host);
      host.addEventListener("pointermove", (e) => { const b = host.getBoundingClientRect(); this.par.tx = (e.clientX - b.left) / b.width - 0.5; this.par.ty = (e.clientY - b.top) / b.height - 0.5; });
      host.addEventListener("pointerleave", () => { this.par.tx = 0; this.par.ty = 0; });
    }
    label(html, cls, pos) {
      const el = document.createElement("div"); el.className = "mlab " + (cls || "");
      const inner = document.createElement("span"); inner.innerHTML = html; el.appendChild(inner);
      this.layer.appendChild(el);
      const L = { el, inner, pos, set: (h) => { inner.innerHTML = h; } };
      this.labels.push(L); return L;
    }
    placeCam() {
      const o = this.offset.clone().applyAxisAngle(new T.Vector3(0, 1, 0), this.par.x * 0.22);
      o.y += -this.par.y * 1.6;
      this.cam.position.copy(this.target).add(o); this.cam.lookAt(this.target); this.cam.updateMatrixWorld();
    }
    fit() {
      const w = Math.max(1, this.host.clientWidth), h = Math.max(1, this.host.clientHeight);
      this.w = w; this.h = h; this.renderer.setSize(w, h, false);
      const saved = { ...this.par }; this.par.x = this.par.y = 0; this.placeCam(); Object.assign(this.par, saved);
      const inv = this.cam.matrixWorldInverse, b = this.bounds, v = new T.Vector3();
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      for (const X of [b.min.x, b.max.x]) for (const Y of [b.min.y, b.max.y]) for (const Z of [b.min.z, b.max.z]) {
        v.set(X, Y, Z).applyMatrix4(inv); x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); y0 = Math.min(y0, v.y); y1 = Math.max(y1, v.y);
      }
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; let bw = (x1 - x0) * 1.04, bh = (y1 - y0) * 1.06;
      const a = w / h; if (bw / bh > a) bh = bw / a; else bw = bh * a;
      Object.assign(this.cam, { left: cx - bw / 2, right: cx + bw / 2, top: cy + bh / 2, bottom: cy - bh / 2 });
      this.cam.updateProjectionMatrix();
    }
    draw() {
      this.placeCam();
      this.renderer.render(this.scene, this.cam);
      const v = new T.Vector3();
      for (const L of this.labels) {
        v.copy(typeof L.pos === "function" ? L.pos() : L.pos).project(this.cam);
        L.el.style.transform = `translate(${((v.x + 1) / 2) * this.w}px, ${((1 - v.y) / 2) * this.h}px)`;
      }
    }
    start(update) {
      this.update = update; this.fit();
      if (REDUCE) { for (let i = 0; i < 600; i++) update(1 / 60); this.draw(); return; }
      this.play();
    }
    play() {
      if (REDUCE || this.raf || !this.update) return;
      let last = performance.now();
      const tick = (now) => {
        if (!this.visible) { this.raf = 0; return; }
        const dt = Math.min(0.05, (now - last) / 1000) * this.pace; last = now;
        this.update(dt);
        const k = 1 - Math.exp(-4 * dt); this.par.x += (this.par.tx - this.par.x) * k; this.par.y += (this.par.ty - this.par.y) * k;
        this.draw();
        this.raf = requestAnimationFrame(tick);
      };
      this.raf = requestAnimationFrame(tick);
    }
  }

  // A card's journey off a belt end into a stacked tray. Shared by both machines.
  function stacker(scene, x, z, baseY, max, onLand) {
    const S = { n: 0, cards: [], flushing: [] };
    S.land = (card) => {
      card.position.set(x + rand(-0.06, 0.06), baseY + CARD.h / 2 + S.n * CARD.h * 1.02, z + rand(-0.05, 0.05));
      card.rotation.set(0, rand(-0.18, 0.18), 0); S.n++; S.cards.push(card); onLand && onLand();
      if (S.n >= max) { S.flushing = S.cards; S.cards = []; S.n = 0; S.t = 0; }
    };
    S.update = (dt) => {
      if (!S.flushing.length) return;
      S.t += dt; const k = clamp(1 - S.t / 0.45, 0, 1);
      for (const c of S.flushing) { c.scale.setScalar(Math.max(0.001, k)); c.position.y += dt * 0.6; }
      if (k <= 0) { for (const c of S.flushing) scene.remove(c); S.flushing = []; }
    };
    return S;
  }

  // ================================================================== machine 1: intake hopper
  function intake(host) {
    const look = STYLE;
    const st = new Stage(host, new T.Box3(new T.Vector3(-6.1, -0.4, -5.9), new T.Vector3(6.5, 8.0, 1.3)));
    st.target.set(-0.2, 2.6, -0.4);
    const S = st.scene;
    const pl = slab(12.6, 7.4, 0.5, 0.6, M.plinth); pl.position.set(0.2, 0, -2.3); S.add(pl);

    // hopper
    const H = new T.Vector3(-2.6, 0, -0.4), yB = 2.35, yT = 4.6, rB = 0.42, rT = 2.0;
    const rWall = (y) => rB + ((rT - rB) * (y - yB)) / (yT - yB);
    const yWall = (r) => yB + ((r - rB) * (yT - yB)) / (rT - rB);
    const funnel = mesh(new T.CylinderGeometry(rT, rB, yT - yB, 72, 1, true), M.glass, false, false);
    funnel.position.set(H.x, (yB + yT) / 2, H.z); funnel.renderOrder = 2; S.add(funnel);
    const rim = mesh(new T.TorusGeometry(rT, 0.08, 14, 80).rotateX(Math.PI / 2), M.paper); rim.position.set(H.x, yT, H.z); S.add(rim);
    const band = mesh(new T.TorusGeometry(rWall(3.5) + 0.02, 0.05, 10, 72).rotateX(Math.PI / 2), M.sage); band.position.set(H.x, 3.5, H.z); S.add(band);
    for (let k = 0; k < 8; k++) {
      const a = (k / 8) * TAU + 0.2;
      S.add(tubeBetween(new T.Vector3(H.x + Math.cos(a) * rB, yB, H.z + Math.sin(a) * rB), new T.Vector3(H.x + Math.cos(a) * rT, yT, H.z + Math.sin(a) * rT), 0.035, M.paper));
    }
    const neck = cyl(rB + 0.04, rB + 0.04, 0.55, M.metal); neck.position.set(H.x, yB - 0.27, H.z); S.add(neck);
    for (let k = 0; k < 4; k++) {
      const a = (k / 4) * TAU + Math.PI / 4, lx = H.x + Math.cos(a) * 1.45, lz = H.z + Math.sin(a) * 1.45;
      const leg = cyl(0.07, 0.07, yB + 0.75, M.metal, 12); leg.position.set(lx, (yB + 0.75) / 2, lz); S.add(leg);
      const foot = cyl(0.16, 0.18, 0.08, M.metal, 16); foot.position.set(lx, 0.04, lz); S.add(foot);
    }
    // the case printer under the neck
    const printer = box(1.6, 1.25, 1.5, M.sand); printer.position.set(H.x, 0.62, H.z); S.add(printer);
    const pcap = box(1.7, 0.1, 1.6, M.paper); pcap.position.set(H.x, 1.3, H.z); S.add(pcap);
    const collar = cyl(0.36, 0.5, 0.55, M.metal); collar.position.set(H.x, 1.6, H.z); S.add(collar);
    const slot = box(0.04, 0.16, 1.05, M.ink); slot.position.set(H.x + 0.81, 0.8, H.z); S.add(slot);
    const pLamp = mesh(new T.SphereGeometry(0.11, 16, 12), lamp(C.sage)); pLamp.position.set(H.x + 0.5, 1.42, H.z + 0.55); S.add(pLamp);
    const vent = box(0.9, 0.5, 0.03, M.metal); vent.position.set(H.x, 0.68, H.z + 0.76); S.add(vent);

    // conveyor to the queue tray
    const by = 0.86, bx0 = H.x + 0.85, bx1 = 4.3, speed = 1.45;
    const belt = conveyor(bx0, bx1, by, H.z, 1.2, speed); S.add(belt.group);
    const qx = 5.35, qz = H.z;
    const qt = tray(1.5, 1.2, 0.5, 0.06, M.paper, M.sage6); qt.position.set(qx, 0, qz); S.add(qt);
    let queue = 112;
    const qLabel = st.label(`One queue <b>${queue}</b>`, "mlab--sage", new T.Vector3(qx + 0.2, 1.75, qz));
    const stack = stacker(S, qx, qz, 0.06, 7, () => { queue++; qLabel.set(`One queue <b>${queue}</b>`); });

    // four provider pipes
    const pipes = [];
    const names = ["PSP A", "PSP B", "PSP C", "PSP D"];
    for (let i = 0; i < 4; i++) {
      const a = Math.PI * (1.08 + i * 0.27);
      const mouth = new T.Vector3(H.x + Math.cos(a) * 1.05, 5.55, H.z + Math.sin(a) * 1.05);
      const start = new T.Vector3(-5.0 + i * 2.1, 6.9, -4.6);
      const curve = new T.CatmullRomCurve3([start, new T.Vector3(start.x, 7.2, -3.4), new T.Vector3(lerp(start.x, mouth.x, 0.6), 7.0, lerp(-3.4, mouth.z, 0.6)), new T.Vector3(mouth.x, 6.3, mouth.z), mouth]);
      S.add(mesh(new T.TubeGeometry(curve, 80, 0.2, 18, false), M.paper));
      for (const t of [0.04, 0.55, 0.985]) {
        const p = curve.getPointAt(t), d = curve.getTangentAt(t);
        const c = mesh(new T.CylinderGeometry(0.27, 0.27, 0.12, 22), t > 0.9 ? M.sage6 : M.metal); c.position.copy(p); orient(c, d); S.add(c);
      }
      const cab = box(1.1, 1.3, 1.0, M.sand); cab.position.set(start.x, 6.4, start.z - 0.35); S.add(cab);
      const cabTop = box(1.2, 0.1, 1.1, M.paper); cabTop.position.set(start.x, 7.1, start.z - 0.35); S.add(cabTop);
      const post = box(0.16, 5.8, 0.16, M.metal); post.position.set(start.x, 2.9, start.z - 0.35); S.add(post);
      const lm = lamp(C.sage); const l = mesh(new T.SphereGeometry(0.12, 16, 12), lm); l.position.set(start.x + 0.35, 7.25, start.z - 0.1); S.add(l);
      const ml = lamp(C.sage); const m2 = mesh(new T.SphereGeometry(0.08, 12, 10), ml); m2.position.copy(mouth).add(new T.Vector3(0, 0.5, 0.22)); S.add(m2);
      st.label(names[i], "", new T.Vector3(start.x, 7.75, start.z - 0.35));
      pipes.push({ mouth, lamps: [lm, ml], glow: 0 });
    }
    st.label("Any format in", "mlab--quiet", new T.Vector3(H.x + 1.4, yT + 0.25, H.z + 1.6));

    // the simulation
    const balls = [], cards = [], pending = [];
    let spawnIn = 0.2, printGlow = 0;
    function spawn() {
      const p = pipes[(Math.random() * 4) | 0];
      const rail = pick({ upi: 0.38, card: 0.3, autopay: 0.17, agent: 0.15 });
      const m = mesh(SHAPES[rail], RAILMAT[rail]); m.position.copy(p.mouth); S.add(m);
      const a = Math.atan2(p.mouth.z - H.z, p.mouth.x - H.x), tan = rand(1.2, 1.7), out = rand(0.05, 0.25);
      const v = new T.Vector3(-Math.sin(a) * tan + Math.cos(a) * out, -0.3, Math.cos(a) * tan + Math.sin(a) * out);
      balls.push({ m, rail, ph: "fall", v, spin: new T.Vector3(rand(-4, 4), rand(-4, 4), rand(-4, 4)) });
      p.glow = 1;
    }
    function update(dt) {
      belt.update(dt); stack.update(dt);
      spawnIn -= dt;
      if (spawnIn <= 0) { if (pending.length + balls.length < 9) spawn(); spawnIn = rand(0.4, 0.95); }
      for (const p of pipes) { p.glow = Math.max(0, p.glow - dt * 2.2); for (const l of p.lamps) l.emissiveIntensity = 0.15 + p.glow * 2.2; }
      printGlow = Math.max(0, printGlow - dt * 2); pLamp.material.emissiveIntensity = 0.15 + printGlow * 2.4;

      for (let i = balls.length - 1; i >= 0; i--) {
        const b = balls[i], p = b.m.position;
        b.m.rotation.x += b.spin.x * dt; b.m.rotation.y += b.spin.y * dt; b.m.rotation.z += b.spin.z * dt;
        if (b.ph === "fall") {
          b.v.y -= 9.5 * dt; p.addScaledVector(b.v, dt);
          const dx = p.x - H.x, dz = p.z - H.z, d = Math.hypot(dx, dz);
          if (p.y < yT && d + BALL_R * 0.7 >= rWall(p.y)) {
            b.ph = "spin"; b.a = Math.atan2(dz, dx); b.r0 = Math.min(d, rWall(p.y) - BALL_R * 0.7); b.s = 0; b.dur = rand(1.5, 2.1);
          }
        } else if (b.ph === "spin") {
          b.s = Math.min(1, b.s + dt / b.dur);
          const r = lerp(b.r0, 0.08, Math.pow(b.s, 1.5));
          b.a += (1.15 / Math.max(r, 0.25)) * dt * 2.2;
          const yy = yWall(r + BALL_R * 0.75) + BALL_R * 0.55;
          p.set(H.x + Math.cos(b.a) * r, Math.max(yy, yB - 0.1), H.z + Math.sin(b.a) * r);
          b.spin.multiplyScalar(1); b.m.rotation.y += dt * 6;
          if (b.s >= 1) { b.ph = "drop"; b.vy = -1; }
        } else {
          b.vy -= 9.5 * dt; p.y += b.vy * dt;
          if (p.y < 1.55) { S.remove(b.m); balls.splice(i, 1); pending.push(b.rail); }
        }
      }

      // print a case card when the slot is clear
      const lastCard = cards[cards.length - 1];
      if (pending.length && (!lastCard || lastCard.m.position.x > bx0 + 1.1 || lastCard.ph === "drop")) {
        const rail = pending.shift(); const m = makeCard(rail, look);
        m.position.set(bx0 - 0.55, by + CARD.h / 2, H.z); m.scale.set(1, 1, 0.96); S.add(m);
        cards.push({ m, ph: "print", t: 0 }); printGlow = 1;
      }
      for (let i = cards.length - 1; i >= 0; i--) {
        const c = cards[i], p = c.m.position;
        if (c.ph === "print") {
          c.t += dt / 0.55; p.x = bx0 - 0.55 + 0.9 * ease(Math.min(1, c.t));
          if (c.t >= 1) c.ph = "belt";
        } else if (c.ph === "belt") {
          p.x += speed * dt;
          if (p.x > bx1 + 0.05) { c.ph = "drop"; c.vy = 1.5; }
        } else {
          c.vy -= 9.5 * dt; p.y += c.vy * dt; p.x += (qx - p.x) * Math.min(1, dt * 6);
          if (c.vy > 0) c.m.rotation.z -= 2.2 * dt; else c.m.rotation.z *= 1 - Math.min(1, dt * 9); // tip, then settle flat
          const top = 0.06 + CARD.h / 2 + stack.n * CARD.h * 1.02;
          if (c.vy < 0 && p.y <= top) { stack.land(c.m); cards.splice(i, 1); }
        }
      }
    }
    st.start(update);
    return st;
  }

  // ================================================================== machine 2: sorter
  function sorter(host) {
    const look = STYLE;
    const st = new Stage(host, new T.Box3(new T.Vector3(-8.0, -0.4, -2.2), new T.Vector3(8.4, 2.6, 3.0)));
    st.target.set(0.4, 1.0, 0.4);
    st.offset.set(6.5, 11, 13);
    const S = st.scene;
    const pl = slab(17.2, 6.8, 0.5, 0.6, M.plinth); pl.position.set(0.2, 0, 0.45); S.add(pl);

    const by = 0.86, bz = -0.6, bw = 1.25, bx0 = -6.9, bx1 = 5.6, speed = 1.25;
    const belt = conveyor(bx0, bx1, by, bz, bw, speed); S.add(belt.group);
    // the hatch the cards come out of (from intake)
    const hatch = box(1.3, 1.5, 1.7, M.sand); hatch.position.set(bx0 - 0.55, 0.75, bz); S.add(hatch);
    const hcap = box(1.4, 0.1, 1.8, M.paper); hcap.position.set(bx0 - 0.55, 1.52, bz); S.add(hcap);
    const hslot = box(0.04, 0.16, 1.05, M.ink); hslot.position.set(bx0 + 0.11, by + 0.06, bz); S.add(hslot);
    st.label("From intake", "mlab--quiet mlab--below", new T.Vector3(bx0 - 0.55, 0, bz + 1.05));

    // the scanner gantry
    const sx = -4.6;
    for (const s of [-1, 1]) { const p = box(0.2, 2.1, 0.2, M.metal); p.position.set(sx, 1.05, bz + s * 0.92); S.add(p); }
    const beam = box(0.42, 0.34, 2.2, M.paper); beam.position.set(sx, 2.2, bz); S.add(beam);
    const lightMat = lamp(C.sage); const bar = mesh(new T.BoxGeometry(0.16, 0.05, 1.7), lightMat, false, false); bar.position.set(sx, 2.02, bz); S.add(bar);
    const sheetMat = new T.MeshBasicMaterial({ color: C.sage, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide });
    const sheet = new T.Mesh(new T.PlaneGeometry(1.6, 1.12).rotateY(Math.PI / 2), sheetMat); sheet.position.set(sx, 1.45, bz); S.add(sheet);
    const read = st.label("Reading…", "mlab--read", new T.Vector3(sx, 3.05, bz));

    // four bins in front of the belt, a pusher behind each
    const BINS = [
      { key: "failed", name: "Failed", x: -2.7 },
      { key: "chargeback", name: "Chargeback", x: -0.75 },
      { key: "mandate", name: "Mandate", x: 1.2 },
      { key: "refund", name: "Refund late", x: 3.15 },
    ];
    const binZ = 1.6, pushZ0 = bz - bw / 2 - 0.12;
    for (const b of BINS) {
      const t = tray(1.6, 1.4, 0.75, 0.06, M.paper, M.sage6); t.position.set(b.x, 0, binZ); S.add(t);
      b.count = 0;
      b.label = st.label(`${b.name} <b>0</b>`, "mlab--below mlab--small", new T.Vector3(b.x, 0, binZ + 0.95));
      b.stack = stacker(S, b.x, binZ, 0.06, 6, () => { b.count++; b.label.set(`${b.name} <b>${b.count}</b>`); });
      const house = box(0.8, 0.55, 0.7, M.sand); house.position.set(b.x, 0.98, bz - bw / 2 - 0.62); S.add(house);
      const rod = cyl(0.05, 0.05, 1, M.metal, 10); rod.geometry.rotateX(Math.PI / 2); S.add(rod);
      const plate = box(0.82, 0.24, 0.07, M.sage6); S.add(plate);
      b.push = { plate, rod, z: pushZ0, t: 1 };
      const setPush = () => { plate.position.set(b.x, by + 0.16, b.push.z); const back = bz - bw / 2 - 0.3; rod.position.set(b.x, by + 0.16, (back + b.push.z) / 2); rod.scale.set(1, 1, Math.max(0.05, b.push.z - back)); };
      b.setPush = setPush; setPush();
    }
    // the fraud chute and the risk team's tray
    const chute = box(1.7, 0.08, 1.2, M.metal); chute.position.set(bx1 + 0.95, by - 0.32, bz); chute.rotation.z = -0.38; S.add(chute);
    const rx = bx1 + 2.15;
    const risk = tray(1.5, 1.4, 0.5, 0.06, M.paper, M.red); risk.position.set(rx, 0, bz); S.add(risk);
    let riskN = 0;
    const rLabel = st.label(`Risk team <b>0</b>`, "mlab--risk", new T.Vector3(rx, 1.2, bz));
    const rStack = stacker(S, rx, bz, 0.06, 5, () => { riskN++; rLabel.set(`Risk team <b>${riskN}</b>`); });
    st.label("Routed, never decided", "mlab--quiet mlab--below", new T.Vector3(rx, 0, bz + 0.95));

    const flagPole = M.metal, flagRed = M.red;
    const FLAG_POLE = new T.CylinderGeometry(0.018, 0.018, 0.5, 6);
    const flagShape = new T.Shape(); flagShape.moveTo(0, 0); flagShape.lineTo(0.3, -0.09); flagShape.lineTo(0, -0.18); flagShape.lineTo(0, 0);
    const FLAG = new T.ShapeGeometry(flagShape);
    const TYPES = { failed: ["upi", "upi", "card"], chargeback: ["card", "card", "agent"], mandate: ["autopay"], refund: ["upi", "card"], fraud: ["card", "upi"] };
    const NAMES = { failed: "Failed payment", chargeback: "Chargeback", mandate: "Mandate complaint", refund: "Refund delayed", fraud: "Fraud claim → risk team" };

    const cards = []; let spawnIn = 0, scanGlow = 0, readHold = 0;
    function spawn() {
      const type = pick({ failed: 0.28, chargeback: 0.27, mandate: 0.17, refund: 0.14, fraud: 0.14 });
      const rails = TYPES[type], rail = rails[(Math.random() * rails.length) | 0];
      const m = makeCard(rail, look); m.position.set(bx0 - 0.5, by + CARD.h / 2, bz); S.add(m);
      cards.push({ m, type, rail, ph: "out", t: 0, scanned: false });
    }
    function update(dt) {
      belt.update(dt);
      for (const b of BINS) b.stack.update(dt);
      rStack.update(dt);
      spawnIn -= dt;
      const last = cards[cards.length - 1];
      if (spawnIn <= 0 && (!last || last.m.position.x > bx0 + 1.0 || last.ph !== "out" && last.ph !== "belt")) { spawn(); spawnIn = rand(0.75, 1.3); }
      scanGlow = Math.max(0, scanGlow - dt * 2.4);
      sheetMat.opacity = scanGlow * 0.42; lightMat.emissiveIntensity = 0.3 + scanGlow * 2.6;
      readHold -= dt; if (readHold < 0 && readHold > -dt * 1.5) read.set("Reading…");

      for (const b of BINS) { // pushers ease back
        const P = b.push; if (P.t < 1) { P.t = Math.min(1, P.t + dt / 0.5); const k = P.t < 0.35 ? ease(P.t / 0.35) : 1 - ease((P.t - 0.35) / 0.65); P.z = lerp(pushZ0, bz + 0.55, k); b.setPush(); }
      }
      for (let i = cards.length - 1; i >= 0; i--) {
        const c = cards[i], p = c.m.position;
        if (c.ph === "out") { c.t += dt / 0.5; p.x = bx0 - 0.5 + 0.75 * ease(Math.min(1, c.t)); if (c.t >= 1) c.ph = "belt"; continue; }
        if (c.ph === "belt") {
          p.x += speed * dt;
          if (!c.scanned && p.x >= sx) {
            c.scanned = true; scanGlow = 1; readHold = 0.9;
            read.set(`${NAMES[c.type]} <i style="color:${RAIL[c.rail].css}">· ${RAIL[c.rail].name}</i>`);
            if (c.type === "fraud") {
              const f = new T.Group(); const pole = mesh(FLAG_POLE, flagPole); pole.position.y = 0.25; f.add(pole);
              const cloth = mesh(FLAG, flagRed); cloth.position.set(0.01, 0.5, 0); f.add(cloth);
              f.position.set(-0.32, CARD.h / 2, -0.2); f.scale.set(1, 0.01, 1); c.m.add(f); c.flag = f;
            }
          }
          if (c.flag && c.flag.scale.y < 1) c.flag.scale.y = Math.min(1, c.flag.scale.y + dt * 4);
          const bin = BINS.find((b) => b.key === c.type);
          if (bin && p.x >= bin.x - 0.04) { c.ph = "push"; c.bin = bin; bin.push.t = 0; c.t = 0; }
          if (c.type === "fraud" && p.x > bx1 + 0.1) { c.ph = "chute"; c.vy = 1.2; }
        } else if (c.ph === "push") {
          c.t += dt; p.x += speed * 0.25 * dt;
          const front = c.bin.push.z + 0.035 + CARD.d / 2; if (p.z < front) p.z = front;
          if (p.z > bz + bw / 2 + 0.05) { c.ph = "fall"; c.vy = 1.6; }
        } else if (c.ph === "fall") {
          c.vy -= 9.5 * dt; p.y += c.vy * dt; const k = Math.min(1, dt * 5.5);
          p.z += (binZ - p.z) * k; p.x += (c.bin.x - p.x) * k; c.m.rotation.x += 4.2 * dt;
          const st2 = c.bin.stack, top = 0.06 + CARD.h / 2 + st2.n * CARD.h * 1.02;
          if (c.vy < 0 && p.y <= top) { st2.land(c.m); cards.splice(i, 1); }
        } else if (c.ph === "chute") {
          c.vy -= 9.5 * dt; p.y += c.vy * dt; p.x += (rx - p.x) * Math.min(1, dt * 4.5); c.m.rotation.z -= 1.2 * dt;
          const top = 0.06 + CARD.h / 2 + rStack.n * CARD.h * 1.02;
          if (c.vy < 0 && p.y <= top) { if (c.flag) c.m.remove(c.flag); rStack.land(c.m); cards.splice(i, 1); }
        }
      }
    }
    st.start(update);
    return st;
  }

  const MACHINES = { intake, sorter };
  // For checking a frame by hand: __fendrMachines.step(seconds) advances every machine and draws it.
  const stages = [];
  window.__fendrMachines = { stages, step(sec) { for (const st of stages) { for (let t = 0; t < sec; t += 1 / 60) st.update(1 / 60); st.draw(); } } };
  for (const host of document.querySelectorAll("[data-machine]")) {
    try { useLook(host.dataset.style); if (STYLE === "calm") host.classList.add("mach--calm"); stages.push(MACHINES[host.dataset.machine](host)); }
    catch (e) { host.classList.add("mach--off"); console.warn("Fendr machine could not start:", e); }
  }
})();
