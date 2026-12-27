// Isolate the extension controls at high DPI for the illustrated instructions.
import { chromium } from '@playwright/test';
import { fileURLToPath } from 'node:url';

const base = 'http://127.0.0.1:4331/Youtube-Live-Chat-Fullscreen-Docs/ja/';
const browser = await chromium.launch();
try {
  const page = await browser.newPage({
    viewport: { width: 1366, height: 920 }, deviceScaleFactor: 4, reducedMotion: 'reduce',
  });
  const capture = async (name, selector, clip) => {
    const path = fileURLToPath(new URL(`../src/assets/${name}.png`, import.meta.url));
    const settings = {
      path, omitBackground: true, animations: 'disabled',
      style: name === 'colour' ? '.ylc-color-popover { border-radius: 0 !important; }' : `
        html, body { background: transparent !important; }
        *, ::before, ::after { visibility: hidden !important; }
        :is(${selector}), :is(${selector}) *, :is(${selector})::before { visibility: visible !important; }
      `,
    };
    if (clip) await page.screenshot({ ...settings, clip });
    else await page.locator(selector).screenshot(settings);
    console.log(path);
  };

  await page.goto(base, { waitUntil: 'networkidle' });
  await page.locator('.theme').click();
  await page.locator('#chat iframe').waitFor();
  await page.locator('#player').evaluate(el => el.scrollIntoView({ block: 'center' }));
  await page.locator('#toggle-chat button').hover();
  const player = await page.locator('#player').boundingBox();
  await capture('switch', '#toggle-chat, #expand, .progress', {
    x: Math.round(player.x + player.width) - 220, y: Math.round(player.y + player.height) - 70,
    width: 220, height: 70,
  });
  await page.locator('#chat').hover();
  await page.locator('[data-ylc-drag-handle]').hover();
  await capture('move', '[data-ylc-control-rail]');
  await page.locator('[data-ylc-settings-btn]').click();
  await page.getByRole('button', { name: /^背景色/ }).click();
  await capture('colour', '.ylc-color-popover');
} finally {
  await browser.close();
}
