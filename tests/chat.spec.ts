import { expect, test, type FrameLocator, type Page } from '@playwright/test';
import sharp from 'sharp';

const chat = (page: Page) => page.frameLocator('#chat iframe');
const leave = (page: Page) => page.mouse.move(25, 150);

async function settings(page: Page) {
  await page.locator('#chat iframe').waitFor();
  await page.locator('#chat').hover();
  await page.locator('[data-ylc-settings-btn]').click();
}

async function closeSettings(page: Page) {
  await page.locator('.ylc-setting-panel').getByRole('button', { name: '閉じる', exact: true }).click();
  await leave(page);
}

async function settled(frame: FrameLocator, collapsed: boolean) {
  await expect(frame.locator('.chat-head')).toHaveCSS('height', collapsed ? '0px' : '56px');
  await expect(frame.locator('#input-panel')).toHaveCSS('opacity', collapsed ? '0' : '1');
  await expect(frame.locator('body')).not.toHaveClass(/chat-only-transition-ready/);
}

async function measureTransition(frame: FrameLocator, action: () => Promise<unknown>, collapsed: boolean) {
  const sampler = await frame.locator('body').evaluateHandle(el => {
    const renderer = el.querySelector('yt-live-chat-renderer')!;
    const head = el.querySelector('.chat-head')!;
    const input = el.querySelector('#input-panel')!;
    const list = el.querySelector('#item-scroller')!;
    const record = { samples: [] as number[][], running: true };
    function sample() {
      if (!record.running) return;
      const { paddingTop, paddingBottom } = getComputedStyle(renderer);
      record.samples.push([head, input, list, renderer].map(part => part.getBoundingClientRect().height)
        .concat(parseFloat(paddingTop), parseFloat(paddingBottom)));
      requestAnimationFrame(sample);
    }
    sample();
    return record;
  });
  await action();
  await settled(frame, collapsed);
  const samples = await sampler.evaluate(record => {
    record.running = false;
    return record.samples;
  });
  await sampler.dispose();
  expect(samples.some(([head, composer]) => head > 0 && head < 56 && composer > 0 && composer < 50)).toBe(true);
  expect(samples.some(([, , , , top, bottom]) => top > 0 && top < 12 && bottom > 0 && bottom < 12)).toBe(true);
  for (const [head, composer, list, height, top, bottom] of samples) {
    expect(height).toBe(samples[0][3]);
    expect(head + composer + list + top + bottom).toBeCloseTo(height, 0);
  }
}

test.beforeEach(async ({ page }) => {
  page.on('pageerror', error => { throw error; });
  await page.goto('ja/');
});

test('the frame paints the selected background opacity exactly once', async ({ page }) => {
  await page.locator('#chat iframe').waitFor();
  // Use a solid backdrop so a sampled pixel tests the actual composited result,
  // including browser behavior that getComputedStyle cannot detect.
  await page.addStyleTag({ content: `
    .stage-art { background: rgb(118, 175, 225); }
    .stage-art > * { visibility: hidden !important; }
  ` });
  const frame = chat(page);
  const pixel = async () => {
    const image = sharp(await page.locator('#chat').screenshot());
    const { width } = await image.metadata();
    return image.extract({ left: width! - 28, top: 78, width: 1, height: 1 }).removeAlpha().raw().toBuffer();
  };
  for (const alpha of [0, .5, .8, 1]) {
    await frame.locator('html').evaluate((el, a) => {
      el.style.setProperty('--chat-tint', `rgba(18, 25, 35, ${a})`);
    }, alpha);
    const rgb = await pixel();
    [118, 175, 225].forEach((value, i) => {
      const expected = Math.round(value * (1 - alpha) + [18, 25, 35][i] * alpha);
      expect(Math.abs(rgb[i] - expected)).toBeLessThanOrEqual(1);
    });
  }
});

