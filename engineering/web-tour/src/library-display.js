import { Data3DTexture, ImageLoader, LinearFilter, RGBAFormat } from 'three';

export async function loadDisplay(assetRoot) {
  const response = await fetch(new URL('display-lut.json', assetRoot));
  if (!response.ok || !response.headers.get('content-type')?.includes('json')) return null;
  const config = await response.json();
  if (config.displayDevice !== 'sRGB') throw new Error('The web display LUT requires an sRGB display transform');
  const { resolution: size, tiles } = config;
  if (!Number.isInteger(size) || size < 8 || size > 128 || tiles * tiles < size) throw new Error('Invalid display LUT layout');
  const atlas = await new ImageLoader().loadAsync(new URL('display-lut.png', assetRoot).href);
  const width = size * tiles;
  if (atlas.width !== width || atlas.height !== width) throw new Error('Display LUT atlas dimensions are inconsistent');
  const canvas = Object.assign(document.createElement('canvas'), { width, height: width });
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(atlas, 0, 0);
  const source = ctx.getImageData(0, 0, width, width).data;
  const rgb = new Uint8Array(size * size * size * 4);
  for (let b = 0; b < size; b++) {
    const tileX = (b % tiles) * size;
    const tileY = Math.floor(b / tiles) * size;
    for (let g = 0; g < size; g++) {
      const y = width - 1 - (tileY + g);
      const sourceIndex = (y * width + tileX) * 4;
      rgb.set(source.subarray(sourceIndex, sourceIndex + size * 4), (b * size * size + g * size) * 4);
    }
  }
  const texture = new Data3DTexture(rgb, size, size, size);
  texture.format = RGBAFormat;
  texture.minFilter = texture.magFilter = LinearFilter;
  texture.needsUpdate = true;
  return { ...config, texture };
}
