/**
 * Persistent Web Worker pool for LightUSD parsing.
 * Reuses initialized WASM workers across global parts, context chunks, and spatial tiles,
 * eliminating 24+ redundant WASM downloads/compilations during campus browsing.
 */
export function createUsdWorkerPool(maxWorkers = 4) {
  const workers = [];
  const idle = [];
  const queue = [];
  let closed = false;

  function spawnWorker() {
    const worker = new Worker(new URL('./library-usd-worker.js', import.meta.url), { type: 'module' });
    const slot = { worker, busy: false, job: null };
    worker.onmessage = ({ data }) => {
      const job = slot.job;
      if (!job) return;
      if (data.progress) {
        job.onProgress?.(data.progress);
        return;
      }
      slot.job = null;
      slot.busy = false;
      if (data.error) job.reject(new Error(job.label + ' ' + data.error));
      else job.resolve(data.plain);
      if (!closed) {
        idle.push(slot);
        pump();
      }
    };
    worker.onerror = event => {
      const job = slot.job;
      slot.job = null;
      slot.busy = false;
      if (job) job.reject(new Error(event.message || 'LightUSD worker failed'));
      const idx = workers.indexOf(slot);
      if (idx >= 0) workers.splice(idx, 1);
      try { worker.terminate(); } catch {}
      if (!closed) pump();
    };
    workers.push(slot);
    return slot;
  }

  function pump() {
    while (queue.length > 0) {
      let slot = idle.pop();
      if (!slot && workers.length < maxWorkers) {
        slot = spawnWorker();
      }
      if (!slot) break;
      const job = queue.shift();
      slot.busy = true;
      slot.job = job;
      slot.worker.postMessage(job.url);
    }
  }

  return {
    parse(url, label, onProgress = null) {
      if (closed) return Promise.reject(new Error('USD worker pool closed'));
      return new Promise((resolve, reject) => {
        queue.push({ url, label, onProgress, resolve, reject });
        pump();
      });
    },
    dispose() {
      closed = true;
      while (queue.length) {
        queue.shift().reject(new Error('USD worker pool disposed'));
      }
      for (const slot of workers) {
        try { slot.worker.terminate(); } catch {}
      }
      workers.length = 0;
      idle.length = 0;
    },
  };
}
