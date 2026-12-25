import * as THREE from 'three';
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';
import { MeshBVH, acceleratedRaycast } from 'three-mesh-bvh';
import { buildNextThreeNode, NextTextureLoadingManager } from 'lightusd/NextRenderSceneUtils.js';
import { createSurfacePipeline, setGlobalSurfaceParams, SHARED_SURFACE_UNIFORMS } from './library-materials.js';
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
import { fetchCachedJson } from './library-cache.js';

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
  const fastBypass = !forceFullQuality && !capture && isMoving && settings.ao === 'off' && settings.aa !== 'fxaa';
  lastDraw = contactLighting.render(scene, { fastBypass });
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
const PLAZA_SPAWN = new THREE.Vector3(-2, 1.9, 110); // Hero spot on Four Inventions Plaza facing Qian Xuesen Library.
const LAST_VIEW_KEY = 'xjtu-campus-last-view-v1';
const _gazeVec = new THREE.Vector3();
const collisionCell = 12;
const eye = 1.66;

const vegetationRecords = []; // { mesh, fullCount, isContext, cellId }
const allMaterials = new Set();
let campusBaseMesh = null;
let campusSkeleton = null;
let fallVelocity = 0;
let lastViewSavedAt = 0;
let introMorph = null;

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
  contactLighting.configureAO(isMoving && !capture ? { taps: 0, strength: 0, radius: 0 } : aoCfg);
  contactLighting.setVignette(settings.vignette && !capture ? 0.22 : 0.0);
  contactLighting.setFxaa(!capture && (settings.aa === 'fxaa' || (settings.aa === 'off' && isMoving)));
  contactLighting.setSharpen(capture ? 0 : (isMoving ? sharpenVal * 0.35 : sharpenVal));
  if (reason === 'all' || reason === 'aa' || reason === 'preset') {
    const baseSamples = AA_CONFIG[settings.aa] ?? 0;
    const samples = capture ? 2 : (!walking ? baseSamples : Math.min(2, baseSamples));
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

  // Streaming concurrency
  if (spatial) {
    spatial.configure({
      concurrency: settings.prefetch ? 3 : 2,
      prefetch: Boolean(settings.prefetch),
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
  let dpr;
  if (capture) {
    dpr = 1;
  } else if (isMoving) {
    // Smooth responsive resolution while moving, dragging, or flying.
    dpr = Math.max(0.55, nativeDpr * Math.min(scale, 0.85) * 0.76);
  } else if (settings.stillClarity) {
    // Stationary Super-Clarity: render at least native 1.0x~1.25x crispness when stopped, even on low-end / iGPU laptops.
    const restFloor = Math.min(nativeDpr, 1.25);
    dpr = Math.max(restFloor, nativeDpr * Math.max(scale, 1.0));
  } else {
    dpr = Math.max(0.55, nativeDpr * scale);
  }
  renderer.setPixelRatio(Math.max(0.5, dpr));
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
    const surfaces = [mesh.material].flat();
    for (const material of surfaces) {
      if (materials.has(material)) continue;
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
    if (veg) {
      mesh.userData.isVegetation = true;
      mesh.userData.isContext = isContext;
      const shCfg = SHADOW_CONFIG[settings.shadows] || SHADOW_CONFIG.soft;
      const vegCfg = VEGETATION_CONFIG[settings.vegetation] || VEGETATION_CONFIG.high;
      mesh.castShadow = !isContext && vegCfg.shadows && shCfg.enabled;
      mesh.receiveShadow = true;
      if (!mesh.userData.usdPointInstance) vegRefs.push(registerVegetationMesh(mesh, isContext, cellId));
    } else {
      // Buildings & terrain ALWAYS keep full shadow fidelity.
      mesh.castShadow = !isContext;
      mesh.receiveShadow = true;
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
    const batch = new THREE.InstancedMesh(first.geometry, first.material, instances.length);
    const veg = isVegetationMesh(first);
    instances.forEach((mesh, index) => {
      batch.setMatrixAt(index, mesh.matrixWorld);
      mesh.removeFromParent();
    });
    batch.computeBoundingSphere();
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

// Progressive campus context manager: adds each context part IMMEDIATELY as it arrives!
function createProgressiveContext(definitions) {
  const cells = new Map();
  const detailedHidden = new Set();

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
    get count() { return cells.size; },
    addPart(node) {
      node.rotation.x = -Math.PI / 2;
      scene.add(node);
      prepareMeshes(node, false, true);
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
      }
      renderer.shadowMap.needsUpdate = true;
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
    cullByDistance(pos, highView) {
      const vegCfg = VEGETATION_CONFIG[settings.vegetation] || VEGETATION_CONFIG.high;
      // Tighter distance culling keeps distant campuses fast on iGPU while preserving visible skyline buildings.
      const maxDist = highView ? Math.max(1150, vegCfg.contextDist * 2.8) : Math.max(360, vegCfg.contextDist + 160);
      const maxDistSq = maxDist * maxDist;
      for (const cell of cells.values()) {
        if (cell.inDetail) {
          cell.batches.visible = false;
          for (const root of cell.roots) root.visible = false;
          continue;
        }
        const c = cell.batches.userData.center;
        const show = !c || c.distanceToSquared(pos) <= maxDistSq;
        if (cell.batches.visible !== show) {
          cell.batches.visible = show;
          for (const root of cell.roots) root.visible = show;
        }
      }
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
    batch.dispose();
  }
  const deadMeshes = new Set(tile.batches);
  tile.node.traverse(m => { if (m.isMesh) deadMeshes.add(m); });
  for (let i = vegetationRecords.length - 1; i >= 0; i--) {
    if (deadMeshes.has(vegetationRecords[i].mesh)) vegetationRecords.splice(i, 1);
  }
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
  // Default ground/walk viewpoint sits cleanly in the center of Four Inventions Plaza (not under library stairs).
  if (key === 'entrance') targetPos.copy(PLAZA_SPAWN);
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
    // Snap shadow target to coarser increments (16m+ during motion) to prevent edge swimming & save iGPU redraws.
    const snapStep = isMoving ? Math.max(16, texelWorld * 16) : Math.max(8, texelWorld * 8);
    const x = Math.round(focus.x / snapStep) * snapStep;
    const z = Math.round(focus.z / snapStep) * snapStep;
    if (shadow.target.position.x !== x || shadow.target.position.z !== z) {
      shadow.target.position.set(x, 0, z);
      renderer.shadowMap.needsUpdate = true;
    }
  } else {
    shadow.target.position.set(0, 0, -35);
  }

  if (Math.abs(volume.right * 2 - snappedWidth) > 20) {
    Object.assign(volume, {
      left: -snappedWidth / 2, right: snappedWidth / 2,
      bottom: -snappedWidth / 2, top: snappedWidth / 2,
    });
    volume.updateProjectionMatrix();
    renderer.shadowMap.needsUpdate = true;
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
  const focus = camera.position.clone();
  if (focus.y < 85) return focus;
  const gaze = camera.getWorldDirection(new THREE.Vector3());
  focus.addScaledVector(gaze, Math.min(460, focus.y / Math.max(0.34, -gaze.y)));
  return focus;
}

function setupLights() {
  RectAreaLightUniformsLib.init();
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

function beginWalk() {
  if (!ready) return;
  // Never abruptly snap camera if ground exists right below; only move to Four Inventions Plaza when high in the air.
  const floor = hit(camera.position.clone().addScaledVector(camera.up, 0.3), down, 35);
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
    const plazaFloor = hit(new THREE.Vector3(PLAZA_SPAWN.x, 12, PLAZA_SPAWN.z), down, 25);
    const targetY = (plazaFloor?.point?.y ?? 0) + eye;
    feet = plazaFloor?.point?.y ?? 0;
    camera.position.set(PLAZA_SPAWN.x, targetY, PLAZA_SPAWN.z);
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
  const origin = camera.position.clone();
  const origins = [origin, origin.clone().setY(origin.y - 0.45)];
  if (Math.abs(step.y) < 0.94) {
    const lateral = new THREE.Vector3().crossVectors(step, camera.up).normalize();
    origins.push(origin.clone().addScaledVector(lateral, 0.23), origin.clone().addScaledVector(lateral, -0.23));
  }
  const hits = origins.map(at => hit(at, step, distance + 0.26)).filter(Boolean);
  const safe = Math.max(0, Math.min(distance, ...hits.map(result => result.distance - 0.26)));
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
      exact = true;
      camera.near = ref.near;
      camera.far = ref.far;
      camera.projectionMatrix.copy(matrixFrom(ref.projection));
      camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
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
  if (!ready || ui.hasOpenModal()) return;
  if (walking && !document.pointerLockElement) {
    renderer.domElement.requestPointerLock?.()?.catch?.(() => {});
    return;
  }
  if (walking) return;
  previewDragging = true;
  lastDragX = event.clientX;
  lastDragY = event.clientY;
});
renderer.domElement.addEventListener('dblclick', () => {
  if (!ready || ui.hasOpenModal()) return;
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
  if (ui.hasOpenModal()) return;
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
  if (!ready || ui.hasOpenModal()) return;
  event.preventDefault();
  exact = false;
  settings = { ...settings, fov: THREE.MathUtils.clamp(Math.round(settings.fov + Math.sign(event.deltaY) * 2), 45, 85) };
  camera.fov = settings.fov;
  camera.updateProjectionMatrix();
  ui.syncSettingsUI();
  dirty = true;
}, { passive: false });

document.addEventListener('keydown', event => {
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

async function loadParts(assetRoot, selection, pipeline = surfacePipeline, onProgress, workers = 4) {
  const files = selection || await fetchCachedJson(new URL('parts.json', assetRoot));
  const group = new THREE.Group();
  const textures = new NextTextureLoadingManager();
  const materialsByBinding = new Map();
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
    const worker = new Worker(new URL('./library-usd-worker.js', import.meta.url), { type: 'module' });
    try {
      while (next < files.length) {
        const file = files[next++];
        const parsed = await new Promise((resolve, reject) => {
          worker.onmessage = ({ data }) => data.error ? reject(new Error(file + ' ' + data.error)) : resolve(data.plain);
          worker.onerror = event => reject(new Error(event.message || 'LightUSD worker failed'));
          worker.postMessage(new URL(file, assetRoot).href);
        });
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
    } finally {
      worker.terminate();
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
  ui.setLoader('download', 0.06, '正在连接校园资产索引…', '6%');
  const pointer = new URL('./library-assets/' + (campusScope ? 'campus-current.json' : 'current.json'), location.href);
  assetRoot = new URL((await getJson(pointer)).directory + '/', pointer);
  metadata = await fetchCachedJson(new URL('scene.json', assetRoot));
  surfacePipeline = createSurfacePipeline(metadata.materials, assetRoot);

  ui.setLoader('download', 0.16, '正在加载 Cycles 间接光与色彩映射…', '16%');
  const [sceneIrradiance, display, sky] = await Promise.all([
    query.has('noirradiance') ? null : loadIrradiance(assetRoot, campusScope),
    query.has('nodisplay') ? null : loadDisplay(assetRoot),
    new EXRLoader().loadAsync(new URL('sky.exr', assetRoot).href),
  ]);
  irradiance = sceneIrradiance;
  contactLighting.setDisplay(display);
  setupLights();

  sky.mapping = THREE.EquirectangularReflectionMapping;
  scene.background = scene.environment = sky;
  // Rebalanced daylight fill: slightly crisper cool-sky vs warm-ground bounce matching Cycles contrast.
  hemiLight = new THREE.HemisphereLight(0xebf3fc, 0x958976, 0.47);
  fillLight = new THREE.AmbientLight(0xfff2e0, 0.07);
  scene.add(hemiLight, fillLight);

  if (campusScope) {
    campusBaseMesh = createCampusGroundBase();
    campusSkeleton = createCampusSkeleton();
    campusSkeleton.setOpacity(1.15);
    scene.add(campusSkeleton.group);
  }

  ui.setLoader('parse', 0.28, '正在解析校园核心几何…', '28%');
  const { node, textureManager } = await loadParts(assetRoot, null, surfacePipeline, (done, total) => {
    ui.setLoader('parse', 0.28 + 0.28 * (done / total), `正在解析 OpenUSD 分卷 ${done} / ${total}`, `${Math.round((0.28 + 0.28 * (done / total)) * 100)}%`);
  });

  ui.setLoader('textures', 0.58, '正在解码高清贴图…', '58%');
  const textureStats = await textureManager.startLoading({
    onProgress: progress => {
      const p = (progress.percentage || 0) / 100;
      ui.setLoader('textures', 0.58 + 0.18 * p, `加载核心贴图 ${Math.round(p * 100)}%`, `${Math.round((0.58 + 0.18 * p) * 100)}%`);
    },
  });

  ui.setLoader('textures', 0.78, '正在编译 PBR 与 MaterialX 材质…', '78%');
  await surfacePipeline.ready();
  node.rotation.x = -Math.PI / 2;
  scene.add(node);
  const { meshes, materials } = prepareMeshes(node);
  batchVegetation(node, scene, 72, false);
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
    const index = await fetchCachedJson(new URL('tiles.json', assetRoot));
    const onlineLite = Boolean(index.lite);
    totalTileCount = onlineLite ? Object.keys(index.context?.roots || {}).length : Object.keys(index.tiles).length;
    campusContext = createProgressiveContext(index.context?.roots || {});

    if (!onlineLite) {
      spatial = createCampusStream(index, {
        concurrency: settings.prefetch ? 3 : 2,
        prefetch: Boolean(settings.prefetch),
        maxResident: settings.vegetation === 'low' ? 6 : 9,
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

      ui.setLoader('render', 0.84, '正在载入图书馆、主楼与核心广场…', '84%');
      await spatial.initialize(camera.position, camera.getWorldDirection(new THREE.Vector3()));
      // Preload core hero tiles fast so Library & Four Inventions Plaza are solid on frame 1.
      const coreLandmarks = ['0/0', '-1/0', '0/-1'];
      await spatial.preload(coreLandmarks, (done, total) => {
        const pct = 0.84 + 0.11 * (done / Math.max(1, total));
        ui.setLoader('render', pct, `正在载入核心建筑区块 ${done} / ${total}`, `${Math.round(pct * 100)}%`);
      });
    }

    // Progressive context loading: each part renders IMMEDIATELY on completion!
    const ctxFiles = index.context?.files || [];
    if (ctxFiles.length) {
      const loadContextPart = async (file, idx) => {
        const pipeline = createSurfacePipeline(metadata.materials, assetRoot, { distant: true });
        const built = await loadParts(assetRoot, [file], pipeline, null, 1);
        const ts = await built.textureManager.startLoading();
        await pipeline.ready();
        campusTilesReport.set('context-' + idx, { ...pipeline.report(), textureStats: ts });
        campusContext.addPart(built.node);
        if (onlineLite) prepareMeshes(built.node, true, false);
        if (ready && !capture) ui.setStreamStatus(`加载校园建筑 ${idx + 1}/${ctxFiles.length}`);
      };

      const runAllContext = async (waitForFirst = 0) => {
        let completed = 0;
        const queue = ctxFiles.map((file, idx) => [file, idx]);
        const workerCount = capture ? 3 : 2;
        let firstReadyResolve;
        const firstReady = waitForFirst > 0 ? new Promise(resolve => { firstReadyResolve = resolve; }) : Promise.resolve();
        const pump = async () => {
          while (queue.length) {
            const [file, idx] = queue.shift();
            await loadContextPart(file, idx);
            completed++;
            const pct = 0.82 + 0.14 * (completed / ctxFiles.length);
            if (!ready && waitForFirst > 0 && completed <= waitForFirst) {
              ui.setLoader('render', pct, `加载核心分卷 ${completed} / ${ctxFiles.length}`, `${Math.round(pct * 100)}%`);
            } else if (ready && !capture) {
              ui.setStreamStatus(`后台补全校园建筑 ${completed}/${ctxFiles.length}`);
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
        return running;
      };

      // Never block initial splash on all 25 context USDC parts (362 MB) during interactive browsing.
      if (capture) await runAllContext(ctxFiles.length);
      else if (onlineLite) await runAllContext(Math.min(2, ctxFiles.length));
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
  if (campusScope && !capture && !query.has('camera') && !query.has('pos')) {
    let targetPos = PLAZA_SPAWN.clone();
    let targetAngles = new THREE.Euler(0.035, 0, 0, 'YXZ');
    try {
      const saved = JSON.parse(localStorage.getItem(LAST_VIEW_KEY) || 'null');
      if (saved && Array.isArray(saved.pos) && saved.pos.length === 3 && saved.pos.every(Number.isFinite)) {
        targetPos.set(saved.pos[0], Math.max(1.8, saved.pos[1]), saved.pos[2]);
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

  const landmarkPins = getLandmarkPins();
  window.libraryTour = {
    selectCamera: (k, opts) => selectCamera(k, opts),
    camera, renderer, scene, metadata, textureStats, node, renderFrame,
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

      // Motion-adaptive resolution scaling: stay crisp while still, reduce pixel load while moving/dragging.
      const movingNow = !capture && (currentSpeed > 0.15 || previewDragging || Boolean(transition));
      if (movingNow) lastMoveTime = now;
      const targetMoving = movingNow || (!capture && now - lastMoveTime < 260);
      if (targetMoving !== isMoving) {
        isMoving = targetMoving;
        const aoCfg = getEffectiveTier('ao', AO_CONFIG, ['off', 'low', 'high', 'ultra']);
        const sharpenVal = SHARPEN_CONFIG[settings.sharpen] ?? SHARPEN_CONFIG.med;
        contactLighting.configureAO(isMoving ? { taps: 0, strength: 0, radius: 0 } : aoCfg);
        contactLighting.setFxaa(settings.aa === 'fxaa' || (settings.aa === 'off' && isMoving));
        contactLighting.setSharpen(isMoving ? sharpenVal * 0.35 : sharpenVal);
        resize();
        dirty = true;
      }

      if (spatial) {
        updateShadow();
        updateInteriorLights();
        camera.getWorldDirection(_gazeVec);
        spatial.update(camera.position, now, campusFocus(), _gazeVec);
        if (campusContext && now - lastCullUpdate > 260) {
          lastCullUpdate = now;
          campusContext.cullByDistance(camera.position, camera.position.y > 95);
        }
      } else if (campusContext) {
        updateShadow();
        updateInteriorLights();
        if (now - lastCullUpdate > 260) {
          lastCullUpdate = now;
          campusContext.cullByDistance(camera.position, camera.position.y > 95);
        }
      }

      // FPS limiter (when not unlimited)
      const fpsLimit = capture ? 0 : settings.fpsLimit;
      const minInterval = fpsLimit > 0 ? 1000 / fpsLimit : 0;
      const shouldRender = dirty || animatingEnv;
      if (shouldRender && now - lastFrameDrawTime >= minInterval - 1.5) {
        const t0 = performance.now();
        renderFrame();
        const frameMs = Math.max(now - lastFrameDrawTime, performance.now() - t0);
        lastFrameDrawTime = now;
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
