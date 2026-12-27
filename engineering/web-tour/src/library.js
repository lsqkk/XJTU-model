import * as THREE from 'three';
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';
import { MeshBVH, acceleratedRaycast } from 'three-mesh-bvh';
import { buildNextThreeNode, NextTextureLoadingManager } from 'lightusd/NextRenderSceneUtils.js';
import { createSurfacePipeline, optimizeMaterialForRealtime, setGlobalSurfaceParams, SHARED_SURFACE_UNIFORMS } from './library-materials.js';
import { mergeStaticMeshes } from './library-batcher.js';
import { createContactLighting } from './library-lighting.js';
import { loadIrradiance } from './library-irradiance.js';
import { createCampusStream } from './library-spatial.js';
import { loadDisplay } from './library-display.js';
import { installSunPenumbra } from './library-shadows.js';
import { createCampusBaseTexture } from './library-blueprint.js';
import { createCampusSkeleton } from './library-skeleton.js';
import { createTourUI } from './library-ui.js';
import {
  AA_CONFIG, AO_CONFIG, ATMOSPHERE_CONFIG, GROUND_CONFIG, REFLECTION_CONFIG,
  SHADOW_CONFIG, SHARPEN_CONFIG, VEGETATION_CONFIG, DEFAULT_SETTINGS,
  applyPreset, createAdaptiveGovernor, loadSettings, saveSettings,
} from './quality.js';
import { fetchCachedBuffer, fetchCachedJson } from './library-cache.js';
import { createUsdWorkerPool } from './library-usd-pool.js';

const viewport = document.querySelector('#viewport');
const status = document.querySelector('#status');
const walk = document.querySelector('#walk');
const flightBtn = document.querySelector('#flight');
const review = document.querySelector('#review');
const query = new URLSearchParams(location.search);
const capture = query.has('capture');
const campusScope = query.get('scope') !== 'library';
document.body.toggleAttribute('data-campus', campusScope);
document.body.toggleAttribute('data-capture', capture);

const CAMERA_LABELS = {
  'campus-overview': '校园总览',
  'south-gate': '南门',
  'main-hall': '主楼',
  'north-axis': '北轴',
  entrance: '南馆入口',
  north: '北馆入口',
  interior: '北馆门厅',
  exterior: '图书馆外景',
  roof: '图书馆屋面',
  ground: '图书馆地面',
};
const SHORTCUT_CAMERAS = campusScope
  ? ['campus-overview', 'south-gate', 'main-hall', 'north-axis', 'entrance', 'north', 'interior', 'exterior', 'roof', 'ground']
  : ['entrance', 'north', 'interior', 'exterior', 'roof', 'ground'];

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, 1, 0.05, 450);
const renderer = new THREE.WebGLRenderer({
  antialias: true, preserveDrawingBuffer: false, logarithmicDepthBuffer: false,
  powerPreference: 'high-performance',
});
renderer.toneMapping = THREE.AgXToneMapping;
renderer.shadowMap.enabled = !query.has('noshadow');
renderer.shadowMap.autoUpdate = false;
renderer.shadowMap.type = THREE.PCFShadowMap;
if (!query.has('hardshadow')) installSunPenumbra();
viewport.append(renderer.domElement);

const { settings: initialSettings, hardware } = loadSettings(renderer.getContext());
let settings = capture
  ? {
      ...DEFAULT_SETTINGS,
      preset: 'ultra',
      renderScale: 1.0,
      shadows: 'fine',
      vegetation: 'ultra',
      ground: 'ultra',
      ao: 'high',
      atmosphere: 'off',
      reflections: 'mirror',
      aa: 'msaa2',
      wind: false,
      vignette: false,
      adaptive: false,
      showStats: false,
      showMinimap: false,
    }
  : initialSettings;

const governor = createAdaptiveGovernor(settings.renderScale);
const contactLighting = createContactLighting(renderer, camera, capture ? 2 : AA_CONFIG[settings.aa] ?? 0);

let isMoving = false;
let lastMoveTime = 0;

const renderFrame = (forceFullQuality = false) => {
  if (query.has('noao')) {
    renderer.render(scene, camera);
    return;
  }
  // Keep Blender AgX LUT & crisp resolution consistent during motion (zero color flash / blur),
  // while skipping half-res SSAO during active movement on non-discrete GPUs for smooth 20+ FPS.
  const skipAO = !forceFullQuality && !capture && isMoving
    && (settings.preset === 'low' || settings.preset === 'medium' || (settings.preset === 'auto' && hardware.tier !== 'high') || governor.fps < 32);
  lastDraw = contactLighting.render(scene, { fastBypass: false, skipAO });
};

const matrixFrom = rows => new THREE.Matrix4().set(...rows.flat());
const keys = new Set();
const angles = new THREE.Euler(0, 0, 0, 'YXZ');
const direction = new THREE.Vector3();
const right = new THREE.Vector3();
const step = new THREE.Vector3();
const cast = new THREE.Raycaster();
const point = new THREE.Vector3();
const down = new THREE.Vector3(0, -1, 0);
const collision = new Map();
const wideCollision = [];
const interiorLights = [];
const lobbyCenter = new THREE.Vector3(0, 4, -90);
const PLAZA_SPAWN = new THREE.Vector3(-2, 6.2, 110); // Safe above-surface default on Four Inventions Plaza; snapped dynamically to true floor.
const LAST_VIEW_KEY = 'xjtu-campus-last-view-v1';
const _gazeVec = new THREE.Vector3();
const _focusVec = new THREE.Vector3();
const _projectVec = new THREE.Vector3();
const _frustum = new THREE.Frustum();
const _projScreenMatrix = new THREE.Matrix4();
const _cullSphere = new THREE.Sphere();
const _tmpVec = new THREE.Vector3();
const collisionCell = 12;
const eye = 1.66;

const vegetationRecords = []; // { mesh, fullCount, isContext, cellId }
const smallDetailRecords = []; // { mesh, cx, cy, cz, r, cellId } for screen-size/distance culling
const residentTileNodes = new Map(); // id -> { node, batches, center, radius, visible }
const allMaterials = new Set();
const downgradedMaterials = new WeakMap();
let lastShadowFocusX = Infinity;
let lastShadowFocusZ = Infinity;
let lastShadowWidth = 0;
let campusBaseMesh = null;
let campusSkeleton = null;
let fallVelocity = 0;
let lastViewSavedAt = 0;
let introMorph = null;
let gameInputLocked = false;
let gameModalPaused = false;
let chronoLensActive = false;
let viewfinderActive = false;
let viewfinderShutterCb = null;
let lastShadowUpdateAt = 0;
let lastIdleRenderAt = 0;
let baseSunOffset = null;
let baseSunColor = null;
let baseSunIntensity = 1;
let baseExposure = 1;
let activeAtmospherePreset = 'day';
let lastCulledSummary = { contextHidden: 0, tilesHidden: 0, detailsHidden: 0 };
const batchMergeStats = { candidates: 0, mergedMeshes: 0, createdBatches: 0 };
const usdPool = createUsdWorkerPool(4);

let ready = false;
let dirty = true;
let exact = true;
let currentCamera;
let metadata;
let assetRoot;
let feet;
let walking = false;
let mode = 'walk';
let lastSpace = -Infinity;
let landingGround;
let shadow;
let shadowOffset;
let shadowAngle;
let hemiLight;
let fillLight;
let surfacePipeline;
let irradiance;
let lastDraw;
let spatial;
let campusContext;
let totalTileCount = 0;
let previewDragging = false;
let lastDragX = 0;
let lastDragY = 0;
let transition = null;
let lastFrameDrawTime = 0;
let lastStatsUpdate = 0;
let lastMinimapUpdate = 0;
let lastCullUpdate = 0;
let currentSpeed = 0;
const campusTilesReport = new Map();

const ui = createTourUI({
  campusScope,
  capture,
  getSettings: () => settings,
  getHardware: () => hardware,
  getCameraState: () => ({ position: camera.position, currentCamera, cameras: metadata?.cameras, reviewCameras: metadata?.reviewCameras }),
  onSettingsChange(next, changedKey) {
    settings = next;
    saveSettings(settings);
    if (changedKey === 'preset' || changedKey === 'renderScale') governor.reset(settings.renderScale);
    applyRuntimeSettings(changedKey);
    dirty = true;
  },
  onResetSettings() {
    settings = { ...DEFAULT_SETTINGS, ...applyPreset(DEFAULT_SETTINGS, 'auto') };
    saveSettings(settings);
    governor.reset(settings.renderScale);
    applyRuntimeSettings('all');
    dirty = true;
  },
  onSelectLandmark(id, opts = {}) {
    if (!ready) return;
    if (document.pointerLockElement) document.exitPointerLock();
    leaveWalk();
    ui.showResumeStrip(false);
    selectCamera(id, { animate: !capture && !opts.instant });
  },
  onResetPosition() {
    if (!ready) return;
    if (document.pointerLockElement) document.exitPointerLock();
    leaveWalk();
    ui.showResumeStrip(false);
    selectCamera(currentCamera || 'entrance', { animate: !capture });
    ui.toast('已回到当前机位原点');
  },
  onGoHome() {
    if (!ready) return;
    if (document.pointerLockElement) document.exitPointerLock();
    leaveWalk();
    ui.showResumeStrip(false);
    selectCamera(campusScope ? 'south-gate' : 'entrance', { animate: !capture });
    ui.toast(campusScope ? '已返回南门' : '已返回南馆入口');
  },
  onResumeWalk() {
    if (!ready) return;
    requestControls();
  },
  onJumpPoint(wx, wz) {
    if (!ready || !campusScope) return;
    if (document.pointerLockElement) document.exitPointerLock();
    exact = false;
    walking = true;
    mode = 'flight';
    document.body.setAttribute('data-flight', '');
    flightBtn.setAttribute('aria-pressed', 'true');
    walk.textContent = '飞行中';
    camera.fov = settings.fov;
    camera.updateProjectionMatrix();
    camera.position.set(wx, Math.max(camera.position.y, 48), wz);
    ui.toast('已跳转至地图选点（按 F 降落）');
    dirty = true;
  },
  onScreenshot() {
    renderFrame(true);
    const link = document.createElement('a');
    link.download = `xjtu-${campusScope ? 'campus' : 'library'}-${currentCamera || 'view'}.png`;
    link.href = renderer.domElement.toDataURL('image/png');
    link.click();
    ui.toast('已保存当前画面截图');
  },
  async onShareLink() {
    const url = new URL(location.href);
    url.searchParams.delete('capture');
    url.searchParams.set('scope', campusScope ? 'campus' : 'library');
    if (currentCamera) url.searchParams.set('camera', currentCamera);
    url.searchParams.set('pos', camera.position.toArray().map(n => n.toFixed(1)).join(','));
    url.searchParams.set('rot', [angles.x, angles.y].map(n => n.toFixed(3)).join(','));
    try {
      await navigator.clipboard.writeText(url.toString());
      ui.toast('已复制当前视角链接');
    } catch {
      ui.toast('请从地址栏复制链接');
    }
  },
  onToggleFullscreen() {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
    else document.exitFullscreen?.();
  },
  onCompare(forcedKey) {
    const key = forcedKey || currentCamera;
    if (!key) return;
    const allowed = metadata.reviewCameras || (metadata.sourceImages ? ['interior', 'exterior', 'north', 'ground', 'roof'] : ['interior', 'exterior']);
    if (!allowed.includes(key)) {
      ui.toast('当前机位暂无离线基准图，请切换至九组验收机位');
      return;
    }
    selectCamera(key);
    renderFrame(true);
    const webUrl = renderer.domElement.toDataURL('image/png');
    const blenderUrl = new URL('blender-' + key + '.png', assetRoot).href;
    ui.showComparison(webUrl, blenderUrl, CAMERA_LABELS[key] || key);
  },
  onCloseCompare() {
    dirty = true;
  },
});

if (campusScope) {
  document.title = '西安交通大学 · 兴庆校区三维漫游';
  document.getElementById('scene-title').textContent = '兴庆校区';
  document.getElementById('loader-title').textContent = '兴庆校区三维数字孪生';
} else {
  document.title = '钱学森图书馆 · 三维漫游';
  document.getElementById('scene-title').textContent = '钱学森图书馆';
  document.getElementById('loader-title').textContent = '钱学森图书馆三维数字孪生';
}

function getEffectiveTier(key, configMap, order) {
  const baseIdx = order.indexOf(settings[key]);
  if (!settings.adaptive || settings.preset !== 'auto' || baseIdx < 0) return configMap[settings[key]];
  const shifted = THREE.MathUtils.clamp(baseIdx + governor.tierOffset, 0, order.length - 1);
  return configMap[order[shifted]];
}

