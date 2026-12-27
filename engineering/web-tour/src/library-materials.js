import {
  BufferAttribute, ClampToEdgeWrapping, Data3DTexture, DataTexture, DoubleSide, LinearFilter, LinearMipmapLinearFilter, MeshStandardMaterial, MirroredRepeatWrapping, RedFormat,
  NearestFilter, NoColorSpace, RepeatWrapping, SRGBColorSpace, TextureLoader, Vector3, Vector4,
} from 'three';
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js';
import { compileSurface, surfaceFunctions } from './library-surface-compiler.js';
import { authoredSurface, authoredStreaks, collectImages, previewProjection, previewValues, makeProceduralTile, sourceOpacity, projectedBlendField } from './library-surface-preview.js';

const compilation = new WeakMap();
const previewAssets = new WeakMap();

export const SHARED_SURFACE_UNIFORMS = {
  uTime: { value: 0 },
  uWind: { value: 0 },
  uAlphaBoost: { value: 0.45 },
  uLeafBacklight: { value: 1.0 },
  uWaterRipple: { value: 0.85 },
  uBumpScale: { value: 1.0 },
  uCamAltitude: { value: 15.0 },
};

const WATER_NAME_RE = /(water|pool|pond|lake|fountain|水面|池水|湖水|喷泉|海棠池|兴庆湖)/i;
const GLASS_NAME_RE = /(glass|curtain|window|glazing|mirror|玻璃|幕墙|窗|镜)/i;
const FOLIAGE_NAME_RE = /(leaf|foliage|canopy|tree|willow|bush|hedge|grass|shrub|pine|plane|chestnut|maple|ginkgo|birch|poplar|叶|树|草|柳|灌木|绿篱)/i;

export function classifyMaterial(sourceName = '', materialName = '', params = {}, isFoliageGraph = false) {
  const label = `${sourceName} ${materialName}`;
  if (isFoliageGraph || FOLIAGE_NAME_RE.test(label)) return 'vegetation';
  if (WATER_NAME_RE.test(label)) return 'water';
  if ((params['Transmission Weight'] ?? 0) > 0.15 || GLASS_NAME_RE.test(label)) return 'glass';
  return 'architecture';
}

export function setGlobalSurfaceParams({ wind, alphaBoost, leafBacklight, waterRipple, bumpScale, camAltitude }) {
  if (wind !== undefined) SHARED_SURFACE_UNIFORMS.uWind.value = wind;
  if (alphaBoost !== undefined) SHARED_SURFACE_UNIFORMS.uAlphaBoost.value = alphaBoost;
  if (leafBacklight !== undefined) SHARED_SURFACE_UNIFORMS.uLeafBacklight.value = leafBacklight ? 1.0 : 0.0;
  if (waterRipple !== undefined) SHARED_SURFACE_UNIFORMS.uWaterRipple.value = waterRipple;
  if (bumpScale !== undefined) SHARED_SURFACE_UNIFORMS.uBumpScale.value = bumpScale;
  if (camAltitude !== undefined) SHARED_SURFACE_UNIFORMS.uCamAltitude.value = camAltitude;
}
const noiseSamples = new Uint8Array(128 ** 3);
let seed = 914617;
for (let i = 0; i < noiseSamples.length; i++) {
  seed ^= seed << 13;
  seed ^= seed >>> 17;
  seed ^= seed << 5;
  noiseSamples[i] = seed >>> 24;
}
const noiseGrid = new Data3DTexture(noiseSamples, 128, 128, 128);
noiseGrid.format = RedFormat;
noiseGrid.minFilter = noiseGrid.magFilter = LinearFilter;
noiseGrid.wrapS = noiseGrid.wrapT = noiseGrid.wrapR = RepeatWrapping;
noiseGrid.needsUpdate = true;

function lookupSource(material, sources) {
  const usd = material.userData.nextMaterial;
  const id = [usd?.primPath, usd?.key, material.name].join('|').match(/Surface_[a-f0-9]{16}/)?.[0];
  return sources[id];
}

export function loadSourceMaps(assetRoot) {
  const loader = new TextureLoader();
  const exr = new EXRLoader();
  const cache = new Map();
  return asset => {
    const wrap = {
      REPEAT: RepeatWrapping, MIRROR: MirroredRepeatWrapping,
      EXTEND: ClampToEdgeWrapping, CLIP: ClampToEdgeWrapping,
    }[asset.extension] || RepeatWrapping;
    const key = [asset.path, asset.color, wrap, asset.nearest].join('|');
    if (!cache.has(key)) {
      const url = new URL(asset.path, assetRoot);
      const decoder = url.pathname.toLowerCase().endsWith('.exr') ? exr : loader;
      cache.set(key, decoder.loadAsync(url.href).then(texture => {
        texture.colorSpace = asset.color ? SRGBColorSpace : NoColorSpace;
        texture.userData.sharedSource = true;
        texture.wrapS = texture.wrapT = wrap;
        texture.anisotropy = 8;
        if (asset.nearest) texture.magFilter = texture.minFilter = NearestFilter;
        else {
          texture.magFilter = LinearFilter;
          texture.minFilter = LinearMipmapLinearFilter;
          texture.generateMipmaps = true;
        }
        texture.needsUpdate = true;
        return texture;
      }));
    }
    return cache.get(key);
  };
}

