// Frame-exact capture of /story chapters with their real entrance animations (de-blur, count-ups, map draw-in).
// A virtual clock drives requestAnimationFrame/performance.now, and every CSS transition is paused and seeked,
// so frames don't depend on how fast the browser renders.
//   node reel/capture_story.mjs <url> <outdir> <fps> <chapter:seconds,...>
import { chromium } from 'playwright';
import fs from 'fs';

const [url, out, fpsArg, plan] = process.argv.slice(2);
const fps = +fpsArg;
const chapters = plan.split(',').map(s => { const [i, d] = s.split(':'); return [+i, +d]; });
fs.mkdirSync(out, { recursive: true });

const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
await p.addInitScript(() => {
  window.__t = 0; let q = [];
  performance.now = () => window.__t;
  window.requestAnimationFrame = cb => { q.push(cb); return q.length; };
  window.__tick = () => { const run = q; q = []; run.forEach(cb => cb(window.__t)); };
});
await p.goto(url, { waitUntil: 'networkidle' });
await p.addStyleTag({ content: 'html{scroll-behavior:auto!important}' });

for (const [idx, secs] of chapters) {
  await p.evaluate(i => {
    window.__t = 0;
    const s = document.querySelectorAll('main section')[i];
    s.classList.remove('seen');
    s.querySelectorAll('[data-done]').forEach(e => delete e.dataset.done);
    s.scrollIntoView({ behavior: 'instant' });
  }, idx);
  await p.waitForTimeout(250);             // IntersectionObserver adds .seen and starts the count-ups at virtual t=0
  await p.evaluate(i => {
    const s = document.querySelectorAll('main section')[i];
    if (!s.classList.contains('seen')) s.classList.add('seen');
  }, idx);
  await p.waitForTimeout(60);
  await p.evaluate(() => document.getAnimations().forEach(a => { a.pause(); a.currentTime = 0; }));
  const n = Math.round(secs * fps);
  for (let f = 0; f < n; f++) {
    const ms = f * 1000 / fps;
    await p.evaluate(ms => {
      window.__t = ms; window.__tick();
      document.getAnimations().forEach(a => { a.pause(); a.currentTime = ms; });
    }, ms);
    await p.screenshot({ path: `${out}/ch${String(idx).padStart(2, '0')}_${String(f).padStart(4, '0')}.png` });
  }
  console.log('chapter', idx, n, 'frames');
}
await b.close();
