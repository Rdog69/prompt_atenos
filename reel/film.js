// Rehearse: the film. A pure function of time: window.seek(t) paints frame t (lib/motion.js).
// Voice-led: every line of type lands on the word George says (assets/vo_words.json, from the ElevenLabs alignment).
// Plan: docs/shotlist.md. Real product only: the game footage (assets/clips, recorded on the GPU) and the story.
import * as M from './lib/motion.js';
import * as G from './lib/gl.js';

const { W, H, E, prog, lerp, clamp, springU, SPRING, font, fill, rrect, mulberry32 } = M;
const THREE = G.THREE;

// ---------------------------------------------------------------- brand
const C = { ink: '#f3efe6', mute: '#a9a597', gold: '#d9b45b', red: '#e0806f', night: '#05080f', navy: '#0b1a33', navy2: '#10244a' };
const D = 'Display', DI = 'DisplayItalic', UI = 'UI';
const T = (t, a, b) => clamp((t - a) / (b - a));            // seconds progress
const ease = E.outCubic, easeIO = E.inOutCubic;

// ---------------------------------------------------------------- voice (word timings) and footage
let WORDS = [], CLIPS = {}, MAPS = null;
const wordAt = (needle, after = 0) => { const w = WORDS.find((x) => x.t0 >= after && x.w.replace(/[^\w']/g, '').toLowerCase() === needle.toLowerCase()); return w ? w.t0 : after; };

// footage clips: frames extracted at 30 fps to assets/clips/<name>/00001.jpg (see clips.json)
const CACHE = new Map();
function clipFrame(name, t) {                                   // t: seconds into the clip
  const c = CLIPS[name]; if (!c) return null;
  const i = clamp(Math.floor(t * 60), 0, c.frames - 1) + 1;
  return `assets/clips/${name}/${String(i).padStart(5, '0')}.jpg`;
}
async function loadImg(src) {
  if (CACHE.has(src)) return CACHE.get(src);
  const im = new Image(); im.src = src; await im.decode().catch(() => {});
  CACHE.set(src, im);
  if (CACHE.size > 90) CACHE.delete(CACHE.keys().next().value);
  return im;
}
const img = (src) => (src && CACHE.get(src)) || null;

// ---------------------------------------------------------------- the edit (seconds)
// filled in init() from the word timings, so a retake re-times the whole film
let S = {};
function timeline() {
  S = {
    hook: [0, 17.95], meet: [17.95, 22.3], how: [22.3, 41.95], vireon: [41.95, 49.6], found: [49.6, 61.85],
    answer: [61.85, 71.25], proof: [71.25, 79.0], end: [79.0, 86.04],
  };
}

// footage placement: which clip plays where (film seconds) and from where in the clip
// [clip, filmStart, filmEnd, clipStart, speed]. The clips are 60 fps frame captures of the live game
// (docs/GAME_CAPTURE.md); until they exist each shot shows a labelled placeholder card.
const PLANNED_SHOTS = [
  ['g_pick', 22.3, 25.2, 0.0, 1],      // "You pick a move": the move picker, budget + tariff, lock in
  ['g_round1', 25.2, 35.2, 0.0, 1],    // "18 AI players answer it": replies landing on the wheel
  ['g_orbit', 35.2, 41.95, 0.0, 1],    // "code turns every reaction into euros...": lines firing, value bar moving
  ['g_round2', 52.4, 56.3, 0.0, 1],    // "the plan's own bonus scheme...": the sales director's round-2 reply
  ['g_call', 56.3, 59.7, 0.0, 1],      // "...backed off Asia": the round-2 call panel, a card chosen
];
let SHOTS = PLANNED_SHOTS;
const CLIP_INFO = { g_pick: 'move picker: €6M into SE Asia + hold prices, lock in', g_round1: 'round 1: replies landing on the wheel', g_orbit: 'drag-orbit while lines fire, value bar moving', g_round2: "round 2: the sales director's reply", g_call: 'round-2 call: "Realign the pay plan" chosen' };

// ---------------------------------------------------------------- 2-D type helpers
// a line whose words sharpen in from a blur as they're spoken; returns the line's width
function sayLine(ctx, words, x, y, size, opts = {}) {
  const { face = D, color = C.ink, track = -0.01, t = 0, out = Infinity, gold = [], italicGold = true, align = 'left', lead = 0.18 } = opts;
  ctx.save();
  ctx.textBaseline = 'alphabetic';
  const fn = (w) => font(size, 400, gold.includes(w.s) && italicGold ? DI : face);
  let widths = words.map((w) => { ctx.font = fn(w); return ctx.measureText(w.s).width; });
  const space = size * 0.26;
  const total = widths.reduce((a, b) => a + b, 0) + space * (words.length - 1);
  let cx = align === 'center' ? x - total / 2 : align === 'right' ? x - total : x;
  const outK = Number.isFinite(out) ? E.inCubic(T(t, out, out + 0.45)) : 0;
  words.forEach((w, i) => {
    const k = ease(T(t, w.t - lead, w.t + 0.42));
    if (k > 0) {
      ctx.font = fn(w);
      ctx.globalAlpha = k * (1 - outK);
      const blur = (1 - k) * 14 + outK * 10;
      ctx.filter = blur > 0.3 ? `blur(${blur.toFixed(1)}px)` : 'none';
      ctx.fillStyle = gold.includes(w.s) ? C.gold : color;
      ctx.fillText(w.s, cx, y + (1 - k) * size * 0.18 - outK * size * 0.12);
    }
    cx += widths[i] + space;
  });
  ctx.restore();
  return total;
}
// words of a phrase with times from the voice: phrase('The customer who walks.', after)
function phrase(str, after = 0, shift = 0) {
  const out = []; let tt = after;
  for (const s of str.split(' ')) {
    const bare = s.replace(/[^\w'€%]/g, '').toLowerCase();
    const w = WORDS.find((x) => x.t0 >= tt - 0.05 && x.w.replace(/[^\w'€%]/g, '').toLowerCase() === bare);
    const t = w ? w.t0 : tt + 0.25; tt = t + 0.01;
    out.push({ s, t: t + shift });
  }
  return out;
}
const at = (words, s) => (words.find((w) => w.s.startsWith(s)) || words[0]).t;
function label(ctx, str, x, y, size, color, a = 1, align = 'left', face = UI, weight = 400, track = 0.12) {
  ctx.save(); ctx.globalAlpha = a; ctx.font = font(size, weight, face); ctx.fillStyle = color; ctx.textAlign = align;
  if (track) ctx.letterSpacing = `${(track * size).toFixed(1)}px`;
  ctx.fillText(str, x, y); ctx.restore();
}
function kicker(ctx, str, x, y, a) { label(ctx, str.toUpperCase(), x, y, 19, C.gold, a, 'left', UI, 700, 0.22); }
function countUp(t, t0, dur, to) { return to * E.outQuint(T(t, t0, t0 + dur)); }

// ---------------------------------------------------------------- backgrounds
function ground(ctx, glow = 0.5, gx = 0.62, gy = 0.42) {
  fill(ctx, C.night);
  const g = ctx.createRadialGradient(W * gx, H * gy, 0, W * gx, H * gy, W * 0.75);
  g.addColorStop(0, `rgba(22,48,94,${0.85 * glow})`); g.addColorStop(0.55, `rgba(11,26,51,${0.7 * glow})`); g.addColorStop(1, 'rgba(5,8,15,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// ---------------------------------------------------------------- 3-D: the constellation (the move and its 18 answers)
let NET = null;
function netSet() {
  const scene = new THREE.Scene(), cam = G.camera(34, 0.1, 200);
  scene.fog = new THREE.FogExp2(0x05080f, 0.035);
  G.keyLights(scene, { key: 1.2, rim: 1.6, fill: 0.25, keyColor: 0xfff1d6, rimColor: 0x9fb8ff });
  const gold = new THREE.MeshStandardMaterial({ color: 0x8a6a1f, emissive: 0xd9b45b, emissiveIntensity: 1.6, metalness: 0.6, roughness: 0.3, envMap: G.ENV });
  const core = new THREE.Mesh(new THREE.IcosahedronGeometry(0.55, 4), gold); scene.add(core);
  const halo = new THREE.Mesh(new THREE.RingGeometry(0.9, 0.93, 128), new THREE.MeshBasicMaterial({ color: 0xd9b45b, transparent: true, opacity: 0.35, side: THREE.DoubleSide }));
  halo.rotation.x = Math.PI / 2; scene.add(halo);
  const rnd = mulberry32(11);
  const nodes = [];
  // 4 inside the company (inner ring), 14 outside (outer shell): 11 customers, distributor, 2 rivals... and a regulator
  for (let i = 0; i < 18; i++) {
    const inner = i < 4;
    const a = (i / (inner ? 4 : 14)) * Math.PI * 2 + (inner ? 0.4 : rnd() * 0.3);
    const r = inner ? 2.2 : 4.6 + rnd() * 1.3;
    const y = inner ? (rnd() - 0.5) * 0.6 : (rnd() - 0.5) * 2.6;
    const pos = new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r);
    const mat = new THREE.MeshStandardMaterial({ color: inner ? 0xd9b45b : 0x8f98ab, emissive: inner ? 0xd9b45b : 0xc9cfdc, emissiveIntensity: 0, metalness: 0.3, roughness: 0.4, envMap: G.ENV, envMapIntensity: 0.5 });
    const m = new THREE.Mesh(new THREE.SphereGeometry(inner ? 0.2 : 0.16, 32, 16), mat);
    m.position.copy(pos); scene.add(m);
    const lg = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), pos]);
    const lm = new THREE.LineBasicMaterial({ color: 0xd9b45b, transparent: true, opacity: 0 });
    const line = new THREE.Line(lg, lm); scene.add(line);
    nodes.push({ m, mat, line, lm, pos, inner, ign: 0.8 + i * 0.25 });
  }
  // a few reactions that set off another (customers watching each other)
  const cross = [];
  for (let i = 0; i < 7; i++) {
    const a = nodes[4 + Math.floor(rnd() * 14)].pos, b = nodes[4 + Math.floor(rnd() * 14)].pos;
    const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b]), new THREE.LineBasicMaterial({ color: 0xf3efe6, transparent: true, opacity: 0 }));
    scene.add(l); cross.push(l);
  }
  // star dust
  const pts = new Float32Array(900 * 3); for (let i = 0; i < 900; i++) { pts[i * 3] = (rnd() - 0.5) * 60; pts[i * 3 + 1] = (rnd() - 0.5) * 30; pts[i * 3 + 2] = (rnd() - 0.5) * 60; }
  const dust = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(pts, 3)), new THREE.PointsMaterial({ color: 0x8fa3c8, size: 0.03, transparent: true, opacity: 0.5 }));
  scene.add(dust);
  return {
    scene, camera: cam, bloom: 0.32, bloomThreshold: 0.78, bloomRadius: 0.45, nodes, core,
    update(t, u, o = {}) {
      const { az = 0.3, el = 0.32, dist = 13, lit = 1, tension = 0, collapse = 0, focus = -1, dim = 0, flare = {} } = o;
      G.lookFrom(cam, [Math.sin(az) * Math.cos(el) * dist, Math.sin(el) * dist, Math.cos(az) * Math.cos(el) * dist], [0, 0, 0]);
      const pulse = 1 + 0.06 * Math.sin(t * 2.4);
      core.scale.setScalar((0.45 + 0.3 * lit) * pulse * (1 + collapse * 0.25));
      gold.emissiveIntensity = 0.55 + 0.45 * lit + collapse * 0.6;
      halo.material.opacity = 0.35 * lit * (1 - dim);
      halo.scale.setScalar(1 + 0.05 * Math.sin(t * 1.3));
      nodes.forEach((n, i) => {
        const k = typeof lit === 'number' ? clamp(lit * 18 - i) : 1;
        const f = flare[i] || 0;
        const home = n.pos.clone().multiplyScalar(1 - collapse);
        n.m.position.copy(home);
        n.m.scale.setScalar(Math.max(0.001, k * (1 + f * 0.9)) * (1 - collapse * 0.7));
        n.mat.emissiveIntensity = (0.12 + f * 1.1 + (i === focus ? 0.9 : 0)) * k * (1 - dim * 0.8);
        if (tension > 0 && !n.inner) n.mat.emissive.setRGB(lerp(0.95, 0.88, tension), lerp(0.94, 0.5, tension), lerp(0.9, 0.44, tension));
        else n.mat.emissive.set(n.inner ? 0xd9b45b : 0xc9cfdc);
        const p = n.line.geometry.attributes.position; p.setXYZ(1, home.x, home.y, home.z); p.needsUpdate = true;
        n.lm.opacity = k * (0.28 + f * 0.6 + (i === focus ? 0.6 : 0)) * (1 - dim * 0.85);
        n.lm.color.set(tension > 0.5 && !n.inner ? 0xe0806f : 0xd9b45b);
      });
      cross.forEach((l, i) => { l.material.opacity = clamp(lit * 1.4 - 0.4) * 0.16 * (1 - dim) * (1 - collapse); });
      dust.rotation.y = t * 0.01;
      // positions on screen for 2-D labels
      this.screen = nodes.map((n) => { const v = n.m.position.clone().project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H, v.z]; });
    },
  };
}

// ---------------------------------------------------------------- 3-D: two markets (extruded outlines)
let MAP = null;
function mapSet() {
  const scene = new THREE.Scene(), cam = G.camera(30, 0.1, 200);
  G.keyLights(scene, { key: 2.0, rim: 1.4, fill: 0.35, keyPos: [-3, 8, 5], rimPos: [6, 2, -5], keyColor: 0xfff3e0, rimColor: 0x8fb0ff });
  const slab = (polys, color) => {
    const g = new THREE.Group();
    for (const poly of polys) {
      const sh = new THREE.Shape(poly.map(([x, y]) => new THREE.Vector2(x * 10 - 5, y * 10)));
      const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.35, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.05, bevelSegments: 3 });
      const top = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color, metalness: 0.1, roughness: 0.6, clearcoat: 0.25, clearcoatRoughness: 0.4, envMap: G.ENV, envMapIntensity: 0.35 }));
      const edges = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 30), new THREE.LineBasicMaterial({ color: 0xd9b45b, transparent: true, opacity: 0.55 }));
      g.add(top, edges);
    }
    g.rotation.x = -Math.PI / 2;
    return g;
  };
  const us = slab(MAPS.usa, 0x123058), sea = slab(MAPS.sea, 0x123058);
  us.position.set(-7.5, 0, 0); sea.position.set(7.5, 0, 0);
  scene.add(us, sea);
  const pinMat = new THREE.MeshStandardMaterial({ color: 0xd9b45b, emissive: 0xd9b45b, emissiveIntensity: 2 });
  const pins = MAPS.sea_sites.map((s) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 1, 24), pinMat); m.position.set(7.5 + s.p[0] * 10 - 5, 0.5, -s.p[1] * 10); scene.add(m); return m; });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ color: 0x05080f, roughness: 1 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.02; scene.add(floor);
  return {
    scene, camera: cam, bloom: 0.35, bloomThreshold: 0.8, us, sea, pins,
    update(t, u, o = {}) {
      const { pan = 0, rise = 1, pin = 0, usHot = 0 } = o;     // pan: -1 US .. +1 SEA
      const cx = pan * 7.5;
      G.lookFrom(cam, [cx * 0.85 - 1.2, 13.5 - 1.5 * Math.abs(pan), 15.5], [cx, 0, -0.3]);
      us.position.y = (1 - rise) * -3; sea.position.y = (1 - rise) * -3;
      us.children.forEach((c, i) => { if (c.material.color && c.isMesh) c.material.color.setRGB(lerp(0.07, 0.15, usHot), lerp(0.19, 0.045, usHot), lerp(0.345, 0.05, usHot)); if (!c.isMesh) c.material.color.set(usHot > 0.3 ? 0xe0806f : 0xd9b45b); });
      pins.forEach((m, i) => { const k = E.outBack(T(pin, i * 0.18, i * 0.18 + 0.5), 2); m.scale.set(1, Math.max(0.001, k * (i === 0 ? 1.4 : 0.9)), 1); m.position.y = k * 0.5 * (i === 0 ? 1.4 : 0.9); });
      this.screen = (x, z) => { const v = new THREE.Vector3(x, 0.6, z).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };
    },
  };
}

