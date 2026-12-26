import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const _box = new THREE.Box3();
const _center = new THREE.Vector3();
const _size = new THREE.Vector3();
const _normalMatrix = new THREE.Matrix3();
const MAX_VERTICES_PER_BATCH = 110000;

function getAttributeSignature(geom) {
  const pos = geom.getAttribute('position');
  if (!pos || pos.count === 0) return null;
  const hasNormal = Boolean(geom.getAttribute('normal'));
  const hasUv = Boolean(geom.getAttribute('uv'));
  const hasUv1 = Boolean(geom.getAttribute('uv1'));
  const hasColor = Boolean(geom.getAttribute('color'));
  const colorSize = hasColor ? geom.getAttribute('color').itemSize : 0;
  return `${hasNormal ? 1 : 0}|${hasUv ? 1 : 0}|${hasUv1 ? 1 : 0}|${colorSize}`;
}

/**
 * Extract a sub-range [start, start + count) (or the full geometry if count < 0)
 * as a baked world-space BufferGeometry. Handles both indexed and non-indexed
 * geometries and flips winding order on negative-determinant mirrored transforms.
 */
function bakeWorldSlice(mesh, start, count, wantIndexed, preserveObjectPos = false) {
  const src = mesh.geometry;
  const mat = mesh.matrixWorld;
  const det = mat.determinant();
  if (!Number.isFinite(det) || Math.abs(det) < 1e-12) return null;

  const srcPos = src.getAttribute('position');
  const srcNormal = src.getAttribute('normal');
  const srcUv = src.getAttribute('uv');
  const srcUv1 = src.getAttribute('uv1');
  const srcColor = src.getAttribute('color');
  const srcIndex = src.getIndex();

  const isSlice = count >= 0;

  if (!isSlice) {
    // Full geometry fast path
    const out = new THREE.BufferGeometry();
    if (preserveObjectPos) {
      out.setAttribute('sourceObjPos', srcPos.clone());
    }
    const pos = srcPos.clone();
    pos.applyMatrix4(mat);
    out.setAttribute('position', pos);

    if (srcNormal) {
      const norm = srcNormal.clone();
      _normalMatrix.getNormalMatrix(mat);
      norm.applyNormalMatrix(_normalMatrix);
      out.setAttribute('normal', norm);
    }
    if (srcUv) out.setAttribute('uv', srcUv.clone());
    if (srcUv1) out.setAttribute('uv1', srcUv1.clone());
    if (srcColor) out.setAttribute('color', srcColor.clone());

    if (srcIndex) {
      const idxArr = new Uint32Array(srcIndex.count);
      for (let i = 0; i < srcIndex.count; i++) idxArr[i] = srcIndex.getX(i);
      if (det < 0) {
        for (let i = 0; i + 2 < idxArr.length; i += 3) {
          const tmp = idxArr[i + 1];
          idxArr[i + 1] = idxArr[i + 2];
          idxArr[i + 2] = tmp;
        }
      }
      out.setIndex(new THREE.BufferAttribute(idxArr, 1));
      if (!wantIndexed) {
        const nonIdx = out.toNonIndexed();
        out.dispose();
        return nonIdx;
      }
    } else {
      if (det < 0) {
        for (const attrName of Object.keys(out.attributes)) {
          const attr = out.getAttribute(attrName);
          const itemSize = attr.itemSize;
          const arr = attr.array;
          for (let i = 0; i + 2 < attr.count; i += 3) {
            const i1 = (i + 1) * itemSize;
            const i2 = (i + 2) * itemSize;
            for (let k = 0; k < itemSize; k++) {
              const tmp = arr[i1 + k];
              arr[i1 + k] = arr[i2 + k];
              arr[i2 + k] = tmp;
            }
          }
        }
      }
      if (wantIndexed) {
        const idxArr = new Uint32Array(pos.count);
        for (let i = 0; i < pos.count; i++) idxArr[i] = i;
        out.setIndex(new THREE.BufferAttribute(idxArr, 1));
      }
    }
    return out;
  }

  // Multi-material group slice path: remap only vertices referenced by [start, start + count)
  const end = Math.min(start + count, srcIndex ? srcIndex.count : srcPos.count);
  const elemCount = end - start;
  if (elemCount < 3) return null;

  const out = new THREE.BufferGeometry();
  if (srcIndex) {
    // Collect unique vertex indices in this group to keep vertex count compact.
    const remap = new Map();
    const uniqueVerts = [];
    const newIndices = new Uint32Array(elemCount);
    for (let i = 0; i < elemCount; i++) {
      const oldIdx = srcIndex.getX(start + i);
      let mapped = remap.get(oldIdx);
      if (mapped === undefined) {
        mapped = uniqueVerts.length;
        remap.set(oldIdx, mapped);
        uniqueVerts.push(oldIdx);
      }
      newIndices[i] = mapped;
    }
    if (det < 0) {
      for (let i = 0; i + 2 < newIndices.length; i += 3) {
        const tmp = newIndices[i + 1];
        newIndices[i + 1] = newIndices[i + 2];
        newIndices[i + 2] = tmp;
      }
    }
    const vCount = uniqueVerts.length;
    const posArr = new Float32Array(vCount * 3);
    for (let i = 0; i < vCount; i++) {
      const u = uniqueVerts[i];
      posArr[i * 3] = srcPos.getX(u);
      posArr[i * 3 + 1] = srcPos.getY(u);
      posArr[i * 3 + 2] = srcPos.getZ(u);
    }
    if (preserveObjectPos) {
      out.setAttribute('sourceObjPos', new THREE.BufferAttribute(new Float32Array(posArr), 3));
    }
    const posAttr = new THREE.BufferAttribute(posArr, 3);
    posAttr.applyMatrix4(mat);
    out.setAttribute('position', posAttr);

    if (srcNormal) {
      const normArr = new Float32Array(vCount * 3);
      for (let i = 0; i < vCount; i++) {
        const u = uniqueVerts[i];
        normArr[i * 3] = srcNormal.getX(u);
        normArr[i * 3 + 1] = srcNormal.getY(u);
        normArr[i * 3 + 2] = srcNormal.getZ(u);
      }
      const normAttr = new THREE.BufferAttribute(normArr, 3);
      _normalMatrix.getNormalMatrix(mat);
      normAttr.applyNormalMatrix(_normalMatrix);
      out.setAttribute('normal', normAttr);
    }
    if (srcUv) {
      const arr = new Float32Array(vCount * 2);
      for (let i = 0; i < vCount; i++) {
        const u = uniqueVerts[i];
        arr[i * 2] = srcUv.getX(u);
        arr[i * 2 + 1] = srcUv.getY(u);
      }
      out.setAttribute('uv', new THREE.BufferAttribute(arr, 2));
    }
    if (srcUv1) {
      const arr = new Float32Array(vCount * 2);
      for (let i = 0; i < vCount; i++) {
        const u = uniqueVerts[i];
        arr[i * 2] = srcUv1.getX(u);
        arr[i * 2 + 1] = srcUv1.getY(u);
      }
      out.setAttribute('uv1', new THREE.BufferAttribute(arr, 2));
    }
    if (srcColor) {
      const cs = srcColor.itemSize;
      const arr = new Float32Array(vCount * cs);
      for (let i = 0; i < vCount; i++) {
        const u = uniqueVerts[i];
        arr[i * cs] = srcColor.getX(u);
        arr[i * cs + 1] = srcColor.getY(u);
        arr[i * cs + 2] = srcColor.getZ(u);
        if (cs === 4) arr[i * cs + 3] = srcColor.getW(u);
      }
      out.setAttribute('color', new THREE.BufferAttribute(arr, cs));
    }

    out.setIndex(new THREE.BufferAttribute(newIndices, 1));
    if (!wantIndexed) {
      const nonIdx = out.toNonIndexed();
      out.dispose();
      return nonIdx;
    }
    return out;
  } else {
    // Non-indexed slice [start, end)
    const vCount = elemCount;
    const copyAttr = (srcAttr, itemSize) => {
      const arr = new Float32Array(vCount * itemSize);
      for (let i = 0; i < vCount; i++) {
        const u = start + i;
        arr[i * itemSize] = srcAttr.getX(u);
        if (itemSize > 1) arr[i * itemSize + 1] = srcAttr.getY(u);
        if (itemSize > 2) arr[i * itemSize + 2] = srcAttr.getZ(u);
        if (itemSize > 3) arr[i * itemSize + 3] = srcAttr.getW(u);
      }
      if (det < 0) {
        for (let i = 0; i + 2 < vCount; i += 3) {
          const i1 = (i + 1) * itemSize;
          const i2 = (i + 2) * itemSize;
          for (let k = 0; k < itemSize; k++) {
            const tmp = arr[i1 + k];
            arr[i1 + k] = arr[i2 + k];
            arr[i2 + k] = tmp;
          }
        }
      }
      return new THREE.BufferAttribute(arr, itemSize);
    };

    const posAttr = copyAttr(srcPos, 3);
    if (preserveObjectPos) {
      out.setAttribute('sourceObjPos', posAttr.clone());
    }
    posAttr.applyMatrix4(mat);
    out.setAttribute('position', posAttr);
    if (srcNormal) {
      const normAttr = copyAttr(srcNormal, 3);
      _normalMatrix.getNormalMatrix(mat);
      normAttr.applyNormalMatrix(_normalMatrix);
      out.setAttribute('normal', normAttr);
    }
    if (srcUv) out.setAttribute('uv', copyAttr(srcUv, 2));
    if (srcUv1) out.setAttribute('uv1', copyAttr(srcUv1, 2));
    if (srcColor) out.setAttribute('color', copyAttr(srcColor, srcColor.itemSize));
    if (wantIndexed) {
      const idxArr = new Uint32Array(vCount);
      for (let i = 0; i < vCount; i++) idxArr[i] = i;
      out.setIndex(new THREE.BufferAttribute(idxArr, 1));
    }
    return out;
  }
}

