// Capture the real demo after building it. Only needed when the artwork or UI changes.
import { chromium } from '@playwright/test';
import sharp from 'sharp';
import { fileURLToPath } from 'node:url';

const base = 'http://127.0.0.1:4331/Youtube-Live-Chat-Fullscreen-Docs/';
const browser = await chromium.launch();
try {
  const page = await browser.newPage({
    viewport: { width: 1200, height: 675 },
    deviceScaleFactor: 2,
    locale: 'en-US',
    reducedMotion: 'reduce',
  });
  for (const lang of ['en', 'ja']) {
    await page.goto(base + (lang === 'en' ? '' : lang + '/'));
    await page.evaluate(() => document.fonts.ready);
    await page.locator('.stage-art img').evaluate(img => img.decode());
    await page.locator('[data-ylc-resizable]').waitFor();
    // Capture the full camera view, without the surrounding page or inset frame.
    await page.locator('#expand').click();
    await page.locator('#expand[aria-pressed=true]').waitFor();
    await page.locator('#chat').hover();
    await page.waitForFunction(() => {
      const host = document.getElementById('shadow-root-live-chat');
      const rail = host.shadowRoot?.querySelector('[data-ylc-control-rail]');
      return rail && getComputedStyle(rail).opacity === '1';
    });
    const capture = await page.screenshot({ animations: 'disabled' });
    const file = fileURLToPath(new URL(`../public/share-${lang}.jpg`, import.meta.url));
    await sharp(capture).resize(1280, 720).jpeg({ quality: 89, mozjpeg: true }).toFile(file);
    console.log(file);
  }
} finally {
  await browser.close();
}
