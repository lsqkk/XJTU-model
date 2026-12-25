import * as THREE from 'three';
import blueprintData from './campus-blueprint.json';

const CELL_SIZE = 144;
const BASE_Y = -5.4;

/**
 * Builds lightweight 3D wireframe architectural silhouettes from real OSM footprints,
 * grouped by 144m spatial cell so unloaded areas immediately show glowing skeletons
 * and smoothly vanish once real 3D geometry streams in.
 */
export function createCampusSkeleton() {
  const group = new THREE.Group();
  group.name = 'campus-3d-skeleton';

  const heroBins = new Map();
  const stdBins = new Map();

  const pushSeg = (bin, cellId, x0, y0, z0, x1, y1, z1) => {
    let arr = bin.get(cellId);
    if (!arr) {
      arr = [];
      bin.set(cellId, arr);
    }
    arr.push(x0, y0, z0, x1, y1, z1);
  };

  for (const [flat, hero] of blueprintData.buildings) {
    if (!flat || flat.length < 6) continue;
    let sx = 0, sz = 0;
    const count = Math.floor(flat.length / 2);
    for (let i = 0; i < count; i++) {
      sx += flat[i * 2];
      sz += flat[i * 2 + 1];
    }
    const cx = sx / count;
    const cz = sz / count;
    const cellId = `${Math.floor(cx / CELL_SIZE)}/${Math.floor(-cz / CELL_SIZE)}`;
    const h = hero ? 24 : 13;
    const bin = hero ? heroBins : stdBins;

    for (let i = 0; i < count; i++) {
      const next = (i + 1) % count;
      const x0 = flat[i * 2];
      const z0 = flat[i * 2 + 1];
      const x1 = flat[next * 2];
      const z1 = flat[next * 2 + 1];
      // Base footprint line
      pushSeg(bin, cellId, x0, BASE_Y, z0, x1, BASE_Y, z1);
      // Roof outline
      pushSeg(bin, cellId, x0, BASE_Y + h, z0, x1, BASE_Y + h, z1);
      // Vertical corners (skip every other vertex on complex polygons to stay clean)
      if (count <= 10 || i % 2 === 0) {
        pushSeg(bin, cellId, x0, BASE_Y, z0, x0, BASE_Y + h, z0);
      }
    }
  }

  const heroMat = new THREE.LineBasicMaterial({
    color: 0xf3a6bc,
    transparent: true,
    opacity: 0.72,
    depthWrite: false,
  });
  const stdMat = new THREE.LineBasicMaterial({
    color: 0x7ea7dc,
    transparent: true,
    opacity: 0.42,
    depthWrite: false,
  });

  const cells = new Map();
  const addBin = (bin, mat) => {
    for (const [cellId, verts] of bin.entries()) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3));
      const lines = new THREE.LineSegments(geo, mat);
      lines.frustumCulled = true;
      group.add(lines);
      if (!cells.has(cellId)) cells.set(cellId, []);
      cells.get(cellId).push(lines);
    }
  };
  addBin(stdBins, stdMat);
  addBin(heroBins, heroMat);

  return {
    group,
    setCellLoaded(cellId, loaded) {
      const list = cells.get(cellId);
      if (!list) return;
      for (const obj of list) obj.visible = !loaded;
    },
    setOpacity(factor) {
      const f = Math.max(0, Math.min(1.5, factor));
      heroMat.opacity = 0.72 * f;
      stdMat.opacity = 0.42 * f;
    },
    get cellCount() {
      return cells.size;
    },
  };
}
