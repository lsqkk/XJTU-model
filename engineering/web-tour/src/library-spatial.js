// A campus tile owns its geometry and textures, plus its collision records.
// Concurrent queue + gaze-weighted priority + ring-2 proactive prefetch.
export function createCampusStream(index, options) {
  const { cellSize, tiles } = index;
  const catalog = Object.entries(tiles).map(([id, tile]) => {
    const [x, y] = id.split('/').map(Number);
    return { ...tile, id, x, y };
  });
  const resident = new Map();
  const pending = new Map();
  const failed = new Map();
  let lastTarget = '';
  let sequence = 0;
  let active = 0;
  let lastAttempt = 0;
  let waiting = [];
  let maxConcurrency = options.concurrency ?? 2;
  let prefetchRadius = options.prefetch ? 2 : 1;
  let maxResidentGround = options.maxResident ?? (prefetchRadius >= 2 ? 8 : 6);
  let maxResidentHigh = options.maxResidentHigh ?? 2;

  function coordinate(position) {
    return [Math.floor(position.x / cellSize), Math.floor(-position.z / cellSize)];
  }

  function metrics(position, tile, gaze) {
    const bounds = tile.bounds ?? [tile.x * cellSize, -(tile.y + 1) * cellSize,
      (tile.x + 1) * cellSize, -tile.y * cellSize];
    const x = Math.max(bounds[0] - position.x, position.x - bounds[2], 0);
    const z = Math.max(bounds[1] - position.z, position.z - bounds[3], 0);
    const cx = (tile.x + .5) * cellSize;
    const cz = -(tile.y + .5) * cellSize;
    const dx = cx - position.x;
    const dz = cz - position.z;
    const center = Math.hypot(dx, dz);
    let gazePenalty = 0;
    if (gaze && center > 10) {
      const dot = (dx * gaze.x + dz * gaze.z) / Math.max(1e-3, center * Math.hypot(gaze.x, gaze.z));
      // Strongly prefer tiles in front of the viewer so nothing visibly stays empty ahead.
      gazePenalty = (1 - Math.max(-1, Math.min(1, dot))) * 58;
    }
    return { distance: Math.hypot(x, z), center, score: Math.hypot(x, z) + gazePenalty };
  }

  async function enter(tile) {
    if (resident.has(tile.id)) {
      const result = resident.get(tile.id);
      result.visited = ++sequence;
      return result;
    }
    if (pending.has(tile.id)) return pending.get(tile.id);
    const loading = (async () => {
      try {
        const value = await options.load(tile);
        const result = { tile, value, visited: ++sequence };
        resident.set(tile.id, result);
        failed.delete(tile.id);
        return result;
      } catch (error) {
        failed.set(tile.id, { at: performance.now(), error: error.message });
        throw error;
      } finally {
        pending.delete(tile.id);
      }
    })();
    pending.set(tile.id, loading);
    return loading;
  }

  function prune(position, focus) {
    const [cx, cy] = coordinate(position);
    const high = position.y > 82;
    const maxRing = high ? 1 : prefetchRadius + 1;
    const near = tile => Math.min(metrics(position, tile).distance, metrics(focus, tile).distance);
    for (const [id, item] of resident) {
      const { x, y } = item.tile;
      if (Math.max(Math.abs(x - cx), Math.abs(y - cy)) > maxRing && near(item.tile) > (high ? 140 : 200)) {
        resident.delete(id);
        options.unload(item.value);
      }
    }
    // High-altitude views rely primarily on merged full-campus context geometry; keep only 2-4 focal hero tiles
    // instead of 14 heavy street-level detail tiles that waste millions of sub-pixel triangles on iGPU!
    const limit = high ? maxResidentHigh : maxResidentGround;
    if (resident.size <= limit) return;
    const evict = [...resident.values()]
      .filter(item => high ? near(item.tile) > 80 : near(item.tile) > 145)
      .sort((a, b) => a.visited - b.visited);
    while (resident.size > limit && evict.length) {
      const item = evict.shift();
      resident.delete(item.tile.id);
      options.unload(item.value);
    }
  }

  function plan(position, focus = position, gaze = null) {
    const [x, y] = coordinate(position);
    const [fx, fy] = coordinate(focus);
    const high = position.y > 82;
    const veryHigh = position.y > 125;
    // At high aerial altitude, context already renders the whole campus; only keep the focal center tile(s).
    if (veryHigh && maxResidentHigh <= 2) {
      return catalog.map(tile => ({ tile, ...metrics(focus, tile, gaze) }))
        .filter(item => item.tile.x === fx && item.tile.y === fy)
        .sort((a, b) => a.distance - b.distance);
    }
    return catalog.map(tile => ({ tile, ...metrics(focus, tile, gaze) }))
      .filter(item => {
        const { x: tx, y: ty } = item.tile;
        const atPlayer = Math.max(Math.abs(tx - x), Math.abs(ty - y));
        const atFocus = Math.max(Math.abs(tx - fx), Math.abs(ty - fy));
        if (high) return (tx === fx && ty === fy) || (maxResidentHigh >= 4 && atFocus <= 1 && item.distance < 130);
        return atPlayer <= prefetchRadius || atFocus <= 1 || item.distance < (prefetchRadius >= 2 ? 115 : 62);
      })
      .sort((a, b) => {
        const aHere = Number(a.tile.x === x && a.tile.y === y);
        const bHere = Number(b.tile.x === x && b.tile.y === y);
        return bHere - aHere || a.score - b.score || a.distance - b.distance || a.center - b.center;
      });
  }

  function pump(position, focus) {
    while (active < maxConcurrency && waiting.length) {
      const entry = waiting.shift();
      if (!entry) break;
      const tile = entry.tile;
      if (resident.has(tile.id) || pending.has(tile.id)) continue;
      active++;
      const totalQueue = active + waiting.length;
      options.status(`加载周边分区 (${resident.size} 已就绪 · ${totalQueue} 排队)`);
      enter(tile)
        .then(() => {
          prune(position, focus);
          if (active <= 1 && !waiting.length) options.status('');
        })
        .catch(error => {
          options.status('部分分区载入失败，靠近时自动重试');
          console.warn('Campus tile ' + tile.id, error);
        })
        .finally(() => {
          active--;
          if (waiting.length) pump(position, focus);
          else if (active === 0) options.status('');
        });
    }
  }

  return {
    configure({ concurrency, prefetch, maxResident, maxResidentHigh: nextHigh }) {
      if (Number.isFinite(concurrency)) maxConcurrency = Math.max(1, Math.min(4, concurrency));
      if (typeof prefetch === 'boolean') prefetchRadius = prefetch ? 2 : 1;
      if (Number.isFinite(maxResident)) maxResidentGround = Math.max(3, Math.min(12, maxResident));
      if (Number.isFinite(nextHigh)) maxResidentHigh = Math.max(1, Math.min(6, nextHigh));
    },
    async initialize(position, gaze = null) {
      const first = plan(position, position, gaze)[0];
      if (!first) throw new Error('当前位置没有校园数据分区');
      await enter(first.tile);
    },
    async preload(ids = [], onProgress = null) {
      const targets = ids
        .map(id => catalog.find(t => t.id === id))
        .filter(Boolean);
      let done = 0;
      await Promise.all(targets.map(async tile => {
        try {
          await enter(tile);
        } catch (error) {
          console.warn('Preload tile failed:', tile.id, error);
        } finally {
          done++;
          onProgress?.(done, targets.length, tile.id);
        }
      }));
    },
    update(position, now, focus = position, gaze = null) {
      const [x, y] = coordinate(position);
      const qx = gaze ? Math.round(gaze.x * 2) : 0;
      const qz = gaze ? Math.round(gaze.z * 2) : 0;
      const key = [x, y, Math.floor(position.x / 30), Math.floor(position.z / 30),
        ...coordinate(focus), position.y > 95, qx, qz, prefetchRadius].join('|');
      if (key !== lastTarget || now - lastAttempt >= 3200) {
        lastTarget = key;
        lastAttempt = now;
        waiting = plan(position, focus, gaze).filter(item => {
          const id = item.tile.id;
          if (resident.has(id)) {
            resident.get(id).visited = ++sequence;
            return false;
          }
          return !pending.has(id) && (!failed.has(id) || now - failed.get(id).at > 8_000);
        });
        prune(position, focus);
      }
      pump(position.clone(), focus.clone());
    },
    metrics() {
      return {
        loaded: [...resident.keys()],
        pending: [...pending.keys()],
        queued: waiting.map(item => item.tile.id),
        errors: Object.fromEntries(failed),
      };
    },
  };
}
