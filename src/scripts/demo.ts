const player = document.getElementById('player')!;
const panel = document.querySelector<HTMLElement>('yt-live-chat-renderer')!;
const toggle = document.getElementById('toggle-chat')!;
const host = document.getElementById('shadow-root-live-chat')!;
const messages = document.getElementById('items')!;
const playback = document.getElementById('playback')!;
const video = document.querySelector<HTMLVideoElement>('#coast')!;
const sound = document.getElementById('sound')!;
const ambience = document.querySelector<HTMLAudioElement>('#ambience')!;
const expand = document.getElementById('expand')!;
const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
const dataSaver = (navigator as Navigator & { connection?: { saveData: boolean } }).connection?.saveData;
let playing = !motion.matches && !dataSaver;
let inView = false;
let reloadShot = false;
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

// Give a tap the same entry point as hovering on desktop, without opening
// the phone keyboard or changing the viewer's playback preference.
document.querySelector('.try-demo')!.addEventListener('click', async event => {
  event.preventDefault();
  player.focus({ preventScroll: true });
  player.scrollIntoView({ block: window.innerHeight > player.offsetHeight + 100 ? 'start' : 'center' });
  await loadOverlay();
  if (host.hasAttribute('data-off')) toggle.querySelector('button')?.click();
  requestAnimationFrame(() => host.dispatchEvent(new Event('show-tools')));
});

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
const highlights = Array.from(ticker.querySelectorAll<HTMLElement>('[data-at]'), group => {
  const button = group.querySelector('button')!;
  const { menu, close } = popover(button.id, button.getAttribute('aria-controls')!);
  // The replay row and the amount button refer to the same local message.
  const message = document.createElement('yt-live-chat-paid-message-renderer');
  message.setAttribute('role', 'listitem');
  message.dir = 'ltr';
  message.className = group.className;
  message.append(...Array.from(menu.children, child => child.cloneNode(true)));
  return { at: Number(group.dataset.at), group, message, close };
});
const pin = panel.querySelector<HTMLElement>('yt-live-chat-banner-renderer')!;
pin.querySelector('button')!.addEventListener('click', () => { pin.hidden = true; });

// Show an amount only after its message arrives. Both expire before the pin.
function updateHighlights(index: number) {
  for (const tip of highlights) {
    tip.group.hidden = index < tip.at || index >= 11;
    if (tip.group.hidden) tip.close();
  }
  ticker.hidden = highlights.every(tip => tip.group.hidden);
  if (index === 12) pin.hidden = false;
  if (index === 0 || index === 16) pin.hidden = true;
}
document.getElementById('close-chat')!.addEventListener('click', () => {
  const button = toggle.querySelector('button')!;
  button.click();
  button.focus({ preventScroll: true });
});

// Keep the original rows for the replay and reset control.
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
  ? ['灯台、まだあの色だ', '潮風が気持ちよさそう', '赤い旗の船、見える？', 'あ、ほんとだ',
     '坂の上に鳥居がある', 'あそこの夏祭り行ったなあ', '夏休みを思い出す', '次は汐見だよ 🚃']
  : ['Same old lighthouse', '潮風が気持ちよさそう', 'See the red flag?', 'On the fishing boat!',
     'A shrine on the hill!', 'I miss the summer festival', '夏休みを思い出す', 'Next stop, Shiomi 🚃'];
const replay = script.map((text, i) => {
  const row = examples[i].cloneNode(true) as HTMLElement;
  row.querySelector('div span')!.textContent = text;
  return row;
}).concat(examples);
for (const tip of highlights) replay.splice(tip.at - 1, 0, tip.message);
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
  append(replay[index].cloneNode(true) as HTMLElement);
  index = (index + 1) % replay.length;
  updateHighlights(index);
}

function currentShot() {
  const theme = document.documentElement.dataset.theme || 'light';
  return document.querySelector<HTMLTemplateElement>('#coast-' + theme)!.content;
}

// One continuous soundscape spans two film loops and all four camera takes.
function syncSound() {
  if (sound.getAttribute('aria-pressed') !== 'true' || video.paused || !playing || !inView
    || document.hidden || document.querySelector('dialog[open]')) {
    ambience.pause();
    return;
  }
  if (!ambience.src) ambience.src = ambience.dataset.src!;
  ambience.play().catch(error => {
    if (error.name !== 'AbortError') sound.setAttribute('aria-pressed', 'false');
  });
}

sound.addEventListener('click', () => {
  sound.setAttribute('aria-pressed', String(sound.getAttribute('aria-pressed') !== 'true'));
  syncSound();
});
video.addEventListener('playing', syncSound);
video.addEventListener('waiting', () => ambience.pause());
video.addEventListener('pause', () => ambience.pause());

function updatePlayback() {
  window.clearInterval(timer);
  player.classList.toggle('playing', playing);
  const label = (playing ? playback.dataset.pause : playback.dataset.play)!;
  playback.title = label;
  playback.setAttribute('aria-label', label);
  if (!playing || !inView || document.hidden || document.querySelector('dialog[open]')) {
    video.pause();
    ambience.pause();
    return;
  }
  timer = window.setInterval(nextMessage, 4300);
  if (reloadShot) {
    // Changing <source> alone can start a download in WebKit, even while paused.
    const time = video.currentTime;
    const sources = currentShot().querySelectorAll('video source');
    video.replaceChildren(...Array.from(sources, source => source.cloneNode(true)));
    video.load();
    if (time > 0) video.currentTime = time;
    reloadShot = false;
  }
  video.muted = true;
  video.play().catch(error => {
    if (error.name === 'AbortError') return;
    playing = false;
    updatePlayback();
  });
  syncSound();
}

function changeShot() {
  video.classList.remove('ready');
  reloadShot = true;
  updatePlayback();
}
window.matchMedia(player.querySelector<HTMLSourceElement>('picture source')!.media)
  .addEventListener('change', changeShot);
// The four camera takes share a clock. Leave the chat and its controls mounted.
new MutationObserver(() => {
  // Keep the current bitmap visible until the browser has decoded its replacement.
  const frame = currentShot();
  const picture = player.querySelector('picture')!;
  const poster = picture.querySelector('img')!;
  const next = frame.querySelector('img')!;
  picture.querySelector('source')!.srcset = frame.querySelector<HTMLSourceElement>('picture source')!.srcset;
  poster.srcset = next.srcset;
  poster.src = next.src;
  changeShot();
}).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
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
const dialogObserver = new MutationObserver(updatePlayback);
for (const dialog of document.querySelectorAll('dialog')) {
  dialogObserver.observe(dialog, { attributes: true, attributeFilter: ['open'] });
}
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
