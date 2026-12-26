const STORAGE_KEY = 'xjtu-campus-tour-settings-v2';

export const PRESET_DEFINITIONS = {
  auto: { label: '自动', desc: '根据设备与实时帧率动态平衡画质与流畅度' },
  low: {
    label: '流畅',
    renderScale: 0.80,
    shadows: 'near',
    vegetation: 'low',
    ground: 'low',
    ao: 'off',
    atmosphere: 'far',
    reflections: 'env',
    aa: 'off',
    wind: false,
  },
  medium: {
    label: '均衡',
    renderScale: 0.90,
    shadows: 'near',
    vegetation: 'medium',
    ground: 'medium',
    ao: 'low',
    atmosphere: 'layer',
    reflections: 'mirror',
    aa: 'fxaa',
    wind: true,
  },
  high: {
    label: '高清',
    renderScale: 1.0,
    shadows: 'soft',
    vegetation: 'high',
    ground: 'high',
    ao: 'high',
    atmosphere: 'volume',
    reflections: 'mirror',
    aa: 'msaa2',
    wind: true,
  },
  ultra: {
    label: '极高',
    renderScale: 1.25,
    shadows: 'fine',
    vegetation: 'ultra',
    ground: 'ultra',
    ao: 'ultra',
    atmosphere: 'volume',
    reflections: 'fine',
    aa: 'msaa4',
    wind: true,
  },
};

export const SHADOW_CONFIG = {
  off: { enabled: false, size: 1024, mode: 'off', pcss: false, minWidth: 200, maxWidth: 420 },
  near: { enabled: true, size: 1024, mode: 'fast', pcss: false, minWidth: 165, maxWidth: 360 },
  soft: { enabled: true, size: 2048, mode: 'pcf', pcss: false, minWidth: 210, maxWidth: 620 },
  fine: { enabled: true, size: 4096, mode: 'pcss', pcss: true, minWidth: 246, maxWidth: 880 },
};

export const VEGETATION_CONFIG = {
  low: { density: 0.55, shadows: false, backlight: false, contextDist: 280, windScale: 0.0, alphaBoost: 0.28, lodDist: 105 },
  medium: { density: 0.78, shadows: false, backlight: false, contextDist: 460, windScale: 0.55, alphaBoost: 0.30, lodDist: 145 },
  high: { density: 0.92, shadows: true, backlight: true, contextDist: 720, windScale: 0.9, alphaBoost: 0.32, lodDist: 210 },
  ultra: { density: 1.0, shadows: true, backlight: true, contextDist: 1900, windScale: 1.0, alphaBoost: 0.34, lodDist: 360 },
};

// Higher baseline anisotropy (4x even on low) virtually eliminates roof tile & plaza paving moiré for tiny GPU cost.
export const GROUND_CONFIG = {
  low: { anisotropy: 4, bumpScale: 0.38 },
  medium: { anisotropy: 8, bumpScale: 0.68 },
  high: { anisotropy: 8, bumpScale: 0.92 },
  ultra: { anisotropy: 16, bumpScale: 1.08 },
};

export const AO_CONFIG = {
  off: { level: 0, taps: 0, strength: 0, radius: 0 },
  low: { level: 1, taps: 6, strength: 0.24, radius: 0.9 },
  high: { level: 2, taps: 12, strength: 0.36, radius: 1.35 },
  ultra: { level: 3, taps: 18, strength: 0.42, radius: 1.85 },
};

export const ATMOSPHERE_CONFIG = {
  off: { density: 0, color: 0xc8d7e6, horizonLift: 0 },
  far: { density: 0.00052, color: 0xc9d7e6, horizonLift: 0.08 },
  layer: { density: 0.00072, color: 0xcad8e8, horizonLift: 0.14 },
  volume: { density: 0.0009, color: 0xcbd9ea, horizonLift: 0.2 },
};

export const REFLECTION_CONFIG = {
  off: { envIntensity: 0.14, glassBoost: 0.55, waterBoost: 0.45, waterRipple: 0 },
  env: { envIntensity: 0.24, glassBoost: 0.90, waterBoost: 0.95, waterRipple: 0 },
  mirror: { envIntensity: 0.34, glassBoost: 1.15, waterBoost: 1.35, waterRipple: 0.75 },
  fine: { envIntensity: 0.44, glassBoost: 1.35, waterBoost: 1.60, waterRipple: 1.0 },
};

export const AA_CONFIG = {
  off: 0,
  fxaa: 0,
  msaa2: 2,
  msaa4: 4,
};

export const SHARPEN_CONFIG = {
  off: 0.0,
  low: 0.24,
  med: 0.42,
  high: 0.62,
};

export const DEFAULT_SETTINGS = {
  fov: 62,
  sensitivity: 100,
  fpsLimit: 60, // 30, 60, 90, 120, 0 (unlimited)
  preset: 'auto',
  renderScale: 1.0,
  shadows: 'soft',
  vegetation: 'high',
  ground: 'high',
  ao: 'high',
  atmosphere: 'layer',
  reflections: 'mirror',
  aa: 'fxaa',
  sharpen: 'med',
  stillClarity: true,
  wind: true,
  vignette: true,
  adaptive: true,
  prefetch: true,
  showStats: true,
  showMinimap: true,
  menuSound: true,
};