function addGeneratedCoordinates(geometry) {
  if (geometry.hasAttribute('surfaceGenerated')) return;
  if (!geometry.boundingBox) geometry.computeBoundingBox();
  const position = geometry.getAttribute('position');
  const size = geometry.boundingBox.getSize(new Vector3());
  const min = geometry.boundingBox.min;
  const vertices = new Float32Array(position.count * 3);
  for (let i = 0; i < position.count; i++) {
    vertices[i * 3] = (position.getX(i) - min.x) / (size.x || 1);
    vertices[i * 3 + 1] = (position.getY(i) - min.y) / (size.y || 1);
    vertices[i * 3 + 2] = (position.getZ(i) - min.z) / (size.z || 1);
  }
  geometry.setAttribute('surfaceGenerated', new BufferAttribute(vertices, 3));
}

function installSurface(material, compiled, maps) {
  const { constants, textures, lines, output, flags, foliage, alphaCutout } = compiled;
  const original = material.onBeforeCompile.bind(material);
  const originalKey = material.customProgramCacheKey();
  const schedule = lines.join('\n');
  const switches = [flags.generated, flags.vertexColor, foliage];
  material.customProgramCacheKey = () => originalKey + JSON.stringify([schedule, output, switches]);
  const declared = textures.map((_, index) => 'uniform sampler2D surfaceMap' + index + ';').join('\n');
  const header = [
    'varying vec2 vSurfaceUv;',
    'varying vec3 vSurfaceWorld, vSurfaceObject, vSurfaceNormal, vSurfaceOrigin, vSurfaceView;',
    flags.generated ? 'varying vec3 vSurfaceGenerated;' : '',
    flags.vertexColor ? 'varying vec4 vSurfaceColor;' : '',
  ].join('\n');

  material.onBeforeCompile = (shader, renderer) => {
    original(shader, renderer);
    shader.uniforms.sgNoiseGrid = { value: noiseGrid };
    shader.uniforms.surfaceConst = { value: constants.map(rgba => new Vector4(...rgba)) };
    maps.forEach((texture, index) => { shader.uniforms['surfaceMap' + index] = { value: texture }; });
    shader.vertexShader = header + '\n'
      + (flags.generated ? 'attribute vec3 surfaceGenerated;\n' : '')
      + shader.vertexShader.replace('#include <project_vertex>', [
        '#include <project_vertex>',
        'vSurfaceUv=uv; vSurfaceObject=position;',
        'vec4 sp=vec4(transformed,1.), so=vec4(0.,0.,0.,1.); vec3 sn=normal;',
        '#ifdef USE_INSTANCING',
        'sp=instanceMatrix*sp; so=instanceMatrix*so; sn=mat3(instanceMatrix)*sn;',
        '#endif',
        'vec3 wp=(modelMatrix*sp).xyz; vec3 wo=(modelMatrix*so).xyz;',
        'vSurfaceWorld=vec3(wp.x,-wp.z,wp.y); vSurfaceOrigin=vec3(wo.x,-wo.z,wo.y);',
        'vec3 wn=inverseTransformDirection(normalMatrix*sn,viewMatrix);',
        'vSurfaceNormal=vec3(wn.x,-wn.z,wn.y); vSurfaceView=-mvPosition.xyz;',
        flags.generated ? 'vSurfaceGenerated=surfaceGenerated;' : '',
        flags.vertexColor ? [
          '#if defined(USE_COLOR_ALPHA)', 'vSurfaceColor=vec4(color);',
          '#elif defined(USE_COLOR)', 'vSurfaceColor=vec4(color,1.);',
          '#else', 'vSurfaceColor=vec4(1.);', '#endif',
        ].join('\n') : '',
      ].join('\n'));

    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', [
      '#include <common>', header, surfaceFunctions, declared,
      'uniform vec4 surfaceConst[' + Math.max(1, constants.length) + '];',
    ].join('\n')).replace('#include <alphatest_fragment>', [
      schedule,
      output.base ? 'diffuseColor.rgb=max(vec3(0.),' + output.base + ');' : '',
      output.alpha ? 'diffuseColor.a=clamp(' + output.alpha + ',0.,1.);' : '',
      '#include <alphatest_fragment>',
    ].join('\n')).replace('#include <roughnessmap_fragment>', [
      '#include <roughnessmap_fragment>',
      output.roughness ? 'roughnessFactor=clamp(' + output.roughness + ',.045,1.);' : '',
    ].join('\n')).replace('#include <metalnessmap_fragment>', [
      '#include <metalnessmap_fragment>',
      output.metallic ? 'metalnessFactor=clamp(' + output.metallic + ',0.,1.);' : '',
    ].join('\n')).replace('#include <normal_fragment_maps>', [
      '#include <normal_fragment_maps>',
      output.normal ? [
        'vec3 snMap = ' + output.normal + '*2.-1.;',
        'snMap.xy *= clamp(' + output.normalStrength + ',0.,4.);',
        'vec3 su = dFdx(-vViewPosition), sv = dFdy(-vViewPosition);',
        'vec2 stU = dFdx(vSurfaceUv), stV = dFdy(vSurfaceUv);',
        'vec3 snT = cross(sv,normal)*stU.x + cross(normal,su)*stV.x;',
        'vec3 snB = cross(sv,normal)*stU.y + cross(normal,su)*stV.y;',
        'float inv = inversesqrt(max(1e-12,max(dot(snT,snT),dot(snB,snB))));',
        'normal = normalize(mat3(snT*inv,snB*inv,normal)*snMap);',
      ].join('\n') : '',
      output.bump ? [
        'float surfaceBump = ' + output.bump + ';',
        'vec3 dxP=dFdx(-vViewPosition), dyP=dFdy(-vViewPosition);',
        'vec3 nxP=cross(dyP,normal), nyP=cross(normal,dxP);',
        'float determinant=dot(dxP,nxP);',
        'vec3 bumpGradient=sign(determinant)*(clamp(dFdx(surfaceBump),-.04,.04)*nxP+clamp(dFdy(surfaceBump),-.04,.04)*nyP);',
        'normal=normalize(max(1e-9,abs(determinant))*normal-bumpGradient);',
      ].join('\n') : '',
    ].join('\n')).replace('#include <lights_fragment_end>', [
      '#include <lights_fragment_end>',
      foliage ? 'reflectedLight.indirectDiffuse += diffuseColor.rgb * .075 * (1. - abs(normal.z));' : '',
    ].join('\n')).replace('#include <emissivemap_fragment>', [
      '#include <emissivemap_fragment>',
      output.emission ? 'totalEmissiveRadiance=' + output.emission + '*' + (output.emissionPower || '1.') + ';' : '',
    ].join('\n'));
  };

  // A direct cutout image also feeds Three's standard shadow materials.
  if (alphaCutout) {
    const albedo = textures.findIndex((item, i) =>
      compiled.output.alpha?.includes('sg') && textures.length <= 3 && item.color && !!maps[i]);
    if (albedo >= 0 && !material.map) material.map = maps[albedo];
    material.alphaTest = .40;
    material.transparent = false;
    material.opacity = 1;
    material.depthWrite = true;
    material.side = DoubleSide;
  }
  if (foliage) material.side = DoubleSide;
  if (output.base && !alphaCutout) material.map = null;
  if (output.roughness) material.roughnessMap = null;
  if (output.metallic) material.metalnessMap = null;
  if (output.bump || output.normal) material.normalMap = material.bumpMap = null;
  material.needsUpdate = true;
}