// ---------------------------------------------------------------- 3-D: a glass card holding real footage
let CARD = null;
function cardSet() {
  const scene = new THREE.Scene(), cam = G.camera(28, 0.1, 100);
  G.keyLights(scene, { key: 1.0, rim: 1.2, fill: 0.5 });
  const tex = G.canvasTexture(1600, 900);
  const geo = new THREE.PlaneGeometry(16, 9);
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false });
  const card = new THREE.Mesh(geo, mat); scene.add(card);
  // a thin glass edge and a soft shadow plate behind
  const edge = new THREE.Mesh(new THREE.PlaneGeometry(16.25, 9.25), new THREE.MeshBasicMaterial({ color: 0xd9b45b, transparent: true, opacity: 0.08 }));
  edge.position.z = -0.02; card.add(edge);
  const shadowTex = G.canvasTexture(256, 256);
  shadowTex.draw((c, w, h) => { const g = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); g.addColorStop(0, 'rgba(0,0,0,0.75)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); });
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(26, 16), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }));
  shadow.position.z = -1.2; card.add(shadow);
  return {
    scene, camera: cam, tex, card,
    update(t, u, o = {}) {
      const { frame = null, x = 0, y = 0, z = 0, ry = 0, rx = 0, s = 1, dist = 30, a = 1, zoom = 1, fx = 0.5, fy = 0.5 } = o;
      G.lookFrom(cam, [0, 0, dist], [0, 0, 0]);
      card.position.set(x, y, z); card.rotation.set(rx, ry, 0); card.scale.setScalar(s);
      mat.opacity = a; edge.material.opacity = 0.08 * a; shadow.material.opacity = a;
      tex.draw((c, w, h) => {
        rrect(c, 0, 0, w, h, 34); c.clip();
        c.fillStyle = '#05080f'; c.fillRect(0, 0, w, h);
        if (o.placeholder) {
          c.strokeStyle = 'rgba(217,180,91,0.35)'; c.lineWidth = 3; c.setLineDash([18, 14]); rrect(c, 24, 24, w - 48, h - 48, 22); c.stroke(); c.setLineDash([]);
          c.fillStyle = '#d9b45b'; c.font = '700 30px UI'; c.textAlign = 'center'; c.fillText('GAME FOOTAGE', w / 2, h / 2 - 40);
          c.fillStyle = '#f3efe6'; c.font = '400 46px Display'; c.fillText(o.placeholder[0], w / 2, h / 2 + 20);
          c.fillStyle = '#a9a597'; c.font = '400 28px UI'; c.fillText(o.placeholder[1], w / 2, h / 2 + 70);
        }
        if (frame && frame.naturalWidth) {
          const sw = frame.naturalWidth / zoom, sh = frame.naturalHeight / zoom;
          const sx = clamp(fx * frame.naturalWidth - sw / 2, 0, frame.naturalWidth - sw), sy = clamp(fy * frame.naturalHeight - sh / 2, 0, frame.naturalHeight - sh);
          c.drawImage(frame, sx, sy, sw, sh, 0, 0, w, h);
        }
        const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, 'rgba(255,255,255,0.07)'); g.addColorStop(0.35, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h);
      });
    },
  };
}
function footage(ctx, t, shot, card = {}) {
  const [name, a, b, c0, speed = 1] = shot;
  const fr = img(clipFrame(name, c0 + (t - a) * speed));
  const ph = fr ? null : [name, `${CLIP_INFO[name] || ''}  ·  ${(b - a).toFixed(1)} s at 60 fps`];
  G.renderSet(ctx, CARD, t, 0, { frame: fr, placeholder: ph, ...card });
}
const shotAt = (t) => SHOTS.find((s) => t >= s[1] && t < s[2]);

