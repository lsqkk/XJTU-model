import { createHash } from 'node:crypto';
import { createReadStream, createWriteStream } from 'node:fs';
import { access, copyFile, mkdir, readFile, readdir, rename, rm, stat, writeFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { basename, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { setTimeout as delay } from 'node:timers/promises';

const { values } = parseArgs({
  options: { blender: { type: 'string' }, force: { type: 'boolean' }, review: { type: 'boolean' }, watch: { type: 'boolean' } },
});
const root = fileURLToPath(new URL('../../../', import.meta.url));
const scripts = join(root, 'engineering', 'scripts');
const workspace = join(root, 'engineering', 'campus-workspace');
const cache = join(root, '.cache', 'web-tour');
const output = join(root, 'engineering', 'web-tour', 'public', 'library-assets');
const assembly = join(workspace, 'campus-assembly.blend');
const blender = values.blender ? resolve(values.blender) : process.env.BLENDER_PATH || 'blender';
const exporter = join(scripts, 'export-campus-usd.py');
const partition = join(scripts, 'partition-campus-usd.py');
const optimizer = join(scripts, 'optimize-campus-usd.py');
const irradiance = join(scripts, 'bake-library-irradiance.py');
const display = join(scripts, 'bake-display-lut.py');

async function inputFiles() {
  const files = [
    assembly, exporter, partition, optimizer, irradiance, display, fileURLToPath(import.meta.url),
    ...['export-library-usd.py', 'audit-web-materialx.py', 'partition-library-usd.py',
      'library-surface-graphs.py'].map(name => join(scripts, name)),
  ];
  for (const kind of ['zones', 'shared']) {
    const location = join(workspace, kind);
    files.push(...(await readdir(location)).filter(name => name.endsWith('.blend')).sort().map(name => join(location, name)));
  }
  return files;
}

async function hashes() {
  const result = {};
  for (const name of await inputFiles()) {
    const hash = createHash('sha256');
    for await (const bytes of createReadStream(name)) hash.update(bytes);
    result[relative(root, name).replaceAll('\\', '/')] = hash.digest('hex');
  }
  return result;
}

function run(args, log) {
  return new Promise((done, reject) => {
    const stream = createWriteStream(log);
    const process = spawn(blender, args, { cwd: root, windowsHide: true, stdio: ['ignore','pipe','pipe'] });
    process.stdout.pipe(stream, { end: false });
    process.stderr.pipe(stream, { end: false });
    process.once('error', reject);
    process.once('close', code => stream.end(() => code ? reject(new Error('Blender failed. See ' + log)) : done()));
  });
}

async function publish(version) {
  const temporary = join(output, '.campus-pointer-' + process.pid);
  await writeFile(temporary, JSON.stringify({ directory: version }));
  await rename(temporary, join(output, 'campus-current.json'));
}

async function compatibleVersion(name, input) {
  try {
    const pointer = JSON.parse(await readFile(join(output, name)));
    const source = join(output, pointer.directory);
    const manifest = JSON.parse(await readFile(join(source, 'scene.json')));
    for (const [path, digest] of Object.entries(input)) {
      if (path.endsWith('.blend') && manifest.build?.inputs?.[path] !== digest) return null;
    }
    return source;
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
    return null;
  }
}

async function reuseMatchingLighting(staging, input) {
  const source = await compatibleVersion('campus-current.json', input);
  if (!source) return { campus: false, local: false };
  const result = { campus: false, local: false };
  for (const [key, files] of [
    ['campus', ['campus-irradiance.json', 'campus-irradiance.bin']],
    ['local', ['irradiance.json', 'irradiance.bin']],
  ]) {
    try {
      for (const file of files) await access(join(source, file));
      for (const file of files) await copyFile(join(source, file), join(staging, file));
      result[key] = true;
    } catch (error) {
      if (error.code !== 'ENOENT') throw error;
    }
  }
  return result;
}

async function reuseLocalLighting(staging, input) {
  const source = await compatibleVersion('current.json', input);
  if (!source) return false;
  try {
    for (const file of ['irradiance.json', 'irradiance.bin']) await access(join(source, file));
    for (const file of ['irradiance.json', 'irradiance.bin']) await copyFile(join(source, file), join(staging, file));
    return true;
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
    return false;
  }
}

await mkdir(output, { recursive:true });
await mkdir(cache, { recursive:true });
async function build() {
const input = await hashes();
const version = 'campus-' + createHash('sha256').update(JSON.stringify({ input, review: !!values.review })).digest('hex').slice(0, 16)
  + (values.force ? '-' + Date.now() : '');
const destination = join(output, version);
const staging = join(cache, '.campus-build-' + process.pid + '-' + Date.now());
try {
  await access(join(destination, 'tiles.json'));
  await publish(version);
  console.log('Up to date: ' + version);
} catch(error) {
  if (error.code !== 'ENOENT') throw error;
  await mkdir(staging);
  try {
    console.log('Exporting ' + version);
    const previous = values.review ? await compatibleVersion('campus-current.json', input) : null;
    await run(['-b', assembly, '-t', '9', '--python-exit-code','1','-P',exporter,'--',staging,
      ...(values.review ? ['--review'] : []), ...(previous ? ['--reuse-review', previous] : [])],
      join(cache,'campus-usd.log'));
    // Automatically deduplicate identical images between surface-maps/ and textures/ to save ~100 MB per build.
    await new Promise((done, reject) => {
      const py = spawn('python', [join(scripts, 'dedupe-surface-maps.py'), staging, '--apply'], {
        cwd: root, windowsHide: true, stdio: 'inherit',
      });
      py.once('error', reject);
      py.once('close', code => code ? reject(new Error('dedupe-surface-maps.py failed')) : done());
    });
    await run(['-b','-t','4','--python-exit-code','1','-P',partition,'--',staging],
      join(cache,'campus-tiles.log'));
    const optimizedStaging = staging + '-opt';
    await run(['-b','--factory-startup','-P',optimizer,'--',staging,optimizedStaging],
      join(cache,'campus-optimize.log'));
    await rm(staging, { recursive:true, force:true });
    await rename(optimizedStaging, staging);
    const reused = await reuseMatchingLighting(staging, input);
    if (!reused.campus) await run(['-b',assembly,'-t','9','--python-exit-code','1','-P',irradiance,'--',staging,'--campus','--samples','9'],
      join(cache,'campus-light.log'));
    const libraryIrradiance = reused.local || await reuseLocalLighting(staging, input);
    if (!libraryIrradiance) await run(['-b',assembly,'-t','9','--python-exit-code','1','-P',irradiance,'--',staging],
      join(cache,'campus-local-light.log'));
    await run(['-b',assembly,'-t','3','--python-exit-code','1','-P',display,'--',staging],
      join(cache,'campus-display.log'));
    if (JSON.stringify(input) !== JSON.stringify(await hashes())) throw new Error('Assembly inputs changed while building');
    const path = join(staging, 'scene.json');
    const scene = JSON.parse(await readFile(path));
    scene.build = { inputs: input, lightusd: '1.0.0', libraryIrradiance, campusIrradiance: true };
    await writeFile(path, JSON.stringify(scene));
    const { tiles, context } = JSON.parse(await readFile(join(staging, 'tiles.json')));
    const globals = JSON.parse(await readFile(join(staging, 'parts.json')));
    const parts = [...globals, ...context.files, ...Object.values(tiles).flatMap(tile => tile.files)];
    await Promise.all(parts.map(async file => {
      if (!(await stat(join(staging, file))).size) throw new Error('Missing USD part ' + file);
    }));
    await rm(join(staging, 'campus.usdc'));
    await rm(join(staging, 'spatial-layout.json'));
    await rename(staging, destination);
    await publish(basename(destination));
    console.log('Ready: ' + parts.length + ' USD crates in ' + version);
  } finally {
    await rm(staging, { recursive:true, force:true });
  }
}
}

async function stamp() {
  return JSON.stringify(await Promise.all((await inputFiles()).map(async path => {
    const item = await stat(path);
    return [path, item.mtimeMs, item.size];
  })));
}

if (values.watch) {
  let attempted;
  for (;;) {
    const current = await stamp();
    if (current !== attempted) {
      await delay(800);
      if (current === await stamp()) {
        attempted = current;
        try { await build(); }
        catch (error) { console.error(error.message); }
      }
    }
    await delay(1500);
  }
} else await build();
