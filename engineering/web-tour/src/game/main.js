// ChronoLens (时镜 · 交大记忆) — Seamless Zero-Reload SPA Game Controller
import { createGameAudio } from './audio.js';
import { evaluatePose, fovToFocalMm } from './camera-match.js';
import { createSpatiotemporalMap } from './map.js';
import { createAtmosphereParticles } from './particles.js';
import { POSTCARD_TEMPLATES, STICKER_CATALOG, renderPostcardCanvas } from './postcard.js';
import { exportSaveJson, isChapterUnlocked, loadSave, resetSave, saveState, todayKey } from './state.js';

const root = document.getElementById('chronolens-root');
const particleCanvas = document.getElementById('cl-particles');
const particles = particleCanvas ? createAtmosphereParticles(particleCanvas) : { setMode() {}, setEnabled() {} };

const ATMOSPHERES = [
  { id: 'day', label: '晴午' },
  { id: 'dawn', label: '晨曦' },
  { id: 'dusk', label: '暮色' },
  { id: 'mist', label: '烟雨' },
  { id: 'sakura', label: '春樱' },
  { id: 'autumn', label: '秋桐' },
];

let engine = null;
let content = null;
let contentLoading = null;
let sourcesMap = new Map();
let placesMap = new Map();
let chaptersMap = new Map();
let state = loadSave();
const audio = createGameAudio(() => state.soundEnabled);

// Runtime game state
let active = false;
let mode = 'curtain'; // 'curtain' | 'explore' | 'viewfinder' | 'era' | 'free-photo'
let activePuzzle = null;
let overlayOpacity = 0.44;
let edgeGuide = false;
let hintLevel = 0;
let failCount = 0;
let wasFocusLocked = false;
let latestModal = null; // 'map' | 'archive' | 'postcard' | 'folio' | 'supply' | 'sidequest' | null
let lastCapturedPhoto = '';
let nearestInteractable = null;
let mapController = null;
let uiLoopId = 0;

function getPuzzleCoord(puzzle) {
  if (puzzle?.solution?.position) return puzzle.solution.position;
  const place = placesMap.get(puzzle?.location);
  if (place?.position) return place.position;
  return [0, 4, 60];
}

function getSupplyCoord(supply) {
  const place = placesMap.get(supply?.location);
  if (place?.position) return place.position;
  return [0, 3, -430];
}

function getNextRecommendedPuzzle() {
  for (const ch of content.chapters) {
    if (!isChapterUnlocked(ch, content, state)) continue;
    for (const pid of ch.puzzleIds) {
      if (!state.completed[pid]) return content.puzzles.find(p => p.id === pid);
    }
  }
  return content.puzzles[0];
}

function getDailyPuzzle() {
  const day = todayKey();
  let hash = 0;
  for (let i = 0; i < day.length; i++) hash = (hash * 31 + day.charCodeAt(i)) >>> 0;
  const candidates = content.puzzles.filter(p => p.type === 'A' || p.type === 'B');
  return candidates[hash % candidates.length];
}

function countCompleted() {
  return Object.keys(state.completed).length;
}

function totalStars() {
  return Object.values(state.completed).reduce((s, v) => s + (v.stars || 0), 0);
}

function formatBearing(fromPos, toPos) {
  const dx = toPos[0] - fromPos[0];
  const dz = toPos[2] - fromPos[2];
  const dist = Math.round(Math.hypot(dx, dz));
  // North = -Z, East = +X
  const deg = (Math.atan2(dx, -dz) * 180 / Math.PI + 360) % 360;
  const dirs = ['正北', '东北', '正东', '东南', '正南', '西南', '正西', '西北'];
  const dir = dirs[Math.round(deg / 45) % 8];
  return { dir, dist, deg };
}

function syncEngineHooks() {
  if (!engine) return;
  const paused = !active ? false : (Boolean(latestModal) || mode === 'curtain' || mode === 'era');
  engine.setModalPaused(paused);
  engine.setGameInputLock(paused);
  const inVf = active && !latestModal && (mode === 'viewfinder' || mode === 'free-photo');
  engine.setViewfinderHooks({
    active: inVf,
    onShutter: inVf ? handleShutter : null,
  });
  if (paused && document.pointerLockElement) document.exitPointerLock();
}

function setModalState(modalName) {
  latestModal = modalName;
  syncEngineHooks();
}

function flyNearPuzzle(puzzle, exactHint = false) {
  const pos = getPuzzleCoord(puzzle);
  const lookAt = puzzle.solution?.lookAt || [pos[0], pos[1], pos[2] - 25];
  if (exactHint && puzzle.solution) {
    engine.setPose({
      position: [pos[0] + 1.2, pos[1], pos[2] + 1.2],
      lookAt,
      fov: puzzle.solution.fov || 50,
      mode: 'walk',
      animate: true,
      groundSnap: true,
    });
    return;
  }
  const dx = pos[0] - lookAt[0];
  const dz = pos[2] - lookAt[2];
  const len = Math.hypot(dx, dz) || 1;
  const offsetDist = puzzle.type === 'C' ? 4 : 10;
  engine.setPose({
    position: [pos[0] + (dx / len) * offsetDist + 3.5, Math.max(2.2, pos[1]), pos[2] + (dz / len) * offsetDist - 2.0],
    lookAt,
    fov: 58,
    mode: 'walk',
    animate: true,
    groundSnap: true,
  });
}

function enterPuzzle(puzzle, { fly = true } = {}) {
  if (!puzzle) return;
  activePuzzle = puzzle;
  hintLevel = 0;
  failCount = 0;
  wasFocusLocked = false;
  edgeGuide = false;
  overlayOpacity = puzzle.type === 'A' ? 0.44 : 0;
  state.started = true;
  saveState(state);

  if (fly) flyNearPuzzle(puzzle, false);

  if (puzzle.type === 'C') {
    mode = 'era';
    setModalState('era');
  } else if (puzzle.type === 'CREATE') {
    mode = 'free-photo';
    setModalState(null);
  } else {
    mode = 'viewfinder';
    setModalState(null);
  }
  audio.flip();
  renderUI();
}

function exitToExplore() {
  mode = 'explore';
  latestModal = null;
  syncEngineHooks();
  renderUI();
}

function triggerFlash() {
  let flash = document.querySelector('.cl-flash');
  if (!flash) {
    flash = document.createElement('div');
    flash.className = 'cl-flash';
    document.body.appendChild(flash);
  }
  flash.classList.add('is-active');
  requestAnimationFrame(() => requestAnimationFrame(() => flash.classList.remove('is-active')));
}

function useHint() {
  if (!activePuzzle) return;
  const cost = hintLevel >= 2 ? 2 : 1;
  if (state.inspiration < cost) {
    engine.toast('灵感不足，可前往康桥苑 / 图书馆等补给点小憩恢复灵感', 2600);
    return;
  }
  state.inspiration -= cost;
  hintLevel = Math.min(3, hintLevel + 1);
  saveState(state);
  audio.dialTick();
  if (hintLevel === 2 && activePuzzle.type === 'A') edgeGuide = true;
  if (hintLevel >= 3) {
    flyNearPuzzle(activePuzzle, true);
    engine.toast('摄影助理已带你靠近最佳机位，微调后按 左键 / Enter 即可快门', 2800);
  }
  renderUI();
}

function handleShutter() {
  if (!engine || !active) return;
  if (mode === 'free-photo') {
    audio.shutter();
    triggerFlash();
    if (document.pointerLockElement) document.exitPointerLock();
    lastCapturedPhoto = engine.captureFrame();
    if (activePuzzle?.type === 'CREATE') {
      completePuzzle(activePuzzle, 100, 3, lastCapturedPhoto);
    } else {
      openPostcardStudio({
        currentPhotoUrl: lastCapturedPhoto,
        archivePhotoUrl: '',
        title: '兴庆校区 · 此刻光影',
        year: '2026',
        credit: '兴庆校区三维数字孪生 · 自由拍摄',
        template: 'blank',
      });
    }
    return;
  }

  if (mode !== 'viewfinder' || !activePuzzle) return;
  const pose = engine.getPose();
  const res = evaluatePose(pose, activePuzzle.solution, { difficulty: state.difficulty, failCount });

  if (res.passed) {
    audio.shutter();
    triggerFlash();
    if (document.pointerLockElement) document.exitPointerLock();
    lastCapturedPhoto = engine.captureFrame();
    setTimeout(() => {
      audio.stamp();
      completePuzzle(activePuzzle, res.score, res.stars, lastCapturedPhoto);
    }, 320);
  } else {
    failCount++;
    audio.softMiss();
    engine.toast(`${res.whisper}（当前契合度 ${res.score}%）`, 2400);
    if (failCount === 3 && hintLevel === 0) {
      hintLevel = 1;
      engine.toast('已免费解锁方向线索，也可按 H 使用灵感提示', 2800);
      renderUI();
    }
  }
}