function applyRuntimeSettings(reason = 'all') {
  const vegCfg = getEffectiveTier('vegetation', VEGETATION_CONFIG, ['low', 'medium', 'high', 'ultra']);
  const groundCfg = GROUND_CONFIG[settings.ground] || GROUND_CONFIG.high;
  const aoCfg = getEffectiveTier('ao', AO_CONFIG, ['off', 'low', 'high', 'ultra']);
  const atmCfg = ATMOSPHERE_CONFIG[settings.atmosphere] || ATMOSPHERE_CONFIG.layer;
  const refCfg = REFLECTION_CONFIG[settings.reflections] || REFLECTION_CONFIG.mirror;
  const shCfg = SHADOW_CONFIG[settings.shadows] || SHADOW_CONFIG.soft;

  // Global shader uniforms
  setGlobalSurfaceParams({
    wind: settings.wind && !capture ? vegCfg.windScale : 0,
    alphaBoost: vegCfg.alphaBoost,
    leafBacklight: vegCfg.backlight,
    waterRipple: refCfg.waterRipple,
    bumpScale: groundCfg.bumpScale,
  });

  // Post-processing AO / Vignette / MSAA / FXAA / CAS Sharpen
  const sharpenVal = SHARPEN_CONFIG[settings.sharpen] ?? SHARPEN_CONFIG.med;
  contactLighting.configureAO(aoCfg);
  contactLighting.setVignette(settings.vignette && !capture ? 0.22 : 0.0);
  contactLighting.setFxaa(!capture && settings.aa === 'fxaa');
  contactLighting.setSharpen(capture ? 0 : sharpenVal);
  if (reason === 'all' || reason === 'aa' || reason === 'preset') {
    const baseSamples = AA_CONFIG[settings.aa] ?? 0;
    const samples = capture ? 2 : (hardware.tier === 'high' ? Math.min(2, baseSamples) : 0);
    contactLighting.quality(samples);
  }

  // Atmospheric aerial perspective fog
  if (!capture && atmCfg.density > 0) {
    scene.fog = new THREE.FogExp2(atmCfg.color, atmCfg.density);
  } else {
    scene.fog = null;
  }

  // Reflections & environment intensity (keep matte architecture realistic, preserve crisp glass/water reflections)
  scene.environmentIntensity = refCfg.envIntensity;
  for (const mat of allMaterials) {
    if (mat.userData.category === 'water') mat.envMapIntensity = refCfg.waterBoost;
    else if (mat.userData.category === 'glass') mat.envMapIntensity = refCfg.glassBoost;
    else mat.envMapIntensity = mat.userData.baseEnvIntensity ?? 0.48;
    if (reason === 'all' || reason === 'ground' || reason === 'preset') {
      for (const texKey of ['map', 'normalMap', 'roughnessMap', 'metalnessMap']) {
        const tex = mat[texKey];
        if (tex?.isTexture && tex.anisotropy !== groundCfg.anisotropy) {
          tex.anisotropy = groundCfg.anisotropy;
          tex.needsUpdate = true;
        }
      }
    }
  }

  // Shadows
  if (shadow && !query.has('noshadow')) {
    renderer.shadowMap.enabled = shCfg.enabled;
    shadow.castShadow = shCfg.enabled;
    if (shadow.shadow.mapSize.x !== shCfg.size) {
      shadow.shadow.map?.dispose();
      shadow.shadow.map = null;
      shadow.shadow.mapSize.set(shCfg.size, shCfg.size);
    }
    updateShadow();
    renderer.shadowMap.needsUpdate = true;
  }

  // Vegetation priority: thin density evenly & toggle vegetation shadow casting independently of architecture!
  for (const rec of vegetationRecords) {
    if (!rec.mesh?.parent) continue;
    const isCtx = rec.isContext;
    const ratio = isCtx ? Math.min(1, vegCfg.density * 0.92) : vegCfg.density;
    if (rec.mesh.isInstancedMesh) {
      rec.mesh.count = Math.max(1, Math.round(rec.fullCount * ratio));
    }
    rec.mesh.castShadow = !isCtx && vegCfg.shadows && shCfg.enabled;
  }

  // Streaming concurrency & altitude-aware tile budgets
  if (spatial) {
    const isHighGpu = hardware.tier === 'high' && settings.preset !== 'low' && settings.preset !== 'medium';
    spatial.configure({
      concurrency: settings.prefetch ? (isHighGpu ? 3 : 2) : 1,
      prefetch: Boolean(settings.prefetch),
      maxResident: isHighGpu ? 9 : (settings.vegetation === 'low' ? 5 : 6),
      maxResidentHigh: isHighGpu ? 4 : 2,
    });
  }

  // FOV & Resize
  if (!exact) {
    camera.fov = settings.fov;
    camera.updateProjectionMatrix();
  }
  resize();
}

function resize() {
  dirty = true;
  const width = capture ? 1280 : viewport.clientWidth;
  const height = capture ? 800 : viewport.clientHeight;
  const frameWidth = exact ? Math.min(width, Math.round(height * 1.6)) : width;
  const frameHeight = exact ? Math.min(height, Math.round(width / 1.6)) : height;
  const scale = settings.adaptive && settings.preset === 'auto' ? governor.scale : settings.renderScale;
  const nativeDpr = Math.min(devicePixelRatio || 1, 2);
  // Stable crisp pixel ratio: never slash resolution to blurry 0.55x on movement or reallocate render targets mid-motion!
  let dpr;
  if (capture) {
    dpr = 1;
  } else if (hardware.tier !== 'high' && (settings.preset === 'auto' || settings.preset === 'low' || settings.preset === 'medium')) {
    // On iGPU / laptop displays, cap effective DPR cleanly around 1.0x * scale (0.75-1.05x) for crisp edges & steady 20+ FPS.
    dpr = Math.min(1.15, Math.max(0.72, Math.min(nativeDpr, 1.25) * scale));
  } else if (settings.stillClarity) {
    const restFloor = Math.min(nativeDpr, 1.25);
    dpr = Math.max(restFloor, nativeDpr * Math.max(scale, 1.0));
  } else {
    dpr = Math.max(0.72, nativeDpr * scale);
  }
  renderer.setPixelRatio(Math.max(0.65, dpr));
  renderer.setSize(frameWidth, frameHeight);
  contactLighting.resize();
  if (!exact) {
    camera.aspect = frameWidth / frameHeight;
    camera.updateProjectionMatrix();
  }
}

function hit(origin, rayDirection, far) {
  cast.set(origin, rayDirection);
  cast.far = far;
  cast.firstHitOnly = true;
  let closest;
  const tail = origin.clone().addScaledVector(rayDirection, far);
  const cell = value => Math.floor(value / collisionCell);
  const candidates = new Set(wideCollision);
  for (let x = cell(Math.min(origin.x, tail.x)); x <= cell(Math.max(origin.x, tail.x)); x++) {
    for (let z = cell(Math.min(origin.z, tail.z)); z <= cell(Math.max(origin.z, tail.z)); z++) {
      for (const item of collision.get(x + '/' + z) || []) candidates.add(item);
    }
  }
  for (const { mesh, bounds, proxy } of candidates) {
    if (!cast.ray.intersectBox(bounds, point) || (!bounds.containsPoint(origin) && point.distanceTo(origin) > cast.far)) continue;
    mesh.geometry.boundsTree ??= new MeshBVH(mesh.geometry, { indirect: true });
    proxy.matrixWorld.copy(mesh.matrixWorld);
    const hits = cast.intersectObject(proxy, false);
    if (hits.length) {
      closest = hits[0];
      cast.far = closest.distance;
    }
  }
  return closest;
}

const collisionMaterial = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });

function isVegetationMesh(mesh) {
  if (mesh.userData.isVegetation) return true;
  const mats = [mesh.material].flat();
  return mats.some(m =>
    m.userData.category === 'vegetation' ||
    m.alphaTest > 0 ||
    /leaf|foliage|canopy|tree|willow|bush|grass|shrub|pine|plane|chestnut|maple|ginkgo|叶|树|草|柳/i.test(`${m.userData?.source || ''} ${m.name || ''}`)
  );
}

// Scrub giant decimated origami bark/branch shards from low-poly tree meshes at runtime so close-up walking looks clean!
function cleanTreeOrigamiGeometry(mesh) {
  const geom = mesh.geometry;
  if (!geom || geom.userData._origamiCleaned) return;
  const mats = [mesh.material].flat();
  const isWoodOrTree = mats.some(m =>
    /bark|trunk|wood|branch|twig|tree|willow|plane|maple|ginkgo|pine|乔木|树|枝|干|梧桐/i.test(`${m.userData?.source || ''} ${m.name || ''}`)
  );
  if (!isWoodOrTree) return;
  const pos = geom.getAttribute('position');
  if (!pos || pos.count < 3) return;
  geom.userData._origamiCleaned = true;

  const isAlphaLeaf = mats.some(m => m.alphaTest > 0 || m.userData.category === 'vegetation');
  // Threshold: real branch/leaf triangles are compact; decimated origami shards span >2.1m!
  const maxAllowedEdge = isAlphaLeaf ? 2.85 : 2.15;
  const maxEdgeSq = maxAllowedEdge * maxAllowedEdge;
  const idx = geom.getIndex();

  if (idx) {
    const arr = idx.array;
    let removed = 0;
    for (let i = 0; i < arr.length; i += 3) {
      const a = arr[i], b = arr[i + 1], c = arr[i + 2];
      const ax = pos.getX(a), ay = pos.getY(a), az = pos.getZ(a);
      const bx = pos.getX(b), by = pos.getY(b), bz = pos.getZ(b);
      const cx = pos.getX(c), cy = pos.getY(c), cz = pos.getZ(c);
      const e1 = (ax - bx) ** 2 + (ay - by) ** 2 + (az - bz) ** 2;
      const e2 = (bx - cx) ** 2 + (by - cy) ** 2 + (bz - cz) ** 2;
      const e3 = (cx - ax) ** 2 + (cy - ay) ** 2 + (cz - az) ** 2;
      if (e1 > maxEdgeSq || e2 > maxEdgeSq || e3 > maxEdgeSq) {
        arr[i + 1] = a;
        arr[i + 2] = a;
        removed++;
      }
    }
    if (removed > 0) idx.needsUpdate = true;
  } else {
    let removed = 0;
    for (let i = 0; i < pos.count; i += 3) {
      const ax = pos.getX(i), ay = pos.getY(i), az = pos.getZ(i);
      const bx = pos.getX(i + 1), by = pos.getY(i + 1), bz = pos.getZ(i + 1);
      const cx = pos.getX(i + 2), cy = pos.getY(i + 2), cz = pos.getZ(i + 2);
      const e1 = (ax - bx) ** 2 + (ay - by) ** 2 + (az - bz) ** 2;
      const e2 = (bx - cx) ** 2 + (by - cy) ** 2 + (bz - cz) ** 2;
      const e3 = (cx - ax) ** 2 + (cy - ay) ** 2 + (cz - az) ** 2;
      if (e1 > maxEdgeSq || e2 > maxEdgeSq || e3 > maxEdgeSq) {
        pos.setXYZ(i + 1, ax, ay, az);
        pos.setXYZ(i + 2, ax, ay, az);
        removed++;
      }
    }
    if (removed > 0) pos.needsUpdate = true;
  }
}

// Shuffle instance matrices deterministically so density thinning removes trees evenly instead of one corner.
function shuffleMatricesInPlace(mesh) {
  const n = mesh.count;
  if (n < 3) return;
  const a = new THREE.Matrix4();
  const b = new THREE.Matrix4();
  let seed = (mesh.id * 2654435761) >>> 0;
  for (let i = n - 1; i > 0; i--) {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const j = seed % (i + 1);
    mesh.getMatrixAt(i, a);
    mesh.getMatrixAt(j, b);
    mesh.setMatrixAt(i, b);
    mesh.setMatrixAt(j, a);
  }
  mesh.instanceMatrix.needsUpdate = true;
}

function registerVegetationMesh(mesh, isContext = false, cellId = null) {
  mesh.userData.isVegetation = true;
  mesh.userData.isContext = isContext;
  if (mesh.isInstancedMesh) shuffleMatricesInPlace(mesh);
  const vegCfg = VEGETATION_CONFIG[settings.vegetation] || VEGETATION_CONFIG.high;
  const shCfg = SHADOW_CONFIG[settings.shadows] || SHADOW_CONFIG.soft;
  mesh.castShadow = !isContext && vegCfg.shadows && shCfg.enabled;
  mesh.receiveShadow = true;
  const rec = { mesh, fullCount: mesh.isInstancedMesh ? mesh.count : 1, isContext, cellId };
  if (mesh.isInstancedMesh) {
    const ratio = isContext ? Math.min(1, vegCfg.density * 0.92) : vegCfg.density;
    mesh.count = Math.max(1, Math.round(rec.fullCount * ratio));
  }
  vegetationRecords.push(rec);
  return rec;
}

function prepareMeshes(node, useCollision = true, isContext = false, cellId = null) {
  node.updateMatrixWorld(true);
  const materials = new Set();
  const collisionItems = [];
  const vegRefs = [];
  let meshes = 0;
  const refCfg = REFLECTION_CONFIG[settings.reflections] || REFLECTION_CONFIG.mirror;
  const groundCfg = GROUND_CONFIG[settings.ground] || GROUND_CONFIG.high;

  node.traverse(mesh => {
    if (!mesh.isMesh) return;
    meshes++;
    // Downgrade opaque non-glass/non-water MeshPhysicalMaterial to equivalent MeshStandardMaterial (~45% faster on iGPU).
    const rawSurfaces = [mesh.material].flat();
    let swapped = false;
    const optSurfaces = rawSurfaces.map(mat => {
      if (!mat) return mat;
      if (downgradedMaterials.has(mat)) {
        const cached = downgradedMaterials.get(mat);
        if (cached !== mat) swapped = true;
        return cached;
      }
      const opt = optimizeMaterialForRealtime(mat, mat.userData?.category);
      downgradedMaterials.set(mat, opt);
      if (opt !== mat) swapped = true;
      return opt;
    });
    if (swapped) {
      mesh.material = Array.isArray(mesh.material) ? optSurfaces : optSurfaces[0];
    }
    const surfaces = optSurfaces;
    for (const material of surfaces) {
      if (!material || materials.has(material)) continue;
      if (isContext) material.userData.distant = true;
      irradiance?.install(material);
      if (material.userData.category === 'water') material.envMapIntensity = refCfg.waterBoost;
      else if (material.userData.category === 'glass') material.envMapIntensity = refCfg.glassBoost;
      else material.envMapIntensity = material.userData.baseEnvIntensity ?? 0.48;
      for (const texKey of ['map', 'normalMap', 'roughnessMap', 'metalnessMap']) {
        if (material[texKey]?.isTexture) material[texKey].anisotropy = groundCfg.anisotropy;
      }
      materials.add(material);
      allMaterials.add(material);
    }

    const veg = isVegetationMesh(mesh);
    cleanTreeOrigamiGeometry(mesh);
    // Freeze static world matrices so Three.js skips redundant matrix multiplies for thousands of campus meshes every frame.
    mesh.matrixAutoUpdate = false;
    mesh.frustumCulled = true;
    if (!mesh.geometry.boundingSphere) mesh.geometry.computeBoundingSphere();
    const localSphere = mesh.geometry.boundingSphere;
    let worldRadius = Infinity;
    if (localSphere) {
      _cullSphere.copy(localSphere).applyMatrix4(mesh.matrixWorld);
      worldRadius = _cullSphere.radius;
    }

    if (veg) {
      mesh.userData.isVegetation = true;
      mesh.userData.isContext = isContext;
      const shCfg = SHADOW_CONFIG[settings.shadows] || SHADOW_CONFIG.soft;
      const vegCfg = VEGETATION_CONFIG[settings.vegetation] || VEGETATION_CONFIG.high;
      mesh.castShadow = !isContext && vegCfg.shadows && shCfg.enabled && worldRadius >= 1.2;
      mesh.receiveShadow = true;
      if (!mesh.userData.usdPointInstance) vegRefs.push(registerVegetationMesh(mesh, isContext, cellId));
    } else {
      // Buildings & terrain keep full shadow fidelity; skip sub-texel tiny props (<1.1m) from shadow pass to save GPU draw calls.
      mesh.castShadow = !isContext && worldRadius >= 1.1;
      mesh.receiveShadow = true;
      if (!isContext && !mesh.isInstancedMesh && worldRadius > 0.01 && worldRadius < 6.2) {
        smallDetailRecords.push({
          mesh,
          cx: _cullSphere.center.x,
          cy: _cullSphere.center.y,
          cz: _cullSphere.center.z,
          r: worldRadius,
          cellId,
        });
      }
    }

    if (!useCollision) return;
    for (let ancestor = mesh; ancestor; ancestor = ancestor.parent) {
      if (!ancestor.visible) return;
    }
    if (mesh.isInstancedMesh || veg || surfaces.every(mat => mat.alphaTest > 0 || mat.opacity < 0.5)) return;
    if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
    const bounds = mesh.geometry.boundingBox.clone().applyMatrix4(mesh.matrixWorld);
    if (bounds.max.y < -7) return;
    const proxy = new THREE.Mesh(mesh.geometry, collisionMaterial);
    proxy.raycast = acceleratedRaycast;
    const item = { mesh, bounds, proxy, keys: [] };
    collisionItems.push(item);
    const x0 = Math.floor(bounds.min.x / collisionCell);
    const x1 = Math.floor(bounds.max.x / collisionCell);
    const z0 = Math.floor(bounds.min.z / collisionCell);
    const z1 = Math.floor(bounds.max.z / collisionCell);
    if ((x1 - x0 + 1) * (z1 - z0 + 1) > 20) wideCollision.push(item);
    else {
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          const key = x + '/' + z;
          if (!collision.has(key)) collision.set(key, []);
          collision.get(key).push(item);
          item.keys.push(key);
        }
      }
    }
  });
  return { meshes, materials, collisionItems, vegRefs };
}