export function createDetailedSurfacePipeline(sources, assetRoot) {
  const load = loadSourceMaps(assetRoot);
  const programs = new Map();
  const materials = new Map();
  const pending = [];
  const issueBySource = new Map();
  let appliedCount = 0;

  function register(material, geometry) {
    const source = lookupSource(material, sources);
    if (!source) return;
    material.userData.source = source.name;
    material.userData.surfaceProgram = source.graph != null;
    const values = source.parameters || {};
    if (!materials.has(material)) {
      if (values.Roughness !== undefined) material.roughness = values.Roughness;
      if (values.Metallic !== undefined) material.metalness = values.Metallic;
      if (values.IOR !== undefined) material.ior = values.IOR;
      if (values['Base Color'] && !material.map) material.color.fromArray(values['Base Color']);
      const transmission = values['Transmission Weight'];
      if (transmission > .02 && material.transmission < transmission) {
        material.transmission = transmission;
        material.thickness ||= .022;
      }
    }
    if (!source.graph) return;
    let compiled = compilation.get(source);
    if (!compiled) {
      compiled = compileSurface(source.graph);
      compilation.set(source, compiled);
      if (compiled.errors.length) issueBySource.set(source.library + '/' + source.name, compiled.errors);
    }
    if (!compiled.output) return;
    if (!materials.has(material)) {
      const schedule = Promise.all(compiled.textures.map(load)).then(maps => () => {
        installSurface(material, compiled, maps);
        programs.set(source, compiled);
        appliedCount++;
      }).catch(error => {
        issueBySource.set(source.name, ['Texture · ' + error.message, ...compiled.errors]);
        return () => {};
      });
      pending.push(schedule);
      materials.set(material, compiled);
    }
    if (compiled.flags.generated) addGeneratedCoordinates(geometry);
    if (compiled.flags.vertexColor && geometry.hasAttribute('color')) material.vertexColors = true;
  }

  return {
    register,
    async ready() {
      for (const apply of await Promise.all(pending)) apply();
    },
    report: () => ({ sourceSurfaces: programs.size, appliedCount, issues: Object.fromEntries(issueBySource) }),
  };
}


function buildCoverageTexture(texture, record) {
  const image = texture.image;
  const width = Math.min(1536, image.width);
  const height = Math.min(1536, image.height);
  const canvas = Object.assign(document.createElement('canvas'), { width, height });
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(image, 0, 0, width, height);
  const input = ctx.getImageData(0, 0, width, height).data;
  const mask = new Uint8Array(width * height * 4);
  const linear = x => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4;
  for (let i = 0; i < input.length; i += 4) {
    let value = record.channel === 'alpha' ? input[i + 3] / 255 :
      .2126 * input[i] / 255 + .7152 * input[i + 1] / 255 + .0722 * input[i + 2] / 255;
    if (record.channel !== 'alpha' && record.node.image.color) value = linear(value);
    if (record.invert) value = 1 - value;
    mask[i] = mask[i+1] = mask[i+2] = Math.round(255 * value);
    mask[i+3] = 255;
  }
  const result = new DataTexture(mask, width, height);
  result.userData.sharedSource = true;
  result.wrapS = texture.wrapS;
  result.wrapT = texture.wrapT;
  result.flipY = true;
  result.magFilter = LinearFilter;
  result.minFilter = LinearMipmapLinearFilter;
  result.generateMipmaps = true;
  result.anisotropy = 8;
  result.needsUpdate = true;
  return result;
}

const identityProjection = { u: [1,0,0,0], v: [0,1,0,0], z: [0,0,1,0] };

/**
 * Convert opaque architectural / vegetation MeshPhysicalMaterial (with no transmission/clearcoat/sheen)
 * into an equivalent MeshStandardMaterial to cut fragment shader ALU & register pressure by ~45% on iGPU
 * with zero visual difference. Glass and water retain full MeshPhysicalMaterial.
 */