export function detectHardwareTier(gl) {
  let gpuName = 'Unknown GPU';
  let software = false;
  try {
    const ext = gl?.getExtension('WEBGL_debug_renderer_info');
    if (ext) {
      const raw = String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) || gpuName);
      const clean = raw.match(/ANGLE \([^,]+,\s*([^,(]+(?:\([^)]*\))?)/i)?.[1] || raw;
      gpuName = clean.replace(/\s*\(0x[0-9a-f]+\).*/i, '').trim() || raw;
    }
    software = /swiftshader|llvmpipe|software|warp|basic render/i.test(gpuName);
  } catch {}
  const memory = navigator.deviceMemory || 8;
  const cores = navigator.hardwareConcurrency || 4;
  const mobile = /android|iphone|ipad|mobile/i.test(navigator.userAgent);
  const discrete = /rtx|gtx|radeon rx|radeon pro|arc a|apple m[2-9]|m[1-9] pro|m[1-9] max/i.test(gpuName);
  const integrated = /intel.*(uhd|iris|hd graphics)|vega [0-9]|radeon\(tm\) graphics|adreno|mali/i.test(gpuName);

  let tier = 'medium';
  if (software || mobile && memory <= 4) tier = 'low';
  else if (discrete && memory >= 8 && cores >= 6) tier = 'high';
  else if (integrated || mobile || memory <= 4 || cores <= 4) tier = 'medium';
  else tier = 'medium';

  return { gpuName, software, mobile, memory, cores, tier };
}

export function loadSettings(gl) {
  const hardware = detectHardwareTier(gl);
  const baseTier = PRESET_DEFINITIONS[hardware.tier] || PRESET_DEFINITIONS.medium;
  const initial = {
    ...DEFAULT_SETTINGS,
    renderScale: baseTier.renderScale,
    shadows: baseTier.shadows,
    vegetation: baseTier.vegetation,
    ground: baseTier.ground,
    ao: baseTier.ao,
    atmosphere: baseTier.atmosphere,
    reflections: baseTier.reflections,
    aa: baseTier.aa,
    wind: baseTier.wind,
  };
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
    if (saved && typeof saved === 'object') {
      for (const key of Object.keys(DEFAULT_SETTINGS)) {
        if (typeof saved[key] === typeof DEFAULT_SETTINGS[key]) initial[key] = saved[key];
      }
      if (initial.preset !== 'auto' && initial.preset !== 'custom' && PRESET_DEFINITIONS[initial.preset]) {
        const p = PRESET_DEFINITIONS[initial.preset];
        Object.assign(initial, {
          renderScale: p.renderScale,
          shadows: p.shadows,
          vegetation: p.vegetation,
          ground: p.ground,
          ao: p.ao,
          atmosphere: p.atmosphere,
          reflections: p.reflections,
          aa: p.aa,
          wind: p.wind,
        });
      }
    }
  } catch {}
  return { settings: initial, hardware };
}

export function saveSettings(settings) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
  } catch {}
}

export function applyPreset(settings, presetId) {
  const next = { ...settings, preset: presetId };
  if (presetId !== 'auto' && presetId !== 'custom' && PRESET_DEFINITIONS[presetId]) {
    const p = PRESET_DEFINITIONS[presetId];
    next.renderScale = p.renderScale;
    next.shadows = p.shadows;
    next.vegetation = p.vegetation;
    next.ground = p.ground;
    next.ao = p.ao;
    next.atmosphere = p.atmosphere;
    next.reflections = p.reflections;
    next.aa = p.aa;
    next.wind = p.wind;
  }
  return next;
}

export function createAdaptiveGovernor(initialScale = 1.0) {
  const samples = [];
  let dynamicScale = initialScale;
  let lastAdjust = performance.now();
  let smoothedFps = 60;
  let tierHint = 0; // -2..+1

  return {
    get fps() { return smoothedFps; },
    get scale() { return dynamicScale; },
    get tierOffset() { return tierHint; },
    reset(baseScale) {
      dynamicScale = baseScale;
      tierHint = 0;
      samples.length = 0;
      lastAdjust = performance.now();
    },
    record(frameMs, now, enabled, baseScale) {
      if (frameMs <= 0 || frameMs > 450) return null;
      const instant = 1000 / Math.max(4, frameMs);
      smoothedFps = smoothedFps * 0.88 + instant * 0.12;
      samples.push(frameMs);
      if (samples.length > 40) samples.shift();
      if (!enabled || samples.length < 18 || now - lastAdjust < 2200) return null;

      const avgMs = samples.reduce((a, b) => a + b, 0) / samples.length;
      const avgFps = 1000 / avgMs;
      let changed = null;
      // Preserve crisp visuals: only intervene gently below 18 FPS, stepping down secondary tiers before touching resolution (floor 0.72).
      if (avgFps < 18 && (tierHint > -2 || dynamicScale > Math.max(0.72, baseScale * 0.78))) {
        lastAdjust = now;
        if (tierHint > -2) {
          tierHint--;
          changed = { type: 'tier', tierOffset: tierHint, fps: Math.round(avgFps), direction: 'down' };
        } else if (dynamicScale > Math.max(0.72, baseScale * 0.78)) {
          dynamicScale = Math.max(0.72, +(dynamicScale - 0.06).toFixed(2));
          changed = { type: 'scale', scale: dynamicScale, fps: Math.round(avgFps), direction: 'down' };
        }
      } else if (avgFps > 34 && (dynamicScale < baseScale || tierHint < 0)) {
        lastAdjust = now;
        if (dynamicScale < baseScale) {
          dynamicScale = Math.min(baseScale, +(dynamicScale + 0.06).toFixed(2));
          changed = { type: 'scale', scale: dynamicScale, fps: Math.round(avgFps), direction: 'up' };
        } else if (tierHint < 0) {
          tierHint++;
          changed = { type: 'tier', tierOffset: tierHint, fps: Math.round(avgFps), direction: 'up' };
        }
      }
      return changed;
    },
  };
}