function completePuzzle(puzzle, score, stars, capturedUrl = '') {
  const prev = state.completed[puzzle.id];
  const isFirst = !prev;
  const ch = chaptersMap.get(puzzle.chapter);
  const wasChapterDone = ch ? ch.puzzleIds.every(id => state.completed[id]) : false;

  state.completed[puzzle.id] = {
    score: Math.max(score, prev?.score || 0),
    stars: Math.max(stars, prev?.stars || 0),
    attempts: (prev?.attempts || 0) + failCount + 1,
    usedHint: hintLevel > 0,
    completedAt: todayKey(),
  };
  if (isFirst) state.inspiration = Math.min(state.maxInspiration, state.inspiration + 1);
  for (const cid of puzzle.cardIds || []) {
    if (!state.unlockedCards.includes(cid)) state.unlockedCards.push(cid);
  }
  const doneN = countCompleted();
  if (doneN >= 2 && !state.stickers.includes('st-train')) state.stickers.push('st-train');
  if (doneN >= 5 && !state.stickers.includes('st-wutong')) state.stickers.push('st-wutong');
  if (doneN >= 8 && !state.stickers.includes('st-sakura')) state.stickers.push('st-sakura');
  if (doneN >= 12 && !state.stickers.includes('st-130')) state.stickers.push('st-130');

  const daily = getDailyPuzzle();
  if (daily && daily.id === puzzle.id) state.dailyCompleted[todayKey()] = { score, puzzleId: puzzle.id };

  const justFinishedChapter = ch && !wasChapterDone && ch.puzzleIds.every(id => state.completed[id]);
  saveState(state);
  openStoryFolio(puzzle, { score, stars, capturedUrl, isFirst, justFinishedChapter });
}

function openStoryFolio(puzzle, { score = 100, stars = 3, capturedUrl = '', isFirst = false, justFinishedChapter = false } = {}) {
  setModalState('folio');
  const ch = chaptersMap.get(puzzle.chapter);
  const sources = (puzzle.sourceIds || []).map(id => sourcesMap.get(id)).filter(Boolean);
  const truthBadges = (puzzle.truth || ['史实']).map(t => `<span class="cl-truth-tag">${t}</span>`).join(' ');
  const stampText = stars >= 3 ? '清晰 · ★★★' : stars === 2 ? '重现 · ★★' : stars === 1 ? '初影 · ★' : '阅览';
  const oldPhoto = puzzle.target?.image || '';
  const hasBoth = Boolean(oldPhoto && capturedUrl && oldPhoto !== capturedUrl);

  const mediaHtml = hasBoth
    ? `<div class="cl-wipe-wrap" id="cl-folio-wipe" title="左右拖动对比今昔">
         <img src="${capturedUrl}" alt="此刻 2026">
         <div class="cl-wipe-top" id="cl-folio-wipe-top" style="width:52%;">
           <img src="${oldPhoto}" alt="历史旧影">
         </div>
         <span class="cl-wipe-tag left">旧影 · ${puzzle.target?.year || ''}</span>
         <span class="cl-wipe-tag right">此刻 · 2026</span>
         <div class="cl-stamp-badge">${stampText}</div>
       </div>`
    : `<img src="${oldPhoto || capturedUrl}" alt="${puzzle.title}"><div class="cl-stamp-badge">${stampText}</div>`;

  const modal = document.createElement('div');
  modal.className = 'cl-modal-backdrop';
  modal.innerHTML = `
    <div class="cl-folio">
      <div class="cl-folio-media">${mediaHtml}</div>
      <div class="cl-folio-content">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
          <span style="font-family:var(--cl-mono);font-size:11px;color:var(--cl-brass);letter-spacing:0.12em;">${ch?.title || ''}</span>
          <div>${truthBadges}</div>
        </div>
        <h2 class="cl-folio-title">${puzzle.title}</h2>
        <p class="cl-folio-story">${puzzle.story || ''}</p>
        ${justFinishedChapter ? `<div style="padding:10px 12px;background:rgba(216,164,92,0.16);border:1px solid var(--cl-brass);border-radius:4px;font-size:13px;color:var(--cl-brass);">✦ 章节印章已盖下：《${ch.title}》全部底片冲洗完成！</div>` : ''}
        ${isFirst ? `<div style="font-size:12px;color:var(--cl-jade);font-family:var(--cl-mono);">✦ 已收入记忆馆 · 灵感 +1${hasBoth ? ' · 拖动左侧照片可对照今昔' : ''}</div>` : ''}
        <details class="cl-source-details">
          <summary>史料来源与参考 (${sources.length || 1})</summary>
          <ul style="margin:8px 0 0;padding-left:16px;line-height:1.7;">
            ${sources.map(s => `<li>${s.title} · ${s.org || ''}${s.year ? ` (${s.year})` : ''}</li>`).join('') || `<li>${puzzle.target?.credit || '兴庆校区模型研究档案'}</li>`}
          </ul>
        </details>
        <div style="display:flex;gap:10px;margin-top:auto;padding-top:12px;flex-wrap:wrap;">
          <button class="cl-btn-primary" id="cl-folio-next">下一帧记忆 →</button>
          <button class="cl-btn-ghost" id="cl-folio-postcard">冲印明信片</button>
          <button class="cl-btn-ghost" id="cl-folio-explore">回到校园</button>
        </div>
      </div>
    </div>
  `;
  root.appendChild(modal);

  // Interactive before/after wipe slider
  const wipe = modal.querySelector('#cl-folio-wipe');
  const wipeTop = modal.querySelector('#cl-folio-wipe-top');
  if (wipe && wipeTop) {
    const moveWipe = clientX => {
      const r = wipe.getBoundingClientRect();
      const pct = Math.max(4, Math.min(96, ((clientX - r.left) / r.width) * 100));
      wipeTop.style.width = `${pct}%`;
    };
    wipe.addEventListener('pointermove', e => { if (e.buttons || e.pointerType === 'mouse') moveWipe(e.clientX); });
    wipe.addEventListener('pointerdown', e => moveWipe(e.clientX));
  }

  modal.querySelector('#cl-folio-next').onclick = () => {
    modal.remove();
    const next = getNextRecommendedPuzzle();
    if (next && next.id !== puzzle.id) enterPuzzle(next, { fly: true });
    else exitToExplore();
  };
  modal.querySelector('#cl-folio-postcard').onclick = () => {
    modal.remove();
    openPostcardStudio({
      currentPhotoUrl: capturedUrl || engine.captureFrame(),
      archivePhotoUrl: oldPhoto,
      title: puzzle.title,
      year: String(puzzle.target?.year || '2026'),
      credit: puzzle.target?.credit || '兴庆校区三维数字孪生',
      template: oldPhoto && capturedUrl ? 'now-then' : 'archival',
    });
  };
  modal.querySelector('#cl-folio-explore').onclick = () => { modal.remove(); exitToExplore(); };
}

function openSideQuestModal(sq) {
  setModalState('sidequest');
  audio.flip();
  const done = state.completedSideQuests.includes(sq.id);
  const modal = document.createElement('div');
  modal.className = 'cl-modal-backdrop';
  modal.innerHTML = `
    <div class="cl-era-card" style="grid-template-columns:1fr;max-width:560px;">
      <div class="cl-era-body">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="font-family:var(--cl-mono);font-size:11px;color:var(--cl-brass);letter-spacing:0.16em;">SIDE QUEST · 支线寻微</span>
          <span class="cl-truth-tag">${(sq.truth || ['史实'])[0]}</span>
        </div>
        <h2 class="cl-folio-title">${sq.title}</h2>
        <p class="cl-folio-story" style="font-size:14px;">${sq.prompt || sq.summary || sq.story || ''}</p>
        ${sq.fact || sq.detail ? `<div style="padding:12px 14px;background:rgba(216,164,92,0.1);border-left:2px solid var(--cl-brass);font-size:13px;line-height:1.75;color:var(--cl-ivory);">${sq.fact || sq.detail}</div>` : ''}
        <div style="display:flex;gap:10px;justify-content:flex-end;margin-top:8px;">
          ${!done ? `<button class="cl-btn-primary" id="cl-sq-claim">记录此物证（灵感 +1）</button>` : `<span style="color:var(--cl-jade);font-size:13px;align-self:center;">✓ 已收入档案</span>`}
          <button class="cl-btn-ghost" id="cl-sq-close">关闭</button>
        </div>
      </div>
    </div>
  `;
  root.appendChild(modal);
  modal.querySelector('#cl-sq-claim')?.addEventListener('click', () => {
    if (!state.completedSideQuests.includes(sq.id)) {
      state.completedSideQuests.push(sq.id);
      state.inspiration = Math.min(state.maxInspiration, state.inspiration + 1);
      saveState(state);
      audio.stamp();
      engine.toast(`支线完成：《${sq.title}》 · 灵感 +1`, 2400);
    }
    modal.remove();
    setModalState(null);
    renderUI();
  });
  modal.querySelector('#cl-sq-close').onclick = () => { modal.remove(); setModalState(null); };
}

