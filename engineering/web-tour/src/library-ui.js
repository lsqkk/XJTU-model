import { CAMPUS_LABELS, createBlueprintLoader, createFullMap, createMinimap } from './library-blueprint.js';
import { createMenuAudio } from './library-audio.js';
import { applyPreset, PRESET_DEFINITIONS } from './quality.js';

const STAGE_ORDER = ['download', 'parse', 'textures', 'render'];
const STAGE_INDEX = Object.fromEntries(STAGE_ORDER.map((id, idx) => [id, idx]));

const GUIDE_CATALOG = [
  { id: 'campus-overview', name: '校园总览', tag: '鸟瞰', campus: true, compare: true, desc: '从东南高空俯瞰兴庆校区全轴、主楼群、田径场与北侧兴庆湖。' },
  { id: 'south-gate', name: '南门', tag: '入口', campus: true, compare: true, desc: '思源南广场、标准毛体校名墙与弧形绿化看台。' },
  { id: 'main-hall', name: '主楼 E 座', tag: '地标', campus: true, compare: true, desc: '文治路跨路平台、主楼南庭天窗与立面幕墙阴影层次。' },
  { id: 'north-axis', name: '北轴 · 腾飞塔', tag: '中轴', campus: true, compare: true, desc: '腾飞塔前池、石阶广场与两侧垂柳林荫层次。' },
  { id: 'entrance', name: '图书馆南馆', tag: '核心', campus: false, compare: false, desc: '四大发明广场北端台阶与钱学森图书馆南馆门楣。' },
  { id: 'north', name: '图书馆北馆', tag: '核心', campus: false, compare: true, desc: '竖纹石材立柱、红框玻璃幕墙与“图书馆”题字。' },
  { id: 'interior', name: '北馆门厅', tag: '室内', campus: false, compare: true, desc: '井字梁天光、浮雕墙、闸机通道与二层通廊。' },
  { id: 'exterior', name: '图书馆外景', tag: '鸟瞰', campus: false, compare: true, desc: '错落退台、屋顶绿化与周边城市天际线。' },
  { id: 'roof', name: '屋面花园', tag: '近景', campus: false, compare: true, desc: '草坪植被细节、弧形天桥与四大发明广场台阶。' },
  { id: 'ground', name: '天桥地面', tag: '步行', campus: false, compare: true, desc: '近人尺度仰视环形天桥、幕墙反射与林下光影。' },
];

