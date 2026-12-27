import { useAtomValue } from 'jotai';
import { useLayoutEffect, useRef, useState } from 'react';
import { getIframeStyles } from '@/entrypoints/content/features/YTDLiveChatIframe/styles';
import {
  IFRAME_CHAT_BODY_CLASS, IFRAME_CHAT_ONLY_TRANSITION_CLASS, IFRAME_HIDE_REGULAR_MESSAGES_CLASS,
} from '@/entrypoints/content/features/YTDLiveChatIframe/constants/styleContract';
import { useChatInputFocus } from '@/entrypoints/content/overlay/useChatInputFocus';
import type { OverlayInteractionState } from '@/entrypoints/content/overlay/useOverlayInteraction';
import { createChatChromeLease } from '@/entrypoints/content/runtime/resources/ChatChromeLease';
import { applyChatProfileToDocument } from '@/entrypoints/content/style/applyStylePatch';
import { effectiveProfileAtom } from '@/shared/state/atoms';

const chat = document.getElementById('chat')!;
const contents = chat.querySelector<HTMLElement>('yt-live-chat-renderer')!;
const scroller = chat.querySelector<HTMLElement>('#item-scroller')!;
const latest = chat.querySelector<HTMLButtonElement>('#show-more')!;
const chrome = createChatChromeLease();

// Mousemove in an iframe does not bubble into OverlayFrame. Notify its normal
// hover handler once on entry, including when opening directly from the toggle.
function enterChat() {
  const frame = contents.ownerDocument.defaultView?.frameElement;
  if (!frame) return;
  const { x, y, width, height } = frame.getBoundingClientRect();
  frame.dispatchEvent(new MouseEvent('mousemove', {
    bubbles: true, clientX: x + width / 2, clientY: y + height / 2,
  }));
}

// Let the extension anchor scroll during transitions. At other times, follow
// the live edge across resizes unless the viewer has scrolled into history.
function followLiveEdge(doc: Document) {
  latest.hidden = true;
  let height = 0;
  let total = 0;
  let partial: Element | null = null;
  const trimFirstLine = () => {
    const { left, top, width } = scroller.getBoundingClientRect();
    const first = latest.hidden ? doc.elementFromPoint(left + width / 2, top + 1)?.closest('#items > *') : null;
    const bounds = first?.getBoundingClientRect();
    const clipped = bounds && bounds.top < top - 1 && bounds.height < height ? first : null;
    if (clipped === partial) return;
    partial?.removeAttribute('data-partial');
    partial = clipped || null;
    partial?.setAttribute('data-partial', '');
  };
  const onScroll = () => {
    if (height === scroller.clientHeight && total === scroller.scrollHeight) {
      latest.hidden = total - height - scroller.scrollTop <= 2;
    }
    trimFirstLine();
  };
  const resize = new doc.defaultView!.ResizeObserver(() => {
    height = scroller.clientHeight;
    total = scroller.scrollHeight;
    if (latest.hidden && !doc.body.classList.contains(IFRAME_CHAT_ONLY_TRANSITION_CLASS)) {
      scroller.scrollTop = total;
    }
    if (total - height - scroller.scrollTop <= 2) latest.hidden = true;
    trimFirstLine();
  });
  scroller.addEventListener('scroll', onScroll);
  resize.observe(scroller);
  resize.observe(scroller.firstElementChild!);
  return () => {
    resize.disconnect();
    partial?.removeAttribute('data-partial');
    scroller.removeEventListener('scroll', onScroll);
  };
}

interface Props {
  visible: boolean;
  interaction: OverlayInteractionState;
  focused: boolean;
  onFocusChange: (focused: boolean) => void;
}