// Merge instanced meshes across wider bins (72m in tiles, whole cell in context) to slash draw calls dramatically.
function batchVegetation(node, destination = scene, spacing = 72, isContext = false, cellId = null) {
  const bins = new Map();
  const location = new THREE.Vector3();
  const targets = Array.isArray(node) ? node : [node];
  for (const root of targets) {
    root.traverse(mesh => {
      if (!mesh.isMesh || !mesh.userData.usdPointInstance) return;
      location.setFromMatrixPosition(mesh.matrixWorld);
      const tile = spacing === Infinity
        ? [0, 0]
        : [Math.floor(location.x / spacing), Math.floor(location.z / spacing)];
      const key = [mesh.geometry.id, ...[mesh.material].flat().map(m => m.id), ...tile].join('/');
      if (!bins.has(key)) bins.set(key, []);
      bins.get(key).push(mesh);
    });
  }
  const batches = [];
  const vegRefs = [];
  for (const instances of bins.values()) {
    if (instances.length < 2) continue;
    const first = instances[0];
    const veg = isVegetationMesh(first);
    // Keep InstancedMesh for vegetation (dynamic density control) and high-repeat props (>=24 instances).
    // Leave small non-vegetation repeats (2-23x architectural parts/furniture) for mergeStaticMeshes so they collapse by material!
    if (!veg && instances.length < 24) continue;
    const batch = new THREE.InstancedMesh(first.geometry, first.material, instances.length);
    instances.forEach((mesh, index) => {
      batch.setMatrixAt(index, mesh.matrixWorld);
      mesh.removeFromParent();
    });
    batch.computeBoundingSphere();
    batch.matrixAutoUpdate = false;
    batch.updateMatrixWorld(true);
    batch.frustumCulled = true;
    if (veg) {
      vegRefs.push(registerVegetationMesh(batch, isContext, cellId));
    } else {
      batch.castShadow = !isContext;
      batch.receiveShadow = true;
    }
    destination.add(batch);
    batches.push(batch);
  }
  return { batches, vegRefs };
}

// Merge static non-instanced meshes by material/spatial cell to cut draw calls 80-92% with zero visual loss.
function applyStaticBatching(roots, { destination, gridSize = 144, isContext = false, separateSmallRadius = 0, cellId = null } = {}) {
  const result = mergeStaticMeshes(roots, { destination, gridSize, isContext, separateSmallRadius });
  batchMergeStats.candidates += result.stats.candidates;
  batchMergeStats.mergedMeshes += result.stats.mergedMeshes;
  batchMergeStats.createdBatches += result.stats.createdBatches;
  if (result.replacedMeshes.size > 0) {
    for (let i = smallDetailRecords.length - 1; i >= 0; i--) {
      if (result.replacedMeshes.has(smallDetailRecords[i].mesh)) smallDetailRecords.splice(i, 1);
    }
    for (let i = vegetationRecords.length - 1; i >= 0; i--) {
      if (result.replacedMeshes.has(vegetationRecords[i].mesh)) vegetationRecords.splice(i, 1);
    }
  }
  for (const sb of result.smallBatches) {
    smallDetailRecords.push({ ...sb, cellId });
  }
  return result;
}

// Create an instant ground-level campus blueprint base plane so unstreamed regions NEVER look empty.
function createCampusGroundBase() {
  const { canvas, bounds } = createCampusBaseTexture(1024);
  const [minX, maxX, minZ, maxZ] = bounds;
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.generateMipmaps = true;
  texture.anisotropy = 8;
  const geo = new THREE.PlaneGeometry(maxX - minX, maxZ - minZ);
  geo.rotateX(-Math.PI / 2);
  const mat = new THREE.MeshStandardMaterial({
    map: texture,
    roughness: 0.96,
    metalness: 0.0,
    polygonOffset: true,
    polygonOffsetFactor: 2,
    polygonOffsetUnits: 2,
  });
  const plane = new THREE.Mesh(geo, mat);
  plane.position.set((minX + maxX) * 0.5, -5.6, (minZ + maxZ) * 0.5);
  plane.receiveShadow = true;
  plane.castShadow = false;
  plane.name = 'campus-blueprint-base';
  scene.add(plane);
  return plane;
}

// Progressive campus context manager: supports both legacy per-cell prototypes and export-layer pre-merged radial chunks!
function createProgressiveContext(definitions, chunkMetaList = [], premerged = false) {
  const cells = new Map();
  const detailedHidden = new Set();
  const chunks = [];
  const chunkMetaByFile = new Map(chunkMetaList.map((m, idx) => [m.file, { ...m, idx }]));

  function getCell(id) {
    if (!cells.has(id)) {
      const group = new THREE.Group();
      const batches = new THREE.Group();
      const [cx, cy] = id.split('/').map(Number);
      group.userData.center = new THREE.Vector3((cx + 0.5) * 144, 0, -(cy + 0.5) * 144);
      batches.userData.center = group.userData.center;
      scene.add(group, batches);
      cells.set(id, { roots: [], group, batches, inDetail: detailedHidden.has(id) });
    }
    return cells.get(id);
  }

  return {
    get count() { return premerged ? chunks.length : cells.size; },
    addPart(node, { useCollision = false, file = null } = {}) {
      node.rotation.x = -Math.PI / 2;
      scene.add(node);
      prepareMeshes(node, useCollision, !useCollision);

      if (premerged) {
        const meta = file ? chunkMetaByFile.get(file) : null;
        const archGroup = new THREE.Group();
        const treeBatches = new THREE.Group();
        scene.add(archGroup, treeBatches);
        const treeCellRoots = new Map();
        const chunkCells = meta?.cells || [];
        const cellGroupsMeta = meta?.cellGroups || null;
        const cellArchGroups = new Map();
        const center = meta?.center
          ? new THREE.Vector3(meta.center[0], meta.center[1], meta.center[2])
          : new THREE.Vector3(0, 15, 0);
        const radius = meta?.radius || 220;

        // Strong depth bias on pre-merged context so full-detail ground tiles ALWAYS win cleanly across cell boundaries with zero z-fighting!
        // Collect reparenting targets BEFORE mutating children (never reparent inside node.traverse!).
        const toMoveArch = [];
        const toMoveCellArch = [];
        node.traverse(object => {
          if (object.isMesh && !object.userData.isVegetation && !object.userData.usdPointInstance) {
            for (const mat of [object.material].flat()) {
              if (mat && mat.userData?.distant) {
                mat.polygonOffset = true;
                mat.polygonOffsetFactor = 10;
                mat.polygonOffsetUnits = 24;
              }
            }
          }
          const prim = object.userData.usdPointInstancer?.primPath || object.userData['primMeta.absPath'];
          if (!prim) return;
          const parts = prim.split('/');
          if (parts.length < 3) return;
          const primName = parts[2];
          if (primName.startsWith('ContextCell_') && cellGroupsMeta?.[primName]) {
            if (object.isMesh) {
              object.userData.isContext = true;
              toMoveCellArch.push({ obj: object, cellId: cellGroupsMeta[primName] });
            }
          } else if (primName.startsWith('ContextChunk_')) {
            if (object.isMesh) {
              object.userData.isContext = true;
              toMoveArch.push(object);
            }
          } else if (parts.length === 3) {
            const id = definitions[primName];
            if (!id) return;
            const cell = getCell(id);
            cell.roots.push(object);
            object.visible = !cell.inDetail;
            if (!treeCellRoots.has(id)) treeCellRoots.set(id, []);
            treeCellRoots.get(id).push(object);
          }
        });
        for (const obj of toMoveArch) archGroup.attach(obj);
        for (const { obj, cellId } of toMoveCellArch) {
          if (!cellArchGroups.has(cellId)) {
            const g = new THREE.Group();
            const [cx, cy] = cellId.split('/').map(Number);
            g.userData.center = new THREE.Vector3((cx + 0.5) * 144, 15, -(cy + 0.5) * 144);
            scene.add(g);
            cellArchGroups.set(cellId, g);
          }
          cellArchGroups.get(cellId).attach(obj);
        }
        for (const [id, roots] of treeCellRoots) {
          const cell = getCell(id);
          cell.batches.visible = !cell.inDetail;
          batchVegetation(roots, cell.batches, Infinity, true, id);
          campusSkeleton?.setCellLoaded(id, true);
        }
        for (const cid of chunkCells) {
          campusSkeleton?.setCellLoaded(cid, true);
        }
        chunks.push({
          file,
          kind: meta?.kind || 'ring',
          cells: chunkCells,
          archGroup,
          cellArchGroups,
          treeBatches,
          center,
          radius,
        });
        dirty = true;
        return;
      }

      const cellRoots = new Map();
      node.traverse(object => {
        const prim = object.userData.usdPointInstancer?.primPath || object.userData['primMeta.absPath'];
        if (!prim || prim.split('/').length !== 3) return;
        const id = definitions[prim.split('/')[2]];
        if (!id) return;
        const cell = getCell(id);
        cell.roots.push(object);
        object.visible = !cell.inDetail;
        if (!cellRoots.has(id)) cellRoots.set(id, []);
        cellRoots.get(id).push(object);
      });
      for (const [id, roots] of cellRoots) {
        const cell = getCell(id);
        cell.batches.visible = !cell.inDetail;
        batchVegetation(roots, cell.batches, Infinity, true, id);
        applyStaticBatching(roots, { destination: cell.batches, gridSize: Infinity, isContext: true, cellId: id });
        campusSkeleton?.setCellLoaded(id, true);
      }
      // Context meshes do not cast shadows; skip redundant full-scene shadow map redraws on every part arrival.
      dirty = true;
    },
    show(id, visible) {
      if (!visible) detailedHidden.add(id);
      else detailedHidden.delete(id);
      const cell = cells.get(id);
      if (!cell) return;
      cell.inDetail = !visible;
      cell.batches.visible = visible;
      for (const root of cell.roots) root.visible = visible;
    },
    hasCell(id) {
      if (premerged) {
        return chunks.some(ch => ch.cells.includes(id));
      }
      const cell = cells.get(id);
      return Boolean(cell && (cell.roots.length > 0 || cell.batches.children.length > 0));
    },
    cullByDistance(pos, highView, frustum = null, aerialHlod = false) {
      const vegCfg = VEGETATION_CONFIG[settings.vegetation] || VEGETATION_CONFIG.high;
      const maxDist = highView ? Math.max(1300, vegCfg.contextDist * 3.0) : Math.max(380, vegCfg.contextDist + 180);
      const maxDistSq = maxDist * maxDist;
      let hiddenCount = 0;

      if (premerged && chunks.length > 0) {
        for (let i = 0; i < chunks.length; i++) {
          const ch = chunks[i];
          const dist = ch.center.distanceTo(pos);
          let show = (dist - ch.radius) <= maxDist;
          if (show && frustum) {
            _cullSphere.set(ch.center, ch.radius);
            if (!frustum.intersectsSphere(_cullSphere)) show = false;
          }
          // Single source of truth: hide ONLY the exact 144m core cell when its detail tile is ACTUALLY visible!
          if (ch.cellArchGroups && ch.cellArchGroups.size > 0) {
            for (const [cid, cg] of ch.cellArchGroups.entries()) {
              const detailOn = !aerialHlod && (residentTileNodes.get(cid)?.visible ?? false);
              let cShow = show && !detailOn;
              if (cShow && frustum && cg.userData.center) {
                _cullSphere.set(cg.userData.center, 118);
                if (!frustum.intersectsSphere(_cullSphere)) cShow = false;
              }
              if (!cShow) hiddenCount++;
              if (cg.visible !== cShow) cg.visible = cShow;
            }
            if (ch.archGroup.visible) ch.archGroup.visible = false;
            continue;
          }
          // On ground level, hide chunk arch meshes once ALL cells in the chunk have visible detail tiles
          // (keeps neighboring landmarks visible while streaming; strong depth bias above keeps ground floor clean).
          if (show && !aerialHlod && ch.cells.length > 0 && ch.cells.every(id => residentTileNodes.get(id)?.visible)) {
            show = false;
          }
          if (!show) hiddenCount++;
          if (ch.archGroup.visible !== show) ch.archGroup.visible = show;
        }
      }

      for (const [id, cell] of cells.entries()) {
        const detailActive = cell.inDetail && !aerialHlod && (residentTileNodes.get(id)?.visible ?? false);
        if (detailActive) {
          if (cell.batches.visible) {
            cell.batches.visible = false;
            for (const root of cell.roots) root.visible = false;
          }
          continue;
        }
        const c = cell.batches.userData.center;
        let show = !c || c.distanceToSquared(pos) <= maxDistSq;
        if (show && frustum && c) {
          _cullSphere.set(c, 138);
          if (!frustum.intersectsSphere(_cullSphere)) show = false;
        }
        if (!premerged && !show) hiddenCount++;
        if (cell.batches.visible !== show) {
          cell.batches.visible = show;
          for (const root of cell.roots) root.visible = show;
        }
      }
      lastCulledSummary.contextHidden = hiddenCount;
    },
  };
}