function visitSupply(supply) {
  setModalState('supply');
  audio.rest();
  const today = todayKey();
  const already = state.supplyVisits[supply.id] === today;
  let rewardMsg = '今日已在此处驻足小憩，欢迎随时再来翻看校园日常。';
  if (!already && supply.effect !== 'save') {
    state.supplyVisits[supply.id] = today;
    state.inspiration = Math.min(state.maxInspiration, state.inspiration + 1);
    if (supply.id === 'sup-kangqiao' && !state.stickers.includes('st-canteen')) state.stickers.push('st-canteen');
    if (supply.id === 'sup-library' && !state.stickers.includes('st-bell')) state.stickers.push('st-bell');
    saveState(state);
    rewardMsg = '小憩片刻，思绪重新清澈 · 灵感 +1';
  }
  const virtualNote = supply.modelStatus === 'virtual-marker'
    ? '<p style="font-size:12px;color:var(--cl-brass);margin:0;">※ 该生活设施精细 3D 模型将在后续版本补入，当前以记忆坐标呈现。</p>'
    : '';

  const modal = document.createElement('div');
  modal.className = 'cl-modal-backdrop';
  modal.innerHTML = `
    <div class="cl-era-card" style="grid-template-columns:1fr;max-width:520px;">
      <div class="cl-era-body">
        <div style="font-family:var(--cl-mono);font-size:11px;color:var(--cl-brass);letter-spacing:0.16em;">CAMPUS SUPPLY · 校园生活锚点</div>
        <h2 class="cl-folio-title">${supply.name}</h2>
        <p class="cl-folio-story" style="font-size:14px;">${supply.action}</p>
        <div style="padding:12px 14px;background:rgba(76,211,150,0.1);border:1px solid rgba(76,211,150,0.3);border-radius:4px;font-size:13px;color:var(--cl-jade);">${rewardMsg}</div>
        ${virtualNote}
        <div style="display:flex;gap:10px;justify-content:flex-end;margin-top:6px;">
          ${supply.id === 'sup-print' || supply.id === 'sup-museum' ? '<button class="cl-btn-primary" id="cl-sup-postcard">打开明信片暗房</button>' : ''}
          <button class="cl-btn-ghost" id="cl-sup-close">继续漫步</button>
        </div>
      </div>
    </div>
  `;
  root.appendChild(modal);
  modal.querySelector('#cl-sup-close').onclick = () => { modal.remove(); exitToExplore(); };
  modal.querySelector('#cl-sup-postcard')?.addEventListener('click', () => {
    modal.remove();
    openPostcardStudio({ currentPhotoUrl: engine.captureFrame() });
  });
}

function openMapModal() {
  setModalState('map');
  audio.flip();
  const modal = document.createElement('div');
  modal.className = 'cl-modal-backdrop';
  modal.innerHTML = `
    <div class="cl-sheet">
      <div class="cl-sheet-head">
        <div class="cl-sheet-title">
          <span>时空校园地图</span>
          <span style="font-family:var(--cl-mono);font-size:12px;color:var(--cl-brass);font-weight:400;">已冲洗 ${countCompleted()} / ${content.puzzles.length}</span>
        </div>
        <div style="display:flex;gap:8px;align-items:center;">
          <button class="cl-pill" id="cl-map-arch">考古地层：关</button>
          <button class="cl-pill" id="cl-map-unlock">${state.unlockAllChapters ? '自由选章：开' : '自由选章：关'}</button>
          <button class="cl-pill" id="cl-map-close">关闭 <kbd>Esc</kbd></button>
        </div>
      </div>
      <div class="cl-map-layout">
        <div class="cl-map-sidebar" id="cl-map-chapters"></div>
        <div class="cl-map-canvas-wrap">
          <canvas id="cl-map-canvas"></canvas>
          <div class="cl-map-float-bar"><button class="cl-pill" id="cl-map-reset">重置视野</button></div>
        </div>
      </div>
    </div>
  `;
  root.appendChild(modal);

  const sidebar = modal.querySelector('#cl-map-chapters');
  const buildSidebar = () => {
    sidebar.innerHTML = content.chapters.map(ch => {
      const unlocked = isChapterUnlocked(ch, content, state);
      const doneInChap = ch.puzzleIds.filter(id => state.completed[id]).length;
      const rows = ch.puzzleIds.map(pid => {
        const p = content.puzzles.find(x => x.id === pid);
        const rec = state.completed[pid];
        return `<div class="cl-puzzle-row ${rec ? 'is-done' : ''}" data-pid="${pid}">
          <span>${rec ? '✓ ' : p.type === 'C' ? '◷ ' : '◎ '}${p.title}</span>
          <span style="font-family:var(--cl-mono);font-size:11px;">${rec ? '★'.repeat(rec.stars || 1) : p.type}</span>
        </div>`;
      }).join('');
      return `<div class="cl-chap-group ${unlocked ? '' : 'is-locked'}">
        <div class="cl-chap-head"><span>${ch.title}</span><span>${doneInChap}/${ch.puzzleIds.length}</span></div>
        ${rows}
      </div>`;
    }).join('');
    sidebar.querySelectorAll('.cl-puzzle-row').forEach(el => {
      el.onclick = () => {
        const p = content.puzzles.find(x => x.id === el.dataset.pid);
        const ch = chaptersMap.get(p.chapter);
        if (!isChapterUnlocked(ch, content, state)) {
          engine.toast('请先完成前一章，或在右上角开启「自由选章」', 2400);
          return;
        }
        modal.remove();
        enterPuzzle(p, { fly: true });
      };
    });
  };
  buildSidebar();

  const canvas = modal.querySelector('#cl-map-canvas');
  const buildMapData = () => {
    const pose = engine.getPose();
    return {
      playerPos: pose.position,
      playerYaw: pose.yaw,
      activePuzzleId: activePuzzle?.id,
      puzzles: content.puzzles.map(p => {
        const [x, , z] = getPuzzleCoord(p);
        const ch = chaptersMap.get(p.chapter);
        const rec = state.completed[p.id];
        return { ...p, x, z, chapterColor: ch?.color, unlocked: isChapterUnlocked(ch, content, state), completed: Boolean(rec), stars: rec?.stars || 0 };
      }),
      supplies: content.supplies.map(s => {
        const [x, , z] = getSupplyCoord(s);
        return { ...s, x, z, visitedToday: state.supplyVisits[s.id] === todayKey() };
      }),
    };
  };

  mapController = createSpatiotemporalMap(canvas, {
    onSelectPuzzle: item => {
      if (!item.unlocked) { engine.toast('完成前一章解锁，或点击右上角「自由选章」', 2400); return; }
      modal.remove();
      enterPuzzle(item, { fly: true });
    },
    onSelectSupply: item => {
      modal.remove();
      const pos = getSupplyCoord(item);
      engine.setPose({ position: [pos[0] + 6, Math.max(2.5, pos[1]), pos[2] + 6], lookAt: pos, fov: 60, mode: 'walk', animate: true });
      setTimeout(() => visitSupply(item), 650);
    },
    onJumpWorld: (wx, wz) => {
      modal.remove();
      exitToExplore();
      engine.setPose({ position: [wx, 42, wz], lookAt: [wx, 2, wz - 35], fov: 62, mode: 'flight', animate: true, groundSnap: false });
      engine.toast('已飞抵目标区域（按 F 可降落步行）', 2200);
    },
  });
  requestAnimationFrame(() => mapController.render(buildMapData()));

  const archBtn = modal.querySelector('#cl-map-arch');
  archBtn.onclick = () => {
    const next = !mapController.getArchaeology();
    mapController.setArchaeology(next);
    archBtn.textContent = `考古地层：${next ? '开' : '关'}`;
    archBtn.classList.toggle('is-brass', next);
    audio.click();
  };
  const unlockBtn = modal.querySelector('#cl-map-unlock');
  unlockBtn.onclick = () => {
    state.unlockAllChapters = !state.unlockAllChapters;
    saveState(state);
    unlockBtn.textContent = `自由选章：${state.unlockAllChapters ? '开' : '关'}`;
    buildSidebar();
    mapController.render(buildMapData());
    audio.click();
  };
  modal.querySelector('#cl-map-reset').onclick = () => mapController.resetView();
  modal.querySelector('#cl-map-close').onclick = () => { modal.remove(); setModalState(null); };
}

