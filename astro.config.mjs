import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import { extension, prepareExtension } from './scripts/extension.mjs';

prepareExtension();

export default defineConfig({
  site: 'https://daichan132.github.io',
  base: process.env.NODE_ENV === 'production' ? '/Youtube-Live-Chat-Fullscreen-Docs/' : '/',
  trailingSlash: 'always',
  build: { inlineStylesheets: 'auto' },
  devToolbar: { enabled: false },
  vite: {
    resolve: { alias: { '@': extension.slice(0, -1) } },
    plugins: [tailwindcss()],
    build: {
      rolldownOptions: {
        onwarn(warning, warn) {
          // Jotai's React Server Components directive is immaterial to
          // this browser-only island. Forward all other build warnings.
          if (warning.code === 'MODULE_LEVEL_DIRECTIVE' &&
              warning.message.includes('use client') && warning.message.includes('jotai/')) return;
          warn(warning);
        },
      },
    },
  },
});
