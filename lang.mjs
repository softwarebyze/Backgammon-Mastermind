import { chromium } from '/usr/local/lib/pnpm/5/.pnpm/playwright@1.63.0-alpha-2026-08-31/node_modules/playwright/index.mjs';
const base = process.argv[2];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
const page = await browser.newPage({ viewport: { width: 430, height: 900 } });
const logs=[]; page.on('console', m => { if (/probe/.test(m.text())) logs.push(m.text().slice(0,200)); });
await page.goto(base + '/'); await page.getByTestId('home-screen').waitFor(); await page.waitForTimeout(600);
await page.getByTestId('position-setup-button').click(); await page.getByTestId('position-screen').waitFor(); await page.waitForTimeout(600);
await page.getByTestId('position-play').first().click(); await page.waitForTimeout(600); const c=page.getByTestId('confirm-dialog-confirm'); if (await c.isVisible().catch(()=>false)) await c.click();
await page.getByTestId('board-view').waitFor(); await page.waitForTimeout(1200);
// open settings from the game, switch language to Deutsch, come back
await page.getByTestId('game-settings-button').click(); await page.waitForTimeout(1200);
console.log('settings url', page.url());
const ids = await page.evaluate(() => [...document.querySelectorAll('[data-testid]')].map(e => e.getAttribute('data-testid')));
console.log(ids.filter(i=>/lang/.test(i)).join(' '));
const lbl = async () => page.evaluate(() => [...document.querySelectorAll('[data-testid="leave-game-button"]')].map(e => e.getAttribute('aria-label')));
console.log('leave label before', await lbl());
await page.goto(base + '/language'); await page.waitForTimeout(1200);
await page.getByText('Deutsch', { exact: true }).first().click(); await page.waitForTimeout(1500);
await page.goBack(); await page.waitForTimeout(800);
if (!/game/.test(page.url())) { await page.goBack(); await page.waitForTimeout(1000); }
console.log('after language url', page.url(), 'leave label', await lbl(), 'logs', JSON.stringify(logs));
logs.length = 0;
await page.goBack(); await page.waitForTimeout(1500);
console.log('after browser back url', page.url(), 'logs', JSON.stringify(logs));
await browser.close();