function openArchiveModal(initialTab = 'cards') {
  setModalState('archive');
  audio.flip();
  let tab = initialTab;
  const modal = document.createElement('div');
  modal.className = 'cl-modal-backdrop';
  modal.innerHTML = `
    <div class="cl-sheet">
      <div class="cl-sheet-head">
        <div class="cl-sheet-title">记忆馆 · 1896–2026</div>
        <div class="cl-tabs">
          <button class="cl-tab" data-tab="cards">记忆卡片 (${state.unlockedCards.length}/${content.cards.length})</button>
          <button class="cl-tab" data-tab="sidequests">支线寻微 (${state.completedSideQuests.length}/${(content.sideQuests || []).length})</button>
          <button class="cl-tab" data-tab="trail">百卅寻踪</button>
          <button class="cl-tab" data-tab="daily">今日画面</button>
          <button class="cl-tab" data-tab="about">档案与存档</button>
        </div>
        <button class="cl-pill" id="cl-arch-close">关闭 <kbd>Esc</kbd></button>
      </div>
      <div class="cl-sheet-body" id="cl-arch-body"></div>
    </div>
  `;
  root.appendChild(modal);
  const body = modal.querySelector('#cl-arch-body');

  const renderTab = () => {
    modal.querySelectorAll('.cl-tab').forEach(b => b.classList.toggle('is-active', b.dataset.tab === tab));
    if (tab === 'cards') {
      body.innerHTML = `<div class="cl-card-grid">${content.cards.map(c => {
        const unlocked = state.unlockedCards.includes(c.id);
        return `<div class="cl-card-item ${unlocked ? '' : 'is-locked'}" data-cid="${c.id}">
          <img class="cl-card-thumb" src="${c.thumb || c.image || ''}" alt="${c.title}" loading="lazy">
          <div class="cl-card-info">
            <div class="cl-card-year">${c.year || '校史'} · ${(c.truth || ['史实'])[0]}</div>
            <div class="cl-card-name">${unlocked ? c.title : '未显影的底片'}</div>
          </div>
        </div>`;
      }).join('')}</div>`;
      body.querySelectorAll('.cl-card-item').forEach(el => {
        el.onclick = () => {
          const c = content.cards.find(x => x.id === el.dataset.cid);
          if (!state.unlockedCards.includes(c.id)) {
            const p = content.puzzles.find(x => x.id === c.unlock);
            if (p) { modal.remove(); enterPuzzle(p, { fly: true }); }
            else engine.toast('完成对应章节即可显影这张底片', 2200);
            return;
          }
          modal.remove();
          openStoryFolio({
            id: c.id, title: c.title, story: c.body,
            target: { image: c.image, year: c.year, credit: '记忆馆藏品' },
            sourceIds: c.sourceIds, truth: c.truth,
          }, { score: 100, stars: 3 });
        };
      });
    } else if (tab === 'sidequests') {
      const sqs = content.sideQuests || [];
      body.innerHTML = `<div style="padding:22px 26px;display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px;">
        ${sqs.map(sq => {
          const done = state.completedSideQuests.includes(sq.id);
          return `<div class="cl-choice-chip ${done ? 'is-active' : ''}" data-sqid="${sq.id}" style="padding:16px;display:flex;flex-direction:column;gap:6px;">
            <div style="display:flex;justify-content:space-between;font-family:var(--cl-mono);font-size:11px;color:var(--cl-brass);">
              <span>${(sq.truth || ['史实'])[0]}</span><span>${done ? '✓ 已发现' : '点击寻微 →'}</span>
            </div>
            <div style="font-family:var(--cl-serif);font-size:15px;font-weight:700;color:var(--cl-ivory);">${sq.title}</div>
            <div style="font-size:12px;color:var(--cl-muted);line-height:1.6;">${(sq.prompt || sq.summary || '').slice(0, 56)}…</div>
          </div>`;
        }).join('')}
      </div>`;
      body.querySelectorAll('[data-sqid]').forEach(el => {
        el.onclick = () => {
          const sq = sqs.find(x => x.id === el.dataset.sqid);
          modal.remove();
          if (sq.location) {
            const place = placesMap.get(sq.location);
            if (place?.position) {
              engine.setPose({ position: [place.position[0] + 5, Math.max(2.5, place.position[1]), place.position[2] + 5], lookAt: place.position, fov: 56, mode: 'walk', animate: true });
            }
          }
          openSideQuestModal(sq);
        };
      });
    } else if (tab === 'trail') {
      const route = content.routes?.[0];
      const stops = route?.stops || [];
      body.innerHTML = `<div style="padding:24px;max-width:860px;margin:0 auto;">
        <h3 style="font-family:var(--cl-serif);margin:0 0 8px;">${route?.name || '百卅寻踪 · 12 个时间坐标'}</h3>
        <p style="font-size:13px;color:var(--cl-muted);margin:0 0 18px;">${route?.summary || '从北门到西迁广场，沿着 12 个校园时间坐标完整重走兴庆校区。'}</p>
        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;">
          ${stops.map((s, idx) => {
            const pid = typeof s === 'string' ? s : (s.puzzleId || s.id);
            const p = content.puzzles.find(x => x.id === pid || x.location === pid);
            const done = p ? Boolean(state.completed[p.id]) : state.trailVisited.includes(pid);
            const label = p?.title || s.name || placesMap.get(pid)?.name || pid;
            return `<div class="cl-choice-chip ${done ? 'is-active' : ''}" data-stop="${p?.id || ''}" style="padding:12px;">
              <div style="font-family:var(--cl-mono);font-size:11px;color:var(--cl-brass);">STOP ${String(idx + 1).padStart(2, '0')} ${done ? '· 已打卡' : ''}</div>
              <div style="font-family:var(--cl-serif);font-size:14px;margin-top:4px;">${label}</div>
            </div>`;
          }).join('')}
        </div>
      </div>`;
      body.querySelectorAll('[data-stop]').forEach(el => {
        if (!el.dataset.stop) return;
        el.onclick = () => {
          const p = content.puzzles.find(x => x.id === el.dataset.stop);
          if (p) { modal.remove(); enterPuzzle(p, { fly: true }); }
        };
      });
    } else if (tab === 'daily') {
      const daily = getDailyPuzzle();
      const doneToday = state.dailyCompleted[todayKey()];
      body.innerHTML = `<div style="padding:32px;max-width:680px;margin:0 auto;text-align:center;">
        <div style="font-family:var(--cl-mono);font-size:12px;color:var(--cl-brass);letter-spacing:0.2em;">DAILY FRAME · ${todayKey()}</div>
        <h2 style="font-family:var(--cl-serif);font-size:28px;margin:10px 0 18px;">${daily.title}</h2>
        <img src="${daily.target?.thumb || daily.target?.image}" style="width:100%;max-height:280px;object-fit:cover;border-radius:4px;border:1px solid var(--cl-brass-line);margin-bottom:18px;">
        <p style="font-size:14px;color:var(--cl-muted);margin:0 0 22px;">每日随机抽取一帧校史底片。在校园中重新找到它的机位，记录今天的光影。</p>
        ${doneToday ? `<div style="color:var(--cl-jade);margin-bottom:16px;font-family:var(--cl-mono);">✓ 今日已完成（契合度 ${doneToday.score}%）</div>` : ''}
        <button class="cl-btn-primary" id="cl-daily-go">前往今日机位</button>
      </div>`;
      body.querySelector('#cl-daily-go').onclick = () => { modal.remove(); enterPuzzle(daily, { fly: true }); };
    } else {
      body.innerHTML = `<div style="padding:26px;max-width:740px;margin:0 auto;display:flex;flex-direction:column;gap:18px;">
        <div>
          <h3 style="font-family:var(--cl-serif);margin:0 0 10px;">难度与辅助</h3>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            ${[['casual', '休闲（宽容度+35%）'], ['standard', '标准（推荐）'], ['photo', '摄影（高精挑战）']].map(([id, label]) =>
              `<button class="cl-choice-chip ${state.difficulty === id ? 'is-active' : ''}" data-diff="${id}">${label}</button>`
            ).join('')}
          </div>
        </div>
        <div>
          <h3 style="font-family:var(--cl-serif);margin:0 0 10px;">本地存档管理</h3>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <button class="cl-btn-ghost" id="cl-export-save">导出存档 JSON</button>
            <button class="cl-btn-ghost" id="cl-reset-save" style="border-color:rgba(201,88,77,0.5);color:#f0a29a;">清空进度重来</button>
          </div>
        </div>
        <details class="cl-source-details" style="margin-top:8px;">
          <summary>关于《时镜 · 交大记忆》与史料致谢</summary>
          <p style="line-height:1.8;margin-top:8px;">
            本项目为兴庆校区三维数字孪生个人开源探索作品，非官方出版物。模型与渲染遵循 CC BY 4.0，代码遵循 MIT，地图轮廓源自 OpenStreetMap (ODbL 1.0)。校史图文与历史老照片仅供校史文化学习与视觉对照参考，原权利归西安交通大学档案馆、新闻网及原作者所有。
          </p>
        </details>
      </div>`;
      body.querySelectorAll('[data-diff]').forEach(b => {
        b.onclick = () => { state.difficulty = b.dataset.diff; saveState(state); renderTab(); audio.click(); };
      });
      body.querySelector('#cl-export-save').onclick = () => exportSaveJson(state);
      body.querySelector('#cl-reset-save').onclick = () => {
        if (confirm('确定清空当前所有记忆进度与卡片收集吗？')) {
          state = resetSave();
          modal.remove();
          mode = 'curtain';
          setModalState('curtain');
          renderUI();
        }
      };
    }
  };

  modal.querySelectorAll('.cl-tab').forEach(b => { b.onclick = () => { tab = b.dataset.tab; audio.click(); renderTab(); }; });
  modal.querySelector('#cl-arch-close').onclick = () => { modal.remove(); setModalState(null); };
  renderTab();
}

