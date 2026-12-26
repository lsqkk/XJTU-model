import { LightUSDLoader } from 'lightusd/LightUSDLoader.js';

const loader = new LightUSDLoader();
const CACHE_NAME = 'xjtu-campus-usd-v1';
let initialized;
let cachePromise;
const fields = ['filename', 'meshes', 'nodes', 'curves', 'points', 'pointInstancers', 'pointInstanceDraws'];

function getCache() {
  if (!cachePromise) {
    cachePromise = typeof caches !== 'undefined'
      ? caches.open(CACHE_NAME).catch(() => null)
      : Promise.resolve(null);
  }
  return cachePromise;
}

async function fetchCachedUrl(url, onProgress) {
  const cache = await getCache();
  if (cache) {
    try {
      const hit = await cache.match(url);
      if (hit && hit.ok) {
        const buf = await hit.arrayBuffer();
        onProgress?.({ phase: 'cache', loaded: buf.byteLength, total: buf.byteLength, ratio: 1 });
        return buf;
      }
    } catch {}
  }
  const resp = await fetch(url);
  if (!resp.ok) throw new Error(`HTTP ${resp.status} for ${url}`);

  const total = Number(resp.headers.get('Content-Length') || 0);
  let buffer;
  if (resp.body && typeof resp.body.getReader === 'function') {
    const reader = resp.body.getReader();
    const chunks = [];
    let loaded = 0;
    let lastEmit = 0;
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      chunks.push(value);
      loaded += value.byteLength;
      const now = performance.now();
      if (now - lastEmit >= 55) {
        lastEmit = now;
        onProgress?.({
          phase: 'download',
          loaded,
          total,
          ratio: total > 0 ? Math.min(0.99, loaded / total) : Math.min(0.95, 1 - Math.exp(-loaded / 8_000_000)),
        });
      }
    }
    const merged = new Uint8Array(loaded);
    let offset = 0;
    for (const c of chunks) {
      merged.set(c, offset);
      offset += c.byteLength;
    }
    buffer = merged.buffer;
    onProgress?.({ phase: 'download', loaded, total: total || loaded, ratio: 1 });
  } else {
    buffer = await resp.arrayBuffer();
    onProgress?.({ phase: 'download', loaded: buffer.byteLength, total: buffer.byteLength, ratio: 1 });
  }

  if (cache) {
    try {
      await cache.put(url, new Response(buffer.slice(0), {
        headers: { 'Content-Type': 'application/octet-stream' },
      }));
    } catch {
      // Storage quota full or opaque response: fail silently.
    }
  }
  return buffer;
}

self.onmessage = async ({ data: url }) => {
  try {
    initialized ??= loader.init({ backend: 'next', suppressNativeInfoLogs: true });
    await initialized;
    let usd;
    if (typeof loader.parseAsync === 'function') {
      const buffer = await fetchCachedUrl(url, progress => {
        self.postMessage({ progress });
      });
      self.postMessage({ progress: { phase: 'parse', loaded: buffer.byteLength, total: buffer.byteLength, ratio: 1 } });
      usd = await loader.parseAsync(buffer, url.split('/').pop(), {
        backend: 'next', computeTangents: false, buildVertexIndices: false, mergeMeshes: false,
      });
    } else {
      usd = await loader.loadAsync(url, {
        backend: 'next', computeTangents: false, buildVertexIndices: false, mergeMeshes: false,
      });
    }
    const plain = Object.fromEntries(fields.map(name => [name, usd[name]]));
    const buffers = new Set();
    function collect(value) {
      if (ArrayBuffer.isView(value)) {
        if (value.buffer instanceof ArrayBuffer) buffers.add(value.buffer);
      } else if (value && typeof value === 'object') {
        for (const item of Object.values(value)) collect(item);
      }
    }
    collect(plain);
    self.postMessage({ plain }, [...buffers]);
  } catch (error) {
    self.postMessage({ error: error.message });
  }
};
