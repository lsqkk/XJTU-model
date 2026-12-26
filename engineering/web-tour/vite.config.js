import { defineConfig } from 'vite';
import { copyFileSync, mkdirSync } from 'node:fs';
import { resolve } from 'node:path';

const LIGHTUSD_RUNTIME_FILES = [
  'lightusd_next.js',
  'lightusd_next.wasm',
  'lightusd_next_64.js',
  'lightusd_next_64.wasm',
  'lightusd.js',
  'lightusd.wasm',
];

function copyLightUsdRuntime() {
  let outDir = 'dist';
  return {
    name: 'copy-lightusd-runtime',
    configResolved(config) {
      outDir = resolve(config.root, config.build.outDir);
    },
    writeBundle() {
      const srcDir = resolve(import.meta.dirname, 'node_modules/lightusd');
      const dstDir = resolve(outDir, 'assets');
      mkdirSync(dstDir, { recursive: true });
      for (const file of LIGHTUSD_RUNTIME_FILES) {
        copyFileSync(resolve(srcDir, file), resolve(dstDir, file));
      }
    },
  };
}

export default defineConfig({
  base: './',
  optimizeDeps: { exclude: ['lightusd'] },
  plugins: [copyLightUsdRuntime()],
  build: {
    rollupOptions: {
      input: {
        index: resolve(import.meta.dirname, 'index.html'),
        library: resolve(import.meta.dirname, 'library.html'),
        game: resolve(import.meta.dirname, 'game.html'),
      },
    },
  },
});
