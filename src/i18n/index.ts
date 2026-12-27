import languages from './languages.json';
import type english from './locales/en.json';

export type Copy = typeof english;
export type Language = keyof typeof languages;
export const base = import.meta.env.BASE_URL;
export const product = 'YouTube Live Chat Fullscreen';
export const links = {
  chrome: 'https://chromewebstore.google.com/detail/youtube-live-chat-fullscr/dlnjcbkmomenmieechnmgglgcljhoepd',
  firefox: 'https://addons.mozilla.org/firefox/addon/youtube-live-chat-fullscreen/',
  github: 'https://github.com/daichan132/Youtube-Live-Chat-Fullscreen',
  donate: 'https://ko-fi.com/daichan132',
};

export const locales = (Object.keys(languages) as Language[]).map(code => {
  const lang = code.replace('_', '-');
  const slug = code === 'en' ? undefined : lang.toLowerCase();
  const rtl = ['ar', 'fa', 'he'].includes(code);
  const guide = ['ja', 'zh_TW'].includes(code)
    ? `translations/user-guide.${lang}.md`
    : 'user-guide.md';

  return {
    code, lang, slug,
    name: languages[code],
    href: base + (slug ? slug + '/' : ''),
    dir: rtl ? 'rtl' as const : 'ltr' as const,
    guide: `${links.github}/blob/main/docs/${guide}`,
  };
});

export type Locale = typeof locales[number];