function openPostcardStudio(initial = {}) {
  setModalState('postcard');
  audio.flip();
  const opts = {
    template: initial.template || (initial.archivePhotoUrl ? 'now-then' : 'blank'),
    format: 'square',
    currentPhotoUrl: initial.currentPhotoUrl || engine.captureFrame(),
    archivePhotoUrl: initial.archivePhotoUrl || '',
    title: initial.title || '西安交通大学 · 兴庆校区',
    year: initial.year || '2026',
    note: '把此刻的光影，留给未来的某一天。',
    credit: initial.credit || '兴庆校区三维数字孪生',
    stickerId: state.stickers[0] || 'st-1896',
  };

  const modal = document.createElement('div');
  modal.className = 'cl-modal-backdrop';
  modal.innerHTML = `
    <div class="cl-sheet">
      <div class="cl-sheet-head">
        <div class="cl-sheet-title">明信片暗房 · Darkroom Studio</div>
        <div style="display:flex;gap:8px;">
          <button class="cl-btn-primary" id="cl-pc-download" style="padding:8px 18px;font-size:13px;">下载高清 PNG</button>
          <button class="cl-pill" id="cl-pc-close">关闭 <kbd>Esc</kbd></button>
        </div>
      </div>
      <div class="cl-studio">
        <div class="cl-studio-col">
          <div style="font-size:12px;color:var(--cl-brass);font-family:var(--cl-mono);">TEMPLATE · 版式</div>
          ${POSTCARD_TEMPLATES.map(t => `<button class="cl-choice-chip ${opts.template === t.id ? 'is-active' : ''}" data-tpl="${t.id}"><strong>${t.name}</strong><div style="font-size:11px;color:var(--cl-muted);margin-top:2px;">${t.desc}</div></button>`).join('')}
          <div style="font-size:12px;color:var(--cl-brass);font-family:var(--cl-mono);margin-top:6px;">FORMAT · 尺寸</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
            <button class="cl-choice-chip is-active" data-fmt="square">方版 1080×1350</button>
            <button class="cl-choice-chip" data-fmt="tall">竖版 1080×1920</button>
          </div>
        </div>
        <div class="cl-studio-preview"><canvas id="cl-pc-canvas"></canvas></div>
        <div class="cl-studio-col" style="border-right:none;border-left:1px solid rgba(242,234,220,0.08);">
          <div style="font-size:12px;color:var(--cl-brass);font-family:var(--cl-mono);">CAPTION · 标题与寄语</div>
          <input class="cl-input" id="cl-pc-title" value="${opts.title}" maxlength="26" placeholder="标题">
          <textarea class="cl-input" id="cl-pc-note" rows="3" maxlength="44" placeholder="写下一句记忆（最多44字）">${opts.note}</textarea>
          <div style="font-size:12px;color:var(--cl-brass);font-family:var(--cl-mono);margin-top:6px;">STAMP · 印章</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">
            ${STICKER_CATALOG.filter(s => state.stickers.includes(s.id)).map(s =>
              `<button class="cl-choice-chip ${opts.stickerId === s.id ? 'is-active' : ''}" data-st="${s.id}">${s.label}</button>`
            ).join('')}
          </div>
          <button class="cl-btn-ghost" id="cl-pc-reshoot" style="margin-top:auto;">重新截取当前 3D 画面</button>
        </div>
      </div>
    </div>
  `;
  root.appendChild(modal);

  const canvas = modal.querySelector('#cl-pc-canvas');
  let latestDataUrl = '';
  const redraw = async () => { latestDataUrl = await renderPostcardCanvas(canvas, opts); };
  redraw();

  modal.querySelectorAll('[data-tpl]').forEach(b => {
    b.onclick = () => { opts.template = b.dataset.tpl; modal.querySelectorAll('[data-tpl]').forEach(x => x.classList.toggle('is-active', x === b)); audio.click(); redraw(); };
  });
  modal.querySelectorAll('[data-fmt]').forEach(b => {
    b.onclick = () => { opts.format = b.dataset.fmt; modal.querySelectorAll('[data-fmt]').forEach(x => x.classList.toggle('is-active', x === b)); audio.click(); redraw(); };
  });
  modal.querySelectorAll('[data-st]').forEach(b => {
    b.onclick = () => { opts.stickerId = b.dataset.st; modal.querySelectorAll('[data-st]').forEach(x => x.classList.toggle('is-active', x === b)); audio.dialTick(); redraw(); };
  });
  modal.querySelector('#cl-pc-title').oninput = e => { opts.title = e.target.value; redraw(); };
  modal.querySelector('#cl-pc-note').oninput = e => { opts.note = e.target.value; redraw(); };
  modal.querySelector('#cl-pc-reshoot').onclick = () => { opts.currentPhotoUrl = engine.captureFrame(); audio.shutter(); redraw(); };
  modal.querySelector('#cl-pc-download').onclick = async () => {
    await redraw();
    const a = document.createElement('a');
    a.download = `chronolens-xjtu-${todayKey()}.png`;
    a.href = latestDataUrl;
    a.click();
    state.postcardCount = (state.postcardCount || 0) + 1;
    state.inspiration = Math.min(state.maxInspiration, state.inspiration + 1);
    saveState(state);
    audio.stamp();
    engine.toast('明信片已冲洗保存！灵感 +1', 2600);
  };
  modal.querySelector('#cl-pc-close').onclick = () => { modal.remove(); setModalState(null); };
}

