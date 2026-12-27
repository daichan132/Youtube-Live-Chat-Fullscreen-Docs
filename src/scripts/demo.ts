const player = document.getElementById('player')!;
const panel = document.querySelector<HTMLElement>('yt-live-chat-renderer')!;
const toggle = document.getElementById('toggle-chat')!;
const host = document.getElementById('shadow-root-live-chat')!;
const messages = document.getElementById('items')!;
const playback = document.getElementById('playback')!;
const video = document.querySelector<HTMLVideoElement>('#coast')!;
const guide = document.querySelector<HTMLDialogElement>('#features dialog')!;
const expand = document.getElementById('expand')!;
const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
const dataSaver = (navigator as Navigator & { connection?: { saveData: boolean } }).connection?.saveData;
let playing = !motion.matches && !dataSaver;
let inView = false;
let timer: number | undefined;

// Keep the static page and video independent from the extension bundle.
let loading: Promise<unknown> | undefined;
function loadOverlay() {
  loading ??= import('./overlay').catch(error => {
    loading = undefined;
    console.error('Unable to load the overlay', error);
  });
  return loading;
}
player.addEventListener('pointerenter', loadOverlay, { once: true });
player.addEventListener('focusin', loadOverlay, { once: true });

toggle.addEventListener('click', event => {
  if (host.hasAttribute('data-mounted')) return;
  event.preventDefault();
  loadOverlay().then(() => requestAnimationFrame(() => {
    if (host.hasAttribute('data-mounted')) toggle.querySelector('button')?.click();
  }));
});

function popover(buttonId: string, menuId: string) {
  const button = document.getElementById(buttonId)!;
  const menu = document.getElementById(menuId)!;
  function show(active: boolean) {
    menu.hidden = !active;
    button.setAttribute('aria-expanded', String(active));
  }
  button.addEventListener('click', () => show(menu.hidden));
  menu.addEventListener('click', () => show(false));
  const outside = (event: Event) => {
    if (!menu.hidden && !event.composedPath().includes(button) && !event.composedPath().includes(menu)) show(false);
  };
  // Chat nodes move from the static page into a local iframe after hydration.
  for (const name of ['pointerdown', 'focusin']) {
    document.addEventListener(name, outside);
    panel.addEventListener(name, outside);
  }
  panel.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !menu.hidden) {
      event.preventDefault();
      show(false);
      button.focus({ preventScroll: true });
    }
  });
  return { menu, close: () => show(false) };
}
popover('chat-options', 'chat-menu');
const { menu: emojis } = popover('smiles', 'emoji-menu');
const ticker = document.getElementById('ticker')!;
const highlights = Array.from(ticker.querySelectorAll('button'), button =>
  popover(button.id, button.getAttribute('aria-controls')!)
);
const pin = panel.querySelector<HTMLElement>('yt-live-chat-banner-renderer')!;
pin.querySelector('button')!.addEventListener('click', () => { pin.hidden = true; });

// Two short events in the local replay exercise the extension's ticker and
// pinned-message filters. The amounts are fictional and only open message text.
function updateHighlights(index: number) {
  if (index === 6) ticker.hidden = false;
  if (index === 0 || index === 11) {
    ticker.hidden = true;
    for (const item of highlights) item.close();
  }
  if (index === 12) pin.hidden = false;
  if (index === 0 || index === 16) pin.hidden = true;
}
document.getElementById('close-chat')!.addEventListener('click', () => {
  const button = toggle.querySelector('button')!;
  button.click();
  button.focus({ preventScroll: true });
});

// Snapshot the original rows before the scroller marks any partially visible lines.
const examples = Array.from(messages.children, child => child.cloneNode(true) as HTMLElement);
const scroller = messages.parentElement!;
const latest = document.getElementById('show-more')!;
latest.addEventListener('click', () => {
  scroller.focus({ preventScroll: true });
  scroller.scrollTop = scroller.scrollHeight;
});

function append(row: HTMLElement, own = false) {
  const follow = own || latest.hidden;
  row.classList.add('new');
  messages.append(row);
  if (messages.childElementCount > 60) {
    // Recycling a row above the viewport must not move the message being read.
    const height = follow ? 0 : scroller.scrollHeight;
    messages.firstElementChild!.remove();
    if (!follow) scroller.scrollTop -= height - scroller.scrollHeight;
  }
  if (follow) scroller.scrollTop = scroller.scrollHeight;
}

// The demo uses only local DOM nodes. Submitted text never leaves the page.
const form = document.querySelector<HTMLFormElement>('.chat-input')!;
const input = form.querySelector('input')!;
emojis.addEventListener('click', event => {
  const choice = (event.target as Element).closest('button');
  if (!choice || input.value.length + choice.textContent!.length > input.maxLength) return;
  input.setRangeText(choice.textContent!, input.selectionStart!, input.selectionEnd!, 'end');
  input.focus({ preventScroll: true });
});
form.addEventListener('submit', event => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  const row = document.createElement('yt-live-chat-text-message-renderer');
  row.setAttribute('role', 'listitem');
  row.setAttribute('data-ylc-own-message', '');
  const body = document.createElement('div');
  body.dir = 'auto';
  const avatar = document.createElement('span');
  avatar.className = 'avatar';
  avatar.textContent = 'Y';
  avatar.setAttribute('aria-hidden', 'true');
  const name = document.createElement('yt-live-chat-author-chip');
  name.className = 'yt-live-chat-text-message-renderer';
  name.textContent = messages.dataset.viewer!;
  body.append(name, document.createTextNode(message));
  row.append(avatar);
  row.append(body);
  row.classList.add('mine');
  append(row, true);
  input.value = '';
  input.focus({ preventScroll: true });
});