// ---------------------------------------------------------------- scenes
function sHook(ctx, t) {
  ground(ctx, 0.6);
  const l1 = phrase('Every strategy meets the real world eventually.', 2.4);
  const c = phrase('The customer who walks.', 5.8), r = phrase('The rival who undercuts you.', 7.5), sTeam = phrase('The sales team that quietly follows its bonus instead of your plan.', 9.6);
  const last = phrase("Most leadership teams find out after they've committed.", 14.0);
  const lit = E.outCubic(T(t, 0.2, 5.6));
  const flare = {}; flare[4] = Math.exp(-3 * Math.max(0, t - c[1].t)) * (t > c[1].t ? 1 : 0); flare[12] = Math.exp(-3 * Math.max(0, t - r[1].t)) * (t > r[1].t ? 1 : 0); flare[1] = Math.exp(-2 * Math.max(0, t - sTeam[1].t)) * (t > sTeam[1].t ? 1 : 0);
  const committed = at(last, 'committed');
  const tension = E.outCubic(T(t, committed - 0.1, committed + 0.5));
  G.renderSet(ctx, NET, t, 0, { az: 0.2 + t * 0.045, el: 0.3 + 0.05 * Math.sin(t * 0.3), dist: lerp(19, 12.5, E.outCubic(T(t, 0, 14))), lit, flare, tension, dim: E.inCubic(T(t, 16.9, 17.95)) * 0.8 });
  // line 1, centred, then out
  sayLine(ctx, l1, W / 2, H * 0.86, 72, { t, out: 5.55, align: 'center' });
  // three answers, each next to the node that flares
  const tag = (words, idx, out) => {
    const p = NET.screen[idx]; if (!p) return;
    const x = clamp(p[0] + 36, 120, W - 700), y = clamp(p[1] + 10, 160, H - 120);
    const k = ease(T(t, words[0].t - 0.1, words[0].t + 0.4)) * (1 - T(t, out, out + 0.4));
    if (k <= 0) return;
    ctx.save(); ctx.strokeStyle = `rgba(217,180,91,${0.6 * k})`; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(x - 10, y - 12); ctx.stroke(); ctx.restore();
    sayLine(ctx, words, x, y, 44, { t, out });
  };
  tag(c, 4, 13.9); tag(r, 12, 13.9);
  const p = NET.screen[1];
  if (p) sayLine(ctx, sTeam, 120, H - 170, 44, { t, out: 13.9 });
  // the punchline, bottom
  sayLine(ctx, last, W / 2, H - 120, 56, { t, out: 17.6, align: 'center', gold: ["committed."] });
}

