// Persistent save state for ChronoLens (localStorage + JSON export/import).
const SAVE_KEY = 'xjtu-chronolens-save-v1';

export const DEFAULT_SAVE = {
  schemaVersion: 1,
  started: false,
  difficulty: 'standard', // 'casual' | 'standard' | 'photo'
  unlockAllChapters: false, // Allows free exploration of any chapter if desired
  inspiration: 3,
  maxInspiration: 5,
  completed: {}, // puzzleId -> { score, stars, attempts, usedHint, completedAt, snapshotUrl? }
  unlockedCards: [], // cardIds
  completedSideQuests: [], // sideQuestIds
  stickers: ['st-1896', 'st-film'],
  supplyVisits: {}, // supplyId -> 'YYYY-MM-DD'
  trailVisited: [], // stop ids for 百卅寻踪
  dailyCompleted: {}, // 'YYYY-MM-DD' -> { score, puzzleId }
  atmosphere: 'day',
  particlesEnabled: true,
  soundEnabled: true,
  lastDailyLogin: '',
  postcardCount: 0,
};

export function todayKey() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

export function loadSave() {
  const state = structuredClone(DEFAULT_SAVE);
  try {
    const raw = JSON.parse(localStorage.getItem(SAVE_KEY) || 'null');
    if (raw && typeof raw === 'object') {
      Object.assign(state, raw);
      state.completed = { ...(raw.completed || {}) };
      state.supplyVisits = { ...(raw.supplyVisits || {}) };
      state.dailyCompleted = { ...(raw.dailyCompleted || {}) };
      state.unlockedCards = Array.isArray(raw.unlockedCards) ? [...new Set(raw.unlockedCards)] : [];
      state.completedSideQuests = Array.isArray(raw.completedSideQuests) ? [...new Set(raw.completedSideQuests)] : [];
      state.stickers = Array.isArray(raw.stickers) ? [...new Set(raw.stickers)] : [...DEFAULT_SAVE.stickers];
      state.trailVisited = Array.isArray(raw.trailVisited) ? [...new Set(raw.trailVisited)] : [];
    }
  } catch {}
  const today = todayKey();
  if (state.lastDailyLogin !== today) {
    state.lastDailyLogin = today;
    state.inspiration = Math.min(state.maxInspiration, (state.inspiration ?? 3) + 1);
    saveState(state);
  }
  return state;
}

export function saveState(state) {
  try {
    // Strip large base64 snapshots if storage gets tight
    const compact = { ...state, completed: {} };
    for (const [k, v] of Object.entries(state.completed || {})) {
      const { snapshot, ...rest } = v;
      compact.completed[k] = rest;
    }
    localStorage.setItem(SAVE_KEY, JSON.stringify(compact));
  } catch {}
}

export function resetSave() {
  const fresh = structuredClone(DEFAULT_SAVE);
  fresh.lastDailyLogin = todayKey();
  saveState(fresh);
  return fresh;
}

export function isChapterUnlocked(chapter, content, state) {
  if (state.unlockAllChapters || !chapter.unlock) return true;
  const reqId = chapter.unlock.requiresChapter;
  if (!reqId) return true;
  const reqChap = content.chapters.find(c => c.id === reqId);
  if (!reqChap) return true;
  // Unlock next chapter as soon as at least 1 puzzle (or all for ch0) in required chapter is completed,
  // keeping narrative momentum smooth and frustration-free!
  const doneCount = reqChap.puzzleIds.filter(pid => Boolean(state.completed[pid])).length;
  return reqId === 'ch0' ? doneCount >= 1 : doneCount >= Math.min(2, reqChap.puzzleIds.length);
}

export function exportSaveJson(state) {
  const blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `chronolens-save-${todayKey()}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