test('the chat-only preset keeps drafts, and hiding the chat preserves the preset', async ({ page }) => {
  await page.route('https://fonts.googleapis.com/**', route =>
    route.fulfill({ status: 200, contentType: 'text/css', body: '/* offline */' }));
  await settings(page);
  await page.getByRole('tab', { name: 'プリセット' }).click();
  await page.getByRole('button', { name: '適用: チャットのみ', exact: true }).click();
  await closeSettings(page);
  const frame = chat(page);
  await settled(frame, true);
  const list = frame.locator('yt-live-chat-renderer');
  await expect(list).toHaveCSS('padding-block', '12px');
  await expect(list).toHaveCSS('transition-duration', '0.001s');
  await expect(frame.locator('.avatar').last()).toBeHidden();
  await expect(frame.locator('yt-live-chat-author-chip').last()).toBeHidden();
  await expect(frame.locator('#items > *').last()).toHaveCSS('margin-top', '8px');
  await expect(frame.locator('yt-live-chat-app')).toHaveCSS('background-color', 'rgba(255, 255, 255, 0.74)');
  await expect(frame.locator('#show-more')).toBeHidden();
  await expect(frame.locator('#items > *').last()).toBeInViewport({ ratio: 1 });
  await page.locator('#chat').hover();
  await settled(frame, false);
  await expect(list).toHaveCSS('padding-block', '0px');
  const input = frame.locator('input');
  await input.fill('書きかけです');
  await leave(page);
  await expect(page.locator('[data-ylc-control-rail]')).toHaveCSS('opacity', '0');
  await expect(input).toBeFocused();
  await expect(frame.locator('#input-panel')).toHaveCSS('opacity', '1');
  await page.locator('#player').click({ position: { x: 35, y: 90 } });
  await settled(frame, true);
  const toggle = page.locator('#toggle-chat button');
  await toggle.click();
  await expect(page.locator('#chat iframe')).toHaveCount(0);
  await toggle.click();
  await settled(frame, true);
  await page.locator('#chat').hover();
  await settled(frame, false);
  await expect(input).toHaveValue('書きかけです');
});

test('chat-only opens and closes progressively without shifting older comments or losing the live edge', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  // Keep the conversation still, independent of the transition clock.
  await page.locator('#playback[aria-label="一時停止"]').click();
  const frame = chat(page);
  await settings(page);
  const mode = page.getByRole('switch', { name: 'チャットのみ表示' });
  await measureTransition(frame, () => mode.check(), true);
  await closeSettings(page);
  await settled(frame, true);
  await expect(frame.locator('yt-live-chat-renderer')).toHaveCSS('transition-duration', '0.26s');
  // Use enough local history for both panel heights, even on very tall screens.
  await frame.locator('#items').evaluate(items => {
    items.prepend(...Array.from(items.children, row => row.cloneNode(true)));
  });
  const scroll = frame.locator('#item-scroller');
  const toEnd = () => scroll.evaluate(el => el.scrollHeight - el.clientHeight - el.scrollTop);
  const row = frame.locator('#items > *').nth(9);
  const y = () => row.evaluate(el => el.getBoundingClientRect().y);
  await expect.poll(toEnd).toBeLessThanOrEqual(1);
  await measureTransition(frame, () => page.locator('#chat').hover(), false);
  await expect.poll(toEnd).toBeLessThanOrEqual(1);
  await measureTransition(frame, () => leave(page), true);
  await expect.poll(toEnd).toBeLessThanOrEqual(1);
  await scroll.evaluate(el => { el.scrollTop = 150; });
  const initial = await y();
  // ChatScrollAnchor corrects offsets strictly above 0.5 CSS px.
  // Firefox can land exactly on that boundary in either direction.
  await measureTransition(frame, () => page.locator('#chat').hover(), false);
  expect(Math.abs(await y() - initial)).toBeLessThanOrEqual(0.5);
  await measureTransition(frame, () => leave(page), true);
  expect(Math.abs(await y() - initial)).toBeLessThanOrEqual(0.5);
  await expect(frame.locator('#show-more')).toBeVisible();
});

test('messages keep coming while reading history, and the arrow returns to the latest message', async ({ page }) => {
  const frame = chat(page);
  const scroll = frame.locator('#item-scroller');
  const rows = frame.locator('#items > *');
  const latest = frame.getByRole('button', { name: '最新のコメントに戻る' });
  await scroll.waitFor();
  await page.locator('#playback').click();
  await scroll.hover();
  await scroll.evaluate(el => { el.scrollTop = 12; });
  await expect(latest).toBeVisible();
  const count = await rows.count();
  await expect(rows).toHaveCount(count + 1, { timeout: 8000 });
  await expect(scroll).toHaveJSProperty('scrollTop', 12);
  await latest.click();
  await expect(latest).toBeHidden();
  await expect(rows.last()).toBeInViewport({ ratio: 1 });
  await expect(scroll).toBeFocused();
});

test('the rail leaves chat-only collapsed and a drag does not reopen the composer', async ({ page }) => {
  const frame = chat(page);
  await settings(page);
  await page.getByRole('switch', { name: 'チャットのみ表示' }).check();
  await closeSettings(page);
  await settled(frame, true);
  const panel = page.locator('#chat');
  await panel.hover();
  await settled(frame, false);
  const grip = page.locator('[data-ylc-drag-handle]');
  await grip.hover();
  await settled(frame, true);
  const box = (await grip.boundingBox())!;
  const initial = (await panel.boundingBox())!;
  await page.mouse.down();
  await page.mouse.move(box.x - 144, box.y - 32, { steps: 8 });
  await expect.poll(async () => (await panel.boundingBox())!.x).toBeLessThan(initial.x - 120);
  await expect(frame.locator('.chat-head')).toHaveCSS('height', '0px');
  await page.mouse.up();
  await leave(page);
  await settled(frame, true);
  await panel.hover();
  await settled(frame, false);
});