/**
 * Merge static single-material AND multi-material meshes under `roots` into consolidated
 * world-space draw-call batches. Splits multi-material meshes by geometry.groups so shared
 * architectural materials across buildings collapse into a handful of draw calls.
 */
export function mergeStaticMeshes(roots, {
  destination,
  gridSize = 144,
  isContext = false,
  separateSmallRadius = 0,
} = {}) {
  const rootList = Array.isArray(roots) ? roots : [roots];
  const bins = new Map();
  // Track how many sub-slices each original mesh contributes so we only remove a mesh if ALL its slices merge.
  const meshSliceTotal = new Map();
  let originalMeshCount = 0;

  for (const root of rootList) {
    if (!root) continue;
    root.updateMatrixWorld(true);
    root.traverse(mesh => {
      if (!mesh.isMesh || mesh.isInstancedMesh || mesh.isSkinnedMesh) return;
      // Note: batchVegetation() runs first and removes multi-instance usdPointInstance meshes into InstancedMesh.
      // Any remaining singleton usdPointInstance meshes are regular static meshes and MUST be merged here!
      if (mesh.userData.mergedStaticBatch) return;
      if (!mesh.visible) return;

      const geom = mesh.geometry;
      if (!geom) return;
      const sig = getAttributeSignature(geom);
      if (!sig) return;

      const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      if (!mats.length) return;
      if (mats.some(m => !m)) return;

      if (!geom.boundingSphere) geom.computeBoundingSphere();
      if (!geom.boundingBox) geom.computeBoundingBox();
      _box.copy(geom.boundingBox).applyMatrix4(mesh.matrixWorld);
      _box.getCenter(_center);
      const worldRadius = geom.boundingSphere
        ? geom.boundingSphere.radius * mesh.matrixWorld.getMaxScaleOnAxis()
        : _box.getSize(_size).length() * 0.5;

      const isVeg = Boolean(mesh.userData.isVegetation);
      const isSmall = !isContext && !isVeg && separateSmallRadius > 0
        && worldRadius > 0.01 && worldRadius < separateSmallRadius;

      const gx = Number.isFinite(gridSize) ? Math.floor(_center.x / gridSize) : 0;
      const gz = Number.isFinite(gridSize) ? Math.floor(_center.z / gridSize) : 0;

      const addEntry = (mat, start, count) => {
        const key = `${mat.id}|${sig}|${mesh.castShadow ? 1 : 0}|${mesh.receiveShadow ? 1 : 0}|${isVeg ? 1 : 0}|${isSmall ? 1 : 0}|${gx}/${gz}`;
        let bucket = bins.get(key);
        if (!bucket) {
          bucket = {
            material: mat,
            castShadow: mesh.castShadow,
            receiveShadow: mesh.receiveShadow,
            isVegetation: isVeg,
            isSmall,
            entries: [],
          };
          bins.set(key, bucket);
        }
        bucket.entries.push({ mesh, start, count, worldRadius });
      };

      if (Array.isArray(mesh.material) && geom.groups && geom.groups.length > 0) {
        let validGroups = 0;
        for (const g of geom.groups) {
          const mat = mesh.material[g.materialIndex];
          if (!mat || g.count < 3) continue;
          addEntry(mat, g.start, g.count);
          validGroups++;
        }
        if (validGroups > 0) {
          meshSliceTotal.set(mesh, validGroups);
          originalMeshCount++;
        }
      } else if (!Array.isArray(mesh.material)) {
        addEntry(mesh.material, 0, -1);
        meshSliceTotal.set(mesh, 1);
        originalMeshCount++;
      }
    });
  }

  // Only merge a multi-material mesh if ALL of its material buckets have >= 2 entries (or >= 1 if splitting saves calls).
  // Actually, even a bucket with 1 entry from a multi-material mesh can be merged if we want, OR simpler:
  // Any mesh that participates in ANY bucket with >= 2 entries can have ALL its buckets flushed so we never double-draw!
  const multiMeshEligible = new Set();
  for (const bucket of bins.values()) {
    if (bucket.entries.length >= 2) {
      for (const e of bucket.entries) multiMeshEligible.add(e.mesh);
    }
  }

  const batches = [];
  const smallBatches = [];
  const replacedMeshes = new Set();
  const meshMergedCount = new Map();

  const batchedObjMaterials = new WeakMap();
  const getBatchMaterial = (mat) => {
    if (!mat.userData?.usesObjectCoords) return mat;
    if (batchedObjMaterials.has(mat)) return batchedObjMaterials.get(mat);
    const cloned = mat.clone();
    cloned.userData = { ...mat.userData };
    cloned.defines = { ...(mat.defines || {}), USE_BATCHED_OBJ_POS: '' };
    const origKey = mat.customProgramCacheKey?.() || '';
    cloned.customProgramCacheKey = () => origKey + '|batched-obj';
    cloned.onBeforeCompile = mat.onBeforeCompile;
    cloned.needsUpdate = true;
    batchedObjMaterials.set(mat, cloned);
    return cloned;
  };

  for (const bucket of bins.values()) {
    const eligibleEntries = bucket.entries.filter(e =>
      bucket.entries.length >= 2 || (meshSliceTotal.get(e.mesh) > 1 && multiMeshEligible.has(e.mesh))
    );
    if (eligibleEntries.length === 0) continue;
    // Skip single-mesh single-slice buckets (no draw call saved)
    if (eligibleEntries.length === 1 && meshSliceTotal.get(eligibleEntries[0].mesh) === 1) continue;

    const preserveObjectPos = Boolean(bucket.material.userData?.usesObjectCoords);
    const batchMaterial = getBatchMaterial(bucket.material);

    let indexedCount = 0;
    for (const item of eligibleEntries) {
      if (item.mesh.geometry.getIndex()) indexedCount++;
    }
    const wantIndexed = indexedCount >= eligibleEntries.length * 0.5;

    let chunkGeoms = [];
    let chunkEntries = [];
    let chunkVerts = 0;
    let chunkMaxRadius = 0;

    const flushChunk = () => {
      if (chunkGeoms.length === 0) return;
      const merged = chunkGeoms.length === 1 ? chunkGeoms[0] : mergeGeometries(chunkGeoms, false);
      if (chunkGeoms.length > 1) {
        for (const g of chunkGeoms) g.dispose();
      }
      if (!merged) {
        chunkGeoms = [];
        chunkEntries = [];
        chunkVerts = 0;
        chunkMaxRadius = 0;
        return;
      }
      merged.computeBoundingBox();
      merged.computeBoundingSphere();

      const batchMesh = new THREE.Mesh(merged, batchMaterial);
      batchMesh.castShadow = bucket.castShadow;
      batchMesh.receiveShadow = bucket.receiveShadow;
      batchMesh.matrixAutoUpdate = false;
      batchMesh.updateMatrixWorld(true);
      batchMesh.frustumCulled = true;
      batchMesh.userData.mergedStaticBatch = true;
      batchMesh.userData.isVegetation = bucket.isVegetation;
      batchMesh.userData.isContext = isContext;

      if (destination) destination.add(batchMesh);
      batches.push(batchMesh);

      if (bucket.isSmall) {
        const s = merged.boundingSphere;
        smallBatches.push({
          mesh: batchMesh,
          cx: s.center.x,
          cy: s.center.y,
          cz: s.center.z,
          r: Math.max(1.2, chunkMaxRadius),
          batchRadius: s.radius,
        });
      }

      for (const e of chunkEntries) {
        const c = (meshMergedCount.get(e.mesh) || 0) + 1;
        meshMergedCount.set(e.mesh, c);
        if (c >= (meshSliceTotal.get(e.mesh) || 1)) {
          e.mesh.removeFromParent();
          replacedMeshes.add(e.mesh);
        }
      }

      chunkGeoms = [];
      chunkEntries = [];
      chunkVerts = 0;
      chunkMaxRadius = 0;
    };

    for (const entry of eligibleEntries) {
      const baked = bakeWorldSlice(entry.mesh, entry.start, entry.count, wantIndexed, preserveObjectPos);
      if (!baked) continue;
      const vCount = baked.getAttribute('position').count;
      if (chunkVerts > 0 && chunkVerts + vCount > MAX_VERTICES_PER_BATCH) {
        flushChunk();
      }
      chunkGeoms.push(baked);
      chunkEntries.push(entry);
      chunkVerts += vCount;
      if (entry.worldRadius > chunkMaxRadius) chunkMaxRadius = entry.worldRadius;
    }
    flushChunk();
  }

  return {
    batches,
    smallBatches,
    replacedMeshes,
    stats: {
      candidates: originalMeshCount,
      mergedMeshes: replacedMeshes.size,
      createdBatches: batches.length,
    },
  };
}