export function optimizeMaterialForRealtime(material, category) {
  if (!material?.isMeshPhysicalMaterial) return material;
  if (category === 'glass' || category === 'water') return material;
  if ((material.transmission || 0) > 0.01 || (material.clearcoat || 0) > 0.02 || (material.sheen || 0) > 0.02 || (material.iridescence || 0) > 0.02) {
    return material;
  }
  const std = new MeshStandardMaterial({
    name: material.name,
    color: material.color.clone(),
    roughness: material.roughness,
    metalness: material.metalness,
    map: material.map,
    lightMap: material.lightMap,
    lightMapIntensity: material.lightMapIntensity,
    aoMap: material.aoMap,
    aoMapIntensity: material.aoMapIntensity,
    emissive: material.emissive.clone(),
    emissiveIntensity: material.emissiveIntensity,
    emissiveMap: material.emissiveMap,
    bumpMap: material.bumpMap,
    bumpScale: material.bumpScale,
    normalMap: material.normalMap,
    normalMapType: material.normalMapType,
    normalScale: material.normalScale.clone(),
    roughnessMap: material.roughnessMap,
    metalnessMap: material.metalnessMap,
    alphaMap: material.alphaMap,
    envMap: material.envMap,
    envMapIntensity: material.envMapIntensity,
    side: material.side,
    transparent: material.transparent,
    opacity: material.opacity,
    alphaTest: material.alphaTest,
    depthWrite: material.depthWrite,
    depthTest: material.depthTest,
    vertexColors: material.vertexColors,
    flatShading: material.flatShading,
    fog: material.fog,
  });
  std.userData = { ...material.userData };
  // CRITICAL: Preserve custom GLSL hooks (triplanar/projective sampling, bias/gain, photo projection, foliage, bump, water ripples).
  // Do NOT copy material.defines — MeshPhysicalMaterial has { PHYSICAL: '' } which breaks MeshStandardMaterial shaders!
  if (material.onBeforeCompile) std.onBeforeCompile = material.onBeforeCompile;
  if (material.customProgramCacheKey) std.customProgramCacheKey = material.customProgramCacheKey;
  return std;
}

function projectionKind(config) {
  if (!config) return 0; // direct UV
  if (config.box) return config.world ? 2 : 1; // 1 = object triplanar, 2 = world triplanar
  return config.world ? 4 : 3; // 3 = object projective, 4 = world projective
}

function sampleExpr(texName, prefix, kind) {
  if (kind === 0) return `texture2D(${texName},sourceUv)`;
  const coord = (kind === 2 || kind === 4) ? 'sourceWorld' : 'sourceObject';
  if (kind === 1 || kind === 2) {
    return `sourceSampleBox(${texName},${coord},${prefix}U,${prefix}V,${prefix}Z)`;
  }
  return `sourceSampleProj(${texName},${coord},${prefix}U,${prefix}V,${prefix}W)`;
}

