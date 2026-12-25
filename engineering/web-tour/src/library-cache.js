const ASSET_CACHE_NAME = 'xjtu-campus-assets-v1';
let cachePromise = null;

function openAssetCache() {
  if (!cachePromise) {
    cachePromise = typeof caches !== 'undefined'
      ? caches.open(ASSET_CACHE_NAME).catch(() => null)
      : Promise.resolve(null);
  }
  return cachePromise;
}

/**
 * Fetch a versioned JSON file with persistent Cache API storage.
 * Do NOT use for mutable pointer files like campus-current.json.
 */
export async function fetchCachedJson(url) {
  const href = url instanceof URL ? url.href : String(url);
  const cache = await openAssetCache();
  if (cache) {
    try {
      const hit = await cache.match(href);
      if (hit && hit.ok) return await hit.json();
    } catch {}
  }
  const response = await fetch(href);
  if (!response.ok) throw new Error('无法读取 ' + href);
  const text = await response.text();
  if (cache) {
    try {
      await cache.put(href, new Response(text, {
        headers: { 'Content-Type': 'application/json' },
      }));
    } catch {}
  }
  return JSON.parse(text);
}

/**
 * Fetch a versioned binary asset (EXR, irradiance .bin, etc.) with Cache API persistence.
 */
export async function fetchCachedBuffer(url) {
  const href = url instanceof URL ? url.href : String(url);
  const cache = await openAssetCache();
  if (cache) {
    try {
      const hit = await cache.match(href);
      if (hit && hit.ok) return await hit.arrayBuffer();
    } catch {}
  }
  const response = await fetch(href);
  if (!response.ok) throw new Error('无法读取 ' + href);
  const buffer = await response.arrayBuffer();
  if (cache) {
    try {
      await cache.put(href, new Response(buffer.slice(0), {
        headers: { 'Content-Type': 'application/octet-stream' },
      }));
    } catch {}
  }
  return buffer;
}
