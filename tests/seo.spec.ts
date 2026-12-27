import { existsSync, readFileSync } from 'node:fs';
import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import languages from '../src/i18n/languages.json' with { type: 'json' };
import site from '../package.json' with { type: 'json' };

const { homepage } = site;
const guides = ['guide/', 'ja/guide/', 'zh-tw/guide/'];
const landings = Object.keys(languages).map(code => code === 'en' ? '' : code.toLowerCase().replace('_', '-') + '/');
const canonical = (path: string) => homepage + (/^en-(au|gb|us)\/$/.test(path) ? '' : path);

// Read the generated head without executing scripts or downloading the demos.
test('all locale clusters, structured data and sitemap entries point at published URLs', async ({ page }) => {
  const heads = [...landings, ...guides].map(path => ({
    path, html: readFileSync('dist/' + path + 'index.html', 'utf8').split('</head>')[0],
  }));
  const xml = readFileSync('dist/sitemap.xml', 'utf8');
  const { locations, videos, pages } = await page.evaluate(({ heads, xml }) => {
    const parser = new DOMParser();
    const sitemap = parser.parseFromString(xml, 'application/xml');
    if (sitemap.querySelector('parsererror')) throw new Error('Invalid sitemap XML');
    const videoNS = 'http://www.google.com/schemas/sitemap-video/1.1';
    return {
      locations: Array.from(sitemap.getElementsByTagNameNS('http://www.sitemaps.org/schemas/sitemap/0.9', 'loc'), el => el.textContent),
      videos: Array.from(sitemap.getElementsByTagNameNS(videoNS, 'video'), el => {
        const field = (name: string) => el.getElementsByTagNameNS(videoNS, name)[0].textContent;
        return {
          url: el.parentElement!.firstElementChild!.textContent, movie: field('content_loc'),
          poster: field('thumbnail_loc'), name: field('title'), date: field('publication_date'),
          duration: field('duration'), description: field('description'),
        };
      }),
      pages: heads.map(({ path, html }) => {
        const doc = parser.parseFromString(html, 'text/html');
        const data = JSON.parse(doc.querySelector('script[type="application/ld+json"]')!.textContent!);
        const links = Array.from(doc.querySelectorAll<HTMLLinkElement>('link[rel="alternate"]'), a => [a.hreflang, a.href]);
        return {
          path, lang: doc.documentElement.lang, title: doc.title, data, links,
          description: doc.querySelector<HTMLMetaElement>('meta[name="description"]')!.content,
          robots: doc.querySelector<HTMLMetaElement>('meta[name="robots"]')!.content,
          social: doc.querySelector<HTMLMetaElement>('meta[property="og:url"]')!.content,
          image: doc.querySelector<HTMLMetaElement>('meta[property="og:image"]')!.content,
          canonicals: Array.from(doc.querySelectorAll<HTMLLinkElement>('link[rel="canonical"]'), a => a.href),
        };
      }),
    };
  }, { heads, xml });

  const homeURLs = [...new Set(landings.map(canonical))].sort();
  const guideURLs = guides.map(canonical).sort();
  expect(locations.sort()).toEqual([...homeURLs, ...guideURLs].sort());
  expect(videos.map(item => item.url).sort()).toEqual(guideURLs);
  const assets = new Set<string>();
  const clusters = new Map<boolean, Record<string, string>>();
  for (const { path, title, description, robots, lang, social, image, canonicals, links, data } of pages) {
    const url = canonical(path);
    const guide = guides.includes(path);
    expect(lang.toLowerCase(), path).toBe(path.replace(/guide\/$/, '').replace(/\/$/, '') || 'en');
    expect(canonicals, path).toEqual([url]);
    expect(social).toBe(url);
    expect(robots).not.toMatch(/noindex|nofollow/i);
    expect(title).toContain('YouTube Live Chat Fullscreen');
    expect(description.trim()).not.toBe('');
    expect(data).toMatchObject({ '@type': 'WebPage', url, name: title, description, inLanguage: lang });
    const cluster = Object.fromEntries(links);
    expect(Object.keys(cluster)).toHaveLength(links.length);
    expect(cluster['x-default']).toBe(homepage + (guide ? 'guide/' : ''));
    if (!clusters.has(guide)) {
      expect([...new Set(Object.values(cluster))].sort()).toEqual(guide ? guideURLs : homeURLs);
      clusters.set(guide, cluster);
    }
    expect(cluster, path).toEqual(clusters.get(guide));
    assets.add(image);
    if (guide) {
      const video = data.mainEntity;
      expect(video).toMatchObject({ '@type': 'VideoObject', inLanguage: lang, thumbnailUrl: image });
      expect(video.transcript.split('\n')).toHaveLength(8);
      expect(videos.find(entry => entry.url === url)).toEqual({
        url, name: video.name, description, poster: image, movie: video.contentUrl,
        duration: video.duration.slice(2, -1), date: video.uploadDate,
      });
      assets.add(video.contentUrl);
    } else {
      expect(guideURLs).toContain(data.relatedLink);
    }
  }
  expect(clusters.get(false)).toMatchObject({
    en: homepage, ja: homepage + 'ja/', es: homepage + 'es-419/', 'es-ES': homepage + 'es/',
    'zh-Hant': homepage + 'zh-tw/', 'zh-Hans': homepage + 'zh-cn/',
  });
  for (const asset of assets) {
    expect(asset.startsWith(homepage), asset).toBe(true);
    expect(existsSync('dist/' + asset.slice(homepage.length)), asset).toBe(true);
  }
});