// The extension mounts a YouTube iframe. Mount only our own local message nodes
// so the very same layout, focus and scroll code can run without a network chat.
export function ChatFrame({ visible, interaction, focused, onFocusChange }: Props) {
  const [viewport, setViewport] = useState<HTMLDivElement | null>(null);
  const frame = useRef<HTMLIFrameElement>(null);
  const { appearance, display } = useAtomValue(effectiveProfileAtom);
  const { r, g, b, a } = appearance.backgroundColor;
  const blur = appearance.blur ? `blur(${appearance.blur}px)` : 'none';

  useLayoutEffect(() => {
    const doc = frame.current!.contentDocument!;
    doc.documentElement.lang = document.documentElement.lang;
    doc.documentElement.dir = document.documentElement.dir;
    doc.title = frame.current!.title;
    const styles = doc.createElement('style');
    styles.textContent = getIframeStyles();
    doc.documentElement.className = 'local-chat';
    doc.head.append(styles, document.getElementById('chat-styles')!.cloneNode(true));
    doc.body.className = IFRAME_CHAT_BODY_CLASS;
    const app = doc.createElement('yt-live-chat-app');
    const messages = doc.createElement('div');
    messages.className = 'chat-content';
    messages.append(contents);
    app.append(messages);
    doc.body.append(app);
    doc.documentElement.addEventListener('pointerenter', enterChat);
    doc.addEventListener('pointerdown', enterChat);
    const stopFollowing = followLiveEdge(doc);
    return () => {
      doc.documentElement.removeEventListener('pointerenter', enterChat);
      doc.removeEventListener('pointerdown', enterChat);
      stopFollowing();
      chrome.release();
      // Keep drafts, message nodes and their listeners through a chat toggle.
      chat.append(contents);
    };
  }, []);
  useChatInputFocus(viewport, onFocusChange);

  useLayoutEffect(() => {
    const doc = frame.current!.contentDocument!;
    const { documentElement, body } = doc;
    documentElement.style.setProperty('--yt-live-chat-sponsor-color', (r + g + b) / 3 > 150 ? '#0a7646' : '#87ddb6');
    documentElement.style.setProperty('--chat-tint', `rgba(${r}, ${g}, ${b}, ${a})`);
    applyChatProfileToDocument(doc, { appearance, display });
    // Local messages already identify the viewer, so no YouTube handle lookup is needed.
    body.classList.toggle(IFRAME_HIDE_REGULAR_MESSAGES_CLASS, appearance.hideRegularMessages);
  }, [appearance, display]);

  // A preset can change the row height and collapse the chrome in one render.
  // Establish the new live edge before the lease takes its scroll snapshot.
  useLayoutEffect(() => {
    if (latest.hidden) scroller.scrollTop = scroller.scrollHeight;
  }, [
    appearance.fontSize, appearance.fontFamily, appearance.spacing,
    appearance.showUserIcon, appearance.showUserName, appearance.hideRegularMessages,
  ]);

  useLayoutEffect(() => {
    frame.current!.contentDocument!.documentElement.classList.toggle('idle', !visible);
  }, [visible]);

  useLayoutEffect(() => {
    // Match ResourceReconciler.getChatChromeIntent, including the hold during
    // pointer gestures and the distinction between chat and its control rail.
    const active = display.idleVisibility === 'always-visible' && display.contentMode === 'messages-only';
    const moving = interaction === 'dragging' || interaction === 'resizing';
    const show = interaction === 'hovering-chat' || focused;
    chrome.sync(frame.current, !active ? 'inactive' : moving ? 'hold' : show ? 'expanded' : 'collapsed');
  }, [display.contentMode, display.idleVisibility, interaction, focused]);

  return <>
    <div data-ylc-chat-background
      className="absolute inset-0 rounded-chat transition-opacity duration-200 ease-out"
      style={{
        backdropFilter: blur, WebkitBackdropFilter: blur, opacity: visible ? 1 : 0,
      }} />
    <div data-ylc-chat-viewport id="chat" ref={setViewport}
      className="relative h-full w-full overflow-hidden rounded-chat will-change-[opacity]">
      <iframe ref={frame} title={chat.getAttribute('aria-label')!} />
    </div>
  </>;
}