function sMeet(ctx, t) {
  ground(ctx, 0.75, 0.5, 0.45);
  const [a] = S.meet;
  const collapse = E.inOutCubic(T(t, a - 0.1, a + 0.9));
  G.renderSet(ctx, NET, t, 0, { az: 0.2 + t * 0.045, el: 0.3, dist: 12.5 + collapse * 2, lit: 1, collapse, dim: collapse * 0.9, alpha: 1 - 0.85 * collapse });
  const rh = phrase('Meet Rehearse.', 18.0), sub = phrase('A flight simulator for leadership decisions.', 19.4);
  // wordmark: the logo's circle-and-play mark drawn in gold, then the name
  const k = E.outBack(T(t, at(rh, 'Rehearse'), at(rh, 'Rehearse') + 0.55), 1.6);
  const cx = W / 2 - 250, cy = H * 0.44;
  if (k > 0) {
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k);
    ctx.strokeStyle = C.gold; ctx.lineWidth = 9; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(0, 0, 52, -Math.PI * 0.32, Math.PI * 1.62); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(40, -46); ctx.lineTo(58, -30); ctx.lineTo(34, -24); ctx.stroke();
    ctx.fillStyle = C.gold; ctx.beginPath(); ctx.moveTo(-16, -24); ctx.lineTo(26, 0); ctx.lineTo(-16, 24); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  sayLine(ctx, [{ s: 'Rehearse', t: at(rh, 'Rehearse') + 0.05 }], cx + 92, cy + 42, 132, { t, out: S.meet[1] - 0.45 });
  sayLine(ctx, sub, W / 2, H * 0.62, 50, { t, out: S.meet[1] - 0.45, align: 'center', color: C.mute });
  label(ctx, 'MEET', W / 2, H * 0.28, 20, C.gold, ease(T(t, 18.0, 18.4)) * (1 - T(t, S.meet[1] - 0.45, S.meet[1])), 'center', UI, 700, 0.4);
}

