import { readFileSync } from 'node:fs';
import { guideLocales, guideMedia, links } from '../i18n';
import en from '../i18n/guides/en.json';
import ja from '../i18n/guides/ja.json';
import zh_TW from '../i18n/guides/zh_TW.json';

const instructions = { en, ja, zh_TW };
const docs = links.github + '/blob/main/docs/';

// First publication of the recordings in 7b6e23f. Keep this stable on rebuilds.
export const published = '2026-12-27T09:05:53Z';
export const clock = (seconds: number) => '0:' + String(Math.round(seconds)).padStart(2, '0');

// These silent clips use plain text WebVTT cues, all within the first minute.
// Build the accessible transcript and seek targets from the displayed text.
function readChapters(filename: string) {
  const vtt = readFileSync('public/' + filename, 'utf8');
  return vtt.trim().split(/\r?\n\r?\n/).slice(1).map(block => {
    const [timing, ...lines] = block.split(/\r?\n/);
    const match = /^00:00:(\d\d\.\d{3}) --> 00:00:(\d\d\.\d{3})/.exec(timing);
    if (!match || !lines.length) throw new Error('Invalid chapter in ' + filename);
    return { start: Number(match[1]), end: Number(match[2]), text: lines.join(' ') };
  });
}

export const guides = guideLocales.map(locale => {
  const media = guideMedia(locale.guideCode);
  const chapters = readChapters(media.subtitles.split('/').pop()!);
  const translated = locale.code !== 'en';
  const doc = (name: string) => docs + (translated ? `translations/${name}.${locale.lang}.md` : `${name}.md`);
  return {
    locale, media, chapters, duration: Math.round(chapters.at(-1)!.end),
    text: instructions[locale.guideCode],
    manual: doc('user-guide'),
    troubleshooting: doc('troubleshooting'),
  };
});

export type Guide = typeof guides[number];
