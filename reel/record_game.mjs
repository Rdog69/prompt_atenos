// Records a real playthrough of the game on the GPU (headless Chromium, ANGLE D3D11) at 1920x1080.
// Logs the time of every action to reel/assets/play/marks.json so the edit can cut on real moments.
import { chromium } from 'playwright';
import fs from 'fs';
const OUT = 'reel/assets/play';
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch({ headless: true, args: ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu-rasterization'] });
const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, recordVideo: { dir: OUT, size: { width: 1920, height: 1080 } } });
const p = await ctx.newPage();
const t0 = Date.now(), marks = [];
const mark = (m) => { const t = (Date.now() - t0) / 1000; marks.push({ t, m }); console.log(t.toFixed(1), m); };
const vis = () => p.locator('button:visible');
const hover = async (loc) => { const bb = await loc.boundingBox(); if (bb) await p.mouse.move(bb.x + bb.width / 2, bb.y + bb.height / 2, { steps: 25 }); };
const press = async (re, m) => { const l = vis().filter({ hasText: re }).first(); await hover(l); await p.waitForTimeout(350); await l.click({ timeout: 20000 }); mark(m); };
const orbit = async (dx, dy, ms) => { await p.mouse.move(960, 470); await p.mouse.down(); const n = Math.round(ms / 16);
  for (let i = 1; i <= n; i++) { const e = 0.5 - 0.5 * Math.cos(Math.PI * i / n); await p.mouse.move(960 + dx * e, 470 + dy * e); await p.waitForTimeout(16); } await p.mouse.up(); };
const ovOn = (id) => p.evaluate(id => { const o = document.getElementById(id); return !!o && getComputedStyle(o).opacity !== '0' && o.classList.contains('on'); }, id);

await p.goto('https://rehearse-styles.vercel.app/game/', { waitUntil: 'networkidle' });
await p.waitForTimeout(3000); mark('intro');
await orbit(220, 0, 2600); mark('intro orbit');
await p.waitForTimeout(800);
await hover(p.locator('#modePlay')); await p.waitForTimeout(400); await p.click('#modePlay'); mark('mode: make the call');
await p.waitForTimeout(1500);
await press(/€6M into Southeast Asia/, 'pick budget');
await p.waitForTimeout(700);
await press(/Hold US prices/, 'pick tariff');
await p.waitForTimeout(900);
await press(/Lock in the move/, 'lock in');
await p.waitForTimeout(1200);
for (let i = 0; i < 2; i++) { const sp = vis().filter({ hasText: /^Speed/ }).first(); await sp.click().catch(() => {}); await p.waitForTimeout(300); }
mark('speed: ' + (await vis().filter({ hasText: /^Speed/ }).first().innerText().catch(() => '?')));
await vis().filter({ hasText: /Auto rounds/ }).first().click().catch(() => {}); mark('auto rounds on');

// round 1 and round 2 replies: let them land, nudge with Next at a brisk pace, orbit twice
let orbits = 0, choice = false;
for (let k = 0; k < 700; k++) {
  await p.waitForTimeout(1500);
  if (!choice && await ovOn('ovDecide')) {
    mark('round-2 panel');
    await p.waitForTimeout(2500);
    const c = p.locator('#calls .call').filter({ hasText: /Realign the 2027 pay plan/ }).first();
    await hover(c); await p.waitForTimeout(900); await c.click(); mark('round-2 call: realign'); choice = true;
    continue;
  }
  if (await ovOn('ovResult')) { mark('result screen'); await p.waitForTimeout(6000); await p.mouse.move(960, 700, { steps: 30 }); await p.mouse.wheel(0, 400); await p.waitForTimeout(3000); mark('result scrolled'); break; }
  if ((k === 8 || k === 30 || k === 70 || k === 140) && orbits < 4) { await orbit(orbits % 2 ? -300 : 300, 40, 3000); orbits++; mark('orbit'); continue; }
  const nx = vis().filter({ hasText: /^Next ▸|^Next round/ }).first();
  if (await nx.isVisible().catch(() => false) && await nx.isEnabled().catch(() => false)) { await nx.click().catch(() => {}); }
}
mark('end');
fs.writeFileSync(`${OUT}/marks.json`, JSON.stringify(marks, null, 1));
const v = await p.video().path();
await ctx.close(); await b.close();
fs.renameSync(v, `${OUT}/play.webm`);
console.log('video', `${OUT}/play.webm`);
