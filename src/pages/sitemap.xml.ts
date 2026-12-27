import type { APIRoute } from 'astro';
import { canonicalLocales } from '../i18n';
import { guides, published } from '../lib/guides';

const xml = (text: string) => text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');

export const GET: APIRoute = ({ site }) => {
  const url = (path: string) => xml(new URL(path, site).href);
  const pages = canonicalLocales.map(({ href }) => `  <url><loc>${url(href)}</loc></url>`);
  const videos = guides.map(({ locale, text, media, duration }) => `  <url>
    <loc>${url(locale.guide)}</loc>
    <video:video>
      <video:thumbnail_loc>${url(media.poster)}</video:thumbnail_loc>
      <video:title>${xml(text.heading)}</video:title>
      <video:description>${xml(text.description)}</video:description>
      <video:content_loc>${url(media.movie)}</video:content_loc>
      <video:duration>${duration}</video:duration>
      <video:publication_date>${published}</video:publication_date>
    </video:video>
  </url>`);
  return new Response([
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">',
    ...pages, ...videos,
    '</urlset>',
  ].join('\n'), { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
};
