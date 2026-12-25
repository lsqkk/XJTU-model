import { LightUSDLoader } from 'lightusd/LightUSDLoader.js';

const loader = new LightUSDLoader();
let initialized;
const fields = ['filename', 'meshes', 'nodes', 'curves', 'points', 'pointInstancers', 'pointInstanceDraws'];

self.onmessage = async ({ data: url }) => {
  try {
    initialized ??= loader.init({ backend: 'next', suppressNativeInfoLogs: true });
    await initialized;
    const usd = await loader.loadAsync(url, {
      backend: 'next', computeTangents: false, buildVertexIndices: false, mergeMeshes: false,
    });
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
