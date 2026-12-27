import languages from './languages.json';
import type english from './locales/en.json';

export type Copy = typeof english;
export type Language = keyof typeof languages;
export type GuideCode = 'en' | 'ja' | 'zh_TW';
export const base = import.meta.env.BASE_URL;
export const product = 'YouTube Live Chat Fullscreen';
export const links = {
  chrome: 'https://chromewebstore.google.com/detail/youtube-live-chat-fullscr/dlnjcbkmomenmieechnmgglgcljhoepd',
  firefox: 'https://addons.mozilla.org/firefox/addon/youtube-live-chat-fullscreen/',
  github: 'https://github.com/daichan132/Youtube-Live-Chat-Fullscreen',
  donate: 'https://ko-fi.com/daichan132',
};

const translations = import.meta.glob<Copy>('./locales/*.json', { eager: true, import: 'default' });
export const copy = (code: Language) => translations[`./locales/${code}.json`];

// Keep all 55 selectable UI locales. The three regional English editions
// have identical public copy and differ only inside the interactive settings.
export const locales = (Object.keys(languages) as Language[]).map(code => {
  const lang = code.replace('_', '-');
  const slug = code === 'en' ? undefined : lang.toLowerCase();
  const rtl = ['ar', 'fa', 'he'].includes(code);
  const href = base + (slug ? slug + '/' : '');
  const guideCode: GuideCode = code === 'ja' || code === 'zh_TW' ? code : 'en';
  const guide = (guideCode === 'en' ? base : href) + 'guide/';

  return {
    code, lang, slug, href, guide, guideCode,
    name: languages[code],
    canonical: code.startsWith('en_') ? base : href,
    dir: rtl ? 'rtl' as const : 'ltr' as const,
  };
});

export type Locale = typeof locales[number];
export const canonicalLocales = locales.filter(item => item.canonical === item.href);
export const guideLocales = locales.filter(item => item.code === item.guideCode);

export function guideMedia(code: GuideCode) {
  const recording = base + (code === 'ja' ? 'guide-ja' : 'guide-en');
  const lang = code.replace('_', '-');
  return {
    movie: recording + '.mp4', poster: recording + '.jpg',
    subtitles: base + 'guide-' + lang.toLowerCase() + '.vtt', lang, label: languages[code],
  };
}

// HTML lang and the path keep the original BCP 47 tags. Search alternates
// use two-letter language and country codes, plus Chinese script fallbacks.
const searchLanguages: Partial<Record<Language, string[]>> = {
  es: ['es-ES'],
  es_419: ['es'],
  fil: ['tl'],
  pt_PT: ['pt-PT', 'pt'],
  zh_CN: ['zh-CN', 'zh-Hans'],
  zh_TW: ['zh-TW', 'zh-Hant'],
};

export function alternates(guide: boolean) {
  const pages = guide ? guideLocales : canonicalLocales;
  return [
    { lang: 'x-default', href: guide ? base + 'guide/' : base },
    ...pages.flatMap(item => (searchLanguages[item.code] ?? [item.lang]).map(lang => ({
      lang, href: guide ? item.guide : item.canonical,
    }))),
  ];
}
