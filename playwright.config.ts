import { defineConfig } from '@playwright/test';

const baseURL = 'http://127.0.0.1:4331/Youtube-Live-Chat-Fullscreen-Docs/';

export default defineConfig({
  testDir: 'tests',
  use: {
    baseURL,
    locale: 'en-US',
    reducedMotion: 'reduce',
    screenshot: 'only-on-failure',
    viewport: { width: 1366, height: 850 },
  },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
    { name: 'firefox', use: { browserName: 'firefox' } },
    { name: 'webkit', use: { browserName: 'webkit' } },
  ],
  workers: 3,
  webServer: {
    command: 'yarn preview --ignore-lock --host 127.0.0.1 --port 4331',
    url: baseURL,
    reuseExistingServer: !process.env.CI,
  },
});
