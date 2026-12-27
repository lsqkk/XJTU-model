import {
  DepthTexture, HalfFloatType, LinearFilter, Matrix4, RedFormat, ShaderMaterial, UnsignedByteType, Vector2, WebGLRenderTarget,
} from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

// Half-resolution dual-scale SSAO (4x fewer pixels than full-res!) + Blender AgX display LUT + lightweight FXAA + CAS sharpen + vignette.
// Keeps color grading 100% consistent during motion & rest (no tone-mapping flash!) while running ultra-fast on iGPU.
export function createContactLighting(renderer, camera, samples = 0) {
  let target = new WebGLRenderTarget(1, 1, {
    type: HalfFloatType,
    depthTexture: new DepthTexture(1, 1),
    samples,
  });
  // Half-res single-channel AO buffer: 1/4 pixel count, 1 byte/pixel, bilinearly upsampled into composite pass!
  const aoTarget = new WebGLRenderTarget(1, 1, {
    format: RedFormat,
    type: UnsignedByteType,
    minFilter: LinearFilter,
    magFilter: LinearFilter,
    depthBuffer: false,
    stencilBuffer: false,
  });

  let useFxaa = false;
  let hasDisplay = false;
  let aoEnabled = true;

  const aoUniforms = {
    sceneDepth: { value: target.depthTexture },
    extent: { value: new Vector2(1, 1) },
    inverseProjection: { value: new Matrix4() },
    projScale: { value: new Vector2(1, 1) },
    projZ: { value: new Vector2(1, 1) },
    projectionY: { value: 1 },
    logDepthRange: { value: 1 },
    useLogDepth: { value: renderer.capabilities.logarithmicDepthBuffer ? 1.0 : 0.0 },
    aoTaps: { value: 6 },
    aoStrength: { value: 0.28 },
    aoRadius: { value: 1.05 },
  };

  const aoMaterial = new ShaderMaterial({
    uniforms: aoUniforms,
    depthTest: false,
    depthWrite: false,
    vertexShader: [
      'varying vec2 screenUv;',
      'void main(){ screenUv=uv; gl_Position=vec4(position.xy,0.,1.); }',
    ].join('\n'),
    fragmentShader: [
      'uniform sampler2D sceneDepth;',
      'uniform vec2 extent, projScale, projZ;',
      'uniform mat4 inverseProjection;',
      'uniform float projectionY, logDepthRange, useLogDepth, aoStrength, aoRadius;',
      'uniform int aoTaps;',
      'varying vec2 screenUv;',
      // Fast algebraic view-space position reconstruction (no per-tap mat4*vec4!).
      'vec3 viewPoint(vec2 uv, float depth){',
      ' if(useLogDepth > 0.5){',
      '  vec4 ray = inverseProjection * vec4(uv*2.-1.,.5,1.);',
      '  return ray.xyz * ((1.-exp2(depth*logDepthRange))/ray.z);',
      ' }',
      ' float zNdc = depth * 2. - 1.;',
      ' float viewZ = projZ.y / max(1e-6, zNdc + projZ.x);',
      ' vec2 ndc = uv * 2. - 1.;',
      ' return vec3(ndc * projScale * (-viewZ), viewZ);',
      '}',
      'float sampleOcclusion(vec2 baseUv, vec3 p, vec3 normal, float radius, int count, float rot, float bias){',
      ' float pixelReach = clamp(.5 * extent.y * radius * projectionY / max(.08, -p.z), 1.5, 44.);',
      ' float obscurance = 0.;',
      ' float invCount = 1. / max(1., float(count));',
      ' vec2 invExt = 1. / max(vec2(1.), extent);',
      ' for(int i = 0; i < 16; i++){',
      '  if(i >= count) break;',
      '  float k = float(i); float phi = k * 2.39996323 + rot;',
      '  float r = sqrt((k + .55) * invCount);',
      '  vec2 uv = baseUv + vec2(cos(phi), sin(phi)) * (r * pixelReach) * invExt;',
      '  if(any(lessThan(uv, vec2(0.))) || any(greaterThan(uv, vec2(1.)))) continue;',
      '  float tap = texture2D(sceneDepth, uv).x;',
      '  if(tap >= .999999) continue;',
      '  vec3 delta = viewPoint(uv, tap) - p;',
      '  float gap = length(delta);',
      '  float angular = (dot(normal, delta) - bias) / max(.035, gap);',
      '  obscurance += smoothstep(.05, .72, angular) * (1. - smoothstep(radius * .22, radius, gap));',
      ' }',
      ' return obscurance * invCount * 2.15;',
      '}',
      'void main(){',
      ' float depth = texture2D(sceneDepth, screenUv).x;',
      ' if(depth >= .999999){ gl_FragColor = vec4(1., 1., 1., 1.); return; }',
      ' vec3 p = viewPoint(screenUv, depth);',
      ' if(-p.z >= 145.){ gl_FragColor = vec4(1., 1., 1., 1.); return; }',
      ' vec3 normal = normalize(cross(dFdx(p), dFdy(p)));',
      ' if(dot(normal, p) > 0.) normal = -normal;',
      ' float rotation = fract(sin(dot(floor(gl_FragCoord.xy), vec2(12.9898, 78.233))) * 43758.5453) * 6.2831853;',
      ' int fineN = max(3, aoTaps / 2);',
      ' int broadN = max(3, aoTaps - fineN);',
      ' float fine = sampleOcclusion(screenUv, p, normal, min(.68, aoRadius * .58), fineN, rotation, .024);',
      ' float broad = sampleOcclusion(screenUv, p, normal, aoRadius * 2.1, broadN, rotation + 1.5708, .055);',
      ' float distFade = 1. - smoothstep(82., 145., -p.z);',
      ' float occ = clamp(fine * .62 + broad * .56, 0., 1.) * distFade;',
      ' float shade = clamp(1. - aoStrength * occ, 0., 1.);',
      ' gl_FragColor = vec4(shade, shade, shade, 1.);',
      '}',
    ].join('\n'),
  });
  const aoQuad = new FullScreenQuad(aoMaterial);

  const uniforms = {
    image: { value: target.texture },
    aoMap: { value: aoTarget.texture },
    extent: { value: new Vector2(1, 1) },
    aoActive: { value: 0.0 },
    vignette: { value: 0.0 },
    fxaaEnabled: { value: 0.0 },
    sharpen: { value: 0.0 },
    displayMap: { value: null },
    displayShape: { value: new Vector2() },
    displayResolution: { value: 1 },
    displayExposure: { value: 1.0 },
  };
  const material = new ShaderMaterial({
    uniforms,
    depthTest: false,
    depthWrite: false,
    vertexShader: [
      'varying vec2 screenUv;',
      'void main(){ screenUv=uv; gl_Position=vec4(position.xy,0.,1.); }',
    ].join('\n'),
    fragmentShader: [
      '#include <common>',
      'uniform sampler2D image, aoMap;',
      'uniform vec2 extent;',
      'uniform float aoActive, vignette, fxaaEnabled, sharpen;',
      '#ifdef USE_BLENDER_DISPLAY',
      'uniform highp sampler3D displayMap;uniform vec2 displayShape;uniform float displayResolution, displayExposure;',
      '#endif',
      'varying vec2 screenUv;',
      'vec3 fetchColor(vec2 uv){',
      ' vec3 rgbM = texture2D(image, uv).rgb;',
      ' vec3 result = rgbM;',
      ' if(fxaaEnabled >= 0.5){',
      '  vec2 inv = 1. / max(vec2(1.), extent);',
      '  vec3 rgbNW = texture2D(image, uv + vec2(-1., -1.) * inv).rgb;',
      '  vec3 rgbNE = texture2D(image, uv + vec2( 1., -1.) * inv).rgb;',
      '  vec3 rgbSW = texture2D(image, uv + vec2(-1.,  1.) * inv).rgb;',
      '  vec3 rgbSE = texture2D(image, uv + vec2( 1.,  1.) * inv).rgb;',
      '  const vec3 luma = vec3(0.299, 0.587, 0.114);',
      '  float lumaNW = dot(rgbNW, luma);',
      '  float lumaNE = dot(rgbNE, luma);',
      '  float lumaSW = dot(rgbSW, luma);',
      '  float lumaSE = dot(rgbSE, luma);',
      '  float lumaM  = dot(rgbM,  luma);',
      '  float lumaMin = min(lumaM, min(min(lumaNW, lumaNE), min(lumaSW, lumaSE)));',
      '  float lumaMax = max(lumaM, max(max(lumaNW, lumaNE), max(lumaSW, lumaSE)));',
      '  if (lumaMax - lumaMin >= max(0.045, lumaMax * 0.11)){',
      '   vec2 dir;',
      '   dir.x = -((lumaNW + lumaNE) - (lumaSW + lumaSE));',
      '   dir.y =  ((lumaNW + lumaSW) - (lumaNE + lumaSE));',
      '   float dirReduce = max((lumaNW + lumaNE + lumaSW + lumaSE) * 0.03125, 0.0078125);',
      '   float rcpDirMin = 1.0 / (min(abs(dir.x), abs(dir.y)) + dirReduce);',
      '   dir = clamp(dir * rcpDirMin, vec2(-3.5), vec2(3.5)) * inv;',
      '   vec3 rgbA = 0.5 * (texture2D(image, uv + dir * (1.0/3.0 - 0.5)).rgb + texture2D(image, uv + dir * (2.0/3.0 - 0.5)).rgb);',
      '   vec3 rgbB = rgbA * 0.5 + 0.25 * (texture2D(image, uv + dir * -0.5).rgb + texture2D(image, uv + dir * 0.5).rgb);',
      '   float lumaB = dot(rgbB, luma);',
      '   result = (lumaB < lumaMin || lumaB > lumaMax) ? rgbA : rgbB;',
      '  }',
      ' }',
      ' return result;',
      '}',
      'void main(){',
      ' vec3 baseColor = fetchColor(screenUv);',
      ' if(sharpen > 0.005){',
      '  // Halo-free Contrast Adaptive Sharpening (CAS-inspired) using 4 orthogonal taps.',
      '  vec2 inv = 1. / max(vec2(1.), extent);',
      '  vec3 n = texture2D(image, screenUv + vec2(0.,  inv.y)).rgb;',
      '  vec3 s = texture2D(image, screenUv - vec2(0.,  inv.y)).rgb;',
      '  vec3 e = texture2D(image, screenUv + vec2(inv.x, 0.)).rgb;',
      '  vec3 w = texture2D(image, screenUv - vec2(inv.x, 0.)).rgb;',
      '  vec3 mn = min(baseColor, min(min(n, s), min(e, w)));',
      '  vec3 mx = max(baseColor, max(max(n, s), max(e, w)));',
      '  vec3 avg = (n + s + e + w) * 0.25;',
      '  vec3 detail = baseColor - avg;',
      '  vec3 amp = clamp(min(mn, max(vec3(0.), 1. - mx)) / max(mx, vec3(0.0001)), 0., 1.);',
      '  float edgeGain = clamp(sqrt(dot(amp, vec3(0.299, 0.587, 0.114))), 0.15, 1.0);',
      '  baseColor = clamp(baseColor + detail * sharpen * edgeGain, mn, mx);',
      ' }',
      ' if(aoActive > 0.5){',
      '  baseColor *= texture2D(aoMap, screenUv).r;',
      ' }',
      ' #ifdef USE_BLENDER_DISPLAY',
      '  vec3 mapped=clamp(log2(1.+max(vec3(0.),baseColor*displayExposure)*displayShape.x)/displayShape.y,0.,1.);',
      '  vec3 address=(mapped*(displayResolution-1.)+.5)/displayResolution;',
      '  vec3 outColor=texture(displayMap,address).rgb;',
      ' #else',
      '  vec3 outColor=baseColor;',
      ' #endif',
      ' if(vignette > 0.001){',
      '  vec2 d=screenUv-.5;',
      '  float vig=1.-vignette*smoothstep(.26,.92,dot(d,d)*2.1);',
      '  outColor*=vig;',
      ' }',
      ' #ifdef USE_BLENDER_DISPLAY',
      '  gl_FragColor=vec4(outColor,1.);',
      ' #else',
      '  gl_FragColor=vec4(outColor,1.);',
      '  #include <tonemapping_fragment>',
      '  #include <colorspace_fragment>',
      ' #endif',
      '}',
    ].join('\n'),
  });
  const quad = new FullScreenQuad(material);

  function rebuildTarget(newSamples) {
    const w = target.width;
    const h = target.height;
    target.dispose();
    target = new WebGLRenderTarget(w, h, {
      type: HalfFloatType,
      depthTexture: new DepthTexture(w, h),
      samples: newSamples,
    });
    uniforms.image.value = target.texture;
    aoUniforms.sceneDepth.value = target.depthTexture;
  }

  return {
    quality(nextSamples) {
      const safe = Math.max(0, Math.min(4, nextSamples | 0));
      if (target.samples === safe) return;
      rebuildTarget(safe);
    },
    configureAO({ taps, strength, radius }) {
      aoUniforms.aoTaps.value = taps;
      aoUniforms.aoStrength.value = strength;
      aoUniforms.aoRadius.value = radius;
      aoEnabled = taps > 0 && strength > 0.001;
    },
    setFxaa(enabled) {
      useFxaa = Boolean(enabled);
      uniforms.fxaaEnabled.value = useFxaa ? 1.0 : 0.0;
    },
    setSharpen(amount) {
      uniforms.sharpen.value = Math.max(0, Math.min(0.85, Number(amount) || 0));
    },
    setVignette(amount) {
      uniforms.vignette.value = amount;
    },
    setDisplay(lut) {
      if (!lut) return;
      hasDisplay = true;
      uniforms.displayMap.value = lut.texture;
      uniforms.displayShape.value.set(lut.scale, lut.range);
      uniforms.displayResolution.value = lut.resolution;
      material.defines = { USE_BLENDER_DISPLAY: '' };
      material.needsUpdate = true;
    },
    setExposure(value) {
      uniforms.displayExposure.value = Math.max(0.02, Math.min(8.0, Number(value) || 1.0));
    },
    resize() {
      renderer.getDrawingBufferSize(uniforms.extent.value);
      const w = Math.max(1, uniforms.extent.value.x);
      const h = Math.max(1, uniforms.extent.value.y);
      if (target.width !== w || target.height !== h) {
        target.setSize(w, h);
      }
      const aw = Math.max(1, Math.round(w * 0.5));
      const ah = Math.max(1, Math.round(h * 0.5));
      if (aoTarget.width !== aw || aoTarget.height !== ah) {
        aoTarget.setSize(aw, ah);
      }
      aoUniforms.extent.value.set(aw, ah);
    },
    render(scene, { fastBypass = false, skipAO = false } = {}) {
      const runAO = aoEnabled && !skipAO && !fastBypass;
      const needsPost = hasDisplay || runAO || useFxaa || uniforms.sharpen.value > 0.005 || uniforms.vignette.value > 0.001;
      if (fastBypass || !needsPost) {
        renderer.setRenderTarget(null);
        renderer.render(scene, camera);
        return { ...renderer.info.render };
      }

      renderer.setRenderTarget(target);
      renderer.render(scene, camera);
      const geometryDraw = { ...renderer.info.render };

      if (runAO) {
        const pe = camera.projectionMatrix.elements;
        aoUniforms.projScale.value.set(1 / Math.max(1e-6, pe[0]), 1 / Math.max(1e-6, pe[5]));
        aoUniforms.projZ.value.set(pe[10], pe[14]);
        aoUniforms.projectionY.value = pe[5];
        if (aoUniforms.useLogDepth.value > 0.5) {
          aoUniforms.inverseProjection.value.copy(camera.projectionMatrixInverse);
          aoUniforms.logDepthRange.value = Math.log2(camera.far + 1);
        }
        renderer.setRenderTarget(aoTarget);
        aoQuad.render(renderer);
        uniforms.aoActive.value = 1.0;
      } else {
        uniforms.aoActive.value = 0.0;
      }

      renderer.setRenderTarget(null);
      uniforms.displayExposure.value = Math.max(0.02, Math.min(8.0, renderer.toneMappingExposure || 1.0));
      quad.render(renderer);
      return geometryDraw;
    },
  };
}