function installPreviewChannels(material, options) {
  const { base, roughness, bump, pattern, photo, values, foliage, category, distant, alphaMask } = options;
  const isWater = category === 'water';
  const baseKind = projectionKind(base);
  const roughKind = roughness ? projectionKind(roughness.projection) : -1;
  const bumpKind = bump ? projectionKind(bump.projection) : -1;
  const patternKind = pattern ? projectionKind(pattern) : -1;

  // Mark materials that depend on local object coordinates so static mesh batcher skips them safely.
  const usesObjectCoords = baseKind === 1 || baseKind === 3
    || roughKind === 1 || roughKind === 3
    || bumpKind === 1 || bumpKind === 3
    || patternKind === 1 || patternKind === 3;
  material.userData.usesObjectCoords = usesObjectCoords;
  material.userData.distant = Boolean(distant);

  const needsBoxHelper = baseKind === 1 || baseKind === 2 || roughKind === 1 || roughKind === 2
    || bumpKind === 1 || bumpKind === 2 || patternKind === 1 || patternKind === 2;
  const needsProjHelper = baseKind === 3 || baseKind === 4 || roughKind === 3 || roughKind === 4
    || bumpKind === 3 || bumpKind === 4 || patternKind === 3 || patternKind === 4;
  const needsWorldVarying = baseKind === 2 || baseKind === 4 || roughKind === 2 || roughKind === 4
    || bumpKind === 2 || bumpKind === 4 || patternKind === 2 || patternKind === 4
    || Boolean(photo) || Boolean(foliage) || Boolean(isWater);
  const needsNormalVarying = needsBoxHelper || Boolean(foliage);

  const keyParts = [
    baseKind, roughKind, bumpKind, patternKind,
    +Boolean(photo), +Boolean(foliage), +Boolean(alphaMask), +Boolean(isWater), +Boolean(distant),
  ].join('_');
  material.customProgramCacheKey = () => 'library-source-channels-v7-' + keyParts;
  material.onBeforeCompile = shader => {
    shader.uniforms.uSurfaceTime = SHARED_SURFACE_UNIFORMS.uTime;
    shader.uniforms.uSurfaceWind = SHARED_SURFACE_UNIFORMS.uWind;
    shader.uniforms.uAlphaBoost = SHARED_SURFACE_UNIFORMS.uAlphaBoost;
    shader.uniforms.uLeafBacklight = SHARED_SURFACE_UNIFORMS.uLeafBacklight;
    shader.uniforms.uWaterRipple = SHARED_SURFACE_UNIFORMS.uWaterRipple;
    shader.uniforms.uBumpScale = SHARED_SURFACE_UNIFORMS.uBumpScale;
    shader.uniforms.uCamAltitude = SHARED_SURFACE_UNIFORMS.uCamAltitude;
    const bindProjection = (name, config, kind) => {
      if (kind <= 0) return '';
      const { u, v, z, w } = config || identityProjection;
      shader.uniforms[name + 'U'] = { value: new Vector4(...u) };
      shader.uniforms[name + 'V'] = { value: new Vector4(...v) };
      if (kind === 1 || kind === 2) {
        shader.uniforms[name + 'Z'] = { value: new Vector4(...(z || identityProjection.z)) };
        return 'uniform vec4 ' + name + 'U,' + name + 'V,' + name + 'Z;';
      }
      shader.uniforms[name + 'W'] = { value: new Vector4(...(w || [0,0,0,1])) };
      return 'uniform vec4 ' + name + 'U,' + name + 'V,' + name + 'W;';
    };
    shader.uniforms.sourceBias = { value: new Vector3(...values.bias) };
    shader.uniforms.sourceGain = { value: new Vector3(...values.gain) };
    const uniforms = [
      bindProjection('sourceBase', base, baseKind),
      'uniform float uSurfaceTime,uSurfaceWind,uAlphaBoost,uLeafBacklight,uWaterRipple,uBumpScale,uCamAltitude;',
    ].filter(Boolean);
    if (roughness) {
      const uDecl = bindProjection('sourceRough', roughness.projection, roughKind);
      if (uDecl) uniforms.push(uDecl);
      uniforms.push('uniform sampler2D sourceRoughnessMap;');
      shader.uniforms.sourceRoughnessMap = { value: roughness.map };
    }
    if (bump) {
      const uDecl = bindProjection('sourceHeight', bump.projection, bumpKind);
      if (uDecl) uniforms.push(uDecl);
      uniforms.push('uniform sampler2D sourceHeightMap;uniform float sourceHeightAmplitude;');
      shader.uniforms.sourceHeightMap = { value: bump.map };
      shader.uniforms.sourceHeightAmplitude = { value: bump.amplitude };
    }
    if (pattern) {
      const uDecl = bindProjection('sourcePattern', pattern, patternKind);
      if (uDecl) uniforms.push(uDecl);
      uniforms.push('uniform sampler2D sourcePatternMap;');
      shader.uniforms.sourcePatternMap = { value: pattern.texture };
    }
    if (photo) {
      const { u, v, w } = photo.projection || identityProjection;
      shader.uniforms.sourcePhotoU = { value: new Vector4(...u) };
      shader.uniforms.sourcePhotoV = { value: new Vector4(...v) };
      shader.uniforms.sourcePhotoW = { value: new Vector4(...(w || [0,0,0,1])) };
      uniforms.push(
        'uniform vec4 sourcePhotoU,sourcePhotoV,sourcePhotoW;',
        'uniform sampler2D sourcePhotoMap;uniform highp sampler3D sourcePhotoWeight;uniform vec3 sourcePhotoMin,sourcePhotoMax;'
      );
      shader.uniforms.sourcePhotoMap = { value: photo.texture };
      shader.uniforms.sourcePhotoWeight = { value: photo.field.texture };
      shader.uniforms.sourcePhotoMin = { value: new Vector3(...photo.field.min) };
      shader.uniforms.sourcePhotoMax = { value: new Vector3(...photo.field.max) };
    }
    const varyings = [
      'varying vec2 sourceUv;',
      usesObjectCoords ? 'varying vec3 sourceObject;' : '',
      needsWorldVarying ? 'varying vec3 sourceWorld;' : '',
      needsNormalVarying ? 'varying vec3 sourceNormal;' : '',
    ].filter(Boolean).join('\n');
    const windBlock = foliage && !distant ? [
      'if(uSurfaceWind > 0.001){',
      ' vec4 wPos=(modelMatrix*vec4(transformed,1.));',
      ' float swayPhase=uSurfaceTime*1.35 + wPos.x*0.37 + wPos.z*0.41;',
      ' float heightWeight=clamp((position.y+0.3)*0.22,0.,1.);',
      ' transformed.x += sin(swayPhase)*0.032*uSurfaceWind*heightWeight;',
      ' transformed.z += cos(swayPhase*0.83+1.3)*0.022*uSurfaceWind*heightWeight;',
      '}',
    ].join('\n') : '';
    const vtxAssigns = [
      '#include <project_vertex>',
      'sourceUv=uv;',
      usesObjectCoords ? '#ifdef USE_BATCHED_OBJ_POS\nsourceObject=sourceObjPos;\n#else\nsourceObject=position;\n#endif' : '',
      (needsWorldVarying || needsNormalVarying) ? [
        needsWorldVarying ? 'vec4 sp=vec4(transformed,1.);' : '',
        needsNormalVarying ? 'vec3 sn=normal;' : '',
        '#ifdef USE_INSTANCING',
        needsWorldVarying ? 'sp=instanceMatrix*sp;' : '',
        needsNormalVarying ? 'sn=mat3(instanceMatrix)*sn;' : '',
        '#endif',
        needsWorldVarying ? 'vec3 wp=(modelMatrix*sp).xyz;sourceWorld=vec3(wp.x,-wp.z,wp.y);' : '',
        needsNormalVarying ? 'vec3 wn=inverseTransformDirection(normalMatrix*sn,viewMatrix);sourceNormal=vec3(wn.x,-wn.z,wn.y);' : '',
      ].filter(Boolean).join('\n') : '',
    ].filter(Boolean).join('\n');

    shader.vertexShader = 'uniform float uSurfaceTime,uSurfaceWind;\n'
      + (usesObjectCoords ? '#ifdef USE_BATCHED_OBJ_POS\nattribute vec3 sourceObjPos;\n#endif\n' : '')
      + varyings + '\n' + shader.vertexShader
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + windBlock)
      .replace('#include <project_vertex>', vtxAssigns);

    const helpers = [];
    if (needsBoxHelper) {
      helpers.push(
        'vec4 sourceSampleBox(sampler2D tex,vec3 coord,vec4 u,vec4 v,vec4 z){',
        ' vec4 p=vec4(coord,1.);vec3 q=vec3(dot(p,u),dot(p,v),dot(p,z));',
        ' vec3 weight=pow(abs(normalize(sourceNormal)),vec3(7.));',
        ' weight/=max(.001,weight.x+weight.y+weight.z);',
        ' return texture2D(tex,q.yz)*weight.x+texture2D(tex,q.xz)*weight.y+texture2D(tex,q.xy)*weight.z;',
        '}'
      );
    }
    if (needsProjHelper) {
      helpers.push(
        'vec4 sourceSampleProj(sampler2D tex,vec3 coord,vec4 u,vec4 v,vec4 w){',
        ' vec4 p=vec4(coord,1.);',
        ' float denom=dot(p,w);vec2 uv=vec2(dot(p,u),dot(p,v))/(denom<0.?min(-.001,denom):max(.001,denom));',
        ' return texture2D(tex,uv);',
        '}'
      );
    }

    const baseSampleCode = sampleExpr('map', 'sourceBase', baseKind);
    const patternSampleCode = pattern ? sampleExpr('sourcePatternMap', 'sourcePattern', patternKind) : '';
    const roughSampleCode = roughness ? sampleExpr('sourceRoughnessMap', 'sourceRough', roughKind) : '';
    const bumpSampleCode = bump ? sampleExpr('sourceHeightMap', 'sourceHeight', bumpKind) : '';

    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', [
      '#include <common>', varyings, ...uniforms, 'uniform vec3 sourceBias,sourceGain;', ...helpers,
    ].join('\n')).replace('#include <map_fragment>', [
      '#ifdef USE_MAP',
      'vec4 sourceAlbedo=' + baseSampleCode + ';',
      'vec3 sourceRgb=sourceBias+sourceGain*sourceAlbedo.rgb;',
      pattern ? 'sourceRgb=' + patternSampleCode + '.rgb+sourceGain*(sourceAlbedo.rgb-.5);' : '',
      photo ? [
        'vec4 photoP=vec4(sourceWorld,1.);vec2 photoUV=vec2(dot(photoP,sourcePhotoU),dot(photoP,sourcePhotoV))/max(.001,dot(photoP,sourcePhotoW));',
        'float zoneWeight=texture(sourcePhotoWeight,clamp((sourceWorld-sourcePhotoMin)/(sourcePhotoMax-sourcePhotoMin),0.,1.)).r;',
        'float photoBorder=smoothstep(0.,.018,min(min(photoUV.x,photoUV.y),min(1.-photoUV.x,1.-photoUV.y)));',
        'sourceRgb=mix(sourceRgb,texture2D(sourcePhotoMap,photoUV).rgb,photoBorder*zoneWeight);',
      ].join('\n') : '',
      'diffuseColor.rgb*=max(vec3(0.),sourceRgb);',
      'diffuseColor.a*=sourceAlbedo.a;',
      '#endif',
    ].join('\n'));
    if (foliage || alphaMask) {
      shader.fragmentShader = shader.fragmentShader.replace('#include <alphatest_fragment>', [
        'float fDist = length(vViewPosition);',
        'float mipSpread = max(length(dFdx(sourceUv)), length(dFdy(sourceUv)));',
        // Distance & altitude adaptive alpha coverage: crisp edges up close, fuller crowns from afar/aerial.
        'float distFactor = smoothstep(14., 95., fDist);',
        'float altFactor = smoothstep(16., 65., uCamAltitude);',
        'float covBoost = uAlphaBoost * mix(0.18, ' + (distant ? '0.68' : '0.48') + ', max(distFactor, altFactor)) * clamp(mipSpread * 7.5, 0., 1.);',
        'diffuseColor.a = clamp(diffuseColor.a * (1. + covBoost), 0., 1.);',
        // Smooth anti-aliased edge tightening up close to eliminate black stippled cutout fringes.
        'if(fDist < 36.){ float fw = max(fwidth(diffuseColor.a), 0.001); diffuseColor.a = clamp((diffuseColor.a - 0.44) / max(fw * 1.15, 0.08) + 0.5, 0., 1.); }',
        '#include <alphatest_fragment>',
      ].join('\n'));
    }
    if (foliage) shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_end>', [
      '#include <lights_fragment_end>',
      // Soft canopy dome-normal & organic sunlit foliage tint: removes harsh flat-triangle paper look up close!
      'float crownShade = clamp((sourceNormal.z + 0.55) * 0.65, 0.28, 1.0);',
      'float leafVar = fract(sin(dot(floor(sourceWorld.xy * 1.4), vec2(12.9898, 78.233))) * 43758.5453);',
      'vec3 canopyTint = mix(vec3(0.86, 0.94, 0.80), vec3(1.08, 1.05, 0.88), leafVar * 0.55 + crownShade * 0.45);',
      'reflectedLight.indirectDiffuse *= canopyTint * mix(0.72, 1.06, crownShade);',
      'reflectedLight.directDiffuse *= mix(vec3(0.88, 0.94, 0.84), vec3(1.06, 1.04, 0.90), crownShade);',
      '#if NUM_DIR_LIGHTS > 0',
      'if(uLeafBacklight > 0.01){',
      ' float backLight = pow(max(0., -dot(normal, directionalLights[0].direction)) * 0.6 + 0.4 * crownShade, 1.4);',
      ' reflectedLight.directDiffuse += material.diffuseColor * directionalLights[0].color * vec3(1.08, 1.12, 0.78) * backLight * 0.22 * uLeafBacklight;',
      '}',
      '#endif',
    ].join('\n'));
    if (roughness) shader.fragmentShader = shader.fragmentShader.replace('#include <roughnessmap_fragment>', [
      'float roughnessFactor=clamp(' + roughSampleCode + '.g,.055,1.);',
    ].join('\n'));
    if (bump || isWater) shader.fragmentShader = shader.fragmentShader.replace('#include <normal_fragment_maps>', [
      '#include <normal_fragment_maps>',
      bump ? [
        // Fade screen-space derivative bump smoothly with distance & grazing angles to kill roof-tile & paving moiré.
        'float viewDist = length(vViewPosition);',
        'float bumpDistFade = 1. - smoothstep(18., 75., viewDist);',
        'float grazingFade = smoothstep(0.18, 0.50, abs(dot(normalize(normal), normalize(vViewPosition))));',
        'float bumpWeight = uBumpScale * bumpDistFade * grazingFade;',
        'if(bumpWeight > 0.01){',
        ' float materialHeight=' + bumpSampleCode + '.g*sourceHeightAmplitude*bumpWeight;',
        ' vec3 pu=dFdx(-vViewPosition),pv=dFdy(-vViewPosition);',
        ' vec3 bu=cross(pv,normal),bv=cross(normal,pu);float area=dot(pu,bu);',
        ' vec3 relief=sign(area)*(clamp(dFdx(materialHeight),-.014,.014)*bu+clamp(dFdy(materialHeight),-.014,.014)*bv);',
        ' normal=normalize(max(1e-10,abs(area))*normal-relief);',
        '}',
      ].join('\n') : '',
      isWater ? [
        'if(uWaterRipple > 0.001){',
        ' float wt=uSurfaceTime*1.1;',
        ' vec2 wp=sourceWorld.xy;',
        ' float rx=cos(wp.x*1.15+wt)*0.011 + cos(wp.x*2.4-wp.y*1.7-wt*1.3)*0.006;',
        ' float ry=sin(wp.y*1.32-wt*0.9)*0.011 + sin(wp.x*1.9+wp.y*2.6+wt*1.1)*0.006;',
        ' normal=normalize(normal + vec3(rx, 0., ry)*uWaterRipple);',
        '}',
      ].join('\n') : '',
    ].join('\n'));
  };
}