function sHow(ctx, t) {
  ground(ctx, 0.55, 0.7, 0.45);
  const [a, b] = S.how;
  // steps on the left, footage on a tilted glass card on the right
  const steps = [
    { n: '01', head: phrase('You pick a move.', 23.8), t0: 23.8 },
    { n: '02', head: [{ s: '18', t: wordAt('Eighteen', 25) }, ...phrase('AI players answer it.', 25.6)], t0: wordAt('Eighteen', 25) },
    { n: '03', head: phrase('Code turns every reaction', 35.2), tail: phrase('into euros, hours and deadlines.', 37.3), t0: 35.2 },
  ];
  kicker(ctx, "Here's how it works", 120, 190, ease(T(t, 22.4, 22.9)) * (1 - T(t, b - 0.4, b)));
  const cur = steps.filter((s) => t >= s.t0 - 0.2).length - 1;
  steps.forEach((s, i) => {
    const y = 330 + i * 190;
    const on = ease(T(t, s.t0 - 0.2, s.t0 + 0.3));
    if (on <= 0) return;
    const active = i === cur ? 1 : 0.38;
    const outK = T(t, b - 0.45, b);
    label(ctx, s.n, 120, y - 64, 22, C.gold, on * (1 - outK) * (0.4 + 0.6 * active), 'left', UI, 700, 0.2);
    ctx.save(); ctx.globalAlpha = 0.4 + 0.6 * active;
    sayLine(ctx, s.head, 120, y, 50, { t, out: b - 0.45 });
    if (s.tail) sayLine(ctx, s.tail, 120, y + 62, 50, { t, out: b - 0.45 });
    ctx.restore();
  });
  // who answers (step 2): the five groups, each lighting as it's named
  const who = [['customers', 'customers,'], ['a distributor', 'distributor,'], ['rivals', 'rivals,'], ['a regulator', 'regulator,'], ['your own people', 'people,']];
  const s2 = steps[1].t0;
  if (t > s2 && t < 35.4) {
    let x = 120;
    who.forEach(([txt, key]) => {
      const tw = wordAt(key.replace(/[^\w]/g, ''), s2);
      const k = ease(T(t, tw - 0.15, tw + 0.3)) * (1 - T(t, 34.9, 35.3));
      ctx.save(); ctx.font = font(24, 400, UI); const w = ctx.measureText(txt).width + 34; ctx.restore();
      if (k > 0) {
        ctx.save(); ctx.globalAlpha = k; rrect(ctx, x, 590, w, 44, 22); ctx.fillStyle = 'rgba(217,180,91,0.12)'; ctx.fill(); ctx.strokeStyle = 'rgba(217,180,91,0.5)'; ctx.lineWidth = 1; ctx.stroke(); ctx.restore();
        label(ctx, txt, x + 17, 620, 24, C.ink, k, 'left', UI, 400, 0);
      }
      x += w + 12;
    });
    const kk = ease(T(t, 32.5, 33.0)) * (1 - T(t, 34.9, 35.3));
    label(ctx, "each knowing only what they'd really know", 120, 690, 26, C.mute, kk, 'left', D, 400, 0);
  }
  // step 3 numbers: euros, hours, deadlines (real figures from the case)
  if (t > 36.8) {
    const k1 = ease(T(t, 37.5, 38.0)), k2 = ease(T(t, 38.5, 39.0)), k3 = ease(T(t, 39.0, 39.5)), out = 1 - T(t, b - 0.45, b);
    const yy = 880;
    label(ctx, `€${countUp(t, 37.5, 1.2, 2.36).toFixed(2)}M`, 120, yy, 46, C.gold, k1 * out, 'left', D, 400, 0);
    label(ctx, `${Math.round(countUp(t, 38.5, 1.0, 374))} h/week`, 400, yy, 46, C.gold, k2 * out, 'left', D, 400, 0);
    label(ctx, '30 Nov', 700, yy, 46, C.gold, k3 * out, 'left', D, 400, 0);
    label(ctx, 'value of the plan', 120, yy + 34, 18, C.mute, k1 * out, 'left', UI, 400, 0.06);
    label(ctx, 'Brno plant', 400, yy + 34, 18, C.mute, k2 * out, 'left', UI, 400, 0.06);
    label(ctx, 'first order ships', 700, yy + 34, 18, C.mute, k3 * out, 'left', UI, 400, 0.06);
  }
  const shot = shotAt(t);
  if (shot) {
    const inK = E.outQuint(T(t, a, a + 1.1)), outK = E.inCubic(T(t, b - 0.6, b));
    footage(ctx, t, shot, { x: lerp(15, 6.4, inK) + outK * 10, y: 0.4, z: -2, ry: lerp(-0.55, -0.3, inK), rx: 0.04, s: 0.66, dist: 30, a: inK * (1 - outK) });
  }
  // "Round after round."
  const rr = phrase('Round after round.', 40.0);
  sayLine(ctx, rr, W - 120, 1000, 40, { t, out: b - 0.35, align: 'right', color: C.mute });
}