function renderUI() {
  if (!content || !active) return;
  const nextRec = activePuzzle || getNextRecommendedPuzzle();
  const doneCount = countCompleted();
  const totalCount = content.puzzles.length;

  let html = `<div class="cl-vignette"></div>`;

  // 1. AAA Cinema Title Curtain (vertical menu rail over live 3D campus)
  if (mode === 'curtain') {
    html += `
      <section class="cl-curtain">
        <div class="cl-curtain-top">
          <span>XJTU · XINGQING CAMPUS ARCHIVE</span>
          <span>1896 — 2026 · 130TH</span>
        </div>
        <div class="cl-curtain-hero">
          <div class="cl-eyebrow">CHRONOLENS · 校园摄影考古</div>
          <h1 class="cl-title-main">时 镜</h1>
          <p class="cl-title-sub">把一张照片，放回它发生的地方。</p>
          <p class="cl-title-desc">
            百卅校庆之后，校史馆整理出一卷没有标签的旧底片。拿起时镜，在实时三维兴庆校区中寻找拍摄机位、对齐焦距与时光，冲洗出沉睡在建筑里的百年故事。
          </p>
          <nav class="cl-aaa-menu" aria-label="主菜单">
            <button class="cl-aaa-item is-primary" id="cl-start-game">${doneCount > 0 ? `继续修复` : '开启第一卷底片'}<small>${doneCount}/${totalCount}</small></button>
            <button class="cl-aaa-item" id="cl-curtain-explore">自由漫步校园<small>EXPLORE</small></button>
            <button class="cl-aaa-item" id="cl-curtain-map">时空地图<small>MAP</small></button>
            <button class="cl-aaa-item" id="cl-curtain-archive">记忆馆与支线<small>ARCHIVE</small></button>
            <button class="cl-aaa-item" id="cl-curtain-daily">今日画面<small>DAILY</small></button>
            <button class="cl-aaa-item" id="cl-curtain-settings">画面与性能<small>GRAPHICS</small></button>
            <button class="cl-aaa-item" id="cl-return-tour">返回兴庆漫游<small>TOUR</small></button>
          </nav>
        </div>
        <div class="cl-curtain-foot">
          <div class="cl-curtain-stats">ARCHIVE ${doneCount}/${totalCount} · STARS ${totalStars()} · SIDE ${state.completedSideQuests.length}/${(content.sideQuests || []).length} · INSPIRATION ${state.inspiration}/${state.maxInspiration}</div>
        </div>
      </section>
    `;
    root.innerHTML = html;
    root.querySelector('#cl-start-game').onclick = () => enterPuzzle(getNextRecommendedPuzzle(), { fly: true });
    root.querySelector('#cl-curtain-explore').onclick = () => exitToExplore();
    root.querySelector('#cl-return-tour').onclick = () => deactivateChronoLens();
    root.querySelector('#cl-curtain-map').onclick = () => { exitToExplore(); openMapModal(); };
    root.querySelector('#cl-curtain-archive').onclick = () => { exitToExplore(); openArchiveModal('cards'); };
    root.querySelector('#cl-curtain-daily').onclick = () => { exitToExplore(); openArchiveModal('daily'); };
    root.querySelector('#cl-curtain-settings').onclick = () => engine?.openSettings();
    return;
  }

  // 2. Top Minimal Game HUD + Diegetic Compass
  html += `
    <div class="cl-compass" id="cl-compass">
      <span>方位</span>
      <span class="cl-compass-bearing" id="cl-compass-text">定位中…</span>
    </div>
    <div class="cl-hud-top">
      <div class="cl-mission-badge" id="cl-mission-btn" title="点击打开时空地图或切换记忆任务">
        <div class="cl-mission-icon">${mode === 'viewfinder' ? '◎' : mode === 'free-photo' ? '✦' : '镜'}</div>
        <div class="cl-mission-meta">
          <span class="cl-mission-kicker">${mode === 'free-photo' ? 'FREE PHOTO · 自由取景' : chaptersMap.get(nextRec?.chapter)?.title || '兴庆校区'}</span>
          <span class="cl-mission-title">${mode === 'free-photo' ? '空白底片 · 记录此刻交大' : nextRec?.title || '自由探索'}</span>
          <span class="cl-mission-sub">${mode === 'viewfinder' ? '点击画布锁定视角 · 左键/Enter 快门 · 右键释放鼠标' : `已冲洗 ${doneCount}/${totalCount} · 点击切换地图`}</span>
        </div>
      </div>

      <div class="cl-hud-tools">
        <span class="cl-perf-pill" id="cl-fps-badge">-- FPS</span>
        <span class="cl-inspiration-pill" title="灵感可用于提示，完成底片或在补给点小憩获得">✦ 灵感 ${state.inspiration}/${state.maxInspiration}</span>
        <button class="cl-pill" id="cl-btn-map">地图 <kbd>M</kbd></button>
        <button class="cl-pill" id="cl-btn-archive">记忆馆 <kbd>J</kbd></button>
        <button class="cl-pill is-brass" id="cl-btn-free">${mode === 'free-photo' ? '退出拍摄' : '自由拍摄'}</button>
        <button class="cl-pill" id="cl-btn-settings" title="画质与性能设置">画质</button>
        <button class="cl-pill" id="cl-btn-tour" title="无缝返回兴庆漫游（无需重新加载）">返回漫游</button>
      </div>
    </div>
  `;

  // 3. Explore Mode
  if (mode === 'explore') {
    html += `<div class="cl-world-markers" id="cl-world-markers"></div>`;
    html += `<div id="cl-interact-slot"></div>`;
    html += `
      <div class="cl-atmo-bar">
        ${ATMOSPHERES.map(a => `<button class="cl-atmo-btn ${state.atmosphere === a.id ? 'is-active' : ''}" data-atmo="${a.id}">${a.label}</button>`).join('')}
      </div>
      <div class="cl-explore-dock">
        <button class="cl-btn-primary" id="cl-resume-puzzle" style="padding:10px 20px;font-size:14px;">前往下一帧：${nextRec?.title?.split('·')[1]?.trim() || '继续'}</button>
      </div>
    `;
  }

  // 4. Optical Viewfinder (A / B / Free Photo)
  if (mode === 'viewfinder' || mode === 'free-photo') {
    const isA = mode === 'viewfinder' && activePuzzle?.type === 'A';
    const isB = mode === 'viewfinder' && activePuzzle?.type === 'B';
    const targetImg = activePuzzle?.target?.image || '';
    const hintText = hintLevel > 0 && activePuzzle?.hints?.[hintLevel - 1]
      ? `线索：${activePuzzle.hints[Math.min(hintLevel - 1, activePuzzle.hints.length - 1)]}`
      : '';

    html += `
      <div class="cl-viewfinder">
        <div class="cl-vf-frame" id="cl-vf-frame">
          <div class="cl-vf-telemetry">
            <span id="cl-vf-lens">50mm · f/2.8</span>
            <span>${mode === 'free-photo' ? 'FREE CAPTURE · 2026' : isA ? 'A · 旧影叠合' : 'B · 今景寻位'}</span>
            <span id="cl-vf-score">${mode === 'free-photo' ? 'READY' : '寻找机位…'}</span>
          </div>
          ${isA && targetImg ? `<img class="cl-vf-overlay-img ${edgeGuide ? 'is-edge-guide' : ''}" id="cl-vf-overlay" src="${targetImg}" style="opacity:${overlayOpacity}">` : ''}
          <div class="cl-vf-grid"></div>
          <div class="cl-focus-ring" id="cl-focus-ring"></div>
          <div class="cl-vf-whisper" id="cl-vf-whisper">${hintText || (mode === 'free-photo' ? '自由构图 · 左键 / Enter / Space 拍摄明信片' : '移动并旋转镜头，让眼前建筑与旧影重合')}</div>
          <span class="cl-vf-corner tl"></span><span class="cl-vf-corner tr"></span>
          <span class="cl-vf-corner bl"></span><span class="cl-vf-corner br"></span>
        </div>
      </div>

      ${(isB || isA) && targetImg ? `
        <div class="cl-ref-pip">
          <img src="${activePuzzle.target?.thumb || targetImg}" alt="参考底片">
          <div class="cl-ref-pip-cap">
            <span>${activePuzzle.target?.year || ''} 底片参考</span>
            <span>${isA ? '叠合' : '寻位'}</span>
          </div>
        </div>
      ` : ''}

      <div class="cl-vf-hotkeys">
        <span><kbd>左键</kbd><kbd>Enter</kbd>快门</span>
        <span><kbd>滚轮</kbd>变焦</span>
        ${isA ? `<span><kbd>[</kbd><kbd>]</kbd>旧影透明度</span><span><kbd>X</kbd>线稿</span>` : ''}
        ${mode === 'viewfinder' ? `<span><kbd>H</kbd>提示</span>` : ''}
        <span><kbd>右键</kbd><kbd>Tab</kbd>切换鼠标</span>
        <span><kbd>Esc</kbd>退出</span>
      </div>

      <div class="cl-vf-controls">
        ${isA ? `
          <div class="cl-dial-group">
            <span>旧影</span>
            <input type="range" id="cl-opacity-slider" min="0" max="0.82" step="0.02" value="${overlayOpacity}">
          </div>
          <button class="cl-pill ${edgeGuide ? 'is-brass' : ''}" id="cl-btn-edge" title="线稿辅助 (X)">线稿</button>
        ` : ''}
        ${mode === 'free-photo' ? `
          <div style="display:flex;gap:3px;">
            ${ATMOSPHERES.map(a => `<button class="cl-atmo-btn ${state.atmosphere === a.id ? 'is-active' : ''}" data-atmo="${a.id}">${a.label}</button>`).join('')}
          </div>
        ` : ''}
        <button class="cl-shutter-btn" id="cl-shutter-btn" title="按下快门 (左键 / Enter / Space)">快门</button>
        ${mode === 'viewfinder' ? `
          <button class="cl-pill" id="cl-btn-hint">提示 (${hintLevel >= 2 ? '2' : '1'}灵感)</button>
          <button class="cl-pill" id="cl-btn-watch" title="直接观看史料故事（不计星级）">观看</button>
        ` : ''}
        <button class="cl-pill" id="cl-btn-exit-vf">退出</button>
      </div>
    `;
  }

  // 5. C-Type Era Dial
  if (mode === 'era' && activePuzzle) {
    html += `
      <div class="cl-era-stage">
        <div class="cl-era-card">
          <div class="cl-era-photo-wrap"><img src="${activePuzzle.target?.image || ''}" alt="${activePuzzle.title}"></div>
          <div class="cl-era-body">
            <div>
              <div style="font-family:var(--cl-mono);font-size:11px;color:var(--cl-brass);letter-spacing:0.16em;">C · 时间切片 · ERA DIAL</div>
              <h2 class="cl-folio-title" style="margin:8px 0 12px;">${activePuzzle.title}</h2>
              <p style="font-size:13px;line-height:1.8;color:var(--cl-muted);margin:0;">
                该处建筑已随时代更迭。请仔细端详老照片中的环境线索，转动年代拨盘，将其放回正确的时间切片：
              </p>
              ${hintLevel > 0 ? `<p style="font-size:12px;color:var(--cl-brass);margin:10px 0 0;">线索：${activePuzzle.hints?.[Math.min(hintLevel - 1, activePuzzle.hints.length - 1)] || ''}</p>` : ''}
            </div>
            <div class="cl-era-dial-grid">
              ${(activePuzzle.choices || []).map(c => `<button class="cl-era-choice" data-era="${c}">${c}</button>`).join('')}
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <button class="cl-pill" id="cl-era-hint">查看线索</button>
              <button class="cl-pill" id="cl-era-exit">暂先离开</button>
            </div>
          </div>
        </div>
      </div>
    `;
  }

  root.innerHTML = html;

  // Bind controls
  root.querySelector('#cl-mission-btn')?.addEventListener('click', () => openMapModal());
  root.querySelector('#cl-btn-map')?.addEventListener('click', () => openMapModal());
  root.querySelector('#cl-btn-archive')?.addEventListener('click', () => openArchiveModal('cards'));
  root.querySelector('#cl-btn-settings')?.addEventListener('click', () => engine?.openSettings());
  root.querySelector('#cl-btn-tour')?.addEventListener('click', () => deactivateChronoLens());
  root.querySelector('#cl-btn-free')?.addEventListener('click', () => {
    if (mode === 'free-photo') exitToExplore();
    else { activePuzzle = null; mode = 'free-photo'; setModalState(null); audio.flip(); renderUI(); }
  });
  root.querySelectorAll('[data-atmo]').forEach(btn => {
    btn.onclick = () => {
      state.atmosphere = btn.dataset.atmo;
      saveState(state);
      engine?.setAtmospherePreset(state.atmosphere);
      particles.setMode(state.atmosphere);
      audio.dialTick();
      renderUI();
    };
  });
  root.querySelector('#cl-resume-puzzle')?.addEventListener('click', () => enterPuzzle(nextRec, { fly: true }));
  root.querySelector('#cl-opacity-slider')?.addEventListener('input', e => {
    overlayOpacity = Number(e.target.value);
    const img = root.querySelector('#cl-vf-overlay');
    if (img) img.style.opacity = overlayOpacity;
  });
  root.querySelector('#cl-btn-edge')?.addEventListener('click', () => { edgeGuide = !edgeGuide; audio.dialTick(); renderUI(); });
  root.querySelector('#cl-shutter-btn')?.addEventListener('click', handleShutter);
  root.querySelector('#cl-btn-exit-vf')?.addEventListener('click', exitToExplore);
  root.querySelector('#cl-btn-watch')?.addEventListener('click', () => {
    openStoryFolio(activePuzzle, { score: 0, stars: 0, capturedUrl: engine.captureFrame(), isFirst: false });
  });
  root.querySelector('#cl-btn-hint')?.addEventListener('click', useHint);

  root.querySelectorAll('[data-era]').forEach(btn => {
    btn.onclick = () => {
      audio.dialTick();
      if (btn.dataset.era === String(activePuzzle.answer)) {
        audio.stamp();
        triggerFlash();
        completePuzzle(activePuzzle, 100, 3, engine.captureFrame());
      } else {
        btn.classList.add('is-wrong');
        audio.softMiss();
        setTimeout(() => btn.classList.remove('is-wrong'), 400);
        engine.toast('这个年份与照片细节不太吻合，再观察一下线索', 2200);
      }
    };
  });
  root.querySelector('#cl-era-hint')?.addEventListener('click', () => { hintLevel = Math.min(3, hintLevel + 1); renderUI(); });
  root.querySelector('#cl-era-exit')?.addEventListener('click', exitToExplore);
}