export function createTourUI({
  campusScope,
  capture,
  getSettings,
  onSettingsChange,
  onResetSettings,
  getHardware,
  getCameraState,
  onSelectLandmark,
  onResetPosition,
  onGoHome,
  onJumpPoint,
  onScreenshot,
  onShareLink,
  onToggleFullscreen,
  onCompare,
  onCloseCompare,
  onResumeWalk,
}) {
  const loaderEl = document.getElementById('loader');
  const loaderCanvas = document.getElementById('loader-canvas');
  const loaderStatus = document.getElementById('loader-status');
  const loaderDetail = document.getElementById('loader-detail');
  const loaderBar = document.getElementById('loader-bar-fill');
  const loaderSteps = [...document.querySelectorAll('#loader-stages span')];

  const hubDialog = document.getElementById('hub-dialog');
  const compareDialog = document.getElementById('comparison');
  const resumeOverlay = document.getElementById('resume-overlay');
  const toastEl = document.getElementById('toast');
  const statsEl = document.getElementById('stats-pill');
  const fpsValEl = document.getElementById('fps-val');
  const drawValEl = document.getElementById('draw-val');
  const tileValEl = document.getElementById('tile-val');
  const hubFpsEl = document.getElementById('hub-fps');
  const hubTilesEl = document.getElementById('hub-tiles');
  const altEl = document.getElementById('altitude-pill');

  const minimapCard = document.getElementById('minimap-card');
  const minimapCanvas = document.getElementById('minimap-canvas');
  const minimapDistEl = document.getElementById('minimap-dist');
  const minimapFpsEl = document.getElementById('minimap-fps');
  const minimapTargetEl = document.getElementById('minimap-target');
  const fullmapCanvas = document.getElementById('fullmap-canvas');
  const guideGrid = document.getElementById('guide-grid');

  const streamPill = document.getElementById('stream-status');
  const splitBox = document.getElementById('compare-split');
  const splitOverlay = document.getElementById('compare-overlay');
  const splitHandle = document.getElementById('compare-handle');
  const comparePair = document.getElementById('compare-pair');
  const gpuLabel = document.getElementById('settings-gpu');
  const liveFpsLabel = document.getElementById('settings-fps');

  const audio = createMenuAudio(() => Boolean(getSettings().menuSound));
  const hubOrder = campusScope ? ['map', 'guide', 'settings', 'keys'] : ['guide', 'settings', 'keys'];
  let activeTab = 'settings';
  let latestMapPayload = null;
  let toastTimer = 0;

  let blueprintLoader = null;
  if (loaderEl && !capture && loaderCanvas) {
    blueprintLoader = createBlueprintLoader(loaderCanvas);
  } else if (loaderEl) {
    loaderEl.hidden = true;
    loaderEl.classList.add('is-done');
  }

  const minimap = minimapCanvas
    ? createMinimap(minimapCanvas, {
        onSelectLandmark: () => openHub('map'),
        onJumpPoint: () => openHub('map'),
      })
    : null;

  const fullmap = fullmapCanvas
    ? createFullMap(fullmapCanvas, {
        onSelectLandmark: id => {
          audio.teleport();
          closeHub();
          onSelectLandmark?.(id);
        },
        onJumpPoint: (wx, wz) => {
          audio.teleport();
          closeHub();
          onJumpPoint?.(wx, wz);
        },
      })
    : null;

  function setLoader(stage, progress01, text, detail = '') {
    if (!loaderEl || capture) return;
    const pct = Math.max(0, Math.min(100, Math.round(progress01 * 100)));
    if (loaderBar) loaderBar.style.width = `${pct}%`;
    if (loaderStatus && text) loaderStatus.textContent = text;
    if (loaderDetail) loaderDetail.textContent = detail || `${pct}%`;
    blueprintLoader?.setProgress(progress01);
    const activeIdx = STAGE_INDEX[stage] ?? 0;
    loaderSteps.forEach((el, idx) => {
      el.classList.toggle('is-active', idx === activeIdx);
      el.classList.toggle('is-done', idx < activeIdx);
    });
  }

  function finishLoader() {
    if (!loaderEl) return;
    setLoader('render', 1, campusScope ? '兴庆校区已就绪' : '钱学森图书馆已就绪', '100%');
    setTimeout(() => {
      loaderEl.classList.add('is-done');
      setTimeout(() => {
        blueprintLoader?.stop();
        loaderEl.hidden = true;
      }, 520);
    }, 180);
  }

  function failLoader(message) {
    if (!loaderEl) return;
    loaderEl.classList.add('is-error');
    if (loaderStatus) loaderStatus.textContent = '加载遇到问题';
    if (loaderDetail) loaderDetail.textContent = message;
  }

  function toast(message, ms = 2400) {
    if (!toastEl || !message) return;
    toastEl.textContent = message;
    toastEl.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('is-visible'), ms);
  }

  function setStreamStatus(text) {
    if (!streamPill) return;
    streamPill.textContent = text || '';
    streamPill.hidden = !text;
  }

  function showResumeStrip(visible) {
    if (!resumeOverlay || capture) return;
    resumeOverlay.hidden = !visible || hasOpenModal();
  }

  function updateStats({ fps, triangles, calls, loaded, total, mode, altitude, speed }) {
    const s = getSettings();
    const f = Math.round(fps || 0);
    if (statsEl) {
      statsEl.hidden = !s.showStats || capture;
      if (fpsValEl) {
        fpsValEl.textContent = `${f} FPS`;
        fpsValEl.dataset.tier = f >= 45 ? 'good' : f >= 25 ? 'mid' : 'low';
      }
      if (drawValEl) {
        const k = triangles >= 1e6 ? `${(triangles / 1e6).toFixed(1)}M` : `${Math.round((triangles || 0) / 1e3)}K`;
        drawValEl.textContent = `${calls || 0} DC · ${k} 三角`;
      }
      if (tileValEl) {
        tileValEl.hidden = !campusScope;
        tileValEl.textContent = campusScope ? `区块 ${loaded || 0}/${total || 0}` : '';
      }
    }
    if (liveFpsLabel) liveFpsLabel.textContent = `${f} FPS`;
    if (hubFpsEl) hubFpsEl.textContent = `${f} FPS`;
    if (hubTilesEl) hubTilesEl.textContent = campusScope ? `· 区块 ${loaded || 0}/${total || 0}` : '';
    if (minimapFpsEl) {
      minimapFpsEl.textContent = `${f} FPS`;
      minimapFpsEl.style.color = f >= 45 ? '#68d391' : f >= 25 ? '#f6c453' : '#ff7a8a';
    }
    if (altEl) {
      const flying = mode === 'flight' || mode === 'landing';
      altEl.hidden = !flying || capture || hasOpenModal();
      if (flying) {
        altEl.textContent = `${mode === 'landing' ? '正在降落' : '飞行模式'} · 高度 ${Math.max(0, altitude).toFixed(1)} m · ${(speed || 0).toFixed(1)} m/s`;
      }
    }
  }

  const GUIDE_CAMERAS = GUIDE_CATALOG.filter(item => campusScope || !item.campus);
  function buildGuideCards() {
    if (!guideGrid) return;
    const camState = getCameraState?.();
    const pos = camState?.position;
    const cur = camState?.currentCamera;
    const allowedReview = camState?.reviewCameras || (campusScope ? ['campus-overview', 'south-gate', 'main-hall', 'north-axis'] : ['north', 'interior', 'exterior', 'roof', 'ground']);
    guideGrid.innerHTML = '';
    for (const item of GUIDE_CAMERAS) {
      const canCompare = item.compare && allowedReview.includes(item.id);
      const meta = camState?.cameras?.[item.id];
      let distText = '';
      if (pos && meta?.matrix) {
        const mx = meta.matrix[0][3], my = meta.matrix[1][3], mz = meta.matrix[2][3];
        const d = Math.hypot(mx - pos.x, my - pos.y, mz - pos.z);
        distText = d < 10 ? '当前位置' : `${Math.round(d)} m`;
      }
      const card = document.createElement('article');
      card.className = 'guide-card' + (item.id === cur ? ' is-current' : '');
      card.innerHTML = `
        <div class="guide-card-top">
          <span class="guide-tag">${item.tag}</span>
          <span class="guide-dist">${distText}</span>
        </div>
        <strong>${item.name}</strong>
        <p>${item.desc}</p>
        <div class="guide-card-actions">
          <button type="button" class="btn-go" data-go="${item.id}">前往</button>
          ${canCompare ? `<button type="button" class="btn-cmp" data-cmp="${item.id}">对照</button>` : ''}
        </div>
      `;
      card.querySelector('[data-go]')?.addEventListener('click', () => {
        audio.teleport();
        closeHub();
        onSelectLandmark?.(item.id);
      });
      card.querySelector('[data-cmp]')?.addEventListener('click', () => {
        audio.click();
        closeHub();
        onSelectLandmark?.(item.id, { instant: true });
        setTimeout(() => onCompare?.(item.id), 90);
      });
      guideGrid.append(card);
    }
  }

  function syncSettingsUI() {
    const s = getSettings();
    const hw = getHardware?.();
    if (gpuLabel && hw) {
      const tierText = PRESET_DEFINITIONS[hw.tier]?.label || hw.tier;
      gpuLabel.textContent = `${hw.gpuName.slice(0, 32)} · 推荐「${tierText}」`;
    }
    document.querySelectorAll('[data-range]').forEach(input => {
      const key = input.dataset.range;
      input.value = String(s[key]);
      const min = Number(input.min || 0), max = Number(input.max || 100);
      input.style.setProperty('--pct', `${(((Number(s[key]) - min) / Math.max(1, max - min)) * 100).toFixed(1)}%`);
      const badge = document.querySelector(`[data-range-val="${key}"]`);
      if (badge) {
        if (key === 'fov') badge.textContent = `${s[key]}°`;
        else if (key === 'renderScale') badge.textContent = `${Math.round(Number(s[key]) * 100)}%`;
        else badge.textContent = `${s[key]}%`;
      }
    });
    document.querySelectorAll('[data-seg]').forEach(group => {
      const key = group.dataset.seg;
      const val = String(s[key]);
      group.querySelectorAll('button').forEach(btn => {
        const active = btn.dataset.val === val;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-pressed', String(active));
      });
    });
    document.querySelectorAll('[data-toggle]').forEach(input => {
      input.checked = Boolean(s[input.dataset.toggle]);
    });
    if (minimapCard) minimapCard.hidden = !s.showMinimap || !campusScope || capture;
    if (statsEl) statsEl.hidden = !s.showStats || capture;
  }

  function selectHubTab(tabId) {
    if (!hubOrder.includes(tabId)) tabId = hubOrder[0];
    activeTab = tabId;
    document.querySelectorAll('[data-hub-tab]').forEach(btn => {
      const active = btn.dataset.hubTab === tabId;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-selected', String(active));
    });
    document.querySelectorAll('[data-hub-panel]').forEach(panel => {
      panel.hidden = panel.dataset.hubPanel !== tabId;
    });
    if (tabId === 'guide') buildGuideCards();
    if (tabId === 'map' && latestMapPayload) {
      requestAnimationFrame(() => fullmap?.draw(latestMapPayload));
    }
    if (tabId === 'settings') syncSettingsUI();
  }

  function openHub(tabId = activeTab) {
    if (!hubDialog) return;
    if (document.pointerLockElement) document.exitPointerLock();
    showResumeStrip(false);
    syncSettingsUI();
    selectHubTab(tabId);
    if (!hubDialog.open) {
      audio.open();
      hubDialog.showModal();
      document.getElementById('hub-close')?.blur();
    }
  }

  function closeHub() {
    if (!hubDialog?.open) return;
    audio.close();
    hubDialog.close();
  }

  function cycleHubTab(delta) {
    if (!hubDialog?.open) return;
    const idx = hubOrder.indexOf(activeTab);
    const next = hubOrder[(idx + delta + hubOrder.length) % hubOrder.length];
    audio.tab();
    selectHubTab(next);
  }

  function hasOpenModal() {
    return Boolean(hubDialog?.open || compareDialog?.open);
  }

  // Bind hub tab buttons
  document.querySelectorAll('[data-hub-tab]').forEach(btn => {
    btn.addEventListener('click', () => {
      audio.tab();
      selectHubTab(btn.dataset.hubTab);
    });
  });

  // Bind sliders
  document.querySelectorAll('[data-range]').forEach(input => {
    input.addEventListener('input', () => {
      const key = input.dataset.range;
      const next = { ...getSettings(), [key]: Number(input.value) };
      if (key === 'renderScale') next.preset = 'custom';
      onSettingsChange?.(next, key);
      syncSettingsUI();
    });
  });

  // Bind segmented selectors
  document.querySelectorAll('[data-seg]').forEach(group => {
    const key = group.dataset.seg;
    group.querySelectorAll('button').forEach(btn => {
      btn.addEventListener('click', () => {
        audio.click();
        const raw = btn.dataset.val;
        const val = ['fpsLimit', 'renderScale'].includes(key) ? Number(raw) : raw;
        let next;
        if (key === 'preset') {
          next = applyPreset(getSettings(), String(val));
          toast(val === 'auto' ? '已启用自动画质与实时帧率自适应' : `已切换至「${PRESET_DEFINITIONS[val]?.label || val}」画质`);
        } else {
          next = { ...getSettings(), [key]: val };
          if (['renderScale', 'shadows', 'vegetation', 'ground', 'ao', 'atmosphere', 'reflections', 'aa'].includes(key)) {
            next.preset = 'custom';
          }
        }
        onSettingsChange?.(next, key);
        syncSettingsUI();
      });
    });
  });

  // Bind switches
  document.querySelectorAll('[data-toggle]').forEach(input => {
    input.addEventListener('change', () => {
      const key = input.dataset.toggle;
      onSettingsChange?.({ ...getSettings(), [key]: input.checked }, key);
      if (input.checked) audio.toggleOn();
      else audio.toggleOff();
      syncSettingsUI();
    });
  });

  // Bind top/bottom controls & hub shortcuts
  document.getElementById('btn-settings')?.addEventListener('click', () => openHub('settings'));
  document.getElementById('btn-hub-map')?.addEventListener('click', () => openHub('map'));
  document.getElementById('btn-hub-guide')?.addEventListener('click', () => openHub('guide'));
  document.getElementById('btn-hub-keys')?.addEventListener('click', () => openHub('keys'));
  document.getElementById('hub-close')?.addEventListener('click', closeHub);
  document.getElementById('minimap-card')?.addEventListener('click', () => openHub('map'));

  document.getElementById('map-btn-center')?.addEventListener('click', () => {
    audio.click();
    fullmap?.centerOn(latestMapPayload?.cameraPos);
  });
  document.getElementById('map-btn-reset')?.addEventListener('click', () => {
    audio.click();
    fullmap?.resetView();
  });
  document.getElementById('map-btn-close')?.addEventListener('click', closeHub);

  document.getElementById('settings-reset')?.addEventListener('click', () => {
    audio.click();
    onResetSettings?.();
    syncSettingsUI();
    toast('已恢复默认设置');
  });
  document.getElementById('btn-hub-fullscreen')?.addEventListener('click', () => {
    audio.click();
    onToggleFullscreen?.();
  });
  document.getElementById('btn-reset-pos')?.addEventListener('click', () => {
    audio.click();
    onResetPosition?.();
  });
  document.getElementById('keys-go-home')?.addEventListener('click', () => {
    audio.teleport();
    closeHub();
    onGoHome?.();
  });
  document.getElementById('keys-reset-pos')?.addEventListener('click', () => {
    audio.click();
    closeHub();
    onResetPosition?.();
  });
  document.getElementById('keys-open-compare')?.addEventListener('click', () => {
    audio.click();
    closeHub();
    onCompare?.();
  });

  document.getElementById('btn-screenshot')?.addEventListener('click', () => {
    audio.click();
    onScreenshot?.();
  });
  document.getElementById('btn-share')?.addEventListener('click', () => {
    audio.click();
    onShareLink?.();
  });
  document.getElementById('btn-fullscreen')?.addEventListener('click', () => {
    audio.click();
    onToggleFullscreen?.();
  });
  document.getElementById('review')?.addEventListener('click', () => {
    audio.click();
    onCompare?.();
  });
  document.getElementById('close')?.addEventListener('click', () => {
    audio.close();
    compareDialog?.close();
    onCloseCompare?.();
  });

  resumeOverlay?.addEventListener('click', () => {
    showResumeStrip(false);
    onResumeWalk?.();
  });

  // Hub keyboard navigation (Q / E tab switching, Space center map, R reset map)
  hubDialog?.addEventListener('keydown', event => {
    if (event.code === 'KeyQ') { event.preventDefault(); cycleHubTab(-1); }
    else if (event.code === 'KeyE') { event.preventDefault(); cycleHubTab(1); }
    else if (activeTab === 'map' && event.code === 'Space') {
      event.preventDefault();
      fullmap?.centerOn(latestMapPayload?.cameraPos);
    } else if (activeTab === 'map' && event.code === 'KeyR') {
      event.preventDefault();
      fullmap?.resetView();
    }
  });

  // Compare split slider
  document.querySelectorAll('[data-compare-mode]').forEach(btn => {
    btn.addEventListener('click', () => {
      audio.click();
      const mode = btn.dataset.compareMode;
      document.querySelectorAll('[data-compare-mode]').forEach(el => {
        el.classList.toggle('is-active', el.dataset.compareMode === mode);
      });
      if (splitBox) splitBox.hidden = mode !== 'split';
      if (comparePair) comparePair.hidden = mode !== 'pair';
    });
  });

  let draggingSplit = false;
  const moveSplit = clientX => {
    if (!splitBox || !splitOverlay || !splitHandle) return;
    const rect = splitBox.getBoundingClientRect();
    const ratio = Math.max(0.02, Math.min(0.98, (clientX - rect.left) / rect.width));
    splitOverlay.style.clipPath = `inset(0 ${(1 - ratio) * 100}% 0 0)`;
    splitHandle.style.left = `${ratio * 100}%`;
  };
  splitBox?.addEventListener('pointerdown', e => {
    draggingSplit = true;
    splitBox.setPointerCapture(e.pointerId);
    moveSplit(e.clientX);
  });
  splitBox?.addEventListener('pointermove', e => { if (draggingSplit) moveSplit(e.clientX); });
  splitBox?.addEventListener('pointerup', () => { draggingSplit = false; });

  function showComparison(webDataUrl, blenderUrl, label) {
    if (!compareDialog) return;
    showResumeStrip(false);
    document.getElementById('web-shot').src = webDataUrl;
    document.getElementById('blender-shot').src = blenderUrl;
    document.getElementById('web-shot-split').src = webDataUrl;
    document.getElementById('blender-shot-split').src = blenderUrl;
    document.getElementById('compare-title').textContent = label ? `同机位对照 · ${label}` : '同机位对照';
    if (splitOverlay) splitOverlay.style.clipPath = 'inset(0 50% 0 0)';
    if (splitHandle) splitHandle.style.left = '50%';
    compareDialog.showModal();
  }

  [compareDialog].forEach(dlg => {
    dlg?.addEventListener('click', event => { if (event.target === dlg) dlg.close(); });
  });

  syncSettingsUI();

  return {
    setLoader,
    finishLoader,
    failLoader,
    toast,
    setStreamStatus,
    showResumeStrip,
    updateStats,
    syncSettingsUI,
    openHub,
    closeHub,
    openSettings: () => openHub('settings'),
    toggleSettings: () => hubDialog?.open && activeTab === 'settings' ? closeHub() : openHub('settings'),
    toggleHelp: () => hubDialog?.open && activeTab === 'keys' ? closeHub() : openHub('keys'),
    toggleMap: () => hubDialog?.open && activeTab === 'map' ? closeHub() : openHub('map'),
    toggleGuide: () => hubDialog?.open && activeTab === 'guide' ? closeHub() : openHub('guide'),
    showComparison,
    hasOpenModal,
    playClick: () => audio.click(),
    playTeleport: () => audio.teleport(),
    drawMinimap(payload) {
      latestMapPayload = payload;
      if (hubDialog?.open && activeTab === 'map') fullmap?.draw(payload);
      if (!minimap || !getSettings().showMinimap || !campusScope || capture) return;
      minimap.draw(payload);
      // Update nearest landmark label & distance pill
      if (payload.cameraPos && minimapDistEl && minimapTargetEl) {
        let best = null, bestDist = Infinity;
        for (const lm of CAMPUS_LABELS) {
          const d = Math.hypot(lm.x - payload.cameraPos.x, lm.z - payload.cameraPos.z);
          if (d < bestDist) { bestDist = d; best = lm; }
        }
        if (best) {
          minimapTargetEl.textContent = best.name;
          minimapDistEl.textContent = `${Math.round(bestDist)} m`;
        }
      }
    },
  };
}
