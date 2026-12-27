import type { APIRoute } from 'astro';
import { locales } from '../i18n';

export const GET: APIRoute = ({ site }) => {
  const entries = locales.map(({ href }) => `  <url><loc>${new URL(href, site)}</loc></url>`);
  return new Response([
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ...entries,
    '</urlset>',
  ].join('\n'), { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
};
