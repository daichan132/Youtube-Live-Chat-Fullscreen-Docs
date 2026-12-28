/**
 * The same controls, pointer sessions, layout, style editor and preset state as
 * the shipped extension. Only the player and its YouTube chat are fixtures.
 */
import { createStore, Provider, useAtomValue } from 'jotai';
import { lazy, Suspense, useLayoutEffect, useRef, useState } from 'react';
import { createPortal, flushSync } from 'react-dom';
import { createRoot } from 'react-dom/client';
import { OverlayFrame } from '@/entrypoints/content/overlay/OverlayFrame';
import { YTDLiveChatSwitch } from '@/entrypoints/content/features/YTDLiveChatSwitch/components/YTDLiveChatSwitch';
import type { OverlayInteractionState } from '@/entrypoints/content/overlay/useOverlayInteraction';
import { ChatFrame } from './chatFrame';
import { ensureFontLoaded } from '@/entrypoints/content/style/fontLoader';
import { DEFAULT_CHAT_SETTINGS } from '@/shared/settings/migrateSettings';
import { DEFAULT_CHAT_PROFILE } from '@/shared/settings/defaults';
import { areChatGeometriesEqual } from '@/shared/settings/equality';
import { layoutGeometryToV2 } from '@/shared/settings/chatGeometry';
import {
  geometryAtom, hydrateAppAtom, themeModeAtom, ytdLiveChatEnabledAtom,
} from '@/shared/state/atoms';
import { commitGeometryAtom, setThemeModeAtom } from '@/shared/state/commands';
import type { LocaleState } from '@/shared/i18n/generated/translationTypes';
import overlayStyles from '../styles/overlay.css?inline';

const Settings = lazy(() => import('./settings'));
const store = createStore();
const host = document.getElementById('shadow-root-live-chat')!;
// The extension measures the host's parent. On phones this excludes the
// transport so the rail can flip above the chat instead of covering buttons.
const stage = host.parentElement!;
const player = document.getElementById('player')!;
const chat = document.getElementById('chat')!;
const poster = chat.parentElement!;
const toggle = document.getElementById('toggle-chat')!;
const locale: LocaleState = JSON.parse(document.getElementById('overlay-locale')!.textContent!);
const theme = () => document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light';

// The CSS poster and the live component share the initial layout, including
// portrait mode. Manual moves then use the extension's player-relative geometry.
function initialGeometry() {
  return layoutGeometryToV2({
    coordinates: { x: poster.offsetLeft, y: poster.offsetTop },
    size: { width: poster.offsetWidth, height: poster.offsetHeight },
  }, { width: stage.clientWidth, height: stage.clientHeight }, true);
}
let original = initialGeometry();
const sampleProfile = {
  ...DEFAULT_CHAT_PROFILE,
  appearance: {
    ...DEFAULT_CHAT_PROFILE.appearance,
    backgroundColor: { r: 18, g: 25, b: 35, a: .8 },
    fontColor: { r: 255, g: 255, b: 255, a: 1 },
    blur: 14, fontSize: 15, spacing: 2,
  },
};

function restore(defaults: boolean) {
  ensureFontLoaded(document, null, 'ylc-selected-font-preview-style');
  store.set(hydrateAppAtom, {
    global: { ytdLiveChat: true, themeMode: theme() },
    locale,
    chat: defaults ? DEFAULT_CHAT_SETTINGS : { ...DEFAULT_CHAT_SETTINGS, geometry: original, profile: sampleProfile },
  });
}
restore(false);
host.addEventListener('defaults', () => restore(true));
host.addEventListener('reset-demo', () => restore(false));
new MutationObserver(() => store.set(setThemeModeAtom, theme()))
  .observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

function Overlay() {
  const enabled = useAtomValue(ytdLiveChatEnabledAtom);
  const geometry = useAtomValue(geometryAtom);
  const mode = useAtomValue(themeModeAtom);
  const [settings, setSettings] = useState(false);
  const [visible, setVisible] = useState(true);
  const [interaction, setInteraction] = useState<OverlayInteractionState>('idle');
  const [focused, setFocused] = useState(false);
  const returnFocus = useRef<HTMLElement>(null);

  useLayoutEffect(() => {
    if (!enabled) setInteraction('idle');
    host.toggleAttribute('data-settings', settings);
    host.toggleAttribute('data-off', !enabled);
    player.parentElement!.classList.toggle('moved', !areChatGeometriesEqual(geometry, original) || !enabled);
  }, [enabled, settings, geometry]);

  return <>
    {createPortal(<YTDLiveChatSwitch />, toggle)}
    <div className="frame-bounds" data-ylc-theme={mode}>
      {enabled && <OverlayFrame
        initialDisplayOnMount
        chatInputFocused={focused}
        settingsOpen={settings}
        onChatVisibilityChange={setVisible}
        onInteractionStateChange={setInteraction}
        onOpenSettings={button => {
          const bounds = player.getBoundingClientRect();
          if (bounds.top < 0 || bounds.bottom > window.innerHeight) {
            player.scrollIntoView({ block: 'center' });
          }
          returnFocus.current = button;
          setSettings(true);
        }}
      >
        <ChatFrame visible={visible} interaction={interaction} focused={focused} onFocusChange={setFocused} />
      </OverlayFrame>}
      {settings && <Suspense fallback={null}>
        <Settings onClose={() => {
          setSettings(false);
          requestAnimationFrame(() => returnFocus.current?.focus({ preventScroll: true }));
        }} />
      </Suspense>}
    </div>
  </>;
}

const shadow = host.attachShadow({ mode: 'open' });
const css = document.createElement('style');
css.textContent = overlayStyles;
shadow.append(css);
const root = document.createElement('div');
shadow.append(root);
const restoreFocus = document.activeElement;
const toggleFocused = toggle.contains(restoreFocus);
const chatFocused = restoreFocus instanceof HTMLElement && chat.contains(restoreFocus);
const chatHovered = chat.matches(':hover');
chat.remove();
toggle.replaceChildren();
host.setAttribute('data-mounted', '');
flushSync(() => {
  createRoot(root).render(<Provider store={store}><Overlay /></Provider>);
});
// The pointer can be stationary over the poster when lazy loading completes.
if (chatHovered) {
  const viewport = shadow.querySelector<HTMLElement>('#chat')!;
  const { x, y } = viewport.getBoundingClientRect();
  viewport.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, clientX: x + 2, clientY: y + 2 }));
}
if (toggleFocused) toggle.querySelector('button')!.focus({ preventScroll: true });
if (chatFocused) {
  restoreFocus.focus({ preventScroll: true });
}

// Preserve user placement across normal resizes. Reframe a still untouched
// example when the player switches between portrait and landscape.
new ResizeObserver(() => {
  const previous = original;
  original = initialGeometry();
  if (areChatGeometriesEqual(store.get(geometryAtom), previous)) store.set(commitGeometryAtom, original);
}).observe(stage);
