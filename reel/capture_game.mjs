// Genuine 60 fps capture of the live game. The page runs on Playwright's virtual clock: timers, Date,
// performance.now and requestAnimationFrame only move when we step them, exactly 1/60 s at a time, and every
// CSS animation/transition is paused and seeked to the same virtual time. So each screenshot is one true frame,
// however slowly the browser renders. Only the moments the edit uses are captured; the rest is fast-forwarded.
//   node reel/capture_game.mjs      -> reel/assets/clips/<shot>/00001.jpg ... + reel/assets/clips/game_marks.json
import { chromium } from 'playwright';
import fs from 'fs';

const OUT = 'reel/assets/clips';
const FPS = 60, DT = 1000 / FPS;
const PROBE = process.argv.includes('--probe');   // step the same clock, but save only 3 stills per shot
const b = await chromium.launch({ channel: 'chromium', args: ['--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
// headless screenshots don't draw the pointer: draw one (with a click ripple) that follows the real mouse
await p.addInitScript(() => {
  addEventListener('DOMContentLoaded', () => {
    const st = document.createElement('style');
    st.textContent = `#fcur{position:fixed;left:0;top:0;width:26px;height:26px;z-index:2147483647;pointer-events:none;transform:translate(-3px,-2px);filter:drop-shadow(0 2px 4px rgba(0,0,0,.6))}
      #fcur svg{width:26px;height:26px} .fclk{position:fixed;z-index:2147483646;pointer-events:none;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;border:2px solid rgba(232,196,104,.9);animation:fclk .5s ease-out forwards}
      @keyframes fclk{from{transform:scale(.3);opacity:1}to{transform:scale(1.4);opacity:0}}`;
    document.head.appendChild(st);
    const c = document.createElement('div'); c.id = 'fcur';
    c.innerHTML = '<svg viewBox="0 0 24 24"><path d="M3 2l7.5 19 2.6-7.9L21 10.5z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>';
    document.body.appendChild(c);
    addEventListener('mousemove', (e) => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    addEventListener('mousedown', (e) => { const r = document.createElement('div'); r.className = 'fclk'; r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px'; document.body.appendChild(r); setTimeout(() => r.remove(), 600); }, true);
  });
});
await p.clock.install({ time: new Date('2026-11-29T10:00:00Z') });
await p.goto('https://rehearse-styles.vercel.app/game/', { waitUntil: 'networkidle' });

const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const syncCSS = () => p.evaluate(() => {
  const vt = Date.now();
  for (const a of document.getAnimations()) { if (a.__v === undefined) { a.__v = vt; a.pause(); } a.currentTime = vt - a.__v; }
});
async function step(ms = DT) { await p.clock.runFor(ms); await syncCSS(); }
async function skip(ms) { for (let t = 0; t < ms; t += 100) await step(100); }
async function until(pred, maxMs, label) { for (let t = 0; t < maxMs; t += 100) { if (await p.evaluate(pred)) return true; await step(100); } log('timeout waiting for', label); return false; }
let mouse = [960, 540];
async function moveTo(x, y) { mouse = [x, y]; await p.mouse.move(x, y); }
const center = (sel) => p.evaluate((sel) => { const e = typeof sel === 'string' ? document.querySelector(sel) : null; if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }, sel);
const centerText = (sel, re) => p.evaluate(([sel, re]) => { const e = [...document.querySelectorAll(sel)].find((x) => new RegExp(re).test(x.innerText) && x.offsetParent); if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }, [sel, re]);

// capture n frames of a shot; perFrame(i, n) may move the mouse (orbit, glide to a button)
const marks = {};
const cursor = (on) => p.evaluate((on) => { const c = document.getElementById('fcur'); if (c) c.style.display = on ? '' : 'none'; }, on);
async function shoot(name, seconds, perFrame = null) {
  const dir = `${OUT}/${name}`; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const n = Math.round(seconds * FPS);
  for (let i = 0; i < n; i++) {
    if (perFrame) await perFrame(i, n);
    await step();
    if (PROBE && ![0, n >> 1, n - 1].includes(i)) continue;
    const t0 = Date.now();
    await p.screenshot({ path: `${dir}/${String(i + 1).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 });
    if (i % 60 === 0) log(name, i, '/', n, Date.now() - t0, 'ms');
  }
  marks[name] = { frames: n, fps: FPS };
  log('shot', name, n, 'frames');
}
const ease = (x) => 0.5 - 0.5 * Math.cos(Math.PI * Math.min(1, Math.max(0, x)));
// a mouse glide toward a target over the first part of a shot, then a click at frame `clickAt`
function glide(target, from, k0, k1) { return async (i, n) => { const k = ease((i / n - k0) / (k1 - k0)); await moveTo(from[0] + (target[0] - from[0]) * k, from[1] + (target[1] - from[1]) * k); }; }
// a drag-orbit across the shot
function orbitDrag(dx, dy) { return async (i, n) => { const k = ease(i / (n - 1)); if (i === 0) { await moveTo(960, 470); await p.mouse.down(); } await moveTo(960 + dx * k, 470 + dy * k); if (i === n - 1) await p.mouse.up(); }; }

await skip(2500);
log('loaded');
// choose "Make the call", then the move
let tgt = await center('#modePlay');
await p.mouse.click(tgt[0], tgt[1]); await p.waitForTimeout(800);
await skip(1200);
tgt = await centerText('button', '€6M into Southeast Asia');
const tgt2 = await centerText('button', 'Hold US prices');
const tgt3 = await centerText('button', 'Lock in the move');
await cursor(true); await shoot('g_pick', 3.9, async (i, n) => {
  const s = i / n;
  if (s < 0.3) await glide(tgt, [1200, 900], 0, 1)(Math.round(s / 0.3 * n), n);
  if (Math.abs(i - Math.round(0.3 * n)) < 1) await p.mouse.click(tgt[0], tgt[1]);
  if (s >= 0.32 && s < 0.6) { const k = ease((s - 0.32) / 0.28); await moveTo(tgt[0] + (tgt2[0] - tgt[0]) * k, tgt[1] + (tgt2[1] - tgt[1]) * k); }
  if (Math.abs(i - Math.round(0.6 * n)) < 1) await p.mouse.click(tgt2[0], tgt2[1]);
  if (s >= 0.62 && s < 0.92) { const k = ease((s - 0.62) / 0.3); await moveTo(tgt2[0] + (tgt3[0] - tgt2[0]) * k, tgt2[1] + (tgt3[1] - tgt2[1]) * k); }
});
await p.mouse.click(tgt3[0], tgt3[1]); await p.waitForTimeout(2500);   // loads the recorded branches (real network)
await moveTo(1700, 1000);
// 3. round 1: the move lands and the first replies arrive
await skip(1500);
await cursor(false); await shoot('g_round1', 11);
// 4. still round 1: drag-orbit while replies keep landing (lines firing across the wheel, value bar moving)
await skip(800);
await shoot('g_orbit', 7.75, orbitDrag(-330, 30));
// auto rounds on, then fast-forward to round 2 until the sales director answers the pay plan
const auto = await centerText('button', 'Auto rounds'); if (auto) await p.mouse.click(auto[0], auto[1]);
await moveTo(1700, 1000);
const sdRound2 = () => /sales director/i.test(document.getElementById('dName').textContent) && /2/.test(document.getElementById('dRound').textContent);
const panelUp = () => { const o = document.getElementById('ovDecide'); return o && o.classList.contains('on'); };
for (let t = 0; t < 120000 && !(await p.evaluate(sdRound2)) && !(await p.evaluate(panelUp)); t += 100) await step(100);
log('round 2 speaker:', await p.evaluate(() => document.getElementById('dName').textContent + ' | ' + document.getElementById('dRound').textContent));
await shoot('g_round2', 4.9);
// 5. the round-2 call panel
await until(panelUp, 120000, 'round-2 panel');
await skip(600);
log('round-2 panel up');
const call = await centerText('#calls .call', 'Realign the 2027 pay plan');
await cursor(true); await shoot('g_call', 4.4, async (i, n) => {
  const s = i / n;
  if (s > 0.2) await glide(call, [960, 980], 0.2, 0.7)(i, n);
  if (i === Math.round(0.78 * n)) await p.mouse.click(call[0], call[1]);
});
fs.writeFileSync(`${OUT}/game_marks.json`, JSON.stringify(marks, null, 1));
if (!PROBE) fs.writeFileSync(`${OUT}/clips.json`, JSON.stringify({ clips: Object.fromEntries(Object.entries(marks).map(([k, v]) => [k, { frames: v.frames }])), shots: [] }, null, 1));
await b.close();
log('done');
