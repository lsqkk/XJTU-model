import './style.css';
import { asset, atlasUV, getPlace, places, route, campusZones } from './places.js';
import { bindSettings } from './settings.js';

const $ = id => document.getElementById(id);
const home = $('home');
const explorer = $('explorer');
const cards = $('landmarks');
const controls = ['orbit', 'fly', 'walk'];
const footer = document.querySelector('footer');
const params = new URLSearchParams(location.hash.slice(1));
let viewer, ready, selected, routeIndex = -1, mode = 'orbit', preview = false;
let opened = 0, statusTimer, inPanorama = false, busyPanorama = false, visible = false;
let progressText = '', fpsText = '', locked = false;
const pins = new Map();
const bytes = {};
const supportedPanos = new Set();
const number = new Intl.NumberFormat('zh-CN', { maximumFractionDigits: 1 });
const settings = bindSettings(value => {
  viewer?.applySettings(value);
  explorer.classList.toggle('hide-map', !value.map);
}, () => viewer?.releasePointer());

async function refreshManifest() {
  const response = await fetch(asset('media/manifest.json'), { cache: 'no-cache' });
  if (!response.ok) throw new Error('Missing campus manifest');
  Object.assign(bytes, await response.json());
  for (const place of places) if (bytes[`pano-${place.pano}.webp`]) supportedPanos.add(place.pano);
  const total = campusZones.reduce((sum, zone) => sum + (bytes[`${zone}.glb`] || 0), 0);
  $('home-size').textContent = campusZones.every(zone => bytes[`${zone}.glb`])
    ? `首次进入需准备 ${size(total)} 模型 · 技术预览`
    : '高清校园资源准备中';
  updateActions();
}

const manifest = refreshManifest().catch(() => {});

function size(count) {
  return `${number.format(count / 1e6)} MB`;
}

function status(message, timeout = 0) {
  clearTimeout(statusTimer);
  $('scene-status').textContent = message;
  if (timeout) statusTimer = setTimeout(() => { $('scene-status').textContent = ''; }, timeout);
}

function updateInstructions() {
  if (!visible) return;
  const touch = matchMedia('(pointer:coarse)').matches;
  const intro = inPanorama ? 'Cycles 360° · 拖动转头' : {
    orbit: touch ? '拖动环绕 · 双指缩放' : '拖动环绕 · 滚轮缩放 · 右键平移',
    fly: touch ? '拖动转头 · 方向键移动' : locked ? '鼠标转头 · WASD 移动 · Q/E 升降 · Esc 释放鼠标' : '点击画面控制视角 · WASD 移动 · Q/E 升降',
    walk: touch ? '拖动转头 · 方向键移动' : locked ? '鼠标转头 · WASD 移动 · Shift 加速 · Esc 释放鼠标' : '点击画面控制视角 · WASD 移动',
  }[mode];
  $('instructions').textContent = [intro, progressText, fpsText].filter(Boolean).join(' · ');
}

function updateActions() {
  if (!selected) return;
  const pano = $('panorama');
  pano.hidden = !supportedPanos.has(selected.pano);
  pano.disabled = busyPanorama;
  pano.textContent = busyPanorama ? '正在加载全景…' : `Cycles 360° · ${size(bytes[`pano-${selected.pano}.webp`] || 0)} ↗`;
}

function updateMode(next) {
  mode = next;
  viewer?.setMode(next, next === 'walk' ? selected?.walk : undefined);
  for (const id of controls) $(id).setAttribute('aria-pressed', String(id === next));
  explorer.classList.toggle('moving', next !== 'orbit');
  $('touch-controls').hidden = next === 'orbit' || inPanorama;
  for (const button of $('touch-controls').querySelectorAll('.vertical')) button.hidden = next !== 'fly';
  updateInstructions();
}

function setPlace(place) {
  selected = place;
  for (const [id, pin] of pins) {
    if (id === place?.id) pin.setAttribute('aria-current', 'location');
    else pin.removeAttribute('aria-current');
  }
  $('place-panel').hidden = !place;
  $('route-controls').hidden = routeIndex < 0;
  if (!place) return;
  $('place-image').src = asset(`media/${place.image}.webp`);
  $('place-meta').textContent = place.type;
  $('place-name').textContent = place.name;
  $('place-copy').textContent = place.description;
  $('route-position').textContent = `${routeIndex + 1} / ${route.length}`;
  $('previous-stop').disabled = routeIndex === 0;
  $('next-stop').disabled = routeIndex === route.length - 1;
  updateActions();
}