function tickGameUI() {
  if (!active) { uiLoopId = 0; return; }
  uiLoopId = requestAnimationFrame(tickGameUI);
  if (!engine || !content || mode === 'curtain' || latestModal) return;

  const now = performance.now();
  if (tickGameUI._last && now - tickGameUI._last < 85) return;
  tickGameUI._last = now;

  const fpsEl = document.getElementById('cl-fps-badge');
  if (fpsEl) {
    const perf = engine.getPerfStats();
    fpsEl.textContent = `${perf.fps} FPS · ${perf.calls} DC`;
  }

  const pose = engine.getPose();
  const targetPuzzle = activePuzzle || getNextRecommendedPuzzle();
  const compassEl = document.getElementById('cl-compass-text');
  if (compassEl && targetPuzzle) {
    const { dir, dist } = formatBearing(pose.position, getPuzzleCoord(targetPuzzle));
    compassEl.textContent = mode === 'free-photo'
      ? `自由取景 · 高度 ${Math.round(pose.position[1])}m`
      : `${targetPuzzle.title.split('·')[1]?.trim() || targetPuzzle.title} · ${dir} ${dist}m`;
  }

  if (mode === 'viewfinder' && activePuzzle) {
    const res = evaluatePose(pose, activePuzzle.solution, { difficulty: state.difficulty, failCount });
    const frame = document.getElementById('cl-vf-frame');
    const ring = document.getElementById('cl-focus-ring');
    const whisper = document.getElementById('cl-vf-whisper');
    const lens = document.getElementById('cl-vf-lens');
    const scoreEl = document.getElementById('cl-vf-score');
    const shutter = document.getElementById('cl-shutter-btn');

    if (lens) lens.textContent = `${fovToFocalMm(pose.fov)}mm · FOV ${Math.round(pose.fov)}°`;
    if (scoreEl) scoreEl.textContent = res.locked ? `LOCK · ${res.score}%` : `契合度 ${res.score}%`;
    if (frame) frame.classList.toggle('is-locked', res.locked);
    if (shutter) shutter.classList.toggle('is-locked', res.locked);
    if (ring) {
      ring.classList.toggle('is-locked', res.locked);
      ring.classList.toggle('is-warm', !res.locked && res.score >= 52);
    }
    if (whisper && hintLevel === 0) whisper.textContent = res.whisper;

    if (res.locked && !wasFocusLocked) { wasFocusLocked = true; audio.focusLock(); }
    else if (!res.locked) wasFocusLocked = false;
  } else if (mode === 'free-photo') {
    const lens = document.getElementById('cl-vf-lens');
    if (lens) lens.textContent = `${fovToFocalMm(pose.fov)}mm · FOV ${Math.round(pose.fov)}°`;
  }

  if (mode === 'explore') {
    const container = document.getElementById('cl-world-markers');
    const promptSlot = document.getElementById('cl-interact-slot');
    if (!container) return;

    const w = window.innerWidth;
    const h = window.innerHeight;
    let closest = null;
    const markers = [];

    for (const p of content.puzzles) {
      const ch = chaptersMap.get(p.chapter);
      if (!isChapterUnlocked(ch, content, state)) continue;
      const pos = getPuzzleCoord(p);
      const proj = engine.projectToScreen([pos[0], pos[1] + 2.2, pos[2]]);
      if (proj.dist < 18 && (!closest || proj.dist < closest.dist)) closest = { kind: 'puzzle', item: p, dist: proj.dist };
      if (!proj.visible || proj.dist > 260) continue;
      const done = Boolean(state.completed[p.id]);
      markers.push(`
        <div class="cl-marker ${done ? 'is-done' : ''}" data-mpid="${p.id}" style="left:${(proj.x * w).toFixed(1)}px;top:${(proj.y * h).toFixed(1)}px;opacity:${Math.max(0.35, 1 - proj.dist / 280).toFixed(2)}">
          <div class="cl-marker-diamond">${done ? '✓' : '◎'}</div>
          <div class="cl-marker-label">${p.title.split('·')[1]?.trim() || p.title}<span class="cl-marker-dist">${Math.round(proj.dist)}m</span></div>
        </div>
      `);
    }

    for (const s of content.supplies) {
      const pos = getSupplyCoord(s);
      const proj = engine.projectToScreen([pos[0], pos[1] + 2.0, pos[2]]);
      if (proj.dist < 16 && (!closest || proj.dist < closest.dist)) closest = { kind: 'supply', item: s, dist: proj.dist };
      if (!proj.visible || proj.dist > 190) continue;
      markers.push(`
        <div class="cl-marker is-supply" data-msid="${s.id}" style="left:${(proj.x * w).toFixed(1)}px;top:${(proj.y * h).toFixed(1)}px;opacity:${Math.max(0.35, 1 - proj.dist / 210).toFixed(2)}">
          <div class="cl-marker-diamond"><span>茶</span></div>
          <div class="cl-marker-label">${s.name}<span class="cl-marker-dist">${Math.round(proj.dist)}m</span></div>
        </div>
      `);
    }

    container.innerHTML = markers.join('');
    container.querySelectorAll('[data-mpid]').forEach(el => {
      el.onclick = () => enterPuzzle(content.puzzles.find(p => p.id === el.dataset.mpid), { fly: true });
    });
    container.querySelectorAll('[data-msid]').forEach(el => {
      el.onclick = () => visitSupply(content.supplies.find(s => s.id === el.dataset.msid));
    });

    nearestInteractable = closest;
    if (promptSlot) {
      if (closest) {
        const label = closest.kind === 'puzzle' ? `拿起底片 · ${closest.item.title}` : `驻足 · ${closest.item.name}`;
        promptSlot.innerHTML = `<button class="cl-interact-prompt" id="cl-interact-btn"><kbd>E</kbd><span>${label}</span></button>`;
        promptSlot.querySelector('#cl-interact-btn').onclick = () => {
          if (closest.kind === 'puzzle') enterPuzzle(closest.item, { fly: false });
          else visitSupply(closest.item);
        };
      } else {
        promptSlot.innerHTML = '';
      }
    }
  }
}