const script = document.documentElement.lang === 'ja'
  ? ['いい天気だね', '潮風が気持ちよさそう', 'あ、船がいる', 'この路線、乗ってみたい！',
     '今日はどこまで行くの？', '波がキラキラしてる', '夏休みを思い出すなあ', '途中下車したい 🚃']
  : ['What a day for a ride', '潮風が気持ちよさそう', 'A sailboat!', 'I miss this coast',
     'How far are we going?', 'Love the sunlight', '夏の海だ！', 'My stop is coming up 🚃'];
let index = 0;
let viewingDefaults = false;
const compare = document.querySelector<HTMLButtonElement>('#compare')!;
async function resetDemo(defaults: boolean) {
  await loadOverlay();
  if (!host.hasAttribute('data-mounted')) return;
  if (!defaults) {
    input.value = '';
    index = 0;
    updateHighlights(index);
    messages.replaceChildren(...examples.map(item => item.cloneNode(true)));
    scroller.scrollTop = scroller.scrollHeight;
  }
  host.dispatchEvent(new Event(defaults ? 'defaults' : 'reset-demo'));
  viewingDefaults = defaults;
  compare.querySelector('span')!.textContent = (defaults ? compare.dataset.reset : compare.dataset.defaults)!;
}
document.getElementById('reset-demo')!.addEventListener('click', async () => {
  await resetDemo(false);
  panel.querySelector<HTMLElement>('#chat-options')!.focus({ preventScroll: true });
});
compare.addEventListener('click', () => {
  resetDemo(!viewingDefaults);
  if (player.getBoundingClientRect().top < 0) player.scrollIntoView({ block: 'start' });
});
function nextMessage() {
  if (host.hasAttribute('data-off')) return;
  const template = examples[index % examples.length];
  const row = template.cloneNode(true) as HTMLElement;
  if (index < script.length) row.querySelector('div span')!.textContent = script[index];
  append(row);
  index = (index + 1) % (script.length + examples.length);
  updateHighlights(index);
}

function updatePlayback() {
  window.clearInterval(timer);
  player.classList.toggle('playing', playing);
  const label = (playing ? playback.dataset.pause : playback.dataset.play)!;
  playback.title = label;
  playback.setAttribute('aria-label', label);
  if (!playing || !inView || document.hidden || guide.open) {
    video.pause();
    return;
  }
  timer = window.setInterval(nextMessage, 4300);
  video.muted = true;
  video.play().catch(error => {
    if (error.name === 'AbortError') return;
    playing = false;
    updatePlayback();
  });
}

window.matchMedia('(max-width: 660px)').addEventListener('change', () => {
  video.classList.remove('ready');
  video.load();
  updatePlayback();
});
video.addEventListener('playing', () => video.classList.add('ready'));
playback.addEventListener('click', () => {
  playing = !playing;
  updatePlayback();
});
motion.addEventListener('change', () => {
  playing = !motion.matches && !dataSaver;
  updatePlayback();
});
document.addEventListener('visibilitychange', updatePlayback);
new MutationObserver(updatePlayback).observe(guide, { attributes: true, attributeFilter: ['open'] });
new IntersectionObserver(([entry]) => {
  inView = entry.isIntersecting;
  updatePlayback();
  if (inView && !dataSaver) loadOverlay();
}).observe(player);

let hideTimer: number | undefined;
function revealControls() {
  clearTimeout(hideTimer);
  player.classList.remove('idle');
  if (expand.getAttribute('aria-pressed') === 'true') {
    hideTimer = window.setTimeout(() => player.classList.add('idle'), 2200);
  }
}
for (const type of ['pointermove', 'pointerdown', 'keydown', 'focusin']) {
  player.addEventListener(type, revealControls, { passive: true });
}
function syncFullscreen() {
  const active = document.fullscreenElement === player || player.classList.contains('expanded');
  expand.setAttribute('aria-pressed', String(active));
  revealControls();
}
document.addEventListener('fullscreenchange', syncFullscreen);
function fallbackFullscreen(active: boolean) {
  player.classList.toggle('expanded', active);
  document.querySelectorAll<HTMLElement>('.topbar, .intro, .demo-meta, #features, #donate, footer')
    .forEach(el => el.inert = active);
  syncFullscreen();
  expand.focus({ preventScroll: true });
}

expand.addEventListener('click', async () => {
  if (document.fullscreenElement) {
    await document.exitFullscreen();
  } else if (player.classList.contains('expanded')) {
    fallbackFullscreen(false);
  } else {
    try {
      await player.requestFullscreen();
    } catch {
      fallbackFullscreen(true);
    }
  }
});

function escapeFullscreen(event: KeyboardEvent) {
  if (event.key !== 'Escape' || event.defaultPrevented) return;
  // Restoring the layout disables the focused button, leaving focus outside
  // the rail on some browsers. Escape should still close the placement menu.
  const placement = host.shadowRoot?.querySelector<HTMLButtonElement>('.ylc-placement-close');
  if (placement) {
    event.preventDefault();
    placement.click();
    return;
  }
  if (!host.hasAttribute('data-settings') && player.classList.contains('expanded')) {
    fallbackFullscreen(false);
  }
}
document.addEventListener('keydown', escapeFullscreen);
panel.addEventListener('keydown', escapeFullscreen);