function makeCard(place) {
  const button = document.createElement('button');
  button.className = 'card';
  const photo = document.createElement('img');
  photo.alt = '';
  photo.src = `./media/${place.image}.webp`;
  photo.decoding = 'async';
  const type = document.createElement('span');
  type.className = 'kicker';
  type.textContent = place.type;
  const name = document.createElement('strong');
  name.textContent = place.name;
  const arrow = document.createElement('span');
  arrow.setAttribute('aria-hidden', 'true');
  arrow.className = 'card-arrow';
  arrow.textContent = '↗';
  button.append(photo, type, name, arrow);
  button.addEventListener('click', () => open(place));
  return button;
}

const cardList = new Map(places.map(place => [place.id, makeCard(place)]));
cards.append(...cardList.values());
$('search').addEventListener('input', event => {
  const query = event.target.value.trim().toLocaleLowerCase();
  let count = 0;
  for (const place of places) {
    const match = `${place.name} ${place.type} ${place.description} ${place.id}`.toLocaleLowerCase().includes(query);
    cardList.get(place.id).hidden = !match;
    if (match) count++;
  }
  $('empty').hidden = count > 0;
});

for (const [index, place] of places.entries()) {
  const [x, y] = atlasUV(place.point);
  const button = document.createElement('button');
  button.style.left = `${x * 100}%`;
  button.style.top = `${y * 100}%`;
  button.title = place.name;
  button.setAttribute('aria-label', place.name);
  button.textContent = String(index + 1);
  button.addEventListener('click', () => open(place));
  $('map').append(button);
  const atlasPin = document.createElement('button');
  atlasPin.className = 'atlas-pin';
  atlasPin.style.left = button.style.left;
  atlasPin.style.top = button.style.top;
  atlasPin.textContent = place.name;
  atlasPin.addEventListener('click', () => open(place));
  $('home-map-pins').append(atlasPin);
  pins.set(place.id, button);
}

function markTab(tab) {
  const button = $('route-tab');
  if (tab === 'route-tab') button.setAttribute('aria-current', 'page');
  else button.removeAttribute('aria-current');
}

async function initialize() {
  const { createViewer } = await import('./viewer.js');
  if (!viewer) {
    viewer = createViewer($('viewport'), {
      onPosition(position, heading) {
        const [x, y] = atlasUV(position);
        const mark = $('map-camera');
        mark.style.left = `${Math.max(3, Math.min(97, x * 100))}%`;
        mark.style.top = `${Math.max(3, Math.min(97, y * 100))}%`;
        mark.style.transform = `translate(-50%,-50%) rotate(${heading}deg)`;
      },
      onFrameRate(fps) {
        fpsText = preview ? `${fps} FPS` : '';
        updateInstructions();
      },
      onPointerLock(active) {
        locked = active;
        explorer.classList.toggle('locked', active);
        $('crosshair').hidden = !active;
        updateInstructions();
      },
      onPointerFallback() { status('点击画面重新尝试锁定鼠标', 2200); },
      onContextLost() { status('图形设备暂停，正在等待浏览器恢复'); },
      onContextRestore() {
        if (!visible) viewer.pause();
        status('图形设备已恢复', 2000);
      },
    });
  }
  viewer.applySettings(settings.value());
  await refreshManifest();
  const total = campusZones.reduce((sum, zone) => sum + (bytes[`${zone}.glb`] ?? 0), 0);
  if (!campusZones.every(zone => bytes[`${zone}.glb`])) throw new Error('Campus export is still being prepared');
  const downloaded = new Map();
  await viewer.loadBase(campusZones, (zone, loading, complete) => {
    for (const [id, amount] of loading) downloaded.set(id, amount);
    if (complete) downloaded.set(zone, bytes[`${zone}.glb`]);
    const received = [...downloaded.values()].reduce((sum, amount) => sum + amount, 0);
    if (received >= total) $('loading-stage').textContent = '校验纹理并准备画面';
    else $('loading-stage').textContent = '准备校园模型与材质';
    $('load-progress').value = Math.min(100, 100 * received / total);
    $('loading-bytes').textContent = `${size(Math.min(total, received))} / ${size(total)}`;
  });
  for (const optionalZone of ['city-exterior']) {
    if (bytes[`${optionalZone}.glb`]) viewer.loadDetail(optionalZone).catch(error => console.warn(error.message));
  }
  preview = true;
}

