import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { Sky } from 'three/addons/objects/Sky.js';
import basisJs from 'three/addons/libs/basis/basis_transcoder.js?url';
import basisWasm from 'three/addons/libs/basis/basis_transcoder.wasm?url';
import { asset } from './places.js';
import { tileInstances } from './instancing.js';


const UP = new THREE.Vector3(0, 1, 0);
const HOME = { position: [212, 185, 287], target: [0, 11, 35] };
const SUN = new THREE.Vector3(-0.705, 0.603, 0.372);
const fogColor = '#bac5cb';
const MOVE_KEYS = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyQ', 'KeyE', 'ShiftLeft', 'ShiftRight', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight']);
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = THREE.MathUtils.clamp;

export function createViewer(container, hooks) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.toneMapping = THREE.AgXToneMapping;
  renderer.toneMappingExposure = 1.18;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.shadowMap.autoUpdate = false;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setClearColor(0xb2c1c4, 0);
  renderer.domElement.setAttribute('aria-label', '可交互的兴庆校园 3D 视图');
  renderer.domElement.tabIndex = 0;
  container.append(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(fogColor);
  scene.fog = new THREE.FogExp2(fogColor, 0.00046);
  scene.add(new THREE.HemisphereLight('#e7f2ff', '#867e66', 1.24));
  const sun = new THREE.DirectionalLight('#fff1d9', 3.25);
  sun.position.copy(SUN).multiplyScalar(350);
  sun.castShadow = true;
  sun.shadow.bias = -0.00023;
  sun.shadow.normalBias = 0.16;
  sun.shadow.camera.near = 60;
  sun.shadow.camera.far = 650;
  scene.add(sun, sun.target);
  const atmosphere = new Sky();
  atmosphere.scale.setScalar(4800);
  atmosphere.material.uniforms.sunPosition.value.copy(SUN);
  atmosphere.material.uniforms.turbidity.value = 2.35;
  atmosphere.material.uniforms.rayleigh.value = 1.15;
  atmosphere.material.uniforms.mieCoefficient.value = 0.0038;
  atmosphere.material.uniforms.mieDirectionalG.value = 0.78;
  atmosphere.frustumCulled = false;
  scene.add(atmosphere);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const environmentScene = new THREE.Scene();
  environmentScene.add(atmosphere.clone());
  const reflections = pmrem.fromScene(environmentScene, 0.035, 0.1, 6500);
  pmrem.dispose();
  scene.environment = reflections.texture;
  scene.environmentIntensity = 0.62;

  const sky = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(64, 1, 0.25, 6500);
  camera.position.fromArray(HOME.position);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.fromArray(HOME.target);
  controls.enableDamping = true;
  controls.minDistance = 7;
  controls.maxDistance = 1680;
  controls.maxPolarAngle = 1.563;
  controls.maxTargetRadius = 620;
  controls.update();

  const manager = new THREE.LoadingManager().setURLModifier(url => {
    if (url.endsWith('basis_transcoder.js')) return basisJs;
    if (url.endsWith('basis_transcoder.wasm')) return basisWasm;
    return url;
  });
  const basis = new KTX2Loader(manager).setWorkerLimit(3).detectSupport(renderer);
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(basis);
  const textures = new THREE.TextureLoader();
  const detail = new Map();
  const foliageTiles = [];
  let foliageUpdated = 0;
  const pending = new Map();
  const coordinates = new THREE.Vector3();
  const direction = new THREE.Vector3();
  const right = new THREE.Vector3();
  const motion = new THREE.Vector3();
  const forward = new THREE.Vector3();
  const down = new THREE.Raycaster(new THREE.Vector3(), new THREE.Vector3(0, -1, 0));
  const angles = new THREE.Euler(0, 0, 0, 'YXZ');
  const keys = new Set();
  const pointers = new Map();
  const panoCamera = new THREE.PerspectiveCamera(65, 1, 0.1, 100);
  panoCamera.rotation.order = 'YXZ';
  let base, activePano, transition, mode = 'orbit';
  let running = false, frameId = 0, last = 0, groundClock = 0, groundHeight = null;
  let ratio = 1, frameCount = 0, sampleStart = 0, hudTimer = 0;
  let frameLimit = 60, turnRate = 0.0017, shadowRange = 0;
  const lastShadow = new THREE.Vector3(Infinity, 0, 0);
  const shadowCenter = new THREE.Vector3();

  function resize() {
    const width = Math.max(1, container.clientWidth);
    const height = Math.max(1, container.clientHeight);
    camera.aspect = panoCamera.aspect = width / height;
    camera.updateProjectionMatrix();
    panoCamera.updateProjectionMatrix();
    renderer.setPixelRatio(ratio);
    renderer.setSize(width, height, false);
  }

  new ResizeObserver(resize).observe(container);
  resize();

  function configureModel(group) {
    group.traverse(object => {
      if (!object.isMesh) return;
      const materials = [object.material].flat();
      object.receiveShadow = true;
      object.castShadow = materials.some(material => !material.transparent && !(material.transmission > 0.08));
      for (const material of materials) {
        for (const map of [material.map, material.normalMap, material.roughnessMap]) {
          if (map) map.anisotropy = Math.min(12, renderer.capabilities.getMaxAnisotropy());
        }
      }
    });
  }

  async function loadBase(zones, onProgress) {
    const loading = new Map();
    const queue = zones.slice();
    await Promise.all(Array.from({ length: Math.min(3, queue.length) }, async () => {
      while (queue.length) {
        const zone = queue.shift();
        await loadDetail(zone, event => {
          loading.set(zone, event.loaded);
          onProgress(zone, loading);
        });
        onProgress(zone, loading, true);
      }
    }));
    loader.loadAsync(asset('media/campus.glb')).then(gltf => { base = gltf.scene; base.updateMatrixWorld(true); }).catch(() => {});
  }

  function loadDetail(zone, onProgress) {
    if (detail.has(zone)) return Promise.resolve();
    if (pending.has(zone)) return pending.get(zone);
    const promise = loader.loadAsync(asset(`media/${zone}.glb`), onProgress).then(async gltf => {
      configureModel(gltf.scene);
      foliageTiles.push(...await tileInstances(gltf.scene));
      scene.add(gltf.scene);
      detail.set(zone, gltf.scene);
      renderer.shadowMap.needsUpdate = true;
    }).finally(() => pending.delete(zone));
    pending.set(zone, promise);
    return promise;
  }

  function updateShadow() {
    if (!shadowRange) return;
    camera.getWorldDirection(forward);
    shadowCenter.copy(camera.position).addScaledVector(forward, Math.min(100, Math.max(20, camera.position.y * 0.7)));
    shadowCenter.y = 10;
    if (lastShadow.distanceToSquared(shadowCenter) < (shadowRange < 130 ? 36 : 81)) return;
    lastShadow.copy(shadowCenter);
    sun.target.position.copy(shadowCenter);
    sun.position.copy(shadowCenter).addScaledVector(SUN, 350);
    sun.target.updateMatrixWorld();
    renderer.shadowMap.needsUpdate = true;
  }

  function applySettings(settings) {
    ratio = settings.scale;
    frameLimit = settings.fps;
    turnRate = 0.002 * settings.sensitivity / 100;
    scene.fog = settings.fog ? new THREE.FogExp2(fogColor, 0.00046) : null;
    scene.environment = settings.reflections ? reflections.texture : null;
    camera.fov = panoCamera.fov = settings.fov;
    const [resolution, range] = { off: [512, 0], near: [1536, 88], soft: [2560, 136], fine: [4096, 173] }[settings.shadows];
    if (shadowRange !== range) {
      shadowRange = range;
      sun.castShadow = range > 0;
      renderer.shadowMap.enabled = range > 0;
      sun.shadow.mapSize.set(resolution, resolution);
      sun.shadow.map?.dispose();
      sun.shadow.map = null;
      const extent = range || 1;
      Object.assign(sun.shadow.camera, { left: -extent, right: extent, top: extent, bottom: -extent });
      sun.shadow.camera.updateProjectionMatrix();
      lastShadow.set(Infinity, 0, 0);
      scene.traverse(object => {
        if (object.isMesh) for (const material of [object.material].flat()) material.needsUpdate = true;
      });
    }
    resize();
  }

  function releasePointer() {
    if (document.pointerLockElement === renderer.domElement) document.exitPointerLock();
  }

  function capturePointer() {
    if (mode === 'orbit' || activePano || matchMedia('(pointer:coarse)').matches || !renderer.domElement.requestPointerLock) return;
    try {
      const result = renderer.domElement.requestPointerLock();
      result?.catch(() => hooks.onPointerFallback());
    } catch {
      hooks.onPointerFallback();
    }
  }

  document.addEventListener('pointerlockchange', () => {
    const locked = document.pointerLockElement === renderer.domElement;
    keys.clear();
    pointers.clear();
    hooks.onPointerLock(locked);
  });

  function setMode(next, walkStart) {
    if (next === mode) return;
    const previous = mode;
    if (next === 'orbit') releasePointer();
    transition = null;
    keys.clear();
    groundHeight = null;
    if (next !== 'orbit') {
      camera.getWorldDirection(direction);
      angles.setFromQuaternion(camera.quaternion);
      if (next === 'walk') {
        coordinates.copy(controls.target);
        if (walkStart) camera.position.fromArray(walkStart);
        else if (previous === 'orbit') camera.position.set(coordinates.x, 14, coordinates.z + 16);
        else camera.position.y = 14;
        if (!walkStart) setGround(true);
        if (previous === 'orbit') angles.x = -0.05;
        camera.quaternion.setFromEuler(angles);
      }
    } else {
      camera.getWorldDirection(direction);
      controls.target.copy(camera.position).addScaledVector(direction, previous === 'walk' ? 32 : 100);
      controls.target.y = Math.min(camera.position.y - 0.2, controls.target.y);
    }
    mode = next;
    controls.enabled = mode === 'orbit' && !activePano;
    if (controls.enabled) controls.update();
  }

  function go(position, target, instant = false) {
    setMode('orbit');
    if (instant || reducedMotion) {
      camera.position.fromArray(position);
      controls.target.fromArray(target);
      controls.update();
      transition = null;
      return;
    }
    transition = {
      started: performance.now(),
      position: camera.position.clone(),
      target: controls.target.clone(),
      destination: new THREE.Vector3().fromArray(position),
      focus: new THREE.Vector3().fromArray(target),
    };
  }

  function flyTo(place) {
    go(place.point.map((value, index) => value + place.offset[index]), place.point);
  }

  function setGround(snap = false) {
    if (!base) return;
    down.ray.origin.copy(camera.position);
    down.ray.origin.y -= snap ? 0 : 0.95;
    down.far = snap ? 115 : 8;
    const floor = down.intersectObject(base, true)
      .find(hit => hit.object.visible && hit.object.parent?.visible);
    if (floor) groundHeight = floor.point.y + 1.68;
    if (snap) camera.position.y = groundHeight ?? 4;
  }

  function move(dt) {
    camera.getWorldDirection(forward);
    if (mode === 'walk') forward.y = 0;
    forward.normalize();
    right.crossVectors(forward, UP).normalize();
    const forwardMove = Number(keys.has('KeyW') || keys.has('ArrowUp')) - Number(keys.has('KeyS') || keys.has('ArrowDown'));
    const sideMove = Number(keys.has('KeyD') || keys.has('ArrowRight')) - Number(keys.has('KeyA') || keys.has('ArrowLeft'));
    motion.copy(forward).multiplyScalar(forwardMove).addScaledVector(right, sideMove);
    if (mode === 'fly') motion.y += Number(keys.has('KeyE')) - Number(keys.has('KeyQ'));
    const fast = keys.has('ShiftLeft') || keys.has('ShiftRight');
    const speed = mode === 'walk' ? (fast ? 7 : 3) : (fast ? 155 : 55);
    if (motion.lengthSq() > 0) {
      camera.position.addScaledVector(motion.normalize(), speed * dt);
      camera.position.x = clamp(camera.position.x, -520, 520);
      camera.position.z = clamp(camera.position.z, -435, 665);
      if (mode === 'fly') camera.position.y = clamp(camera.position.y, -2, 850);
      if (mode === 'walk' && (groundClock += dt) >= 0.18) {
        groundClock = 0;
        setGround();
      }
    }
    if (mode === 'walk' && groundHeight !== null) camera.position.y = THREE.MathUtils.lerp(camera.position.y, groundHeight, Math.min(1, dt * 10));
  }

  function render(time) {
    if (!running) return;
    frameId = requestAnimationFrame(render);
    if (last && frameLimit && time - last < Math.max(0, 1000 / frameLimit - 1.5)) return;
    const dt = last ? Math.min(0.075, (time - last) / 1000) : 0;
    last = time;
    if (activePano) renderer.render(sky, panoCamera);
    else {
      if (transition) {
        const t = clamp((time - transition.started) / 1050, 0, 1);
        const blend = t * t * (3 - 2 * t);
        camera.position.lerpVectors(transition.position, transition.destination, blend);
        controls.target.lerpVectors(transition.target, transition.focus, blend);
        if (t === 1) transition = null;
      }
      if (mode === 'orbit') controls.update();
      else move(dt);
      if (time - foliageUpdated > 160) {
        foliageUpdated = time;
        for (const { tile, levels, point, hasShadow } of foliageTiles) {
          const squaredDistance = point.distanceToSquared(camera.position);
          const index = squaredDistance < 44 ** 2 ? 0 : squaredDistance < 114 ** 2 ? 1 : 2;
          tile.geometry = levels[index];
          tile.castShadow = hasShadow && squaredDistance < 175 ** 2;
        }
      }
      if (!transition || frameCount % 6 === 0) updateShadow();
      renderer.render(scene, camera);
    }

    frameCount++;
    if (time - hudTimer >= 100 && !activePano) {
      hudTimer = time;
      camera.getWorldDirection(direction);
      hooks.onPosition(camera.position.toArray(), THREE.MathUtils.radToDeg(Math.atan2(direction.x, -direction.z)));
    }
    if (!sampleStart) sampleStart = time;
    if (time - sampleStart > 2000) {
      const fps = Math.round(frameCount * 1000 / (time - sampleStart));
      hooks.onFrameRate(fps);
      frameCount = 0;
      sampleStart = time;
    }
  }

  function pointerDown(event) {
    transition = null;
    if (!activePano && mode === 'orbit') return;
    if (!activePano && event.pointerType === 'mouse' && renderer.domElement.requestPointerLock) {
      capturePointer();
      return;
    }
    pointers.set(event.pointerId, [event.clientX, event.clientY]);
    renderer.domElement.setPointerCapture(event.pointerId);
  }

  function pointerMove(event) {
    const previous = pointers.get(event.pointerId);
    if (!previous) return;
    const dx = event.clientX - previous[0];
    const dy = event.clientY - previous[1];
    pointers.set(event.pointerId, [event.clientX, event.clientY]);
    if (pointers.size !== 1) return;
    const target = activePano ? panoCamera.rotation : angles;
    const sign = activePano ? 1 : -1;
    target.y += sign * dx * turnRate;
    target.x = clamp(target.x + sign * dy * turnRate, -1.52, 1.52);
    if (!activePano) camera.quaternion.setFromEuler(angles);
  }

  document.addEventListener('mousemove', event => {
    if (document.pointerLockElement !== renderer.domElement || activePano || mode === 'orbit') return;
    angles.y -= event.movementX * turnRate;
    angles.x = clamp(angles.x - event.movementY * turnRate, -1.52, 1.52);
    camera.quaternion.setFromEuler(angles);
  });
  renderer.domElement.addEventListener('pointerdown', pointerDown);
  renderer.domElement.addEventListener('pointermove', pointerMove);
  for (const event of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    renderer.domElement.addEventListener(event, input => pointers.delete(input.pointerId));
  }
  renderer.domElement.addEventListener('wheel', event => {
    if (!activePano) return;
    event.preventDefault();
    panoCamera.fov = clamp(panoCamera.fov + Math.sign(event.deltaY) * 4, 35, 90);
    panoCamera.updateProjectionMatrix();
  }, { passive: false });
  renderer.domElement.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    pause();
    hooks.onContextLost();
  });
  renderer.domElement.addEventListener('webglcontextrestored', () => {
    resume();
    hooks.onContextRestore();
  });

  function key(event, pressed) {
    if (!running || activePano || mode === 'orbit' || !MOVE_KEYS.has(event.code)) return;
    if (pressed && (event.altKey || event.ctrlKey || event.metaKey || event.target.matches('input,button,a,textarea,select'))) return;
    event.preventDefault();
    if (pressed) keys.add(event.code);
    else keys.delete(event.code);
  }
  window.addEventListener('keydown', event => key(event, true));
  window.addEventListener('keyup', event => key(event, false));
  window.addEventListener('blur', () => keys.clear());

  async function enterPanorama(id) {
    const map = await textures.loadAsync(asset(`media/pano-${id}.webp`));
    map.colorSpace = THREE.SRGBColorSpace;
    const geometry = new THREE.SphereGeometry(30, 64, 32);
    geometry.scale(-1, 1, 1);
    const material = new THREE.MeshBasicMaterial({ map, toneMapped: false });
    leavePanorama();
    releasePointer();
    activePano = new THREE.Mesh(geometry, material);
    activePano.rotation.y = -Math.PI / 2;
    sky.add(activePano);
    panoCamera.rotation.set(0, 0, 0, 'YXZ');
    panoCamera.fov = 65;
    panoCamera.updateProjectionMatrix();
    controls.enabled = false;
    pointers.clear();
    keys.clear();
  }

  function leavePanorama() {
    if (!activePano) return;
    sky.remove(activePano);
    activePano.geometry.dispose();
    activePano.material.map.dispose();
    activePano.material.dispose();
    activePano = null;
    pointers.clear();
    controls.enabled = mode === 'orbit';
  }

  function resume() {
    if (running) return;
    running = true;
    last = 0;
    sampleStart = 0;
    frameCount = 0;
    resize();
    frameId = requestAnimationFrame(render);
  }

  function pause() {
    running = false;
    releasePointer();
    cancelAnimationFrame(frameId);
    keys.clear();
  }

  return {
    loadBase, loadDetail, setMode, flyTo, go, enterPanorama, leavePanorama, resume, pause,
    applySettings, capturePointer, releasePointer,
    reset() { go(HOME.position, HOME.target); },
    focus() { renderer.domElement.focus({ preventScroll: true }); },
    touch(code, pressed) { if (pressed) keys.add(code); else keys.delete(code); },
    snapshot() {
      camera.getWorldDirection(direction);
      const target = mode === 'orbit' ? controls.target : camera.position.clone().addScaledVector(direction, 35);
      return [...camera.position.toArray(), ...target.toArray()].map(value => Number(value.toFixed(1)));
    },
  };
}