function sVireon(ctx, t) {
  ground(ctx, 0.5, 0.5, 0.6);
  const [a, b] = S.vireon;
  const six = wordAt('six', 43), tariff = wordAt('tariff', 46);
  const pan = lerp(lerp(0, 1, easeIO(T(t, a + 0.3, six))), -1, easeIO(T(t, tariff - 0.6, tariff + 0.5)));
  const rise = E.outCubic(T(t, a - 0.1, a + 1.2));
  G.renderSet(ctx, MAP, t, 0, { pan, rise, pin: t - (six + 0.4), usHot: E.outCubic(T(t, tariff, tariff + 0.6)) * 0.85 });
  // supers
  sayLine(ctx, phrase('We ran it on Vireon,', 41.9), 120, 190, 60, { t, out: b - 0.4, gold: ['Vireon,'] });
  const k6 = ease(T(t, six, six + 0.5)) * (1 - T(t, tariff - 0.5, tariff - 0.1));
  label(ctx, `€${countUp(t, six, 1.3, 6).toFixed(0)}M`, 120, H - 190, 150, C.gold, k6, 'left', D, 400, 0);
  label(ctx, 'into Southeast Asia', 126, H - 130, 34, C.ink, k6, 'left', D, 400, 0);
  const k15 = E.outBack(T(t, tariff, tariff + 0.4), 2.2) * (1 - T(t, b - 0.4, b));
  if (k15 > 0) {
    ctx.save(); ctx.translate(250, H - 230); ctx.scale(lerp(1.6, 1, clamp(k15)), lerp(1.6, 1, clamp(k15))); ctx.rotate(-0.08);
    label(ctx, '15%', 0, 0, 150, C.red, clamp(k15), 'center', D, 400, 0);
    label(ctx, 'US TARIFF', 0, 46, 22, C.red, clamp(k15), 'center', UI, 700, 0.3);
    ctx.restore();
  }
}