async function open(place, stop = -1, camera = null) {
  const ticket = ++opened;
  visible = true;
  home.hidden = footer.hidden = true;
  explorer.hidden = false;
  routeIndex = stop;
  markTab(stop < 0 ? 'explore-tab' : 'route-tab');
  leavePano();
  setPlace(place);
  $('scene-poster').src = asset(`media/${place?.image ?? 'campus'}.webp`);
  $('retry').hidden = true;
  if (!preview) {
    status('');
    $('loading').hidden = false;
    $('loading-stage').textContent = '准备兴庆校区';
    $('load-progress').removeAttribute('value');
  }
  if (!ready) ready = initialize().catch(error => { ready = null; throw error; });
  try {
    await ready;
    if (ticket !== opened) return;
    $('loading').hidden = true;
    viewer.resume();
    updateMode('orbit');
    if (camera) viewer.go(camera.slice(0, 3), camera.slice(3), true);
    else if (place) viewer.flyTo(place);
    else viewer.reset();
    viewer.focus();
    status('');
    updateInstructions();
  } catch (error) {
    if (ticket !== opened) return;
    console.error(error);
    $('loading').hidden = true;
    status(error.message === 'Campus export is still being prepared'
      ? '高清校园资源正在生成，稍后可在这里重试。'
      : '校园 3D 加载失败，可以重试，或返回总平面。');
    $('retry').hidden = false;
  }
}

function back() {
  opened++;
  visible = false;
  leavePano();
  viewer?.pause();
  status('');
  home.hidden = footer.hidden = false;
  explorer.hidden = true;
  markTab('home-tab');
  if (location.hash) history.replaceState(null, '', location.pathname + location.search);
}

function leavePano() {
  viewer?.leavePanorama();
  inPanorama = false;
  explorer.classList.remove('pano');
  $('leave-pano').hidden = true;
  $('touch-controls').hidden = mode === 'orbit';
  updateInstructions();
}

function routeTo(index) {
  const id = route[index];
  if (id) open(getPlace(id), index);
}

$('back').onclick = back;
$('hero-explore').onclick = () => open();
$('hero-route').onclick = $('route-tab').onclick = () => routeTo(0);
$('next-stop').onclick = () => routeTo(routeIndex + 1);
$('previous-stop').onclick = () => routeTo(routeIndex - 1);
$('retry').onclick = () => open(selected, routeIndex);
$('close-place').onclick = () => {
  routeIndex = -1;
  markTab('explore-tab');
  setPlace();
};
$('leave-pano').onclick = () => { leavePano(); viewer?.focus(); };

for (const id of controls) $(id).onclick = () => {
  if (!preview || inPanorama) return;
  updateMode(id);
  viewer.focus();
  viewer.capturePointer();
};

$('reset').onclick = () => {
  if (!preview) return;
  updateMode('orbit');
  if (selected) viewer.flyTo(selected);
  else viewer.reset();
  viewer.focus();
};

$('quality').onclick = () => settings.open();

$('panorama').onclick = async () => {
  if (!preview || !selected?.pano || busyPanorama) return;
  const ticket = opened;
  busyPanorama = true;
  updateActions();
  try {
    await viewer.enterPanorama(selected.pano);
    if (opened !== ticket) {
      viewer.leavePanorama();
      return;
    }
    inPanorama = true;
    explorer.classList.add('pano');
    $('leave-pano').hidden = false;
    $('touch-controls').hidden = true;
    viewer.focus();
    updateInstructions();
  } catch (error) {
    console.error(error);
    if (opened === ticket) status('全景加载失败，可以重试', 2500);
  } finally {
    busyPanorama = false;
    updateActions();
  }
};

$('share').onclick = async () => {
  if (!preview) return;
  const share = new URL(location.href);
  const hash = new URLSearchParams({ view: viewer.snapshot().join(',') });
  if (selected) hash.set('place', selected.id);
  if (inPanorama) hash.set('pano', selected.pano);
  share.hash = hash.toString();
  try {
    await navigator.clipboard.writeText(share.href);
    status('已复制视角链接', 2200);
  } catch {
    window.prompt('复制这个视角链接', share.href);
  }
};

for (const button of $('touch-controls').querySelectorAll('button')) {
  const code = button.dataset.key;
  button.addEventListener('pointerdown', event => {
    button.setPointerCapture(event.pointerId);
    viewer?.touch(code, true);
  });
  for (const event of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    button.addEventListener(event, () => viewer?.touch(code, false));
  }
}
window.addEventListener('keydown', event => {
  if (event.code === 'KeyT' && visible && !event.target.matches('input,select,textarea')) settings.open();
  if (event.key === 'Escape' && inPanorama && !$('settings').open) $('leave-pano').click();
});
document.addEventListener('visibilitychange', () => {
  if (!visible || !preview) return;
  if (document.hidden) viewer.pause();
  else viewer.resume();
});

const rawCamera = params.get('view')?.split(',').map(Number);
const sharedCamera = rawCamera?.length === 6 && rawCamera.every(value => Number.isFinite(value) && Math.abs(value) < 7000) ? rawCamera : null;
const sharedPlace = getPlace(params.get('place'));
if (sharedCamera || sharedPlace) {
  Promise.all([open(sharedPlace, -1, sharedCamera), manifest]).then(() => {
    if (visible && sharedPlace?.pano && params.get('pano') === sharedPlace.pano) $('panorama').click();
  });
}