// Unified keyboard shortcuts (work seamlessly both with and without Pointer Lock!)
document.addEventListener('keydown', e => {
  if (!active || !engine || !content) return;
  if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

  if (e.code === 'Escape') {
    if (latestModal) {
      e.preventDefault();
      document.querySelectorAll('.cl-modal-backdrop').forEach(m => m.remove());
      setModalState(null);
      return;
    }
    if (mode === 'viewfinder' || mode === 'free-photo') {
      e.preventDefault();
      if (document.pointerLockElement) document.exitPointerLock();
      exitToExplore();
      return;
    }
    if (mode === 'explore') {
      e.preventDefault();
      mode = 'curtain';
      setModalState('curtain');
      renderUI();
      return;
    }
  }

  if (mode === 'curtain' || latestModal) return;

  // Shutter: Enter or Space in Viewfinder / Free Photo!
  if ((e.code === 'Enter' || e.code === 'Space') && (mode === 'viewfinder' || mode === 'free-photo')) {
    e.preventDefault();
    if (!e.repeat) handleShutter();
    return;
  }
  // Toggle Pointer Lock / Free Cursor with Tab
  if (e.code === 'Tab' && (mode === 'viewfinder' || mode === 'free-photo' || mode === 'explore')) {
    e.preventDefault();
    engine.togglePointerLock();
    return;
  }
  // Adjust overlay opacity with [ and ]
  if ((e.code === 'BracketLeft' || e.code === 'BracketRight') && mode === 'viewfinder' && activePuzzle?.type === 'A') {
    e.preventDefault();
    overlayOpacity = Math.max(0, Math.min(0.82, overlayOpacity + (e.code === 'BracketRight' ? 0.1 : -0.1)));
    const img = document.getElementById('cl-vf-overlay');
    const slider = document.getElementById('cl-opacity-slider');
    if (img) img.style.opacity = overlayOpacity;
    if (slider) slider.value = overlayOpacity;
    audio.dialTick();
    return;
  }
  if (e.code === 'KeyX' && mode === 'viewfinder' && activePuzzle?.type === 'A') {
    edgeGuide = !edgeGuide;
    audio.dialTick();
    renderUI();
    return;
  }
  if (e.code === 'KeyH' && mode === 'viewfinder') {
    e.preventDefault();
    useHint();
    return;
  }
  if (e.code === 'KeyE' && mode === 'explore' && nearestInteractable) {
    e.preventDefault();
    if (nearestInteractable.kind === 'puzzle') enterPuzzle(nearestInteractable.item, { fly: false });
    else visitSupply(nearestInteractable.item);
    return;
  }
  if (e.code === 'KeyM') { e.preventDefault(); openMapModal(); return; }
  if (e.code === 'KeyJ') { e.preventDefault(); openArchiveModal('cards'); return; }
  if (e.code === 'KeyP') {
    e.preventDefault();
    activePuzzle = null;
    mode = 'free-photo';
    setModalState(null);
    renderUI();
  }
});

async function ensureContentLoaded() {
  if (content) return content;
  if (!contentLoading) {
    contentLoading = Promise.all([
      fetch('./game/content/game-content.json').then(r => r.json()),
      fetch('./game/content/sources.json').then(r => r.json()),
    ]).then(([c, s]) => {
      content = c;
      sourcesMap = new Map((s.sources || s || []).map(x => [x.id, x]));
      placesMap = new Map((content.places || []).map(p => [p.id, p]));
      chaptersMap = new Map((content.chapters || []).map(ch => [ch.id, ch]));
      return content;
    });
  }
  return contentLoading;
}

export async function activateChronoLens({ deepPuzzle = null, deepSpot = null } = {}) {
  if (!engine) return;
  await ensureContentLoaded();
  active = true;
  engine.setChronoLensActive(true);
  engine.setAtmospherePreset(state.atmosphere || 'day');
  particles.setEnabled(state.particlesEnabled !== false);
  particles.setMode(state.atmosphere || 'day');
  root.hidden = false;

  if (deepPuzzle) {
    const p = content.puzzles.find(x => x.id === deepPuzzle);
    if (p) { enterPuzzle(p, { fly: true }); if (!uiLoopId) tickGameUI(); return; }
  }
  if (deepSpot) {
    const p = content.puzzles.find(x => x.location === deepSpot);
    if (p) {
      if (!state.trailVisited.includes(deepSpot)) { state.trailVisited.push(deepSpot); saveState(state); }
      enterPuzzle(p, { fly: true });
      if (!uiLoopId) tickGameUI();
      return;
    }
  }

  mode = 'curtain';
  setModalState('curtain');
  renderUI();
  if (!uiLoopId) tickGameUI();
}

export function deactivateChronoLens() {
  active = false;
  latestModal = null;
  if (uiLoopId) { cancelAnimationFrame(uiLoopId); uiLoopId = 0; }
  root.hidden = true;
  root.innerHTML = '';
  particles.setMode('none');
  engine?.setAtmospherePreset('day');
  engine?.setChronoLensActive(false);
  engine?.toast('已切换回兴庆校区自由漫游', 1800);
}

window.enterChronoLens = activateChronoLens;
window.exitChronoLens = deactivateChronoLens;

function onEngineReady(tourEngine) {
  engine = tourEngine;
  document.getElementById('btn-enter-chronolens')?.addEventListener('click', () => activateChronoLens());

  const params = new URLSearchParams(location.search);
  const wantGame = params.get('mode') === 'game' || params.has('puzzle') || params.has('spot') || window.__CHRONOLENS_MODE;
  if (wantGame) {
    activateChronoLens({ deepPuzzle: params.get('puzzle'), deepSpot: params.get('spot') });
  }
}

if (window.libraryTour) onEngineReady(window.libraryTour);
else window.addEventListener('libraryTourReady', e => onEngineReady(e.detail), { once: true });