function disposeCampusTile(tile) {
  tile.node.removeFromParent();
  const geometries = new Set();
  const materials = new Set();
  const add = mesh => {
    if (!mesh.isMesh) return;
    geometries.add(mesh.geometry);
    for (const material of [mesh.material].flat()) materials.add(material);
  };
  tile.node.traverse(add);
  for (const batch of tile.batches) {
    add(batch);
    batch.removeFromParent();
    batch.dispose?.();
  }
  const deadMeshes = new Set(tile.batches);
  tile.node.traverse(m => { if (m.isMesh) deadMeshes.add(m); });
  for (let i = vegetationRecords.length - 1; i >= 0; i--) {
    if (deadMeshes.has(vegetationRecords[i].mesh)) vegetationRecords.splice(i, 1);
  }
  for (let i = smallDetailRecords.length - 1; i >= 0; i--) {
    if (deadMeshes.has(smallDetailRecords[i].mesh)) smallDetailRecords.splice(i, 1);
  }
  if (tile.id) residentTileNodes.delete(tile.id);
  for (const item of tile.collisionItems) {
    if (item.keys.length) {
      for (const key of item.keys) {
        const bucket = collision.get(key);
        const at = bucket?.indexOf(item) ?? -1;
        if (at >= 0) bucket.splice(at, 1);
        if (!bucket?.length) collision.delete(key);
      }
    } else {
      const at = wideCollision.indexOf(item);
      if (at >= 0) wideCollision.splice(at, 1);
    }
    geometries.add(item.mesh.geometry);
  }
  const textures = new Set();
  for (const material of materials) {
    allMaterials.delete(material);
    for (const value of Object.values(material)) if (value?.isTexture && !value.userData.sharedSource) textures.add(value);
    material.dispose();
  }
  for (const texture of textures) texture.dispose();
  for (const geometry of geometries) geometry.dispose();
  dirty = true;
}

function selectCamera(key, { animate = false } = {}) {
  const reference = metadata.cameras[key];
  if (!reference) return;
  if (ready) status.hidden = true;
  currentCamera = key;
  const targetPos = new THREE.Vector3();
  const targetQuat = new THREE.Quaternion();
  const targetScale = new THREE.Vector3();
  matrixFrom(reference.matrix).decompose(targetPos, targetQuat, targetScale);
  // Default ground/walk viewpoint sits cleanly on top of Four Inventions Plaza (never underground).
  if (key === 'entrance') {
    const plazaY = findTopGround(PLAZA_SPAWN.x, PLAZA_SPAWN.z, 4.6) + eye;
    targetPos.set(PLAZA_SPAWN.x, plazaY, PLAZA_SPAWN.z);
  }
  // Lower the default campus-overview altitude to ~122m framing Main Building, Four Inventions Plaza & Qian Xuesen Library.
  const overrideOverview = key === 'campus-overview' && campusScope && !capture && targetPos.y > 160;
  if (overrideOverview) {
    targetPos.set(88, 122, 320);
    const lookHelper = new THREE.Object3D();
    lookHelper.position.copy(targetPos);
    lookHelper.lookAt(-6, 14, 80);
    targetQuat.copy(lookHelper.quaternion);
  }

  if (animate && ready && !capture) {
    exact = false;
    camera.fov = settings.fov;
    camera.updateProjectionMatrix();
    transition = {
      startPos: camera.position.clone(),
      startQuat: camera.quaternion.clone(),
      endPos: targetPos,
      endQuat: targetQuat,
      t: 0,
      duration: 0.65,
      reference,
    };
  } else {
    transition = null;
    exact = !overrideOverview;
    camera.position.copy(targetPos);
    camera.quaternion.copy(targetQuat);
    angles.setFromQuaternion(camera.quaternion);
    if (overrideOverview) {
      camera.fov = settings.fov;
      camera.near = 1.4;
      camera.far = 4800;
      camera.updateProjectionMatrix();
    } else {
      camera.near = reference.near;
      camera.far = reference.far;
      camera.projectionMatrix.copy(matrixFrom(reference.projection));
      camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    }
    resize();
    updateShadow();
  }

  feet = undefined;
  document.querySelectorAll('[data-camera]').forEach(button => {
    button.setAttribute('aria-pressed', String(button.dataset.camera === key));
  });
  const allowedReview = metadata.reviewCameras || (metadata.sourceImages ? ['interior', 'exterior', 'north', 'ground', 'roof'] : ['interior', 'exterior']);
  review.hidden = !allowedReview.includes(key) || !metadata.review;
  if (campusScope && camera.position.y <= 72) {
    // Ground-level view: prioritize the exact cell directly under the camera's look target so the hero landmark
    // (e.g. Qian Xuesen Library viewed from Four Inventions Plaza) never lags behind with its low-res ContextCell!
    const lookDir = camera.getWorldDirection(_tmpVec);
    const lookFocus = camera.position.clone().addScaledVector(lookDir, Math.min(180, camera.position.y < 20 ? 110 : 60));
    spatial?.update(camera.position, performance.now(), lookFocus, lookDir);
  }
  dirty = true;
}

function updateShadow() {
  if (!shadow) return;
  const shCfg = SHADOW_CONFIG[settings.shadows] || SHADOW_CONFIG.soft;
  if (!shCfg.enabled) return;

  const width = campusScope
    ? THREE.MathUtils.clamp(camera.position.y * 2.5, shCfg.minWidth, shCfg.maxWidth)
    : shCfg.minWidth;
  const volume = shadow.shadow.camera;
  const snappedWidth = 2 * Math.round(width / 2);
  const texelWorld = snappedWidth / shCfg.size;

  if (campusScope) {
    const focus = campusFocus();
    const now = performance.now();
    // Only redraw the shadow map when focus shifts > 20% of coverage width (or > 14% when still) — zero redraws on pure camera rotation!
    const snapStep = Math.max(8, texelWorld * 8);
    const x = Math.round(focus.x / snapStep) * snapStep;
    const z = Math.round(focus.z / snapStep) * snapStep;
    const shiftThreshold = snappedWidth * (isMoving ? 0.22 : 0.14);
    const shifted = Math.hypot(x - lastShadowFocusX, z - lastShadowFocusZ) >= shiftThreshold;
    const widthChanged = Math.abs(snappedWidth - lastShadowWidth) > Math.max(24, lastShadowWidth * 0.25);
    if ((shifted || widthChanged) && (!isMoving || now - lastShadowUpdateAt > 360)) {
      shadow.target.position.set(x, 0, z);
      lastShadowFocusX = x;
      lastShadowFocusZ = z;
      lastShadowWidth = snappedWidth;
      Object.assign(volume, {
        left: -snappedWidth / 2, right: snappedWidth / 2,
        bottom: -snappedWidth / 2, top: snappedWidth / 2,
      });
      volume.updateProjectionMatrix();
      renderer.shadowMap.needsUpdate = true;
      lastShadowUpdateAt = now;
    }
  } else {
    shadow.target.position.set(0, 0, -35);
    if (Math.abs(volume.right * 2 - snappedWidth) > 20) {
      Object.assign(volume, {
        left: -snappedWidth / 2, right: snappedWidth / 2,
        bottom: -snappedWidth / 2, top: snappedWidth / 2,
      });
      volume.updateProjectionMatrix();
      renderer.shadowMap.needsUpdate = true;
    }
  }

  // Scale bias dynamically with shadow texel size to eliminate curved shadow-acne moiré rings on grass, roads, and roofs.
  shadow.shadow.normalBias = Math.max(0.085, texelWorld * 1.45);
  shadow.shadow.bias = -Math.max(0.00035, 0.00028 * (snappedWidth / 220));

  // Encode tap tier cleanly for library-shadows.js:
  // <=1.25 = fast 4-tap PCF, <=2.75 = 9-tap soft PCF, >2.75 = Cycles-like PCSS penumbra.
  if (!shCfg.pcss || shCfg.mode === 'fast' || query.has('hardshadow')) {
    shadow.shadow.radius = shCfg.mode === 'pcf' ? 2.1 : 1.0;
  } else {
    shadow.shadow.radius = Math.max(3.0, shadowAngle * 414 * shCfg.size / (volume.right * 2));
  }
  shadow.position.copy(shadow.target.position).add(shadowOffset);
}

function updateInteriorLights() {
  if (!campusScope) return;
  const nearby = camera.position.distanceToSquared(lobbyCenter) < 78 ** 2;
  if (interiorLights[0]?.visible === nearby) return;
  for (const light of interiorLights) light.visible = nearby;
  dirty = true;
}

function campusFocus() {
  _focusVec.copy(camera.position);
  if (_focusVec.y < 85) return _focusVec;
  camera.getWorldDirection(_tmpVec);
  _focusVec.addScaledVector(_tmpVec, Math.min(460, _focusVec.y / Math.max(0.34, -_tmpVec.y)));
  return _focusVec;
}

let aerialHlodActive = false;

function updateSceneVisibility(now) {
  camera.updateMatrixWorld();
  _projScreenMatrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
  _frustum.setFromProjectionMatrix(_projScreenMatrix);
  const pos = camera.position;
  const highView = pos.y > 95;
  // Hysteresis-protected aerial HLOD switch: above 68m, display batched full-campus context instead of
  // 100MB+ street-level detail tiles (slashing aerial triangle count from ~20M to ~2M with crisp visuals!).
  if (!capture && campusScope) {
    if (pos.y > 68) aerialHlodActive = true;
    else if (pos.y < 62) aerialHlodActive = false;
  } else {
    aerialHlodActive = false;
  }
  SHARED_SURFACE_UNIFORMS.uCamAltitude.value = pos.y;

  // Altitude-adaptive foliage density:
  // - Bird's-eye (>68m): show full lightweight context canopy while thinning heavy high-poly ground tree instances!
  // - Ground walk (<22m): show crisp near trees while thinning distant context canopy overdraw.
  if (!capture && vegetationRecords.length > 0) {
    const vegCfg = getEffectiveTier('vegetation', VEGETATION_CONFIG, ['low', 'medium', 'high', 'ultra']);
    const groundWalk = pos.y < 22;
    const ctxScale = groundWalk ? 0.68 : (pos.y > 48 ? 1.0 : 0.85);
    const detailTreeScale = aerialHlodActive ? 0.28 : (isMoving ? 0.82 : 1.0);
    for (let i = 0; i < vegetationRecords.length; i++) {
      const rec = vegetationRecords[i];
      if (!rec.mesh?.parent || !rec.mesh.isInstancedMesh) continue;
      const baseRatio = rec.isContext ? Math.min(1, vegCfg.density * ctxScale) : vegCfg.density * detailTreeScale;
      const desired = Math.max(1, Math.round(rec.fullCount * baseRatio));
      if (rec.mesh.count !== desired) rec.mesh.count = desired;
    }
  }

  // Frustum + HLOD cull loaded detailed tiles:
  // - Above 68m (aerial HLOD): hide street-level detail tiles whenever their context cell is ready.
  // - At ground level: show tiles within 180m in front of camera, fallback distant tiles to lightweight context.
  let tilesHidden = 0;
  if (!capture && residentTileNodes.size > 0) {
    for (const [id, rec] of residentTileNodes.entries()) {
      const hasCtx = campusContext?.hasCell?.(id) ?? false;
      const distSq = rec.center.distanceToSquared(pos);
      let show;
      if (aerialHlodActive && hasCtx) {
        show = false;
      } else if (distSq > 290 * 290 && hasCtx) {
        show = false;
      } else {
        show = distSq < 42 * 42;
        if (!show) {
          _cullSphere.set(rec.center, rec.radius);
          show = _frustum.intersectsSphere(_cullSphere);
        }
      }
      if (!show) tilesHidden++;
      if (rec.visible !== show) {
        rec.visible = show;
        rec.node.visible = show;
        for (const b of rec.batches) b.visible = show;
      }
    }
  }
  lastCulledSummary.tilesHidden = tilesHidden;

  if (campusContext) {
    campusContext.cullByDistance(pos, highView, capture ? null : _frustum, aerialHlodActive);
  }

  // Screen-size / altitude culling for small props (<4.2m) & merged small-detail batches:
  // hides sub-pixel street clutter during aerial flight (>58m) for cleaner visuals & much higher FPS.
  let detailsHidden = 0;
  if (!capture && smallDetailRecords.length > 0) {
    const aerialHide = pos.y > 58;
    const mult = isMoving ? 48 : 68;
    const px = pos.x, py = pos.y, pz = pos.z;
    for (let i = 0; i < smallDetailRecords.length; i++) {
      const rec = smallDetailRecords[i];
      if (!rec.mesh.parent) continue;
      let show = false;
      const tileRec = rec.cellId ? residentTileNodes.get(rec.cellId) : null;
      if (!aerialHide && (!tileRec || tileRec.visible)) {
        const dx = rec.cx - px, dy = rec.cy - py, dz = rec.cz - pz;
        const maxD = rec.r * mult + (rec.batchRadius || 0) + 20;
        show = (dx * dx + dy * dy + dz * dz) <= maxD * maxD;
      }
      if (!show) detailsHidden++;
      if (rec.mesh.visible !== show) rec.mesh.visible = show;
    }
  }
  lastCulledSummary.detailsHidden = detailsHidden;
}

