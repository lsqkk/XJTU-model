import assert from 'node:assert/strict';
import { readdir, readFile, stat, writeFile } from 'node:fs/promises';
import { campusZones, places } from '../src/places.js';

const media = new URL('../public/media/', import.meta.url);
const manifest = new URL('manifest.json', media);
const available = await readdir(media);
const required = new Set([
  'campus.webp', 'campus.glb', 'atlas.webp', 'atlas-mini.webp',
  'city-exterior.glb', ...campusZones.map(zone => `${zone}.glb`),
]);
for (const place of places) {
  required.add(`${place.image}.webp`);
  if (place.zone) required.add(`${place.zone}.glb`);
  if (place.pano) required.add(`pano-${place.pano}.webp`);
}
const write = process.argv.includes('--write');
const partial = process.argv.includes('--partial');
assert(!partial || write, 'Partial manifest is for local previews only');
for (const file of required) if (!partial) assert(available.includes(file), `Missing ${file}`);
const actual = {};
for (const file of [...required].sort()) {
  if (!available.includes(file)) continue;
  const url = new URL(file, media);
  const { size } = await stat(url);
  const limit = file.endsWith('.glb') ? 260_000_000 : 2_000_000;
  assert(size > 0 && size <= limit, `${file} is ${size} bytes, budget is ${limit}`);
  actual[file] = size;
  if (file.endsWith('.glb')) {
    const data = await readFile(url);
    assert.equal(data.toString('ascii', 0, 4), 'glTF', file);
    assert.equal(data.readUInt32LE(4), 2, file);
    assert.equal(data.readUInt32LE(8), size, file);
    const document = JSON.parse(data.toString('utf8', 20, 20 + data.readUInt32LE(12)));
    assert(document.meshes?.length > 0, `Missing geometry in ${file}`);
    assert(document.extensionsUsed?.includes('EXT_meshopt_compression'), `Missing mesh compression in ${file}`);
    assert(!document.buffers?.some(buffer => buffer.uri), `External buffer in ${file}`);
    if (file !== 'campus.glb' && document.images?.length) {
      assert(document.extensionsUsed?.includes('KHR_texture_basisu'), `Missing GPU texture compression in ${file}`);
    }
    assert(!document.images?.some(image => image.uri), `External image in ${file}`);
  }
}
const total = campusZones.reduce((bytes, zone) => bytes + (actual[`${zone}.glb`] ?? 0), 0);
assert(total <= 550_000_000, `Initial campus is ${total} bytes, above the 550 MB deployment budget`);
if (write) await writeFile(manifest, JSON.stringify(actual, null, 2) + '\n');
else assert.deepEqual(JSON.parse(await readFile(manifest, 'utf8')), actual, 'Regenerate the media manifest');
console.log(`Initial 3D media: ${total} bytes across ${campusZones.length} zones. Verified ${Object.keys(actual).length} assets.`);