function sFound(ctx, t) {
  ground(ctx, 0.35, 0.5, 0.5);
  const [a, b] = S.found;
  const l1 = phrase('And the AI found something nobody told it.', 49.6);
  sayLine(ctx, l1, W / 2, H * 0.5, 72, { t, out: 52.45, align: 'center', gold: ['nobody'] });
  const shot = shotAt(t);
  if (shot && t > 52.4) {
    const inK = E.outQuint(T(t, 52.4, 53.4)), outK = E.inCubic(T(t, 59.2, 59.7));
    footage(ctx, t, shot, { x: lerp(0, 3.2, inK), y: lerp(-6, 0.6, inK), z: -1, ry: -0.22 * inK, rx: 0.06, s: 0.74, a: inK * (1 - outK) });
    sayLine(ctx, phrase("The plan's own bonus scheme pays for US sales.", 52.6), 120, 230, 46, { t, out: 59.2 });
    sayLine(ctx, phrase('So the sales director quietly backed off Asia.', 56.3), 120, 300, 46, { t, out: 59.2, color: C.mute });
  }
  // nine out of ten
  const n9 = wordAt('nine', 59), k = ease(T(t, n9 - 0.1, n9 + 0.35));
  if (k > 0) {
    const out = T(t, b - 0.4, b);
    label(ctx, `${Math.round(countUp(t, n9, 0.9, 9))}`, W * 0.43, H * 0.6, 300, C.gold, k * (1 - out), 'right', D, 400, 0);
    label(ctx, 'worlds', W * 0.45, H * 0.6 - 130, 54, C.ink, ease(T(t, wordAt('worlds', 59), wordAt('worlds', 59) + 0.4)) * (1 - out), 'left', D, 400, 0);
    label(ctx, 'out of ten', W * 0.45, H * 0.6 - 50, 54, C.ink, ease(T(t, wordAt('ten', 59), wordAt('ten', 59) + 0.4)) * (1 - out), 'left', D, 400, 0);
    // ten dots, nine gold
    for (let i = 0; i < 10; i++) {
      const kd = ease(T(t, n9 + i * 0.07, n9 + i * 0.07 + 0.3)) * (1 - out);
      ctx.save(); ctx.globalAlpha = kd; ctx.fillStyle = i < 9 ? C.gold : 'rgba(243,239,230,0.25)';
      ctx.beginPath(); ctx.arc(W * 0.45 + 12 + i * 40, H * 0.6 + 40, 11, 0, Math.PI * 2); ctx.fill(); ctx.restore();
    }
  }
}

function sAnswer(ctx, t) {
  ground(ctx, 0.6, 0.66, 0.45);
  const [a, b] = S.answer;
  const trap = wordAt('trap', 69);
  const snap = E.outCubic(T(t, trap, trap + 0.3));
  const flare = { 6: Math.max(0, Math.sin(clamp((t - wordAt('partner', 65)) / 1.2) * Math.PI)) };
  const hedge = E.inOutCubic(T(t, 67.3, 67.9));
  G.renderSet(ctx, NET, t, 0, { az: 1.3 + t * 0.03, el: 0.42, dist: 15 + 5 * hedge, lit: 1, focus: 6, flare, dim: 0.35 + 0.5 * hedge, tension: snap, alpha: 1 - 0.7 * hedge });
  kicker(ctx, 'The answer', 120, 230, ease(T(t, 62.0, 62.4)) * (1 - T(t, 67.4, 67.8)));
  sayLine(ctx, phrase('Put the money in the US.', 62.9), 120, 330, 68, { t, out: 67.4, gold: ['US.'] });
  sayLine(ctx, phrase('Hold prices.', 64.5), 120, 420, 68, { t, out: 67.4 });
  sayLine(ctx, phrase('Keep one partner on side.', 65.6), 120, 510, 68, { t, out: 67.4 });
  // the hedge, then the trap
  sayLine(ctx, phrase('Skip the cautious hedge.', 67.7), W / 2, H * 0.46, 76, { t, out: b - 0.35, align: 'center', color: C.mute });
  const k = E.outBack(T(t, trap - 0.05, trap + 0.35), 2.4);
  if (k > 0) {
    ctx.save(); ctx.translate(W / 2, H * 0.62); const s = lerp(1.3, 1, clamp(k)); ctx.scale(s, s);
    label(ctx, "That's the trap.", 0, 0, 92, C.gold, clamp(k) * (1 - T(t, b - 0.35, b)), 'center', DI, 400, 0);
    ctx.restore();
  }
  const hit = Math.exp(-6 * Math.max(0, t - trap)) * (t > trap ? 1 : 0);
  if (hit > 0.01) { ctx.save(); ctx.globalAlpha = hit * 0.12; fill(ctx, C.gold); ctx.restore(); }
}

