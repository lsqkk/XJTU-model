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

async function fetchCachedUrl(url) {
  const cache = await getCache();
  if (cache) {
    try {
      const hit = await cache.match(url);
      if (hit && hit.ok) {
        return await hit.arrayBuffer();
      }
    } catch {}
  }
  const resp = await fetch(url);
  if (!resp.ok) throw new Error(`HTTP ${resp.status} for ${url}`);
  const buffer = await resp.arrayBuffer();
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
      const buffer = await fetchCachedUrl(url);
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