test('turning off Show When Idle hides the whole chat and restores normal controls on activity', async ({ page }) => {
  const frame = chat(page);
  await settings(page);
  const compact = page.getByRole('switch', { name: 'チャットのみ表示' });
  await compact.check();
  await settled(frame, true);
  await page.getByRole('switch', { name: '操作していないときも表示' }).uncheck();
  await expect(compact).toBeHidden();
  await settled(frame, false);
  await closeSettings(page);
  await page.locator('#player').click({ position: { x: 45, y: 95 } });
  await expect(frame.locator('.chat-content')).toHaveCSS('opacity', '0');
  await page.locator('#chat').hover();
  await expect(frame.locator('.chat-content')).toHaveCSS('opacity', '1');
  await settled(frame, false);
});

test('the initial chat fills the space below the header with whole messages', async ({ page }) => {
  const frame = chat(page);
  for (const [width, height, rows] of [[1221, 955, 7], [942, 955, 6], [390, 844, 3], [375, 667, 2]]) {
    await page.setViewportSize({ width, height });
    await page.reload();
    const list = frame.locator('#item-scroller');
    await list.waitFor();
    await expect(frame.locator('#ticker')).toBeHidden();
    await expect.poll(() => list.evaluate(el => {
      const box = el.getBoundingClientRect();
      const avatars = [...el.querySelectorAll('.avatar')]
        .filter(a => getComputedStyle(a.parentElement!).opacity !== '0')
        .map(a => a.getBoundingClientRect())
        .filter(rect => rect.top >= box.top && rect.bottom <= box.bottom);
      return { rows: avatars.length, topGap: Math.round(avatars[0]?.top - box.top) };
    })).toEqual({ rows, topGap: 6 });
  }
});

test('the Super Chat bar and pinned-message settings affect their respective replay events', async ({ page }) => {
  await page.setViewportSize({ width: 1221, height: 955 });
  await page.clock.install();
  await page.reload();
  const frame = chat(page);
  const list = frame.locator('#item-scroller');
  const listHeight = () => list.evaluate(el => el.clientHeight);
  const fullHeight = await listHeight();
  const playback = page.locator('#playback');
  const advance = async (messages: number) => {
    await playback.click();
    for (let i = 0; i < messages; i++) await page.clock.fastForward(4300);
    await playback.click();
  };
  const tip = frame.getByRole('button', { name: 'Lin · ¥500' });
  const secondTip = frame.getByRole('button', { name: 'Kai · ¥1,000' });
  const paid = list.locator('yt-live-chat-paid-message-renderer');
  const pin = frame.locator('yt-live-chat-banner-renderer');
  await advance(5);
  await expect(paid).toHaveCount(0);
  await expect(frame.locator('#ticker')).toBeHidden();
  await expect.poll(listHeight).toBe(fullHeight);
  await advance(1);
  await expect(paid).toHaveCount(1);
  await expect(paid.first()).toContainText('Lin · ¥500');
  await expect(secondTip).toBeHidden();
  await expect.poll(listHeight).toBe(fullHeight - 38);
  await tip.click();
  await expect(frame.locator('#highlight-text-0')).toContainText('海側の席に座りたい');
  await tip.press('Escape');
  await expect(frame.locator('#highlight-text-0')).toBeHidden();
  await settings(page);
  const showTips = page.getByRole('switch', { name: 'スーパーチャットバーを表示' });
  await showTips.uncheck();
  await expect(tip).toBeHidden();
  await expect(paid.first()).toBeVisible();
  await expect.poll(listHeight).toBe(fullHeight);
  await showTips.check();
  await expect(tip).toBeVisible();
  await expect.poll(listHeight).toBe(fullHeight - 38);
  await closeSettings(page);
  await advance(3);
  await expect(paid).toHaveCount(2);
  await expect(paid.last()).toContainText('Kai · ¥1,000');
  await expect(secondTip).toBeVisible();
  await expect.poll(listHeight).toBe(fullHeight - 38);
  await advance(2);
  await expect(tip).toBeHidden();
  await expect(secondTip).toBeHidden();
  await expect(pin).toBeHidden();
  await expect.poll(listHeight).toBe(fullHeight);
  await advance(1);
  await expect(pin).toBeVisible();
  await settings(page);
  const showPins = page.getByRole('switch', { name: 'アンケートと固定コメントを表示' });
  await showPins.uncheck();
  await expect(pin).toBeHidden();
  await showPins.check();
  await expect(pin).toBeVisible();
  await closeSettings(page);
  await pin.getByRole('button').click();
  await expect(pin).toBeHidden();
});