function setupLights() {
  RectAreaLightUniformsLib.init();
  // Restore calibrated Cycles exposure (Blender AgX LUT already encodes the filmic contrast curve).
  const scale = Math.pow(2, metadata.view.exposure);
  renderer.toneMappingExposure = scale;
  const shCfg = SHADOW_CONFIG[settings.shadows] || SHADOW_CONFIG.soft;
  for (const light of metadata.lights) {
    const transform = matrixFrom(light.matrix);
    const color = new THREE.Color().fromArray(light.color);
    if (light.type === 'SUN') {
      // Stronger direct sun balanced with lower flat ambient fill -> Cycles-grade shadow separation.
      shadow = new THREE.DirectionalLight(color, light.power * 0.96);
      shadow.castShadow = shCfg.enabled;
      shadow.shadow.mapSize.set(shCfg.size, shCfg.size);
      Object.assign(shadow.shadow.camera, { left: -122, right: 122, top: 133, bottom: -133, near: 1, far: 415 });
      shadow.shadow.camera.updateProjectionMatrix();
      shadow.shadow.normalBias = 0.048;
      shadow.shadow.bias = -0.00008;
      shadowAngle = Math.tan((light.angle || 0.02) / 2);
      shadowOffset = new THREE.Vector3(0, 0, 1).transformDirection(transform).multiplyScalar(240);
      baseSunOffset = shadowOffset.clone();
      baseSunColor = color.clone();
      baseSunIntensity = light.power * 0.96;
      baseExposure = scale;
      scene.add(shadow, shadow.target);
    }
    if (light.type === 'AREA') {
      const at = new THREE.Vector3().setFromMatrixPosition(transform);
      if (at.distanceTo(lobbyCenter) > 78) continue;
      const width = light.size;
      const height = ['RECTANGLE', 'ELLIPSE'].includes(light.shape) ? light.sizeY : width;
      if (!(width > 0 && height > 0)) continue;
      const area = new THREE.RectAreaLight(color, light.power / (Math.PI * width * height), width, height);
      transform.decompose(area.position, area.quaternion, area.scale);
      scene.add(area);
      interiorLights.push(area);
    }
  }
}

function leaveWalk() {
  walking = false;
  mode = 'walk';
  keys.clear();
  currentSpeed = 0;
  walk.textContent = '开始步行';
  document.body.removeAttribute('data-locked');
  document.body.removeAttribute('data-flight');
  flightBtn.setAttribute('aria-pressed', 'false');
  resize();
}

function requestControls() {
  transition = null;
  walking = true;
  exact = false;
  camera.fov = mode === 'walk' ? settings.fov : Math.min(82, settings.fov + 4);
  camera.near = mode === 'walk' ? 0.12 : Math.max(0.18, Math.min(1.8, camera.position.y * 0.012));
  camera.far = 4800;
  camera.updateProjectionMatrix();
  status.hidden = true;
  resize();
  if (document.pointerLockElement === renderer.domElement) return;
  const lock = renderer.domElement.requestPointerLock?.();
  lock?.catch?.(() => {
    walk.textContent = '拖动环视';
  });
}

// Find the highest walkable ground surface at (x, z) by raycasting down from high above so player never spawns under a slab!
function findTopGround(x, z, fallbackY = 4.2) {
  const topHit = hit(new THREE.Vector3(x, 42, z), down, 62);
  if (topHit && topHit.point.y > -4 && topHit.point.y < 32) {
    const n = topHit.face?.normal?.clone().transformDirection(topHit.object.matrixWorld);
    if (!n || n.y >= 0.45) return topHit.point.y;
  }
  return fallbackY;
}

function beginWalk() {
  if (!ready) return;
  // Never abruptly snap camera if ground exists right below; only move to Four Inventions Plaza when high in the air.
  const floor = hit(camera.position.clone().addScaledVector(camera.up, 1.5), down, 40);
  if (floor && camera.position.y < 38) {
    feet = floor.point.y;
    mode = 'landing';
    landingGround = feet;
    walking = true;
    walk.textContent = '正在降落';
    requestControls();
    return;
  }
  if (campusScope && camera.position.y >= 38) {
    const groundY = findTopGround(PLAZA_SPAWN.x, PLAZA_SPAWN.z, 4.4);
    feet = groundY;
    camera.position.set(PLAZA_SPAWN.x, groundY + eye, PLAZA_SPAWN.z);
    angles.set(-0.04, 0, 0, 'YXZ');
    camera.quaternion.setFromEuler(angles);
    mode = 'walk';
    walk.textContent = '步行中';
    requestControls();
    ui.toast('已前往四大发明广场正中央');
    return;
  }
  if (!floor) {
    ui.toast('当前位置无地面，可直接使用 WASD / Q / E 飞行浏览');
    return;
  }
  feet = floor.point.y;
  camera.position.y = feet + eye;
  mode = 'walk';
  walk.textContent = '步行中';
  requestControls();
}

function toggleFlight() {
  if (!ready) return;
  if (mode === 'landing') {
    mode = 'flight';
    walk.textContent = '飞行中';
    return;
  }
  if (mode === 'flight') {
    const ground = hit(camera.position, down, campusScope ? 350 : 125);
    if (!ground || ground.face.normal.clone().transformDirection(ground.object.matrixWorld).y < 0.45) {
      ui.toast('下方无开阔地面，请移动后再降落');
      return;
    }
    landingGround = ground.point.y;
    mode = 'landing';
    walk.textContent = '正在降落';
    return;
  }
  mode = 'flight';
  keys.delete('Space');
  lastSpace = -Infinity;
  document.body.setAttribute('data-flight', '');
  flightBtn.setAttribute('aria-pressed', 'true');
  walk.textContent = '飞行中';
  requestControls();
  const overhead = hit(camera.position, camera.up, 1.4);
  camera.position.y += Math.max(0, overhead ? overhead.distance - 0.22 : 1.15);
}

function updateFlight(elapsed, east, north) {
  if (mode === 'landing') {
    const target = landingGround + eye;
    const diff = camera.position.y - target;
    // Realistic snappy gravitational acceleration with smooth cushion ease-out near the ground.
    if (diff > 3.2) {
      fallVelocity = Math.min(48, fallVelocity + 19.6 * elapsed);
    } else {
      const cushion = Math.max(3.5, diff * 4.2);
      fallVelocity = Math.min(fallVelocity, cushion);
    }
    currentSpeed = fallVelocity;
    camera.position.y -= Math.sign(diff) * Math.min(Math.abs(diff), Math.max(1.5, fallVelocity) * elapsed);
    dirty = true;
    if (Math.abs(diff) < 0.06) {
      feet = landingGround;
      fallVelocity = 0;
      mode = 'walk';
      currentSpeed = 0;
      document.body.removeAttribute('data-flight');
      flightBtn.setAttribute('aria-pressed', 'false');
      walk.textContent = '步行中';
      camera.fov = settings.fov;
      resize();
    }
    return;
  }
  const vertical = Number(keys.has('Space') || keys.has('KeyE'))
    - Number(keys.has('ControlLeft') || keys.has('ControlRight') || keys.has('KeyQ') || keys.has('KeyC'));
  if (!(east || north || vertical)) {
    currentSpeed = 0;
    return;
  }
  camera.getWorldDirection(direction);
  direction.y = 0;
  direction.normalize();
  right.crossVectors(direction, camera.up);
  step.copy(direction).multiplyScalar(north).addScaledVector(right, east);
  step.y = vertical;
  const fast = keys.has('ShiftLeft') || keys.has('ShiftRight');
  const spd = fast ? (campusScope ? 60 : 24) : 11;
  currentSpeed = spd;
  const distance = spd * elapsed;
  step.normalize();
  // Never trap the player under a floor slab or bridge when ascending in flight mode!
  let safe = distance;
  if (!(step.y > 0.25 && camera.position.y < 22)) {
    const origin = camera.position.clone();
    const origins = [origin, origin.clone().setY(origin.y - 0.45)];
    if (Math.abs(step.y) < 0.94) {
      const lateral = new THREE.Vector3().crossVectors(step, camera.up).normalize();
      origins.push(origin.clone().addScaledVector(lateral, 0.23), origin.clone().addScaledVector(lateral, -0.23));
    }
    const hits = origins.map(at => hit(at, step, distance + 0.26)).filter(Boolean);
    safe = Math.max(0, Math.min(distance, ...hits.map(result => result.distance - 0.26)));
  }
  camera.position.addScaledVector(step, safe);
  const bounds = metadata.bounds || [-95, 95, -112, 148];
  // Expand north boundary generously so users can explore Xingqing Palace Park (兴庆宫).
  const minX = Math.min(bounds[0], -680);
  const maxX = Math.max(bounds[1], 680);
  const northLimit = Math.max(bounds[3], 920);
  const southLimit = Math.min(bounds[2], -680);
  camera.position.x = THREE.MathUtils.clamp(camera.position.x, minX, maxX);
  camera.position.y = THREE.MathUtils.clamp(camera.position.y, -3, campusScope ? 325 : 105);
  camera.position.z = THREE.MathUtils.clamp(camera.position.z, -northLimit, -southLimit);
  dirty = true;
}

function stepPosition(elapsed) {
      if (transition) {
        transition.t += elapsed / transition.duration;
        const u = Math.min(1, transition.t);
        const e = 1 - Math.pow(1 - u, 3);
        camera.position.lerpVectors(transition.startPos, transition.endPos, e);
        camera.quaternion.slerpQuaternions(transition.startQuat, transition.endQuat, e);
        angles.setFromQuaternion(camera.quaternion);
        dirty = true;
        if (u >= 1) {
          const ref = transition.reference;
          transition = null;
          if (ref) {
            exact = true;
            camera.near = ref.near;
            camera.far = ref.far;
            camera.projectionMatrix.copy(matrixFrom(ref.projection));
            camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
          }
          resize();
          updateShadow();
        }
        return;
      }

  const east = Number(keys.has('KeyD')) - Number(keys.has('KeyA'));
  const north = Number(keys.has('KeyW')) - Number(keys.has('KeyS'));
  const vertInput = Number(keys.has('Space') || keys.has('KeyE')) - Number(keys.has('ControlLeft') || keys.has('ControlRight') || keys.has('KeyQ') || keys.has('KeyC'));
  // Allow immediate WASD / Q / E flight right after load without forcing a click on "Start Walk".
  if (!walking) {
    if (ready && !ui.hasOpenModal() && (east || north || vertInput)) {
      exact = false;
      walking = true;
      mode = 'flight';
      document.body.setAttribute('data-flight', '');
      flightBtn.setAttribute('aria-pressed', 'true');
      walk.textContent = '飞行中';
      updateFlight(elapsed, east, north);
    }
    return;
  }
  if (mode !== 'walk') {
    updateFlight(elapsed, east, north);
    return;
  }
  if (!(east || north) || feet === undefined) {
    currentSpeed = 0;
    return;
  }
  camera.getWorldDirection(direction);
  direction.y = 0;
  direction.normalize();
  right.crossVectors(direction, camera.up);
  const speed = keys.has('ShiftLeft') || keys.has('ShiftRight') ? 4.4 : 2.6;
  currentSpeed = speed;
  step.copy(direction).multiplyScalar(north).addScaledVector(right, east).normalize();
  const distance = speed * elapsed;
  right.crossVectors(step, camera.up);
  for (const height of [0.44, 1.05, 1.63]) {
    for (const width of [-0.21, 0, 0.21]) {
      const origin = new THREE.Vector3(camera.position.x, feet + height, camera.position.z).addScaledVector(right, width);
      if (hit(origin, step, distance + 0.24)) return;
    }
  }
  const next = camera.position.clone().addScaledVector(step, distance);
  const floor = hit(new THREE.Vector3(next.x, feet + 0.41, next.z), down, 1.26);
  if (!floor || Math.abs(floor.face.normal.clone().transformDirection(floor.object.matrixWorld).y) < 0.4) return;
  feet = floor.point.y;
  dirty = true;
  camera.position.set(next.x, THREE.MathUtils.lerp(camera.position.y, feet + eye, Math.min(1, elapsed * 16)), next.z);
}

// Mouse look: works in pointer-lock walking AND free drag-to-look preview mode!
document.addEventListener('pointerlockchange', () => {
  const locked = document.pointerLockElement === renderer.domElement;
  if (locked) {
    document.body.setAttribute('data-locked', '');
    ui.showResumeStrip(false);
    walk.textContent = mode === 'walk' ? '步行中' : '飞行中';
  } else if (document.body.hasAttribute('data-locked')) {
    document.body.removeAttribute('data-locked');
    keys.clear();
    if (!ui.hasOpenModal() && walking) {
      ui.showResumeStrip(true);
    } else {
      leaveWalk();
    }
  }
});

