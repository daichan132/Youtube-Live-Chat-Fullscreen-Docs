import { expect, test } from '@playwright/test';

const published = 'https://daichan132.github.io/Youtube-Live-Chat-Fullscreen-Docs/';
test.use({ hasTouch: true, viewport: { width: 390, height: 844 } });

test('the phone demo exposes chat tools without blocking playback, even after a toggle', async ({ page }) => {
  await page.goto('ja/');
  const player = page.locator('#player');
  const tools = page.locator('[data-ylc-control-rail]');
  const toggle = page.locator('#toggle-chat button');
  const chat = page.frameLocator('#chat iframe');
  await expect(page.locator('.install')).toBeHidden();
  await page.getByRole('link', { name: 'デモを試す' }).tap();
  await expect(player).toBeInViewport({ ratio: .99 });
  await expect(tools).toHaveCSS('opacity', '1');
  const input = chat.locator('input');
  await expect(input).not.toBeFocused();
  expect(await input.evaluate(el => parseFloat(getComputedStyle(el).fontSize))).toBeGreaterThanOrEqual(16);
  await input.fill('車窓から');
  await toggle.tap();
  await expect(page.locator('#chat iframe')).toHaveCount(0);
  await page.locator('.try-demo').tap();
  await expect(tools).toHaveCSS('opacity', '1');
  await expect(input).toHaveValue('車窓から');
  await player.tap({ position: { x: 30, y: 80 } });
  await expect(tools).toHaveCSS('opacity', '0');
  await page.locator('#chat').tap();
  await expect(tools).toHaveCSS('opacity', '1');
  await page.locator('[data-ylc-settings-btn]').tap();
  await expect(page.locator('.ylc-setting-panel')).toBeVisible();
  await page.locator('[data-ylc-setting-close-button]').tap();
  await expect(page.locator('.ylc-setting-panel')).toBeHidden();
});

test('position controls fit above the playback bar on short screens in both orientations', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 568 });
  await page.goto('ja/');
  for (const [width, height] of [[320, 568], [568, 320], [844, 390], [390, 844]]) {
    await page.setViewportSize({ width, height });
    await page.locator('.try-demo').tap();
    const player = page.locator('#player');
    await expect(player).toBeInViewport({ ratio: .99 });
    const rail = page.locator('[data-ylc-control-rail]');
    await expect(rail).toHaveCSS('opacity', '1');
    const bar = (await page.locator('.progress').boundingBox())!;
    const bounds = (await player.boundingBox())!;
    const buttons = (await rail.boundingBox())!;
    expect(buttons.y + buttons.height).toBeLessThan(bar.y);
    await page.locator('[data-ylc-placement-button]').tap();
    const panel = page.locator('[data-ylc-placement-panel]');
    await expect(panel).toBeVisible();
    const box = (await panel.boundingBox())!;
    expect(box.y).toBeGreaterThanOrEqual(bounds.y);
    expect(box.x).toBeGreaterThanOrEqual(bounds.x);
    expect(box.x + box.width).toBeLessThanOrEqual(bounds.x + bounds.width);
    expect(box.y + box.height).toBeLessThan(bar.y);
    const restore = (await page.locator('.ylc-placement-restore').boundingBox())!;
    expect(restore.y + restore.height).toBeLessThanOrEqual(box.y + box.height);
    const chat = page.locator('#chat');
    const x = (await chat.boundingBox())!.x;
    await page.locator('[data-ylc-placement-action=left]').tap();
    await expect.poll(async () => (await chat.boundingBox())!.x).toBeCloseTo(x - 10, 0);
    await page.locator('.ylc-placement-restore').tap();
    await expect.poll(async () => (await chat.boundingBox())!.x).toBeCloseTo(x, 0);
    await page.locator('.ylc-placement-close').tap();
    await expect(panel).toBeHidden();
  }
});

test('copy and share send only the public, localized landing URL', async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { value: {
      writeText: async (text: string) => { document.body.dataset.copied = text; },
    } });
    Object.defineProperty(navigator, 'canShare', { value: () => true });
    Object.defineProperty(navigator, 'share', { value: async ({ url }: ShareData) => {
      document.body.dataset.shared = url;
    } });
  });
  for (const path of ['ja/?ref=private#hero', 'ja/guide/']) {
    await page.goto(path);
    await page.getByRole('button', { name: 'PCで使う' }).tap();
    const dialog = page.getByRole('dialog', { name: 'PCで使う' });
    await expect(dialog).toBeVisible();
    await expect(dialog.getByRole('link', { name: 'Chrome に追加' })).toHaveAttribute('href', /^https:\/\/chromewebstore\.google\.com\//);
    await expect(dialog.getByRole('link', { name: 'Firefox に追加' })).toHaveAttribute('href', /^https:\/\/addons\.mozilla\.org\//);
    await dialog.getByRole('button', { name: 'リンクをコピー' }).tap();
    await expect(dialog.getByRole('button', { name: 'コピーしました' })).toBeVisible();
    await expect(page.locator('body')).toHaveAttribute('data-copied', published + 'ja/');
    await dialog.getByRole('button', { name: '共有' }).tap();
    await expect(page.locator('body')).toHaveAttribute('data-shared', published + 'ja/');
    await dialog.getByRole('button', { name: '閉じる' }).tap();
    await expect(dialog).toBeHidden();
  }
});

for (const [width, height] of [[320, 568], [568, 320], [844, 390]]) {
  test(`the full opacity slider can be tapped at ${width} × ${height}`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.goto('ja/');
    await page.locator('.try-demo').tap();
    await expect(page.locator('[data-ylc-control-rail]')).toHaveCSS('opacity', '1');
    await page.locator('[data-ylc-settings-btn]').tap();
    const background = page.getByRole('button', { name: /^背景色 / });
    await background.tap();
    const alpha = page.locator('.react-colorful__alpha');
    await expect(alpha).toBeVisible();
    await expect.poll(async () => {
      const bounds = (await page.locator('.ylc-setting-body').boundingBox())!;
      const slider = (await alpha.boundingBox())!;
      return slider.y >= bounds.y && slider.y + slider.height <= bounds.y + bounds.height;
    }).toBe(true);
    await alpha.tap();
    await expect(background).toHaveAccessibleName(/50%/);
  });
}

test('a manual link remains selectable without sharing or clipboard access', async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { value: undefined });
    Object.defineProperty(navigator, 'share', { value: undefined });
  });
  await page.setViewportSize({ width: 320, height: 568 });
  await page.goto('ar/');
  await page.locator('#open-desktop').tap();
  await expect(page.locator('#share-url')).toBeHidden();
  await page.locator('#copy-url').tap();
  const url = page.locator('#site-url');
  await expect(url).toBeVisible();
  await expect(url).toHaveValue(published + 'ar/');
  expect(await url.evaluate(el => {
    const input = el as HTMLInputElement;
    return input.selectionStart === 0 && input.selectionEnd === input.value.length;
  })).toBe(true);
  await page.keyboard.press('Escape');
  await expect(page.locator('#desktop')).toBeHidden();
  await page.setViewportSize({ width: 1366, height: 900 });
  await expect(page.locator('.install')).toBeVisible();
  await expect(page.locator('.mobile-actions')).toBeHidden();
});
