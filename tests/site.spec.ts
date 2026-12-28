import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';

test.beforeEach(({ page }) => {
  page.on('pageerror', error => { throw error; });
});

const liveChat = (page: Page) => page.frameLocator('#chat iframe');

async function showControls(page: Page) {
  await expect(page.locator('[data-ylc-resizable]')).toBeVisible();
  await page.locator('#chat').hover();
  await expect(page.locator('[data-ylc-control-rail]')).toHaveCSS('opacity', '1');
}

test('landing page works as static HTML with the published base path', async ({ browser, baseURL }) => {
  const page = await browser.newPage({ javaScriptEnabled: false });
  const errors: string[] = [];
  page.on('response', response => { if (!response.ok()) errors.push(response.url()); });
  await page.goto(baseURL! + 'ja/');
  await expect(page.locator('html')).toHaveAttribute('lang', 'ja');
  await expect(page.locator('h1')).toContainText('全画面');
  await expect(page.locator('.store').first()).toHaveAttribute('href', /chromewebstore.google.com.*cljhoepd$/);
  await expect(page.locator('.store').last()).toHaveAttribute('href', /addons.mozilla.org.*youtube-live-chat-fullscreen\/$/);
  await expect(page.locator('link[hreflang="ja"]')).toHaveAttribute('href', /\/Youtube-Live-Chat-Fullscreen-Docs\/ja\/$/);
  await expect(page.locator('link[hreflang="x-default"]')).toHaveAttribute('href', /\/Youtube-Live-Chat-Fullscreen-Docs\/$/);
  expect(await page.locator('.stage-art img').evaluate(el => (el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
  await expect(page.locator('.topbar a[href="#demo"], .topbar a[href="#features"]')).toHaveCount(0);
  await expect(page.locator('#features h3')).toHaveCount(3);
  await expect(page.locator('#features .watch')).toHaveAttribute('href', /\/guide-ja\.mp4$/);
  await expect(page.locator('#features .jump').last()).toHaveAttribute('href', /\/guide-ja\.mp4#t=8\.9$/);
  expect(errors).toEqual([]);
  await page.close();
});

test('language and theme persist and explicit localized links win', async ({ page }) => {
  await page.goto('./');
  await page.locator('.theme').click();
  await page.locator('.language').click();
  await page.locator('[data-code=ja]').click();
  await expect(page.locator('html')).toHaveAttribute('lang', 'ja');
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
  await page.goto('./');
  await expect(page).toHaveURL(/\/ja\/$/);
  await page.goto('ar/');
  await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
  await page.locator('.language').click();
  await page.locator('[data-code=en]').click();
  await expect(page.locator('html')).toHaveAttribute('lang', 'en');
  await expect(page.locator('.theme')).toHaveAttribute('aria-pressed', 'true');
});

test('ambient sound loads on request and follows the player', async ({ page }) => {
  const requests: string[] = [];
  page.on('request', request => {
    if (request.url().endsWith('/shiomi.mp3')) requests.push(request.url());
  });
  await page.goto('ja/');
  const sound = page.getByRole('button', { name: '環境音' });
  const audio = page.locator('#ambience');
  const play = page.locator('#playback');
  await play.click();
  await expect(page.locator('#coast')).toHaveClass('ready');
  expect(requests).toHaveLength(0);
  await sound.click();
  await expect.poll(() => audio.evaluate(el => (el as HTMLAudioElement).currentTime)).toBeGreaterThan(0);
  await play.click();
  await expect(audio).toHaveJSProperty('paused', true);
  await play.click();
  await expect(audio).toHaveJSProperty('paused', false);
  await sound.click();
  await expect(audio).toHaveJSProperty('paused', true);
  await expect(sound).toHaveAttribute('aria-pressed', 'false');
});

test('the coast follows the theme without preloading another movie or resetting chat', async ({ page }) => {
  const scenery: string[] = [];
  page.on('request', request => {
    const file = new URL(request.url()).pathname.split('/').pop()!;
    if (/^(sky-|shiomi|coast)/.test(file)) scenery.push(file);
  });
  await page.addInitScript(() => localStorage.setItem('theme', 'dark'));
  await page.goto('ja/');
  const poster = page.locator('.stage-art img');
  const movie = page.locator('#coast');
  const source = () => movie.evaluate(el => (el as HTMLVideoElement).currentSrc);
  await poster.evaluate(img => (img as HTMLImageElement).decode());
  expect(scenery.some(file => file.startsWith('shiomi-night.'))).toBe(true);
  expect(scenery.filter(file => /^(sky-day|shiomi\.|coast)/.test(file))).toEqual([]);

  const draft = liveChat(page).locator('input');
  await draft.fill('海がきれい');
  await page.locator('.theme').click();
  await expect(poster).toHaveAttribute('src', /\/shiomi\./);
  await poster.evaluate(img => (img as HTMLImageElement).decode());
  expect(scenery.filter(file => file.endsWith('.mp4'))).toEqual([]);
  await page.locator('#playback').click();
  await expect(movie).toHaveClass('ready');
  await expect.poll(source).toMatch(/\/coast(-av1)?\.mp4$/);
  await page.locator('.theme').click();
  await expect.poll(source).toMatch(/\/coast-night(-av1)?\.mp4$/);
  await expect(movie).toHaveClass('ready');
  await expect(draft).toHaveValue('海がきれい');
  await page.setViewportSize({ width: 390, height: 844 });
  await expect.poll(source).toMatch(/\/coast-night-tall(-av1)?\.mp4$/);
  await expect(movie).toHaveClass('ready');
  await expect(draft).toHaveValue('海がきれい');
  await page.locator('#playback').click();
  await expect(movie).toHaveJSProperty('paused', true);
  scenery.length = 0;
  await page.locator('.theme').click();
  await expect(poster).toHaveAttribute('src', /\/shiomi\./);
  await poster.evaluate(img => (img as HTMLImageElement).decode());
  expect(scenery.filter(file => file.startsWith('coast-tall'))).toEqual([]);
});

test('real overlay uses its hover toolbar, cancels a drag, moves and resizes from the edges', async ({ page }) => {
  await page.goto('./');
  const panel = page.locator('#chat');
  const handle = page.locator('[data-ylc-drag-handle]');
  await expect(page.locator('[data-ylc-control-rail]')).toHaveCSS('opacity', '0');
  await page.locator('#player').evaluate(el => el.scrollIntoView({ block: 'center' }));
  await showControls(page);
  const initial = (await panel.boundingBox())!;
  const grip = (await handle.boundingBox())!;
  await page.mouse.move(grip.x + 18, grip.y + 15);
  await page.mouse.down();
  await page.mouse.move(grip.x - 205, grip.y + 60, { steps: 6 });
  await expect.poll(async () => (await panel.boundingBox())!.x).toBeLessThan(initial.x - 190);
  await page.keyboard.press('Escape');
  await page.mouse.up();
  await expect.poll(async () => (await panel.boundingBox())!.x).toBeCloseTo(initial.x, 0);
  await handle.press('ArrowLeft');
  await expect.poll(async () => (await panel.boundingBox())!.x).toBeCloseTo(initial.x - 10, 0);
  await expect(page.locator('[data-ylc-resize-direction]')).toHaveCount(8);
  const edge = (await page.locator('[data-ylc-resize-direction=left]').boundingBox())!;
  await page.mouse.move(edge.x + 10, edge.y + 20);
  await page.mouse.down();
  await page.mouse.move(edge.x - 55, edge.y + 20, { steps: 5 });
  await page.mouse.up();
  await expect.poll(async () => (await panel.boundingBox())!.width).toBeCloseTo(initial.width + 65, 0);
  await liveChat(page).locator('#chat-options').click();
  await liveChat(page).locator('#reset-demo').click();
  await expect.poll(async () => (await panel.boundingBox())!.width).toBeCloseTo(initial.width, 0);
});

test('placement menu moves in 10px steps, resizes and restores its opening layout in RTL', async ({ page }) => {
  await page.goto('ar/');
  await page.locator('#player').evaluate(el => el.scrollIntoView({ block: 'center' }));
  await showControls(page);
  const panel = page.locator('#chat');
  const initial = (await panel.boundingBox())!;
  await page.locator('[data-ylc-placement-button]').click();
  const restore = page.locator('.ylc-placement-restore');
  await expect(restore).toBeDisabled();
  await page.locator('[data-ylc-placement-action=left]').click();
  await page.locator('[data-ylc-placement-action=shorter]').click();
  await expect.poll(async () => (await panel.boundingBox())!.x).toBeCloseTo(initial.x - 10, 0);
  expect((await panel.boundingBox())!.height).toBeCloseTo(initial.height - 10, 0);
  await restore.click();
  await expect.poll(async () => panel.boundingBox()).toEqual(initial);
  await page.keyboard.press('Escape');
  await expect(restore).toBeHidden();
});

test('extension settings edit the chat, undo, redo, switch presets and reset', async ({ page }) => {
  await page.goto('ja/');
  await showControls(page);
  const panel = liveChat(page).locator('html');
  const settings = page.locator('[data-ylc-settings-btn]');
  await settings.click();
  const blur = page.getByRole('slider', { name: '背景のぼかし' });
  await blur.press('Home');
  await expect(page.locator('[data-ylc-chat-background]')).toHaveCSS('backdrop-filter', 'none');
  const font = page.getByRole('slider', { name: 'フォントサイズ' });
  await font.press('End');
  await expect(panel).toHaveCSS('--extension-yt-live-chat-font-size', '40px');
  await page.getByRole('button', { name: 'スタイル変更を元に戻す' }).click();
  await expect(panel).toHaveCSS('--extension-yt-live-chat-font-size', '15px');
  await page.getByRole('button', { name: 'スタイル変更をやり直す' }).click();
  await expect(panel).toHaveCSS('--extension-yt-live-chat-font-size', '40px');
  await page.getByRole('tab', { name: 'プリセット' }).click();
  await page.getByRole('button', { name: '適用: スタンダード' }).click();
  await expect(liveChat(page).locator('yt-live-chat-app')).toHaveCSS('background-color', 'rgb(255, 255, 255)');
  await expect(panel).toHaveCSS('--extension-yt-live-chat-font-size', '13px');
  await page.keyboard.press('Escape');
  await expect(page.locator('.ylc-setting-panel')).toBeHidden();
  await expect(settings).toBeFocused();
  await liveChat(page).locator('#chat-options').click();
  await liveChat(page).locator('#reset-demo').click();
  await expect(page.locator('[data-ylc-chat-background]')).toHaveCSS('backdrop-filter', 'blur(14px)');
  await expect(panel).toHaveCSS('--extension-yt-live-chat-font-size', '15px');
});

test('chat-only mode, member filter and usernames follow the real switches', async ({ page }) => {
  await page.goto('ja/');
  await showControls(page);
  const chat = liveChat(page);
  const input = chat.locator('input');
  await input.fill('試してみます');
  await input.press('Enter');
  await page.locator('[data-ylc-settings-btn]').click();
  await page.getByRole('switch', { name: 'チャットのみ表示' }).check();
  await page.getByRole('switch', { name: 'ユーザー名を表示' }).uncheck();
  await page.getByRole('switch', { name: 'メンバーのコメントのみ表示' }).check();
  await page.keyboard.press('Escape');
  await page.mouse.move(0, 0);
  await expect(chat.locator('#input-panel')).toHaveCSS('height', '0px');
  await expect(chat.locator('.chat-head')).toHaveCSS('opacity', '0');
  await expect(chat.locator('[author-type=member]')).toHaveCount(2);
  await expect(chat.locator('[author-type=member]').first()).toBeVisible();
  await expect(chat.locator('#items > :not([author-type=member], .mine)').last()).toBeHidden();
  await expect(chat.locator('.mine')).toBeVisible();
  await expect(chat.locator('.mine yt-live-chat-author-chip')).toBeHidden();
  await page.locator('#chat').hover();
  await expect(chat.locator('.chat-head')).toHaveCSS('height', '56px');
  await expect(chat.locator('#input-panel')).toHaveCSS('opacity', '1');
  await expect(input).toBeVisible();
});

test('font selection only loads the requested family and clears on reset', async ({ page }) => {
  const requests: string[] = [];
  await page.route('https://fonts.googleapis.com/**', route => {
    requests.push(route.request().url());
    return route.fulfill({ status: 200, contentType: 'text/css', body: '/* offline test */' });
  });
  await page.goto('ja/');
  await showControls(page);
  await page.locator('[data-ylc-settings-btn]').click();
  await page.locator('[data-ylc-font-combobox-trigger]').click();
  const search = page.getByRole('combobox', { name: 'フォントを検索' });
  await search.fill('Lobster');
  expect(requests).toEqual([]);
  await search.press('Enter');
  await expect(liveChat(page).locator('html')).toHaveCSS('font-family', /Lobster/);
  // The settings preview and the local chat are separate documents.
  await expect(page.locator('#ylc-selected-font-preview-style')).toHaveAttribute('data-font-family', 'Lobster');
  await expect(liveChat(page).locator('#custom-font-style')).toHaveAttribute('data-font-family', 'Lobster');
  await expect.poll(() => requests.length).toBeGreaterThan(0);
  expect(requests.length).toBeLessThanOrEqual(2);
  expect([...new Set(requests)]).toEqual([expect.stringContaining('family=Lobster')]);
  await page.keyboard.press('Escape');
  await page.locator('#compare').click();
  await expect(liveChat(page).locator('html')).not.toHaveCSS('font-family', /Lobster/);
  await expect(liveChat(page).locator('#custom-font-style')).toHaveCount(0);
  await expect(page.locator('#ylc-selected-font-preview-style')).toHaveCount(0);
});

test('messages stay local and only render as text', async ({ page }) => {
  await page.goto('ja/');
  await expect(page.locator('[data-ylc-drag-handle]')).toBeAttached();
  const requests: string[] = [];
  page.on('request', request => {
    if (['xhr', 'fetch', 'document', 'ping'].includes(request.resourceType())) requests.push(request.url());
  });
  const input = liveChat(page).locator('.chat-input input');
  const sample = '<b>こんにちは</b>';
  await input.fill(sample);
  await input.press('Enter');
  await expect(liveChat(page).locator('#items .mine')).toContainText(sample);
  await expect(liveChat(page).locator('.mine yt-live-chat-author-chip')).toHaveCount(1);
  await expect(liveChat(page).locator('.mine yt-live-chat-author-chip')).toHaveText('自分');
  await expect(input).toHaveValue('');
  await liveChat(page).locator('#smiles').click();
  await liveChat(page).locator('#emoji-menu button').first().click();
  await expect(input).toHaveValue('👋');
  await liveChat(page).locator('#chat-options').click();
  await liveChat(page).locator('#close-chat').click();
  await expect(page.locator('#chat')).toBeHidden();
  await page.locator('#toggle-chat button').click();
  await expect(liveChat(page).locator('.mine')).toBeVisible();
  expect(requests).toEqual([]);
});

test('compares the example with the extension defaults, even after hiding the chat', async ({ page }) => {
  await page.goto('ja/');
  const chat = page.locator('#chat');
  const player = page.locator('#player');
  await expect(page.locator('[data-ylc-resizable]')).toBeVisible();
  const initial = (await chat.boundingBox())!;
  await page.locator('#toggle-chat button').click();
  await expect(chat).toBeHidden();
  await page.getByRole('button', { name: '初期設定で試す' }).click();
  await expect(liveChat(page).locator('yt-live-chat-app')).toHaveCSS('background-color', 'rgb(255, 255, 255)');
  await expect(liveChat(page).locator('html')).toHaveCSS('--extension-yt-live-chat-font-size', '13px');
  const bounds = (await player.boundingBox())!;
  await expect.poll(async () => (await chat.boundingBox())!.x - bounds.x).toBeLessThan(40);
  await expect.poll(async () => (await chat.boundingBox())!.y - bounds.y).toBeLessThan(40);
  await page.locator('#compare').click();
  await expect(page.locator('[data-ylc-chat-background]')).toHaveCSS('backdrop-filter', 'blur(14px)');
  await expect.poll(async () => (await chat.boundingBox())!.x).toBeCloseTo(initial.x, 0);
  await expect(page.locator('#compare')).toHaveAccessibleName('初期設定で試す');
});

test.describe('portrait demo', () => {
  test.use({ hasTouch: true, viewport: { width: 390, height: 844 } });

  test('tap opens the control rail and settings inside the player', async ({ page }) => {
    await page.goto('ja/');
    await expect(page.locator('[data-ylc-resizable]')).toBeVisible();
    const messages = liveChat(page).locator('#items');
    const visible = await messages.evaluate(list => {
      const viewport = list.parentElement!.getBoundingClientRect();
      return Array.from(list.children).filter(item => {
        const row = item.getBoundingClientRect();
        return row.top >= viewport.top - 1 && row.bottom <= viewport.bottom + 1;
      }).length;
    });
    expect(visible).toBeGreaterThanOrEqual(3);
    await page.locator('#chat').tap();
    await expect(page.locator('[data-ylc-control-rail]')).toHaveCSS('opacity', '1');
    await page.locator('[data-ylc-settings-btn]').tap();
    const sheet = page.locator('.ylc-setting-panel');
    await expect(sheet).toBeVisible();
    const bounds = (await page.locator('#player').boundingBox())!;
    const frame = (await sheet.boundingBox())!;
    expect(frame.x).toBeGreaterThanOrEqual(bounds.x);
    expect(frame.x + frame.width).toBeLessThanOrEqual(bounds.x + bounds.width + 1);
    expect(frame.y).toBeGreaterThanOrEqual(bounds.y);
    expect(frame.y + frame.height).toBeLessThanOrEqual(bounds.y + bounds.height + 1);
  });

  test('selects the taller shot and switches cameras on rotation', async ({ page }) => {
    await page.goto('ja/');
    const movie = page.locator('#coast');
    const ratio = () => movie.evaluate(el => (el as HTMLVideoElement).videoWidth / (el as HTMLVideoElement).videoHeight);
    await page.locator('#playback').tap();
    await expect(movie).toHaveClass('ready');
    await expect.poll(ratio).toBeCloseTo(4 / 5, 2);
    await page.setViewportSize({ width: 844, height: 390 });
    await expect.poll(ratio).toBeCloseTo(16 / 9, 2);
    await expect(movie).toHaveClass('ready');
  });

  test('a tap on a guide step plays that chapter without a prior hover', async ({ page }) => {
    await page.goto('ja/#features');
    const step = page.locator('.guide .jump').nth(1);
    await step.tap();
    await expect(page.locator('.guide .instruction')).toContainText('ドラッグ');
    await page.locator('.guide dialog button').tap();
    await expect(page.locator('.guide dialog')).toBeHidden();
    await expect(step).toBeInViewport();
  });
});

test('data saver leaves videos and the extension bundle idle until requested', async ({ page }) => {
  const requests: string[] = [];
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'connection', { value: { saveData: true } });
  });
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  page.on('request', request => {
    if (/\.mp4$|\/overlay\..+\.js$/.test(request.url())) requests.push(request.url());
  });
  await page.goto('ja/');
  await page.evaluate(() => document.fonts.ready);
  await expect(page.locator('#coast')).toHaveJSProperty('paused', true);
  expect(requests).toEqual([]);
  await page.locator('#chat').hover();
  await expect(page.locator('[data-ylc-control-rail]')).toHaveCSS('opacity', '1');
  await expect(page.locator('#coast')).toHaveJSProperty('paused', true);
  await page.locator('#playback').click();
  await expect(page.locator('#coast')).toHaveClass('ready');
});

test('no motion by default when reduced, both videos play on request', async ({ page }) => {
  const media: string[] = [];
  page.on('request', request => { if (request.url().endsWith('.mp4')) media.push(request.url()); });
  await page.goto('./');
  const movie = page.locator('#coast');
  await expect(movie).toHaveJSProperty('paused', true);
  expect(media).toEqual([]);
  await page.locator('#playback').click();
  await expect.poll(async () => movie.evaluate(el => (el as HTMLVideoElement).currentTime)).toBeGreaterThan(0);
  await page.locator('#playback').click();
  await expect(movie).toHaveJSProperty('paused', true);
  const watch = page.locator('.watch');
  const guide = page.locator('.guide video');
  await expect(guide).not.toHaveAttribute('src');
  await watch.click();
  await expect(page.locator('.guide dialog')).toBeVisible();
  await expect.poll(() => guide.evaluate(el => (el as HTMLVideoElement).currentTime)).toBeGreaterThan(0);
  await expect.poll(() => guide.evaluate(el => (el as HTMLVideoElement).textTracks[0].cues?.length)).toBe(8);
  await page.keyboard.press('Escape');
  await expect(guide).toBeHidden();
  await expect(guide).toHaveJSProperty('paused', true);
  await expect(guide).toHaveJSProperty('currentTime', 0);
  await expect(watch).toBeFocused();
  await watch.click();
  await page.locator('.guide dialog button').click();
  await expect(guide).toBeHidden();
  await expect(guide).toHaveJSProperty('paused', true);
});

test('the guide previews one control at a time without fetching the movie', async ({ page, browserName }) => {
  const recordings: string[] = [];
  page.on('request', request => {
    if (request.url().endsWith('guide-ja.mp4')) recordings.push(request.url());
  });
  await page.goto('ja/#features');
  const links = page.locator('.guide .jump');
  const previews = page.locator('.guide .detail');
  const visible = () => previews.evaluateAll(nodes => nodes.map(el => Number(getComputedStyle(el).opacity)));
  await expect.poll(visible).toEqual([1, 0, 0]);
  await links.nth(1).hover();
  await expect.poll(visible).toEqual([0, 1, 0]);
  await links.last().hover();
  await expect.poll(visible).toEqual([0, 0, 1]);
  await page.mouse.move(0, 0);
  await links.first().focus();
  // macOS WebKit uses Option-Tab to include links in keyboard navigation.
  const nextLink = browserName === 'webkit' && process.platform === 'darwin' ? 'Alt+Tab' : 'Tab';
  await page.keyboard.press(nextLink);
  await expect(links.nth(1)).toBeFocused();
  await expect.poll(visible).toEqual([0, 1, 0]);
  await page.keyboard.press(nextLink);
  await expect.poll(visible).toEqual([0, 0, 1]);
  expect(recordings).toEqual([]);
});

test('each guide step opens its own chapter and restores focus when closed', async ({ page }) => {
  await page.goto('ja/');
  const links = page.locator('.guide .jump');
  const video = page.locator('.guide dialog video');
  const caption = page.locator('.guide .instruction');
  await expect(video).not.toHaveAttribute('src');
  for (const index of [2, 1, 0]) {
    const link = links.nth(index);
    const start = [0, 2.8, 8.9][index];
    await expect(link).toHaveAccessibleName(/動画で見る/);
    await link.focus();
    await link.press('Enter');
    await expect(video).toBeVisible();
    await expect(caption).toContainText(['吹き出し', 'ドラッグ', '設定を開く'][index]);
    await expect.poll(() => video.evaluate((el: HTMLVideoElement) => el.currentTime)).toBeGreaterThan(start);
    await page.keyboard.press('Escape');
    await expect(video).toHaveJSProperty('paused', true);
    await expect(caption).toBeEmpty();
    await expect(link).toBeFocused();
  }
});

test('guide instructions stay readable above the recording while seeking and resizing', async ({ page }) => {
  await page.goto('ja/');
  await page.locator('.guide .watch').click();
  const dialog = page.locator('.guide dialog');
  const video = dialog.locator('video');
  const caption = dialog.getByRole('status');
  await expect(caption).toContainText('吹き出し');
  // The VTT can load before WebKit has read the movie duration.
  await expect.poll(() => video.evaluate((v: HTMLVideoElement) => v.readyState >= v.HAVE_METADATA)).toBe(true);
  const cues = await video.evaluate((movie: HTMLVideoElement) => {
    movie.pause();
    return Array.from(movie.textTracks[0].cues!, cue => ({
      start: cue.startTime, end: cue.endTime, text: (cue as VTTCue).text,
    }));
  });
  expect(cues).toHaveLength(8);
  expect(cues[0].start).toBe(0);
  for (const [i, cue] of cues.entries()) {
    if (i) expect(cue.start).toBe(cues[i - 1].end);
  }
  expect(cues.at(-1)!.end).toBeCloseTo(await video.evaluate((v: HTMLVideoElement) => v.duration), 2);

  for (const [width, height] of [[1069, 955], [320, 640], [390, 844], [844, 390]]) {
    await page.setViewportSize({ width, height });
    const font = await caption.evaluate(el => getComputedStyle(el).fontSize);
    expect(parseFloat(font)).toBeGreaterThanOrEqual(width === 1069 ? 28 : 18);
    const initial = (await video.boundingBox())!;
    for (const cue of cues) {
      await video.evaluate((v: HTMLVideoElement, time) => { v.currentTime = time; }, cue.start + .2);
      await expect(caption).toHaveText(cue.text);
      const bounds = (await caption.boundingBox())!;
      expect(bounds.y + bounds.height).toBeLessThanOrEqual(initial.y);
      expect(bounds.x + bounds.width).toBeLessThan((await dialog.locator('button').boundingBox())!.x);
      expect((await video.boundingBox())!.y).toBeCloseTo(initial.y, 0);
    }
    expect(initial.y + initial.height).toBeLessThanOrEqual(height);
  }
  await video.evaluate((v: HTMLVideoElement) => { v.currentTime = v.duration - .1; return v.play(); });
  await expect(video).toHaveJSProperty('ended', true);
  await expect(caption).toHaveText(cues.at(-1)!.text);
  await video.evaluate((v: HTMLVideoElement) => v.play());
  await expect(caption).toHaveText(cues[0].text);
});

test('the guide uses native subtitles in fullscreen and restores the current instruction on exit', async ({ page }) => {
  await page.goto('./');
  await page.locator('.guide .watch').click();
  const dialog = page.locator('.guide dialog');
  const video = dialog.locator('video');
  const caption = dialog.getByRole('status');
  await expect(caption).toContainText('chat bubble');
  await video.evaluate((v: HTMLVideoElement) => { v.pause(); v.currentTime = 17; });
  await expect(caption).toContainText('Chat-Only Mode');
  const mode = () => video.evaluate((v: HTMLVideoElement) => v.textTracks[0].mode);
  expect(await mode()).toBe('hidden');
  await video.evaluate((v: HTMLVideoElement) => v.requestFullscreen());
  await expect.poll(mode).toBe('showing');
  await page.evaluate(() => document.exitFullscreen());
  await expect.poll(mode).toBe('hidden');
  await expect(caption).toContainText('Chat-Only Mode');
});

test('plays when in view, expands to fullscreen and pauses offscreen', async ({ page, browserName }) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.goto('./');
  const movie = page.locator('#coast');
  await expect(movie).toHaveClass('ready');
  const expand = page.locator('#expand');
  const live = page.locator('#player .live');
  const edges = page.locator('.stage-edges');
  await expect(edges).toBeVisible();
  await expect(live).toHaveCSS('position', 'absolute');
  await expand.click();
  await expect(expand).toHaveAttribute('aria-pressed', 'true');
  await expect(edges).toBeHidden();
  await expect(live).toHaveCSS('position', 'static');
  // Firefox fires fullscreenchange before resizing to the screen. The exit
  // button moves with the bottom edge, so wait for its final position.
  if (browserName === 'firefox') {
    await expect.poll(() => page.evaluate(() => innerHeight === screen.height)).toBe(true);
  }
  await expand.click();
  await expect(expand).toHaveAttribute('aria-pressed', 'false');
  await expect(edges).toBeVisible();
  await page.locator('footer').evaluate(el => el.scrollIntoView());
  await expect(movie).toHaveJSProperty('paused', true);
});