renderer.domElement.addEventListener('pointerdown', event => {
  if (!ready || ui.hasOpenModal() || gameModalPaused) return;
  // In ChronoLens Viewfinder/Free-Photo mode while pointer-locked: Left-Click fires shutter, Right-Click unlocks cursor!
  if (chronoLensActive && viewfinderActive && document.pointerLockElement === renderer.domElement) {
    if (event.button === 0) {
      event.preventDefault();
      viewfinderShutterCb?.();
      return;
    }
    if (event.button === 2) {
      event.preventDefault();
      document.exitPointerLock();
      return;
    }
  }
  if (walking && !document.pointerLockElement) {
    renderer.domElement.requestPointerLock?.()?.catch?.(() => {});
    return;
  }
  if (walking) return;
  previewDragging = true;
  lastDragX = event.clientX;
  lastDragY = event.clientY;
});
renderer.domElement.addEventListener('contextmenu', event => {
  if (chronoLensActive && viewfinderActive) event.preventDefault();
});
renderer.domElement.addEventListener('dblclick', () => {
  if (!ready || ui.hasOpenModal() || gameModalPaused) return;
  if (!walking) {
    exact = false;
    walking = true;
    mode = camera.position.y > 12 ? 'flight' : 'walk';
    document.body.toggleAttribute('data-flight', mode === 'flight');
    flightBtn.setAttribute('aria-pressed', String(mode === 'flight'));
    walk.textContent = mode === 'flight' ? '飞行中' : '步行中';
  }
  requestControls();
});
window.addEventListener('pointerup', () => { previewDragging = false; });
document.addEventListener('mousemove', event => {
  if (ui.hasOpenModal() || gameModalPaused) return;
  const sens = 0.0022 * (settings.sensitivity / 100);
  if (walking && (document.pointerLockElement || (event.buttons & 1))) {
    angles.y -= event.movementX * sens;
    angles.x = THREE.MathUtils.clamp(angles.x - event.movementY * sens, -1.54, 1.54);
    angles.z = 0;
    camera.quaternion.setFromEuler(angles);
    dirty = true;
  } else if (!walking && previewDragging && ready) {
    transition = null;
    exact = false;
    camera.fov = settings.fov;
    camera.updateProjectionMatrix();
    const dx = event.clientX - lastDragX;
    const dy = event.clientY - lastDragY;
    lastDragX = event.clientX;
    lastDragY = event.clientY;
    angles.y -= dx * sens * 1.15;
    angles.x = THREE.MathUtils.clamp(angles.x - dy * sens * 1.15, -1.5, 1.5);
    angles.z = 0;
    camera.quaternion.setFromEuler(angles);
    dirty = true;
  }
});

renderer.domElement.addEventListener('wheel', event => {
  if (!ready || ui.hasOpenModal() || gameModalPaused) return;
  event.preventDefault();
  exact = false;
  const minFov = chronoLensActive ? 22 : 45;
  const maxFov = chronoLensActive ? 88 : 85;
  const delta = Math.sign(event.deltaY) * 2;
  const nextFov = THREE.MathUtils.clamp(Math.round(camera.fov + delta), minFov, maxFov);
  camera.fov = nextFov;
  camera.updateProjectionMatrix();
  if (!chronoLensActive) {
    settings = { ...settings, fov: nextFov };
    ui.syncSettingsUI();
  }
  dirty = true;
}, { passive: false });

document.addEventListener('keydown', event => {
  if (gameInputLocked || gameModalPaused) return;
  // Let ChronoLens own Esc, M, P, Space, Enter when active so Tour HUD shortcuts never collide!
  if (chronoLensActive && (event.code === 'Escape' || event.code === 'KeyM' || event.code === 'KeyP' || event.code === 'KeyG' || event.code === 'KeyC' || event.code === 'KeyR')) {
    return;
  }
  if (chronoLensActive && viewfinderActive && (event.code === 'Space' || event.code === 'Enter')) {
    return;
  }
  if (event.code === 'Escape' && !event.repeat) {
    if (walking && !document.pointerLockElement && !ui.hasOpenModal()) {
      ui.showResumeStrip(false);
      leaveWalk();
      ui.openHub('settings');
      return;
    }
    if (!walking && !ui.hasOpenModal() && ready && !capture) {
      ui.openHub(campusScope ? 'map' : 'guide');
      return;
    }
  }
  if ((event.code === 'KeyO' || event.code === 'Comma') && !event.repeat && !event.ctrlKey && !event.metaKey) {
    event.preventDefault();
    ui.toggleSettings();
    return;
  }
  if ((event.code === 'KeyH' || (event.key === '?' && !event.ctrlKey)) && !event.repeat) {
    event.preventDefault();
    ui.toggleHelp();
    return;
  }
  if (event.code === 'KeyG' && !event.repeat && !event.ctrlKey && !event.metaKey) {
    event.preventDefault();
    ui.toggleGuide();
    return;
  }
  if (event.code === 'KeyM' && !event.repeat && campusScope && !event.ctrlKey && !event.metaKey) {
    event.preventDefault();
    ui.toggleMap();
    return;
  }
  if (ui.hasOpenModal()) return;
  if (event.code === 'KeyR' && !event.repeat && !event.ctrlKey && !event.metaKey && ready) {
    event.preventDefault();
    leaveWalk();
    ui.showResumeStrip(false);
    selectCamera(currentCamera || 'entrance', { animate: !capture });
    ui.toast('已回到当前机位原点');
    return;
  }
  if (event.code === 'Home' && !event.repeat && ready) {
    event.preventDefault();
    leaveWalk();
    ui.showResumeStrip(false);
    selectCamera(campusScope ? 'south-gate' : 'entrance', { animate: !capture });
    ui.toast(campusScope ? '已返回南门' : '已返回南馆入口');
    return;
  }
  if (event.code === 'KeyP' && !event.repeat && ready) {
    event.preventDefault();
    document.getElementById('btn-screenshot')?.click();
    return;
  }
  if (event.code === 'KeyC' && !event.repeat && !event.ctrlKey && !event.metaKey && ready) {
    event.preventDefault();
    document.getElementById('review')?.click();
    return;
  }
  if (!event.ctrlKey && !event.metaKey && !event.altKey) {
    const digit = event.key === '0' ? 9 : (event.key >= '1' && event.key <= '9' ? Number(event.key) - 1 : -1);
    if (digit >= 0 && SHORTCUT_CAMERAS[digit] && ready) {
      if (document.pointerLockElement) document.exitPointerLock();
      leaveWalk();
      ui.showResumeStrip(false);
      selectCamera(SHORTCUT_CAMERAS[digit], { animate: !capture });
      return;
    }
  }
  if (event.code === 'KeyF' && !event.repeat && !event.ctrlKey && !event.metaKey) {
    event.preventDefault();
    toggleFlight();
    return;
  }
  if (event.code === 'Space' && ready && (walking || document.activeElement === document.body || document.activeElement === renderer.domElement)) {
    event.preventDefault();
    if (!event.repeat) {
      const now = performance.now();
      if (now - lastSpace < 340) {
        lastSpace = -Infinity;
        keys.delete('Space');
        toggleFlight();
        return;
      }
      lastSpace = now;
    }
  }
  if (walking) keys.add(event.code);
  else if (ready && !ui.hasOpenModal() && ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyQ', 'KeyE', 'ShiftLeft', 'ShiftRight'].includes(event.code)) {
    keys.add(event.code);
  }
});

document.addEventListener('keyup', event => keys.delete(event.code));
window.addEventListener('blur', () => { keys.clear(); previewDragging = false; });
window.addEventListener('resize', resize);
walk.addEventListener('click', beginWalk);
flightBtn.addEventListener('click', toggleFlight);
for (const button of document.querySelectorAll('[data-camera]')) {
  button.addEventListener('click', () => {
    if (!ready) return;
    if (document.pointerLockElement) document.exitPointerLock();
    leaveWalk();
    selectCamera(button.dataset.camera, { animate: !capture });
  });
}

async function getJson(url) {
  const response = await fetch(url, { cache: 'no-cache' });
  if (!response.ok) throw new Error('无法读取 ' + url.pathname);
  return response.json();
}

async function loadParts(assetRoot, selection, pipeline = surfacePipeline, onProgress, workers = 4, onByteProgress = null, sharedMaterialsByBinding = null) {
  const files = selection || await fetchCachedJson(new URL('parts.json', assetRoot));
  const group = new THREE.Group();
  const textures = new NextTextureLoadingManager();
  const materialsByBinding = sharedMaterialsByBinding || new Map();
  const images = new Map();
  const imageLoader = new THREE.ImageLoader();
  const sharedTextures = {
    getPrefetchedArchiveImage(assetPath) {
      const relative = assetPath.startsWith('./') ? assetPath.slice(2) : assetPath;
      if (!relative.startsWith('textures/') || relative.includes('..')) {
        throw new Error('无效的贴图路径 ' + assetPath);
      }
      const url = new URL(relative, assetRoot).href;
      if (!images.has(url)) images.set(url, imageLoader.loadAsync(url));
      return images.get(url);
    },
  };
  let next = 0;
  let complete = 0;
  const load = async () => {
    while (next < files.length) {
      const file = files[next++];
      const parsed = await usdPool.parse(
        new URL(file, assetRoot).href,
        file,
        progress => onByteProgress?.(progress, file, complete, files.length)
      );
      const built = buildNextThreeNode(parsed, {
        skipTextures: false, lazyTextures: true, showCurves: false, pruneEmptyNodes: true,
      });
      const used = new Set();
      function canonical(material) {
        const path = material.userData.nextMaterial?.primPath;
        if (!path) {
          used.add(material);
          return material;
        }
        const key = [path, material.side, material.vertexColors].join('|');
        if (!materialsByBinding.has(key)) {
          materialsByBinding.set(key, material);
          used.add(material);
        }
        return materialsByBinding.get(key);
      }
      built.node.traverse(mesh => {
        if (!mesh.isMesh) return;
        mesh.material = Array.isArray(mesh.material) ? mesh.material.map(canonical) : canonical(mesh.material);
        for (const material of [mesh.material].flat()) pipeline.register(material, mesh.geometry);
      });
      for (const task of built.textureManager.tasks) {
        for (const { material, mapProperty } of task.bindings) {
          if (!used.has(material)) continue;
          textures.queueTexture(material, mapProperty, sharedTextures, task.assetPath, task.colorRole,
            { wrapS: task.wrapS, wrapT: task.wrapT }, task.materialXOps, task.colorTransform);
        }
      }
      group.add(built.node);
      complete++;
      onProgress?.(complete, files.length, file);
    }
  };
  await Promise.all(Array.from({ length: Math.min(workers, files.length) }, load));
  return { node: group, textureManager: textures };
}

function getLandmarkPins() {
  if (!metadata?.cameras) return [];
  const list = campusScope
    ? ['south-gate', 'main-hall', 'entrance', 'north', 'north-axis', 'campus-overview']
    : ['entrance', 'north', 'interior', 'exterior'];
  return list.filter(id => metadata.cameras[id]).map(id => {
    const m = metadata.cameras[id].matrix;
    return { id, x: m[0][3], z: m[2][3] };
  });
}