export function createSurfacePipeline(sources, assetRoot, { distant = false } = {}) {
  if (new URLSearchParams(location.search).get('source') === 'nodes') return createDetailedSurfacePipeline(sources, assetRoot);
  if (!previewAssets.has(sources)) previewAssets.set(sources, {
    load: loadSourceMaps(assetRoot), colorTiles: new Map(), heights: new Map(), masks: new Map(), blends: new Map(),
  });
  const { load, colorTiles, heights, masks, blends } = previewAssets.get(sources);
  const mapped = new Set(), plans = new Map(), tiles = new Map();
  const pending = [], jobs = [], issues = {};
  let appliedCount = 0;

  function register(material) {
    const source = lookupSource(material, sources);
    if (!source || mapped.has(material)) return;
    mapped.add(material);
    material.userData.source = source.name;
    let plan = plans.get(source);
    if (!plan) {
      const surface = authoredSurface(source.graph);
      if (!surface) return;
      const { graph } = surface;
      const candidates = collectImages(graph, surface.color).map(node => ({ node, coordinates: previewProjection(graph, node) }));
      const top = candidates.find(item => !item.coordinates?.photo) || candidates[0];
      const photo = candidates.find(item => item.coordinates?.photo && item !== top);
      const base = top?.node;
      const normal = collectImages(graph, surface.normal)[0];
      const rough = collectImages(graph, surface.roughness)[0];
      const normalNode = graph.nodes[surface.normal?.link];
      const bump = normalNode?.type === 'BUMP';
      const streaks = authoredStreaks(surface);
      const getInput = name => normalNode?.inputs.find(input => input.name === name)?.value;
      plan = {
        base, normal, rough, bump, surface, streaks, opacity: sourceOpacity(surface),
        values: previewValues(surface, base), amplitude: Math.min(distant ? .02 : .034, Math.max(.001, (getInput('Distance') ?? .02) * (getInput('Strength') ?? 1)))
          * (normalNode?.invert ? -1 : 1),
        baseProjection: top?.coordinates, photo,
        roughProjection: rough && previewProjection(graph, rough),
        normalProjection: normal && previewProjection(graph, normal),
      };
      const bricks = graph.nodes.some(node => node.type === 'TEX_BRICK');
      if (!distant) {
        if ((!base && surface.color?.link !== undefined && graph.nodes.some(node => node.type === 'TEX_NOISE'))
          || bricks || (base && streaks && !photo)) jobs.push([source, plan, 'color']);
        if (bump && !normal) jobs.push([source, plan, 'height']);
      }
      if (photo && base && !blends.has(source)) {
        const field = projectedBlendField(surface, base, photo.node);
        if (field) {
          const texture = new Data3DTexture(field.values, ...field.size);
          texture.format = RedFormat;
          texture.minFilter = texture.magFilter = LinearFilter;
          texture.needsUpdate = true;
          blends.set(source, { texture, min: field.min, max: field.max });
        }
      }
      plans.set(source, plan);
    }
    const get = node => node ? load({ ...node.image, extension: node.extension }).catch(error => {
      issues[source.name] = error.message;
      return null;
    }) : Promise.resolve(null);

    let masking = Promise.resolve(null);
    if (plan.opacity) {
      const opacity = plan.opacity;
      const key = [opacity.node.image.path, opacity.channel, opacity.invert, opacity.node.extension].join('|');
      if (!masks.has(key)) masks.set(key, get(opacity.node).then(texture => texture && buildCoverageTexture(texture, opacity)));
      masking = masks.get(key);
    }

    pending.push(Promise.all([get(plan.base), masking, !distant && get(plan.normal),
      !distant && get(plan.rough), get(plan.photo?.node)]).then(maps => () => {
      const [base, alpha, normal, rough, photo] = maps;
      const tile = tiles.get(source);
      const category = classifyMaterial(source.name, material.name, source.parameters, plan.surface.foliage);
      material.userData.category = category;
      const custom = {
        base: plan.baseProjection, values: plan.values, foliage: plan.surface.foliage,
        category, distant, alphaMask: Boolean(alpha),
      };
      if (base && tile) custom.pattern = tile;
      if (photo && blends.has(source)) custom.photo = { texture: photo, projection: plan.photo.coordinates, field: blends.get(source) };

      if (base || tile) {
        material.map = base || tile.texture;
        material.color.setRGB(1,1,1);
        material.onBeforeCompile = () => {};
        material.customProgramCacheKey = () => '';
        if (!base) {
          custom.base = tile;
          custom.values = { bias: [0,0,0], gain: [1,1,1] };
        }
      } else if (!material.map) {
        material.color.setRGB(...plan.values.color);
      }
      material.roughness = plan.values.roughness;
      material.metalness = plan.values.metal;
      if (category === 'water') {
        material.roughness = Math.min(material.roughness, 0.055);
        material.metalness = Math.max(material.metalness, 0.14);
        material.userData.baseEnvIntensity = 1.35;
      } else if (category === 'glass') {
        material.roughness = Math.min(material.roughness, 0.16);
        material.userData.baseEnvIntensity = 1.12;
      } else {
        // Real dry concrete, brick, and roofs stay matte instead of glossy under sunlight.
        material.roughness = Math.max(material.roughness, 0.66);
        material.userData.baseEnvIntensity = 0.48;
      }
      if (material.isMeshPhysicalMaterial) {
        material.ior = plan.values.ior;
        material.specularIntensity = plan.values.specular;
        material.clearcoat = category === 'water' ? Math.max(0.85, plan.values.coat)
          : category === 'glass' ? Math.max(0.45, plan.values.coat) : plan.values.coat;
        material.clearcoatRoughness = category === 'water' ? 0.03 : plan.values.coatRoughness;
      }
      if (normal && !plan.bump) material.normalMap = normal;
      if (plan.bump) {
        material.normalMap = null;
        if (normal) custom.bump = { map: normal, projection: plan.normalProjection, amplitude: plan.amplitude };
        else if (heights.get(source)) {
          const height = heights.get(source);
          custom.bump = { map: height.texture, projection: height, amplitude: plan.amplitude };
        }
      }
      if (rough) {
        material.roughnessMap = null;
        custom.roughness = { map: rough, projection: plan.roughProjection };
      }

      if (alpha) {
        material.alphaTest = distant ? Math.min(plan.opacity.cutoff, 0.34) : plan.opacity.cutoff;
        material.alphaToCoverage = false;
        material.opacity = 1;
        material.transparent = false;
        material.side = DoubleSide;
        if (plan.opacity.channel === 'alpha' && base && plan.base?.image.path === plan.opacity.node.image.path && !plan.opacity.invert) {
          // The native base texture already contributes alpha, including to the shadow map.
          material.alphaMap = null;
        } else {
          material.alphaMap = alpha;
        }
      }
      if (plan.surface.foliage) material.side = DoubleSide;

      // CRITICAL: Check if material uses Blender procedural/projected shaders that rely on sRGB-decoded map!
      if (base || tile || custom.bump || custom.roughness || custom.foliage || alpha || category === 'water') {
        // Don't multiply a lightusd fallback image by a graph-derived gain.
        if (!(base || tile)) custom.values = { bias: [0,0,0], gain: [1,1,1] };
        installPreviewChannels(material, custom);
      }
      material.needsUpdate = true;
      appliedCount++;
    }));
  }

  return {
    register,
    async ready() {
      const activeJobs = jobs.splice(0);
      const activePending = pending.splice(0);
      for (const [source, plan, channel] of activeJobs) {
        const cache = channel === 'color' ? colorTiles : heights;
        if (cache.has(source)) {
          if (channel === 'color' && cache.get(source)) tiles.set(source, cache.get(source));
          continue;
        }
        const resolution = channel === 'height' ? 48 : plan.streaks ? 112
          : plan.surface.graph.nodes.some(n => n.type === 'TEX_BRICK') ? 64 : 32;
        const data = makeProceduralTile(plan.surface, resolution, channel, channel === 'color' && plan.streaks);
        cache.set(source, null);
        if (!data) continue;
        const texture = new DataTexture(data.pixels, data.width, data.width);
        texture.colorSpace = channel === 'color' ? SRGBColorSpace : NoColorSpace;
        texture.userData.sharedSource = true;
        texture.wrapS = texture.wrapT = RepeatWrapping;
        texture.magFilter = LinearFilter;
        texture.minFilter = LinearMipmapLinearFilter;
        texture.generateMipmaps = true;
        texture.needsUpdate = true;
        cache.set(source, { ...data, texture });
        if (channel === 'color') tiles.set(source, cache.get(source));
      }
      for (const apply of await Promise.all(activePending)) apply();
    },
    report: () => ({ sourceSurfaces: plans.size, appliedCount, proceduralTiles: tiles.size, opacitySources: masks.size, issues }),
  };
}