test('landscape reaches the page edges while the panel and controls stay framed', async ({ page }) => {
  for (const width of [320, 375, 390, 620, 768, 942, 1069, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto('ja/');
    await page.evaluate(() => document.fonts.ready);
    expect(await page.evaluate(() => document.documentElement.scrollWidth), String(width)).toEqual(width);
    await expect(page.locator('[data-ylc-resizable]')).toBeVisible();
    const bounds = (await page.locator('#player').boundingBox())!;
    const chat = (await page.locator('#chat').boundingBox())!;
    const art = (await page.locator('.stage-art').boundingBox())!;
    expect(art.x).toBeLessThanOrEqual(0);
    expect(art.x + art.width).toBeGreaterThanOrEqual(width);
    if (width <= 660) {
      // A narrow phone crops both ends of the bridge equally.
      const poster = (await page.locator('.stage-art img').boundingBox())!;
      expect(poster.x + poster.width / 2).toBeCloseTo(width / 2, 0);
    }
    const live = (await page.locator('#player .live').boundingBox())!;
    expect(live.x).toBeGreaterThan(bounds.x);
    expect(live.y - bounds.y).toBeGreaterThan(0);
    expect(live.y - bounds.y).toBeLessThan(24);
    const bar = (await page.locator('.progress').boundingBox())!;
    expect(bar.x).toBeGreaterThan(bounds.x);
    expect(bar.x + bar.width).toBeLessThan(bounds.x + bounds.width);
    expect(chat.y + chat.height).toBeLessThan(bar.y);
    if (width >= 768) expect(bounds.width / bounds.height).toBeCloseTo(16 / 9, 2);
    expect(chat.x).toBeGreaterThanOrEqual(bounds.x);
    expect(chat.x + chat.width).toBeLessThanOrEqual(bounds.x + bounds.width + 1);
    expect(chat.y + chat.height).toBeLessThanOrEqual(bounds.y + bounds.height + 1);
  }
});

test('initial hover controls stay on screen on short laptops and desktops', async ({ page }) => {
  for (const [width, height] of [[991, 768], [1069, 955], [1280, 720], [1366, 768], [1536, 864], [1920, 1080]]) {
    await page.setViewportSize({ width, height });
    await page.goto('ja/');
    await page.evaluate(() => document.fonts.ready);
    await expect(page.locator('[data-ylc-control-rail]')).toBeAttached();
    const rail = (await page.locator('[data-ylc-control-rail]').boundingBox())!;
    expect(rail.y + rail.height, String(width)).toBeLessThan(height);
    const bounds = (await page.locator('#player').boundingBox())!;
    expect(bounds.width / bounds.height).toBeCloseTo(16 / 9, 2);
    const install = (await page.locator('.store').last().boundingBox())!;
    const hint = (await page.locator('.hint').boundingBox())!;
    expect(hint.x).toBeGreaterThan(install.x + install.width);
    expect(hint.y + hint.height).toBeLessThan(bounds.y);
    if (width === 1920) expect(bounds.height).toBeGreaterThan(800);
  }
});

test('the player leaves room below its bottom corners in the initial viewport', async ({ page }) => {
  for (const [width, height] of [[375, 812], [390, 844], [942, 849], [1221, 900], [1221, 955], [1280, 960]]) {
    await page.setViewportSize({ width, height });
    await page.goto('ja/');
    await page.evaluate(() => document.fonts.ready);
    const box = (await page.locator('#player').boundingBox())!;
    const gap = height - box.y - box.height;
    expect(gap, `${width} × ${height}`).toBeGreaterThan(width < 800 ? 16 : 44);
    if (width >= 800) {
      const note = (await page.locator('.demo-meta p').boundingBox())!;
      expect(note.y + note.height).toBeLessThan(height);
      expect(box.width).toBeGreaterThanOrEqual(width * .75 - 1);
    }
  }
});

test('browser language and explicit choices work even when storage is blocked', async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } });
    Object.defineProperty(navigator, 'languages', { value: ['ja-JP'] });
  });
  await page.goto('./?source=test#features');
  await expect(page).toHaveURL(/ja\/\?source=test#features$/);
  await page.locator('.language').click();
  await page.locator('[data-code=en]').click();
  await expect(page.locator('html')).toHaveAttribute('lang', 'en');
  await page.locator('.theme').click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
});

test('WCAG checks for both themes', async ({ page }) => {
  await page.goto('./');
  for (const dark of [false, true]) {
    if (dark) await page.locator('.theme').click();
    const results = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
    expect(results.violations.map(v => [v.id, v.nodes.map(n => n.target)])).toEqual([]);
  }
});

test('native settings and presets remain accessible in the embedded overlay', async ({ page }) => {
  await page.goto('ja/');
  await showControls(page);
  await page.locator('[data-ylc-settings-btn]').click();
  for (const name of ['設定', 'プリセット']) {
    await page.getByRole('tab', { name, exact: true }).click();
    const results = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
    expect(results.violations.map(v => [v.id, v.nodes.map(n => n.target)])).toEqual([]);
  }
});
