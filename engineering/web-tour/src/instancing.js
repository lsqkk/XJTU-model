import { BufferAttribute, BufferGeometry, Color, InstancedMesh, Matrix4, Vector3 } from 'three';
import { MeshoptSimplifier } from 'meshoptimizer/simplifier';

const foliage = /(?:leaf\d|leaves|bark|twig|flowers)|叶|树皮|雪松|枝条|黄杨|树冠|植被/i;
const cachedLods = new WeakMap();

function copyIndexGeometry(source, indices) {
  const level = new BufferGeometry();
  for (const [name, attribute] of Object.entries(source.attributes)) level.setAttribute(name, attribute);
  const TypedArray = source.index.array.constructor;
  level.setIndex(new BufferAttribute(new TypedArray(indices), 1));
  level.boundingBox = source.boundingBox;
  level.boundingSphere = source.boundingSphere;
  return level;
}

function vegetationLods(geometry) {
  if (cachedLods.has(geometry)) return cachedLods.get(geometry);
  const index = new Uint32Array(geometry.index.array);
  const position = geometry.getAttribute('position');
  const vertices = new Float32Array(position.count * 3);
  for (let i = 0; i < position.count; i++) {
    vertices.set([position.getX(i), position.getY(i), position.getZ(i)], i * 3);
  }
  const target = ratio => Math.max(162, 3 * Math.round(index.length * ratio / 3));
  const [mid] = MeshoptSimplifier.simplify(index, vertices, 3, target(0.25), 0.027, ['Permissive', 'Prune']);
  const [far] = MeshoptSimplifier.simplifySloppy(index, vertices, 3, null, target(0.065), 0.15);
  const levels = [
    geometry,
    mid.length && mid.length < index.length * 0.8 ? copyIndexGeometry(geometry, mid) : geometry,
    far.length && far.length < index.length * 0.6 ? copyIndexGeometry(geometry, far) : geometry,
  ];
  cachedLods.set(geometry, levels);
  return levels;
}

// Split large instance batches into spatial groups and preserve original,
// intermediate and distant geometry from the same textured tree mesh.
export async function tileInstances(group) {
  await MeshoptSimplifier.ready;
  const batches = [];
  group.updateMatrixWorld(true);
  group.traverse(object => {
    if (object.isInstancedMesh && object.count >= 6) batches.push(object);
  });
  const transform = new Matrix4();
  const center = new Vector3();
  const tint = new Color();
  const foliageTiles = [];
  for (const batch of batches) {
    const isFoliage = !Array.isArray(batch.material) && foliage.test(batch.material.name)
      && batch.geometry.index?.count > 2100;
    if (!isFoliage && batch.count < 128) continue;
    const cellSize = isFoliage ? 39 : 155;
    const cells = new Map();
    for (let i = 0; i < batch.count; i++) {
      batch.getMatrixAt(i, transform);
      center.setFromMatrixPosition(transform).applyMatrix4(batch.matrixWorld);
      const cell = `${Math.floor(center.x / cellSize)}:${Math.floor(center.z / cellSize)}`;
      if (!cells.has(cell)) cells.set(cell, []);
      cells.get(cell).push(i);
    }
    if (!isFoliage && cells.size <= 2) continue;

    const levels = isFoliage ? vegetationLods(batch.geometry) : null;
    for (const indices of cells.values()) {
      const tile = new InstancedMesh(batch.geometry, batch.material, indices.length);
      tile.name = batch.name;
      tile.position.copy(batch.position);
      tile.quaternion.copy(batch.quaternion);
      tile.scale.copy(batch.scale);
      tile.castShadow = batch.castShadow;
      tile.receiveShadow = batch.receiveShadow;
      for (const [index, original] of indices.entries()) {
        batch.getMatrixAt(original, transform);
        tile.setMatrixAt(index, transform);
        if (batch.instanceColor) {
          batch.getColorAt(original, tint);
          tile.setColorAt(index, tint);
        }
      }
      tile.computeBoundingSphere();
      batch.parent.add(tile);
      if (levels) {
        foliageTiles.push({
          tile,
          levels,
          point: tile.boundingSphere.center.clone().applyMatrix4(batch.matrixWorld),
          hasShadow: tile.castShadow,
        });
      }
    }
    batch.removeFromParent();
    batch.dispose();
  }
  return foliageTiles;
}