async function start() {
  const began = performance.now();
  const mark = (name) => {
    window.__LOAD_TIMINGS = window.__LOAD_TIMINGS || {};
    window.__LOAD_TIMINGS[name] = Math.round(performance.now() - began);
  };
  ui.setLoader('download', 0.06, '正在连接校园资产索引…', '6%');
  const pointer = new URL('./library-assets/' + (campusScope ? 'campus-current.json' : 'current.json'), location.href);
  assetRoot = new URL((await getJson(pointer)).directory + '/', pointer);
  metadata = await fetchCachedJson(new URL('scene.json', assetRoot));
  surfacePipeline = createSurfacePipeline(metadata.materials, assetRoot);

  ui.setLoader('download', 0.14, '正在加载 Cycles 间接光与天空环境…', '14%');
  const exrLoader = new EXRLoader();
  const loadCachedSky = async () => {
    const buf = await fetchCachedBuffer(new URL('sky.exr', assetRoot));
    const parsed = exrLoader.parse(buf);
    const tex = new THREE.DataTexture(parsed.data, parsed.width, parsed.height, parsed.format || THREE.RGBAFormat, parsed.type || THREE.HalfFloatType);
    tex.colorSpace = parsed.colorSpace || THREE.LinearSRGBColorSpace;
    tex.minFilter = THREE.LinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.generateMipmaps = false;
    tex.flipY = true;
    tex.needsUpdate = true;
    return tex;
  };
  const [sceneIrradiance, display, sky, tilesIndex] = await Promise.all([
    query.has('noirradiance') ? null : loadIrradiance(assetRoot, campusScope),
    query.has('nodisplay') ? null : loadDisplay(assetRoot),
    loadCachedSky().catch(() => exrLoader.loadAsync(new URL('sky.exr', assetRoot).href)),
    campusScope ? fetchCachedJson(new URL('tiles.json', assetRoot)) : Promise.resolve(null),
  ]);
  irradiance = sceneIrradiance;
  contactLighting.setDisplay(display);
  setupLights();

  sky.mapping = THREE.EquirectangularReflectionMapping;
  scene.background = sky;
  // Pre-filter environment map with PMREM once at startup to eliminate expensive equirectangular filtering per fragment!
  try {
    const pmrem = new THREE.PMREMGenerator(renderer);
    pmrem.compileEquirectangularShader();
    scene.environment = pmrem.fromEquirectangular(sky).texture;
    pmrem.dispose();
  } catch {
    scene.environment = sky;
  }
  // Rebalanced daylight fill: crisp cool-sky vs warm-ground bounce matching Cycles contrast.
  hemiLight = new THREE.HemisphereLight(0xebf3fc, 0x958976, 0.47);
  fillLight = new THREE.AmbientLight(0xfff2e0, 0.07);
  scene.add(hemiLight, fillLight);

  if (campusScope) {
    campusBaseMesh = createCampusGroundBase();
    campusSkeleton = createCampusSkeleton();
    campusSkeleton.setOpacity(1.15);
    scene.add(campusSkeleton.group);
  }

  ui.setLoader('parse', 0.22, '正在下载基础校园几何…', '22%');
  // Prefetch the core campus context chunk #0 IN PARALLEL with global parts so Frame 1 shows ground + core landmarks fast!
  const contextPipeline = (campusScope && tilesIndex?.context?.files?.length)
    ? createSurfacePipeline(metadata.materials, assetRoot, { distant: true })
    : null;
  const contextMaterialsByBinding = new Map();
  const isPremergedCtx = Boolean(tilesIndex?.context?.premerged);
  const ctxFilesEarly = tilesIndex?.context?.files || [];
  const coreCtxFile = (campusScope && ctxFilesEarly.length > 0 && isPremergedCtx) ? ctxFilesEarly[0] : null;
  const coreCtxPromise = coreCtxFile
    ? loadParts(assetRoot, [coreCtxFile], contextPipeline, null, 1, null, contextMaterialsByBinding).catch(err => {
        console.warn('Core context prefetch failed:', err);
        return null;
      })
    : null;

  const { node, textureManager } = await loadParts(assetRoot, null, surfacePipeline, (done, total) => {
    const pct = 0.22 + 0.34 * (done / total);
    ui.setLoader('parse', pct, `正在解析基础分卷 ${done} / ${total}`, `${Math.round(pct * 100)}%`);
  }, 4, (prog, _file, done, total) => {
    const base = done / Math.max(1, total);
    const sub = (prog.phase === 'parse' ? 0.92 : prog.ratio * 0.85) / Math.max(1, total);
    const pct = Math.min(0.56, 0.22 + 0.34 * (base + sub));
    const mb = (prog.loaded / 1048576).toFixed(1);
    const tot = prog.total ? ` / ${(prog.total / 1048576).toFixed(1)} MB` : ' MB';
    const verb = prog.phase === 'parse' ? '解析基础几何' : prog.phase === 'cache' ? '读取缓存' : '下载基础几何';
    ui.setLoader('parse', pct, `${verb} ${Math.min(done + 1, total)}/${total} · ${mb}${tot}`, `${Math.round(pct * 100)}%`);
  });
  mark('globalPartsDone');

  ui.setLoader('textures', 0.58, '正在解码高清贴图…', '58%');
  const textureStats = await textureManager.startLoading({
    onProgress: progress => {
      const p = (progress.percentage || 0) / 100;
      ui.setLoader('textures', 0.58 + 0.18 * p, `加载核心贴图 ${Math.round(p * 100)}%`, `${Math.round((0.58 + 0.18 * p) * 100)}%`);
    },
  });
  mark('globalTexturesDone');

  ui.setLoader('textures', 0.78, '正在编译 PBR 与 MaterialX 材质…', '78%');
  await surfacePipeline.ready();
  mark('globalPipelineReady');
  node.rotation.x = -Math.PI / 2;
  scene.add(node);
  const { meshes, materials } = prepareMeshes(node);
  batchVegetation(node, scene, 72, false);
  applyStaticBatching(node, { destination: scene, gridSize: 144, isContext: false, separateSmallRadius: 6.2 });
  mark('globalMerged');
  if (!meshes) throw new Error('USD 中没有可显示的网格');

  selectCamera(query.get('camera') || (campusScope ? 'campus-overview' : 'entrance'));
  // Optional URL deep-link restoration
  if (!capture && query.has('pos')) {
    const p = query.get('pos').split(',').map(Number);
    if (p.length === 3 && p.every(Number.isFinite)) {
      exact = false;
      camera.position.set(p[0], p[1], p[2]);
      if (query.has('rot')) {
        const r = query.get('rot').split(',').map(Number);
        if (r.length === 2 && r.every(Number.isFinite)) {
          angles.set(r[0], r[1], 0, 'YXZ');
          camera.quaternion.setFromEuler(angles);
        }
      }
    }
  }
  updateInteriorLights();

  if (campusScope) {
    const index = tilesIndex || await fetchCachedJson(new URL('tiles.json', assetRoot));
    const onlineLite = Boolean(index.lite);
    totalTileCount = onlineLite ? Object.keys(index.context?.roots || {}).length : Object.keys(index.tiles).length;
    campusContext = createProgressiveContext(index.context?.roots || {}, index.context?.chunks || [], isPremergedCtx);

    if (!onlineLite) {
      const isHighGpu = hardware.tier === 'high' && settings.preset !== 'low' && settings.preset !== 'medium';
      spatial = createCampusStream(index, {
        concurrency: settings.prefetch ? (isHighGpu ? 3 : 2) : 1,
        prefetch: Boolean(settings.prefetch),
        maxResident: isHighGpu ? 9 : (settings.vegetation === 'low' ? 5 : 6),
        maxResidentHigh: isHighGpu ? 4 : 2,
        async load(tile) {
          const pipeline = createSurfacePipeline(metadata.materials, assetRoot);
          const built = await loadParts(assetRoot, tile.files, pipeline, null, 2);
          const ts = await built.textureManager.startLoading();
          await pipeline.ready();
          campusTilesReport.set(tile.id, { ...pipeline.report(), textureStats: ts });
          built.node.rotation.x = -Math.PI / 2;
          scene.add(built.node);
          const stats = prepareMeshes(built.node, true, false, tile.id);
          const { batches } = batchVegetation(built.node, scene, 72, false, tile.id);
          const staticRes = applyStaticBatching(built.node, { destination: scene, gridSize: Infinity, isContext: false, separateSmallRadius: 6.2, cellId: tile.id });
          batches.push(...staticRes.batches);
          const [tx, ty] = tile.id.split('/').map(Number);
          residentTileNodes.set(tile.id, {
            node: built.node,
            batches,
            center: new THREE.Vector3((tx + 0.5) * 144, 15, -(ty + 0.5) * 144),
            radius: 138,
            visible: true,
          });
          campusContext?.show(tile.id, false);
          campusSkeleton?.setCellLoaded(tile.id, true);
          renderer.shadowMap.needsUpdate = true;
          dirty = true;
          return { id: tile.id, node: built.node, batches, ...stats };
        },
        unload(tile) {
          disposeCampusTile(tile);
          campusContext?.show(tile.id, true);
          campusSkeleton?.setCellLoaded(tile.id, false);
          renderer.shadowMap.needsUpdate = true;
          dirty = true;
        },
        status: text => ui.setStreamStatus(text),
      });

      // Only preload the immediate camera tile at startup when starting at ground level;
      // aerial overview uses fast pre-merged context geometry first to avoid stalling on 230MB+ street-level tiles!
      if (camera.position.y <= 72 || capture) {
        ui.setLoader('render', 0.84, '正在载入当前区域细节…', '84%');
        await spatial.initialize(camera.position, camera.getWorldDirection(new THREE.Vector3()));
      }
    }

    // Progressive context loading: pre-merged radial chunks load Core Campus (#0) FIRST in parallel with global!
    const ctxFiles = index.context?.files || [];
    if (ctxFiles.length) {
      const ctxPipe = contextPipeline || createSurfacePipeline(metadata.materials, assetRoot, { distant: true });
      const runAllContext = async (waitForFirst = 0) => {
        let completed = 0;
        const partRatios = new Float32Array(Math.max(1, waitForFirst));
        let orderedIndices;
        if (isPremergedCtx) {
          // Pre-merged chunks are already sorted radially from campus center outward (0 = core plaza/library/main hall).
          orderedIndices = ctxFiles.map((_, i) => i);
        } else {
          const mid = Math.floor(ctxFiles.length * 0.52);
          orderedIndices = [];
          for (let d = 0; orderedIndices.length < ctxFiles.length; d++) {
            if (mid + d < ctxFiles.length) orderedIndices.push(mid + d);
            if (d > 0 && mid - d >= 0) orderedIndices.push(mid - d);
          }
        }
        const queue = orderedIndices.map((fileIdx, orderIdx) => [ctxFiles[fileIdx], orderIdx]);
        // Persistent worker pool allows 2 concurrent pre-merged chunks without WASM spawn overhead or JS stall.
        const workerCount = capture ? 3 : (isPremergedCtx ? 2 : 1);
        let firstReadyResolve;
        const firstReady = waitForFirst > 0 ? new Promise(resolve => { firstReadyResolve = resolve; }) : Promise.resolve();

        const loadContextPart = async (file, idx) => {
          let built;
          if (idx === 0 && coreCtxPromise && file === coreCtxFile) {
            built = await coreCtxPromise;
          }
          if (!built) {
            built = await loadParts(assetRoot, [file], ctxPipe, null, 1, prog => {
              if (!ready && waitForFirst > 0 && idx < waitForFirst) {
                partRatios[idx] = prog.phase === 'parse' ? 0.94 : prog.ratio * 0.88;
                let avg = 0;
                for (let k = 0; k < waitForFirst; k++) avg += partRatios[k];
                avg /= waitForFirst;
                const pct = 0.80 + 0.16 * avg;
                const mbLoaded = (prog.loaded / 1048576).toFixed(1);
                const mbTotal = prog.total ? ` / ${(prog.total / 1048576).toFixed(1)} MB` : ' MB';
                const phaseLabel = prog.phase === 'parse' ? '解析首屏核心建筑' : prog.phase === 'cache' ? '读取本地缓存' : `下载首屏核心区 ${Math.min(completed + 1, waitForFirst)} / ${waitForFirst}`;
                ui.setLoader('render', pct, `${phaseLabel} · ${mbLoaded}${mbTotal}`, `${Math.round(pct * 100)}%`);
              }
            }, contextMaterialsByBinding);
          }
          const ts = await built.textureManager.startLoading();
          await ctxPipe.ready();
          campusTilesReport.set('context-' + idx, { ...ctxPipe.report(), textureStats: ts });
          campusContext.addPart(built.node, { useCollision: onlineLite, file });
        };

        const pump = async () => {
          while (queue.length) {
            const [file, idx] = queue.shift();
            await loadContextPart(file, idx);
            completed++;
            if (idx < waitForFirst) partRatios[idx] = 1;
            if (!ready && waitForFirst > 0 && completed <= waitForFirst) {
              const pct = 0.80 + 0.16 * (completed / waitForFirst);
              ui.setLoader('render', pct, `首屏核心区就绪 ${completed} / ${waitForFirst}`, `${Math.round(pct * 100)}%`);
            } else if (ready && !capture) {
              ui.setStreamStatus(`后台补全校园建筑 ${completed}/${ctxFiles.length}`);
              // Short yield so the browser stays responsive while filling the outer skyline smoothly.
              await new Promise(r => setTimeout(r, isPremergedCtx ? 8 : 16));
            }
            if (firstReadyResolve && completed >= waitForFirst) {
              firstReadyResolve();
              firstReadyResolve = null;
            }
            dirty = true;
          }
        };
        const running = Promise.all(Array.from({ length: Math.min(workerCount, ctxFiles.length) }, pump))
          .then(() => {
            if (!capture) ui.setStreamStatus('');
          })
          .catch(error => console.error('Campus context:', error));
        if (waitForFirst > 0) await firstReady;
      };

      // Start interactive scene IMMEDIATELY once global base geometry is ready (~10-15s)!
      // Core Campus chunk #0 (prefetched in parallel from t=0) pops in right after Frame 1 with zero 50s shader stall!
      if (capture) await runAllContext(ctxFiles.length);
      else if (onlineLite) await runAllContext(Math.min(1, ctxFiles.length));
      else runAllContext(0);
    }
  }

  applyRuntimeSettings('all');
  renderer.shadowMap.needsUpdate = true;
  ui.setLoader('render', 0.96, '正在绘制首帧…', '96%');
  await new Promise(requestAnimationFrame);
  renderFrame();
  ready = true;
  walk.disabled = false;
  flightBtn.disabled = false;
  status.hidden = true;
  ui.finishLoader();

  // Smooth 2D-blueprint -> 3D-wireframe -> real-world glide into last saved view or hero Four Inventions Plaza spot.
  if (campusScope && !capture && !query.has('camera') && !query.has('pos') && !window.__CHRONOLENS_MODE) {
    const plazaY = findTopGround(PLAZA_SPAWN.x, PLAZA_SPAWN.z, 4.6) + eye;
    let targetPos = new THREE.Vector3(PLAZA_SPAWN.x, plazaY, PLAZA_SPAWN.z);
    let targetAngles = new THREE.Euler(0.035, 0, 0, 'YXZ');
    try {
      const saved = JSON.parse(localStorage.getItem(LAST_VIEW_KEY) || 'null');
      if (saved && Array.isArray(saved.pos) && saved.pos.length === 3 && saved.pos.every(Number.isFinite)) {
        const safeGround = findTopGround(saved.pos[0], saved.pos[2], 4.2) + eye;
        targetPos.set(saved.pos[0], Math.max(safeGround, saved.pos[1]), saved.pos[2]);
        if (Array.isArray(saved.rot) && saved.rot.length === 2 && saved.rot.every(Number.isFinite)) {
          targetAngles.set(saved.rot[0], saved.rot[1], 0, 'YXZ');
        }
      }
    } catch {}
    const startPos = new THREE.Vector3(38, 118, 265);
    const startLook = new THREE.Object3D();
    startLook.position.copy(startPos);
    startLook.lookAt(-2, 12, 48);
    const endQuat = new THREE.Quaternion().setFromEuler(targetAngles);
    exact = false;
    camera.position.copy(startPos);
    camera.quaternion.copy(startLook.quaternion);
    camera.fov = settings.fov;
    camera.updateProjectionMatrix();
    introMorph = {
      startPos,
      startQuat: startLook.quaternion.clone(),
      endPos: targetPos,
      endQuat,
      endAngles: targetAngles,
      t: 0,
      duration: 1.75,
    };
  }

  const ATMOSPHERE_PRESETS = {
    day: { label: '晴午', sunRotY: 0, sunPitch: 0, sunColor: 0xffffff, sunMul: 1.0, hemiSky: 0xebf3fc, hemiGround: 0x958976, hemiInt: 0.47, expMul: 1.0, fogColor: 0xcad8e8, fogDensity: 0.00068 },
    dawn: { label: '晨曦', sunRotY: 0.85, sunPitch: -0.32, sunColor: 0xffd2a6, sunMul: 0.82, hemiSky: 0xffdfbe, hemiGround: 0x6f687a, hemiInt: 0.42, expMul: 0.94, fogColor: 0xe6d3c5, fogDensity: 0.00095 },
    dusk: { label: '暮色', sunRotY: -0.92, sunPitch: -0.36, sunColor: 0xffa66b, sunMul: 0.86, hemiSky: 0xd99f8c, hemiGround: 0x4c485c, hemiInt: 0.36, expMul: 0.90, fogColor: 0xd9a892, fogDensity: 0.00105 },
    mist: { label: '烟雨', sunRotY: 0.15, sunPitch: -0.05, sunColor: 0xdce6f2, sunMul: 0.56, hemiSky: 0xd2dde8, hemiGround: 0x828b94, hemiInt: 0.58, expMul: 0.96, fogColor: 0xc2ced9, fogDensity: 0.00175 },
    sakura: { label: '春樱', sunRotY: 0.38, sunPitch: -0.14, sunColor: 0xfff0e8, sunMul: 0.96, hemiSky: 0xfcebf2, hemiGround: 0x9c8e8a, hemiInt: 0.50, expMul: 1.02, fogColor: 0xeadce4, fogDensity: 0.00078 },
    autumn: { label: '秋桐', sunRotY: -0.55, sunPitch: -0.22, sunColor: 0xffd699, sunMul: 0.95, hemiSky: 0xf5e3cc, hemiGround: 0x8f7658, hemiInt: 0.44, expMul: 0.98, fogColor: 0xe2cfb8, fogDensity: 0.00084 },
  };

  function setAtmospherePreset(presetId = 'day') {
    const p = ATMOSPHERE_PRESETS[presetId] || ATMOSPHERE_PRESETS.day;
    activeAtmospherePreset = presetId;
    if (shadow && baseSunOffset) {
      const euler = new THREE.Euler(p.sunPitch, p.sunRotY, 0, 'YXZ');
      shadowOffset.copy(baseSunOffset).applyEuler(euler);
      if (shadowOffset.y < 36) shadowOffset.y = 36;
      shadow.color.copy(baseSunColor).multiply(new THREE.Color(p.sunColor));
      shadow.intensity = baseSunIntensity * p.sunMul;
      shadow.position.copy(shadow.target.position).add(shadowOffset);
      renderer.shadowMap.needsUpdate = true;
    }
    if (hemiLight) {
      hemiLight.color.setHex(p.hemiSky);
      hemiLight.groundColor.setHex(p.hemiGround);
      hemiLight.intensity = p.hemiInt;
    }
    renderer.toneMappingExposure = baseExposure * p.expMul;
    if (p.fogDensity > 0) {
      scene.fog = new THREE.FogExp2(p.fogColor, p.fogDensity);
    }
    dirty = true;
    return activeAtmospherePreset;
  }

  function getPose() {
    camera.getWorldDirection(_tmpVec);
    const lookAt = [
      camera.position.x + _tmpVec.x * 20,
      camera.position.y + _tmpVec.y * 20,
      camera.position.z + _tmpVec.z * 20,
    ];
    return {
      position: camera.position.toArray(),
      direction: _tmpVec.toArray(),
      lookAt,
      fov: camera.fov,
      aspect: camera.aspect,
      yaw: angles.y,
      pitch: angles.x,
      mode,
    };
  }

  function setPose({ position, lookAt, fov, mode: nextMode = 'walk', animate = true, groundSnap = true } = {}) {
    if (!Array.isArray(position) || position.length < 3) return;
    introMorph = null;
    if (document.pointerLockElement) document.exitPointerLock();
    const targetPos = new THREE.Vector3(position[0], position[1], position[2]);
    if (groundSnap && nextMode === 'walk') {
      const groundY = findTopGround(targetPos.x, targetPos.z, Math.max(2.6, targetPos.y - eye));
      feet = groundY;
      targetPos.y = groundY + eye;
    } else {
      feet = targetPos.y - eye;
    }
    const lookHelper = new THREE.Object3D();
    lookHelper.position.copy(targetPos);
    if (Array.isArray(lookAt) && lookAt.length >= 3) {
      lookHelper.lookAt(lookAt[0], lookAt[1], lookAt[2]);
    } else {
      lookHelper.quaternion.copy(camera.quaternion);
    }
    exact = false;
    mode = nextMode;
    walking = nextMode === 'walk' || nextMode === 'flight';
    document.body.toggleAttribute('data-flight', mode === 'flight');
    if (flightBtn) flightBtn.setAttribute('aria-pressed', String(mode === 'flight'));
    if (walk) walk.textContent = mode === 'flight' ? '飞行中' : '步行中';
    if (Number.isFinite(fov)) {
      camera.fov = THREE.MathUtils.clamp(fov, 20, 88);
    }
    camera.near = mode === 'walk' ? 0.12 : Math.max(0.18, Math.min(1.8, targetPos.y * 0.012));
    camera.far = 4800;
    camera.updateProjectionMatrix();

    if (animate && ready && !capture) {
      transition = {
        startPos: camera.position.clone(),
        startQuat: camera.quaternion.clone(),
        endPos: targetPos,
        endQuat: lookHelper.quaternion.clone(),
        t: 0,
        duration: 0.72,
        reference: null,
      };
    } else {
      transition = null;
      camera.position.copy(targetPos);
      camera.quaternion.copy(lookHelper.quaternion);
      angles.setFromQuaternion(camera.quaternion);
      updateShadow();
    }
    dirty = true;
  }

  function setFov(deg) {
    if (!Number.isFinite(deg)) return;
    exact = false;
    camera.fov = THREE.MathUtils.clamp(deg, 20, 88);
    camera.updateProjectionMatrix();
    dirty = true;
  }

  function projectToScreen(worldPos) {
    _projectVec.set(worldPos[0], worldPos[1], worldPos[2]);
    const dist = _projectVec.distanceTo(camera.position);
    camera.getWorldDirection(_tmpVec);
    const toPointX = worldPos[0] - camera.position.x;
    const toPointY = worldPos[1] - camera.position.y;
    const toPointZ = worldPos[2] - camera.position.z;
    const inFront = (toPointX * _tmpVec.x + toPointY * _tmpVec.y + toPointZ * _tmpVec.z) > 0.2;
    _projectVec.project(camera);
    const x = (_projectVec.x + 1) * 0.5;
    const y = (1 - _projectVec.y) * 0.5;
    const visible = inFront && x >= -0.08 && x <= 1.08 && y >= -0.08 && y <= 1.08;
    return { x, y, visible, dist };
  }

  function captureFrame() {
    renderFrame(true);
    return renderer.domElement.toDataURL('image/jpeg', 0.92);
  }

  const landmarkPins = getLandmarkPins();
  window.libraryTour = {
    selectCamera: (k, opts) => selectCamera(k, opts),
    camera, renderer, scene, metadata, textureStats, node, renderFrame,
    getPose,
    setPose,
    setFov,
    projectToScreen,
    setAtmospherePreset,
    getAtmospherePreset: () => activeAtmospherePreset,
    captureFrame,
    setGameInputLock: locked => { gameInputLocked = Boolean(locked); if (locked) keys.clear(); },
    setModalPaused: paused => { gameModalPaused = Boolean(paused); if (paused) keys.clear(); else dirty = true; },
    setChronoLensActive: active => {
      chronoLensActive = Boolean(active);
      document.body.classList.toggle('chronolens-active', chronoLensActive);
      if (chronoLensActive) {
        ui.showResumeStrip(false);
      } else {
        viewfinderActive = false;
        viewfinderShutterCb = null;
        gameInputLocked = false;
        gameModalPaused = false;
      }
      dirty = true;
    },
    setViewfinderHooks: ({ active, onShutter } = {}) => {
      viewfinderActive = Boolean(active);
      viewfinderShutterCb = onShutter || null;
    },
    isPointerLocked: () => document.pointerLockElement === renderer.domElement,
    togglePointerLock: () => {
      if (document.pointerLockElement === renderer.domElement) document.exitPointerLock();
      else renderer.domElement.requestPointerLock?.()?.catch?.(() => {});
    },
    openSettings: () => ui.openHub('settings'),
    openMap: () => ui.openHub('map'),
    toast: (msg, ms) => ui.toast(msg, ms),
    requestWalk: () => beginWalk(),
    toggleFlight: () => toggleFlight(),
    getPerfStats: () => ({
      fps: Math.round(governor.fps),
      calls: lastDraw?.calls || 0,
      triangles: lastDraw?.triangles || 0,
      dpr: +renderer.getPixelRatio().toFixed(2),
      culled: { ...lastCulledSummary },
      batching: { ...batchMergeStats },
      loadedTiles: spatial?.metrics()?.loaded?.length || 0,
      totalTiles: totalTileCount,
    }),
    get settings() { return settings; },
    get mode() { return mode; },
    get cells() { return spatial?.metrics(); },
    get contextCells() { return campusContext?.count || 0; },
    get tileMaterials() { return Object.fromEntries(campusTilesReport); },
    get draw() { return lastDraw; },
    metrics: {
      ...surfacePipeline.report(),
      meshes, materials: materials.size,
      graphMaterials: [...materials].filter(material => material.userData.rawData?.openPBR?.nodeGraph).length,
      mappedMaterials: [...materials].filter(material => material.map).length,
      irradianceDomains: irradiance?.domains?.length || 0,
      displayTransform: display?.look || 'Three.js AgX',
      triangles: lastDraw?.triangles || renderer.info.render.triangles,
      calls: lastDraw?.calls || renderer.info.render.calls,
      loadMs: Math.round(performance.now() - began),
      gpu: hardware.gpuName,
      tier: hardware.tier,
    },
  };
  window.dispatchEvent(new CustomEvent('libraryTourReady', { detail: window.libraryTour }));

  let last = performance.now();
  if (!capture || query.has('interactive')) {
    renderer.setAnimationLoop(now => {
      const elapsed = Math.min(0.075, (now - last) / 1000);
      last = now;

      // Update live animation uniforms (wind & gentle water ripple)
      const animatingEnv = !capture && (settings.wind || REFLECTION_CONFIG[settings.reflections]?.waterRipple > 0);
      if (animatingEnv) {
        SHARED_SURFACE_UNIFORMS.uTime.value = now * 0.001;
      }

      if (introMorph) {
        introMorph.t += elapsed / introMorph.duration;
        const u = Math.min(1, introMorph.t);
        const e = 1 - Math.pow(1 - u, 3);
        camera.position.lerpVectors(introMorph.startPos, introMorph.endPos, e);
        camera.quaternion.slerpQuaternions(introMorph.startQuat, introMorph.endQuat, e);
        angles.setFromQuaternion(camera.quaternion);
        // Smoothly cross-fade glowing 3D wireframe into crisp unloaded-cell guides.
        campusSkeleton?.setOpacity(1.15 * (1 - e) + 0.50 * e);
        dirty = true;
        if (u >= 1) {
          angles.copy(introMorph.endAngles);
          camera.quaternion.copy(introMorph.endQuat);
          introMorph = null;
        }
      }

      stepPosition(elapsed);

      if (!capture && ready && !introMorph && now - lastViewSavedAt > 1500) {
        lastViewSavedAt = now;
        try {
          localStorage.setItem(LAST_VIEW_KEY, JSON.stringify({
            pos: camera.position.toArray().map(n => +n.toFixed(2)),
            rot: [+(angles.x.toFixed(3)), +(angles.y.toFixed(3))],
          }));
        } catch {}
      }

      // Keep 24-bit depth buffer razor-sharp across altitudes without logarithmicDepthBuffer (restores Early-Z).
      if (!exact && !capture) {
        const desiredNear = mode === 'walk'
          ? 0.12
          : THREE.MathUtils.clamp(camera.position.y * 0.012, 0.18, 1.8);
        if (Math.abs(camera.near - desiredNear) > desiredNear * 0.2) {
          camera.near = desiredNear;
          camera.updateProjectionMatrix();
        }
      }

      // Pause 3D rendering completely while a fullscreen modal/hub/card is open to save 100% GPU.
      if (!capture && (ui.hasOpenModal() || gameModalPaused)) {
        return;
      }

      // Smooth motion state tracking: NEVER reallocate render targets or slash resolution on motion start/stop!
      const movingNow = !capture && (currentSpeed > 0.15 || previewDragging || Boolean(transition));
      if (movingNow) lastMoveTime = now;
      const targetMoving = movingNow || (!capture && now - lastMoveTime < 180);
      if (targetMoving !== isMoving) {
        isMoving = targetMoving;
        updateSceneVisibility(now);
        dirty = true;
      }

      if (spatial) {
        updateShadow();
        updateInteriorLights();
        // Pause streaming heavy 100MB street-level detail tiles while cruising high in aerial HLOD mode!
        if (!aerialHlodActive) {
          camera.getWorldDirection(_gazeVec);
          spatial.update(camera.position, now, campusFocus(), _gazeVec);
        }
        if (now - lastCullUpdate > (isMoving ? 80 : 220)) {
          lastCullUpdate = now;
          updateSceneVisibility(now);
        }
      } else if (campusContext) {
        updateShadow();
        updateInteriorLights();
        if (now - lastCullUpdate > (isMoving ? 80 : 220)) {
          lastCullUpdate = now;
          updateSceneVisibility(now);
        }
      }

      // FPS limiter + smart idle pacing (throttle stationary ambient wind renders to ~20fps so laptops stay cool & quiet).
      const fpsLimit = capture ? 0 : settings.fpsLimit;
      const minInterval = fpsLimit > 0 ? 1000 / fpsLimit : 0;
      const idleAmbientOnly = !dirty && !isMoving && !introMorph && !transition && animatingEnv;
      const shouldRender = dirty || (idleAmbientOnly && now - lastIdleRenderAt >= 50);
      if (shouldRender && now - lastFrameDrawTime >= minInterval - 1.5) {
        const t0 = performance.now();
        renderFrame();
        const frameMs = Math.max(now - lastFrameDrawTime, performance.now() - t0);
        lastFrameDrawTime = now;
        if (idleAmbientOnly) lastIdleRenderAt = now;
        dirty = false;

        if (!capture) {
          const adj = governor.record(frameMs, now, settings.adaptive && settings.preset === 'auto', settings.renderScale);
          if (adj) {
            applyRuntimeSettings('adaptive');
            if (adj.direction === 'down') {
              ui.toast(`帧率偏低 (${adj.fps} FPS)，已自动优化画质以保持流畅`, 2600);
            }
          }
        }
      }

      if (!capture && now - lastStatsUpdate > 320) {
        lastStatsUpdate = now;
        const cellMetrics = spatial?.metrics();
        ui.updateStats({
          fps: governor.fps,
          triangles: lastDraw?.triangles || 0,
          calls: lastDraw?.calls || 0,
          loaded: cellMetrics?.loaded?.length || 0,
          total: totalTileCount,
          mode,
          altitude: camera.position.y,
          speed: currentSpeed,
        });
      }

      if (!capture && campusScope && now - lastMinimapUpdate > 140) {
        lastMinimapUpdate = now;
        ui.drawMinimap({
          cameraPos: camera.position,
          yaw: angles.y,
          cells: spatial?.metrics(),
          cellSize: 144,
          landmarks: landmarkPins,
          currentCamera,
        });
      }
    });
  }
}

start().catch(error => {
  console.error(error);
  ui.failLoader(error.message);
  status.hidden = false;
  status.textContent = (campusScope ? '校区' : '图书馆') + '加载失败：' + error.message;
  status.dataset.error = 'true';
});