test('guide chapters can start a cold video, follow seeks and switch language on mobile', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('ja/');
  await page.locator('#features .more').click();
  await expect(page).toHaveURL(/\/ja\/guide\/$/);
  const video = page.locator('#guide-video');
  const current = page.locator('[aria-current="step"]');
  const caption = page.locator('.instruction');
  await expect(video).toHaveAttribute('preload', 'none');
  await expect(page.locator('button[data-start]')).toHaveCount(8);
  await caption.evaluate(el => {
    const observer = new MutationObserver(() => {
      if (el.textContent) {
        observer.disconnect();
        el.setAttribute('data-first-caption', el.textContent);
      }
    });
    observer.observe(el, { childList: true });
  });
  await page.getByRole('button', { name: /チャットのみ表示/ }).click();
  await expect(caption).toContainText('チャットのみ表示');
  await expect(caption).toHaveAttribute('data-first-caption', /チャットのみ表示/);
  await expect(current).toHaveCount(1);
  await expect(current).toContainText('チャットのみ表示');
  await video.evaluate((v: HTMLVideoElement) => { v.pause(); v.currentTime = 4; });
  await expect(current).toContainText('ドラッグ');
  await expect(caption).toContainText('ドラッグ');
  await page.locator('.language').click();
  await page.locator('[data-code=zh_TW]').click();
  await expect(page).toHaveURL(/\/zh-tw\/guide\/$/);
  await expect(page.locator('track')).toHaveAttribute('srclang', 'zh-TW');
  await page.locator('.start-film').click();
  await expect(caption).toContainText('對話泡泡');
  await expect(current).toContainText('對話泡泡');
  await video.evaluate((v: HTMLVideoElement) => v.pause());
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  const audit = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
  expect(audit.violations).toEqual([]);
});

test('replaying chapters after the final frame keeps the caption and current step in sync', async ({ page }) => {
  await page.goto('ja/guide/');
  const movie = page.locator('#guide-video');
  const buttons = page.locator('button[data-start]');
  await buttons.last().click();
  await expect(movie).toHaveJSProperty('ended', true);
  for (const index of [5, 4, 1, 7, 0, 3, 6, 2]) {
    const button = buttons.nth(index);
    const text = (await button.innerText()).replace(/^0:\d+\s*/, '');
    await button.click();
    await expect(button).toHaveAttribute('aria-current', 'step', { timeout: 1500 });
    await expect(page.locator('.instruction')).toHaveText(text, { timeout: 1500 });
    await movie.evaluate((video: HTMLVideoElement) => video.pause());
  }
});

test('guide video, transcript, FAQ and language links work without JavaScript', async ({ browser, baseURL }) => {
  const page = await browser.newPage({ javaScriptEnabled: false });
  await page.goto(baseURL! + 'guide/');
  await expect(page.locator('h1')).toHaveCount(1);
  await expect(page.locator('video[controls]')).toHaveAttribute('src', /\/guide-en\.mp4$/);
  await expect(page.locator('video')).toHaveAttribute('poster', /\/guide-en\.jpg$/);
  await expect(page.locator('track[default]')).toHaveAttribute('srclang', 'en');
  await expect(page.locator('.film-title')).toBeHidden();
  await expect(page.locator('ol li')).toHaveCount(8);
  await expect(page.locator('ol')).toContainText('Chat-Only Mode');
  await page.locator('summary').first().click();
  await expect(page.locator('details[open] p')).toBeVisible();
  await page.locator('.language').click();
  await page.locator('[data-code=ja]').click();
  await expect(page).toHaveURL(/\/ja\/guide\/$/);
  await expect(page.locator('h1')).toContainText('チャット');
  await page.close();
});
