import { createHash } from 'node:crypto';
import { createReadStream, createWriteStream } from 'node:fs';
import { access, mkdir, readFile, readdir, rename, rm, stat, writeFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { basename, dirname, extname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const app = join(root, 'engineering', 'web-tour');
const workspace = join(root, 'engineering', 'campus-workspace');
const script = join(root, 'engineering', 'scripts', 'export-library-usd.py');
const partition = join(dirname(script), 'partition-library-usd.py');
const irradiance = join(dirname(script), 'bake-library-irradiance.py');
const display = join(dirname(script), 'bake-display-lut.py');
const output = join(app, 'public', 'library-assets');
const cache = join(root, '.cache', 'web-tour');
const { values: options } = parseArgs({
  options: {
    blender: { type: 'string' },
    force: { type: 'boolean' },
    review: { type: 'boolean' },
    watch: { type: 'boolean' },
  },
});
const blender = options.blender ? resolve(options.blender) : process.env.BLENDER_PATH || 'blender';
const assembly = join(workspace, 'campus-assembly.blend');
const delay = ms => new Promise(resolveDelay => setTimeout(resolveDelay, ms));

async function inputs() {
  const files = [assembly, script, partition, irradiance, display, join(dirname(script), 'audit-web-materialx.py'), join(dirname(script), 'library-surface-graphs.py'), fileURLToPath(import.meta.url),
    join(app, 'package-lock.json')];
  for (const folder of ['zones', 'shared']) {
    const directory = join(workspace, folder);
    const blends = (await readdir(directory)).filter(file => extname(file) === '.blend').sort();
    files.push(...blends.map(file => join(directory, file)));
  }
  return files;
}

async function sha256(file) {
  const hash = createHash('sha256');
  for await (const chunk of createReadStream(file)) hash.update(chunk);
  return hash.digest('hex');
}

function invoke(args, logPath) {
  return new Promise((resolveResult, reject) => {
    const child = spawn(blender, args, { cwd: root, windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] });
    const log = createWriteStream(logPath);
    child.stdout.pipe(log, { end: false });
    child.stderr.pipe(log, { end: false });
    child.on('error', error => {
      log.end();
      reject(error);
    });
    child.on('close', code => {
      log.end(() => {
        if (code) reject(new Error('Blender exited with code ' + code + '. See ' + logPath));
        else resolveResult();
      });
    });
  });
}

async function hashInputs() {
  const hashes = {};
  for (const file of await inputs()) hashes[relative(root, file).split('\\').join('/')] = await sha256(file);
  return hashes;
}

async function publish(directory) {
  const pending = join(output, '.current-' + process.pid + '.json');
  await writeFile(pending, JSON.stringify({ directory }));
  await rename(pending, join(output, 'current.json'));
}

async function stamp() {
  const paths = await inputs();
  return (await Promise.all(paths.map(async file => {
    const info = await stat(file);
    return [file, info.size, info.mtimeMs];
  }))).map(String).join('\n');
}

async function build() {
  const initialStamp = await stamp();
  const hashes = await hashInputs();
  const identity = createHash('sha256').update(JSON.stringify({ hashes, review: !!options.review })).digest('hex').slice(0, 16);
  const version = 'library-' + identity + (options.force ? '-' + Date.now() : '');
  const destination = join(output, version);
  const staging = join(cache, '.library-build-' + process.pid + '-' + Date.now());
  try {
    await access(join(destination, 'scene.json'));
    await access(join(destination, 'parts.json'));
    await publish(version);
    console.log('Up to date: ' + version);
    return initialStamp;
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
  await mkdir(staging, { recursive: true });
  const log = join(cache, 'library-build.log');
  try {
    console.log('Exporting ' + version + ' (Blender log: ' + relative(root, log) + ')');
    await invoke(['-b', assembly, '--python-exit-code', '1', '-P', script, '--', staging,
      ...(options.review ? ['--review'] : [])], log);
    await invoke(['-b', '-t', '4', '--python-exit-code', '1', '-P', partition, '--',
      join(staging, 'library.usdc'), staging], join(cache, 'library-partition.log'));
    await invoke(['-b', assembly, '-t', '9', '--python-exit-code', '1', '-P', irradiance, '--', staging],
      join(cache, 'library-irradiance.log'));
    await invoke(['-b', assembly, '-t', '3', '--python-exit-code', '1', '-P', display, '--', staging],
      join(cache, 'library-display.log'));
    if (initialStamp !== await stamp()) throw new Error('An input changed during export. Run the command again.');
    const metadataPath = join(staging, 'scene.json');
    const metadata = JSON.parse(await readFile(metadataPath, 'utf8'));
    for (const name of ['library.usdz', 'sky.exr', 'irradiance.bin', 'irradiance.json', 'display-lut.png', 'display-lut.json']) {
      if ((await stat(join(staging, name))).size === 0) throw new Error('Empty asset: ' + name);
    }
    const warnings = (await readFile(log, 'utf8')).split(/\r?\n/).filter(line => /warn|missing|unsupported/i.test(line));
    metadata.build = {
      inputs: hashes, lightusd: '1.0.0', node: process.version,
      warnings: [...new Set(warnings.map(line => line.trim()))],
    };
    metadata.review = !!options.review;
    await writeFile(metadataPath, JSON.stringify(metadata, null, 2));
    await rm(join(staging, 'library.usdc'));
    try {
      await rename(staging, destination);
    } catch (error) {
      if (!['EEXIST', 'ENOTEMPTY', 'EPERM'].includes(error.code)) throw error;
      await access(join(destination, 'scene.json'));
    await access(join(destination, 'parts.json'));
    }
    await publish(basename(destination));
    console.log('Ready: ' + relative(root, destination));
    return initialStamp;
  } finally {
    await rm(staging, { recursive: true, force: true });
  }
}

await mkdir(output, { recursive: true });
await mkdir(cache, { recursive: true });
if (!options.watch) {
  await build();
} else {
  let attempted;
  while (true) {
    const snapshot = await stamp();
    if (snapshot !== attempted) {
      await delay(800);
      if (snapshot === await stamp()) {
        attempted = snapshot;
        try {
          attempted = await build();
        } catch (error) {
          console.error(error.message);
        }
      }
    }
    await delay(1200);
  }
}
