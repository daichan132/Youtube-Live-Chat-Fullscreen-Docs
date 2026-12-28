# YouTube Live Chat Fullscreen

[Visit the site](https://daichan132.github.io/Youtube-Live-Chat-Fullscreen-Docs/) · [Chrome Web Store](https://chromewebstore.google.com/detail/youtube-live-chat-fullscr/dlnjcbkmomenmieechnmgglgcljhoepd) · [Firefox Add-ons](https://addons.mozilla.org/firefox/addon/youtube-live-chat-fullscreen/) · [Extension source](https://github.com/daichan132/Youtube-Live-Chat-Fullscreen)

This is the Astro site for a desktop browser extension that displays YouTube live chat over fullscreen video. Astro generates static landing pages for 55 locales, each with installation links, an illustrated guide and an interactive demo.

![A red train heading for Shiomi with a live chat panel and controls over the water](public/share-en.jpg)

## Develop

Use Node.js 24, Yarn 4.12.0, Git and tar. The pinned Yarn release is included in the repository.

```sh
corepack enable
yarn install --immutable
yarn dev
```

Open [the development site](http://localhost:4321/ja/). The English page lives at the root. Locale paths use lowercase BCP 47 tags, for example `/ja/` and `/zh-tw/`. Direct links take precedence over the saved language. The root checks the visitor's language preferences.

## Video guides and search

The [English](https://daichan132.github.io/Youtube-Live-Chat-Fullscreen-Docs/guide/), [Japanese](https://daichan132.github.io/Youtube-Live-Chat-Fullscreen-Docs/ja/guide/) and [Traditional Chinese](https://daichan132.github.io/Youtube-Live-Chat-Fullscreen-Docs/zh-tw/guide/) guides include a short recording, chapter links and answers to common questions. Edit [the guide copy](src/i18n/guides) and the corresponding WebVTT file in `public/`. The [guide builder](src/lib/guides.ts) uses the cues for the chapter times, visible instructions and structured transcript. Traditional Chinese subtitles accompany the English recording.

[Site.astro](src/layouts/Site.astro) emits the canonical URL, language alternatives, social previews and JSON-LD in the initial HTML. [Locale definitions](src/i18n/index.ts) keep the three regional English URLs selectable while consolidating their identical text under the English root. The [sitemap](https://daichan132.github.io/Youtube-Live-Chat-Fullscreen-Docs/sitemap.xml) contains 52 canonical landing pages and three video guides. Submit this URL in Search Console using the project's URL-prefix property. Only the host root can serve an effective `/robots.txt` for GitHub Pages.

## How the demo works

- [Demo.astro](src/components/Demo.astro) renders the initial chat. [Coast.astro](src/components/Coast.astro) selects a daytime or evening shot and a landscape or portrait camera. One video fills the scene. The inset frame marks the actual player, including the limits for moving and resizing chat. Fullscreen removes the frame and shows the uncropped camera view.
- The player pauses when hidden or offscreen. Reduced motion and data saver disable autoplay. Changing the theme or rotating the screen while paused updates the poster without requesting video until playback resumes.
- [demo.ts](src/scripts/demo.ts) runs the player and a local conversation. Names, messages and Super Chat amounts are fictional. Each amount appears in the ticker when its message enters the conversation. Selecting it reveals the message. Hiding the ticker returns the space to the conversation and keeps the messages in history. A pinned message appears later in the replay. Nothing can be posted or purchased. The demo has no access to YouTube, the visitor's account or their extension settings.
- [overlay.tsx](src/scripts/overlay.tsx) loads the extension's React overlay, drag and resize behavior, chat switch and profile compiler. [settings.tsx](src/scripts/settings.tsx) loads the extension's editor when opened. Styles are isolated in a shadow root. Choosing an optional font uses the extension's Google Fonts loader.
- [chatFrame.tsx](src/scripts/chatFrame.tsx) moves the local messages into an empty same-origin iframe. The extension's chat styles, input focus tracking, scroll anchoring and Chat-Only Mode transitions run on these nodes. While the viewer reads earlier messages, new arrivals leave the scroll position alone. The arrow returns to the live edge.
- The sunset image in [Guide.astro](src/components/Guide.astro) starts the full recording. Hover or focus a numbered step to preview the relevant control. Activate the step to play from its WebVTT cue. The recording and captions load on demand. Without JavaScript the links open the MP4 with a time fragment.
- The first view is a customized example. **Try the default settings** restores the extension's original white panel, position and typography. **Reset demo** returns to the example and clears the local conversation and edits. A page reload clears the demo session.

The overlay comes from [extension v2.3.27](https://github.com/daichan132/Youtube-Live-Chat-Fullscreen/tree/385de6365572dbb9c2c2b64c116cbb168fb9a3bc), distributed under [GPLv3](public/extension-LICENSE.txt). [The preparation script](scripts/extension.mjs) extracts the pinned Git tree from a sibling checkout at `../Youtube-Live-Chat-Fullscreen` when available. Otherwise it fetches the same commit into a temporary bare repository. The first build in that case needs network access to GitHub. The extracted source is cached in `.extension/`. Changing the pin requires reviewing the upstream components, dependency versions, language data and license together.

## Check the production build

```sh
yarn typecheck
yarn build
yarn playwright install chromium firefox webkit
yarn test
```

Playwright starts or reuses the local preview on port 4331. Tests run against the built files, so rebuild after editing the site. The suite covers the real controls and settings, keyboard and touch interaction, rotation, playback, fullscreen, accessibility, language selection and the static fallback. [The chat tests](tests/chat.spec.ts) also sample rendered pixels for opacity and measure each animation frame when entering and leaving Chat-Only Mode.

Run `yarn test tests/seo.spec.ts` after building to check the canonical URLs, reciprocal language links, structured data, video sitemap, chapter navigation and JavaScript-free guide.

To inspect the [published path locally](http://127.0.0.1:4331/Youtube-Live-Chat-Fullscreen-Docs/ja/), run `yarn preview --host 127.0.0.1 --port 4331`. With that preview running, `yarn share` captures the English and Japanese demo images for link previews. `yarn guide` captures the three guide controls from the same preview. Rebuild to include the new captures.

## Content and deployment

- Edit [the language list](src/i18n/languages.json) and [site copy](src/i18n/locales) together. Keep the `{browser}` placeholder in install labels. The native controls use the corresponding extension translations.
- [Artwork and reproduction instructions](art/README.md) cover the two camera rigs, day and night scenery, animations, guide clip, model sources and local fonts. The landing page loads only the scenery for the selected theme. The pre-rendered media are included, so regular builds require neither Blender nor FFmpeg.
- [GitHub Actions](.github/workflows/deploy.yml) builds `dist/` and publishes it to GitHub Pages on pushes to `main`. [Astro config](astro.config.mjs) sets the production base to `/Youtube-Live-Chat-Fullscreen-Docs/`.