function sProof(ctx, t) {
  ground(ctx, 0.45, 0.5, 0.5);
  const [a, b] = S.proof;
  sayLine(ctx, phrase("Tested against Vireon's own history.", 71.3), W / 2, 260, 54, { t, out: b - 0.4, align: 'center', color: C.mute });
  const s6 = wordAt('six', 73);
  const k = ease(T(t, s6 - 0.1, s6 + 0.4)), out = 1 - T(t, b - 0.4, b);
  label(ctx, `${Math.round(countUp(t, s6, 0.9, 6))} of 6`, W / 2, 560, 230, C.gold, k * out, 'center', D, 400, 0);
  label(ctx, 'calls in the right direction', W / 2, 640, 36, C.ink, ease(T(t, wordAt('calls', 74), wordAt('calls', 74) + 0.4)) * out, 'center', D, 400, 0);
  const others = [['8 of 8', 'hidden problems found, blind'], ['2', 'AI model families agree'], ['148', 'automated checks']];
  others.forEach(([n, d], i) => {
    const kk = ease(T(t, 75.9 + i * 0.25, 76.4 + i * 0.25)) * out;
    const x = W / 2 + (i - 1) * 420;
    label(ctx, n, x, 800, 64, C.ink, kk, 'center', D, 400, 0);
    label(ctx, d, x, 840, 22, C.mute, kk, 'center', UI, 400, 0.02);
  });
  sayLine(ctx, phrase("And where it's wrong, we tell you.", 76.8), W / 2, 950, 40, { t, out: b - 0.4, align: 'center', gold: ['wrong,'] });
}

function sEnd(ctx, t) {
  ground(ctx, 0.8, 0.5, 0.42);
  const [a] = S.end;
  G.renderSet(ctx, NET, t, 0, { az: 0.6 + t * 0.03, el: 0.25, dist: 22, lit: 1, dim: 0.55, collapse: 0 });
  ctx.save(); ctx.globalAlpha = 0.72; fill(ctx, C.night); ctx.restore();
  const rh = wordAt('Rehearse', 78.9);
  const k = E.outBack(T(t, rh, rh + 0.6), 1.5);
  const cx = W / 2 - 230, cy = H * 0.4;
  if (k > 0) {
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k);
    ctx.strokeStyle = C.gold; ctx.lineWidth = 8; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(0, 0, 46, -Math.PI * 0.32, Math.PI * 1.62); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(35, -41); ctx.lineTo(51, -27); ctx.lineTo(30, -21); ctx.stroke();
    ctx.fillStyle = C.gold; ctx.beginPath(); ctx.moveTo(-14, -21); ctx.lineTo(23, 0); ctx.lineTo(-14, 21); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  sayLine(ctx, [{ s: 'Rehearse', t: rh + 0.05 }], cx + 84, cy + 40, 118, { t });
  const tag = phrase('See the response before you move.', 80.1);
  sayLine(ctx, tag, W / 2, H * 0.62, 76, { t, align: 'center', gold: ['before'] });
  label(ctx, 'rehearse-ochre.vercel.app', W / 2, H * 0.74, 26, C.mute, ease(T(t, 82.2, 82.8)), 'center', UI, 400, 0.08);
  label(ctx, 'ATENOS CHALLENGE  ·  PROMPT STRATEGY HACKATHON 2026', W / 2, H - 70, 16, C.gold, ease(T(t, 82.6, 83.2)) * 0.8, 'center', UI, 700, 0.3);
}

// ---------------------------------------------------------------- sound accents: [beat, label, sfx, opts]
let HITS = [];

M.film({
  fonts: [font(80, 400, D), font(80, 400, DI), font(24, 400, UI), font(24, 700, UI)],
  hits: HITS,
  samples: (t) => Number(new URLSearchParams(location.search).get('s') || 8),
  async init() {
    const [vo, clips, maps] = await Promise.all([fetch('assets/vo_words.json').then((r) => r.json()), fetch('assets/clips/clips.json').then((r) => r.json()).catch(() => ({ clips: {}, shots: [] })), fetch('assets/maps.json').then((r) => r.json())]);
    WORDS = vo.words; CLIPS = clips.clips || {}; SHOTS = (clips.shots && clips.shots.length) ? clips.shots : PLANNED_SHOTS; MAPS = maps;
    timeline();
    await G.initGL({ exposure: 1.05 });
    NET = netSet(); MAP = mapSet(); CARD = cardSet();
  },
  async prepare(t0, t1) {
    const need = new Set();
    for (const tt of [t0, t1]) { const s = shotAt(tt); if (s) need.add(clipFrame(s[0], s[3] + (tt - s[1]) * (s[4] || 1))); }
    await Promise.all([...need].filter(Boolean).map(loadImg));
  },
  draw(ctx, u, t) {
    if (t < S.hook[1]) sHook(ctx, t);
    else if (t < S.meet[1]) sMeet(ctx, t);
    else if (t < S.how[1]) sHow(ctx, t);
    else if (t < S.vireon[1]) sVireon(ctx, t);
    else if (t < S.found[1]) sFound(ctx, t);
    else if (t < S.answer[1]) sAnswer(ctx, t);
    else if (t < S.proof[1]) sProof(ctx, t);
    else sEnd(ctx, t);
  },
  post(ctx, u, t) {
    // vignette and a fine, seeded grain
    const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.75);
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.45)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  },
});
