import { chromium } from '/usr/local/lib/pnpm/5/.pnpm/playwright@1.63.0-alpha-2026-08-31/node_modules/playwright/index.mjs';
import fs from 'node:fs';
const [,, base, label, exit, mode='human'] = process.argv;
const OUT = `/workspace/bgmm-back-exit/proof/${label}`;
fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
const ctx = await browser.newContext({ viewport: { width: 430, height: 900 } });
const events = [];
await ctx.route(/posthog|\/i\/v0|\/e\/?/i, async (r) => {
  const req = r.request();
  let body = req.postData() || '';
  try { const u = new URL(req.url()); if (!body && u.searchParams.get('data')) body = Buffer.from(u.searchParams.get('data'), 'base64').toString(); } catch {}
  for (const m of body.matchAll(/"event"\s*:\s*"([^"]+)"/g)) events.push({ t: Date.now(), event: m[1] });
  if (/game_exited/.test(body)) events.push({ t: Date.now(), event: 'game_exited(raw)' });
  await r.continue();
});
const page = await ctx.newPage();
const logs = [];
page.on('console', m => logs.push(m.text().slice(0, 300)));
const sess = () => page.evaluate(() => {
  const raw = localStorage.getItem('mmkv.default\\ACTIVE_GAME_SESSION');
  if (!raw) return null;
  const s = JSON.parse(raw);
  const st = s.state ?? s;
  return { phase: st.phase, currentPlayer: st.currentPlayer, dice: st.dice, remainingDice: st.remainingDice, mode: st.mode, winner: st.winner ?? null, moveLog: (s.moveLog||[]).length, points: st.points?.map(p => p.count ? `${p.player[0]}${p.count}` : '.').join('') , cubeEvents: (s.cubeEvents||[]).length };
});
const snap = async (name) => { await page.screenshot({ path: `${OUT}/${name}.png` }); };
await page.goto(base + '/', { waitUntil: 'domcontentloaded' });
await page.getByTestId('home-screen').waitFor({ timeout: 60000 });
await page.waitForTimeout(800);
await page.getByTestId('position-setup-button').click();
await page.getByTestId('position-screen').waitFor({ timeout: 30000 });
await page.waitForTimeout(800);
await snap('01-position');
const modeBtn = page.getByTestId(mode === 'human' ? 'position-mode-human' : 'position-mode-computer');
if (await modeBtn.count()) await modeBtn.first().click();
await page.getByTestId('position-play').first().click();
await page.waitForTimeout(600);
const confirm = page.getByTestId('confirm-dialog-confirm');
if (await confirm.isVisible().catch(() => false)) await confirm.click();
await page.getByTestId('board-view').waitFor({ timeout: 30000 });
await page.waitForTimeout(1500);
// try a move: click point 8 then 5 (white 3-1 style) - fall back to roll
const before = await sess();
await snap('02-game-start');
await page.getByTestId('point-8').click().catch(()=>{});
await page.waitForTimeout(300);
await page.getByTestId('point-5').click().catch(()=>{});
await page.waitForTimeout(1200);
const inGame = await sess();
await snap('03-game-after-move');
const hist = await page.evaluate(() => history.length);
events.length = 0;
if (exit === 'back') {
  await page.goBack();
} else {
  await page.getByTestId('leave-game-button').click();
}
await page.waitForTimeout(2500);
const urlAfter = page.url();
await snap('04-after-exit');
const homeVisible = await page.getByTestId('home-screen').isVisible().catch(() => false);
const afterExit = await sess();
await page.waitForTimeout(4000);
const afterWait = await sess();
const resume = await page.getByTestId('resume-game-button').isVisible().catch(() => false);
const review = await page.getByTestId('review-last-game-button').isVisible().catch(() => false);
await snap('05-home-later');
const rec = { label, base, exit, mode, historyLength: hist, urlAfter, homeVisible, resume, review, before, inGame, afterExit, afterWait, events: events.map(e => e.event), logs: logs.filter(l => /probe|error/i.test(l)) };
fs.writeFileSync(`${OUT}/result.json`, JSON.stringify(rec, null, 2));
console.log(JSON.stringify(rec, null, 2));
await ctx.close();
await browser.close();
