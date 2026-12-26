import {
  DepthTexture, HalfFloatType, Matrix4, ShaderMaterial, Vector2, WebGLRenderTarget,
} from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

// Dual-scale screen-space ambient occlusion + Blender AgX display LUT + optional lightweight FXAA + vignette.
// Automatically bypasses the offscreen HalfFloat render target when post-processing is not needed.
export function createContactLighting(renderer, camera, samples = 0) {
  let target = new WebGLRenderTarget(1, 1, {
    type: HalfFloatType,
    depthTexture: new DepthTexture(1, 1),
    samples,
  });
  let useFxaa = false;
  let hasDisplay = false;
  const uniforms = {
    image: { value: target.texture },
    sceneDepth: { value: target.depthTexture },
    extent: { value: new Vector2(1, 1) },
    inverseProjection: { value: new Matrix4() },
    projectionY: { value: 1 },
    logDepthRange: { value: 1 },
    useLogDepth: { value: renderer.capabilities.logarithmicDepthBuffer ? 1.0 : 0.0 },
    cameraNear: { value: 0.1 },
    cameraFar: { value: 4500 },
    aoTaps: { value: 12 },
    aoStrength: { value: 0.36 },
    aoRadius: { value: 1.25 },
    vignette: { value: 0.0 },
    fxaaEnabled: { value: 0.0 },
    sharpen: { value: 0.0 },
    displayMap: { value: null },
    displayShape: { value: new Vector2() },
    displayResolution: { value: 1 },
  };
  const material = new ShaderMaterial({
    uniforms, depthTest: false, depthWrite: false,
    vertexShader: [
      'varying vec2 screenUv;',
      'void main(){ screenUv=uv; gl_Position=vec4(position.xy,0.,1.); }',
    ].join('\n'),
    fragmentShader: [
      '#include <common>',
      'uniform sampler2D image,sceneDepth;',
      'uniform vec2 extent;',
      'uniform mat4 inverseProjection;',
      'uniform float projectionY, logDepthRange, useLogDepth, cameraNear, cameraFar, aoStrength, aoRadius, vignette, fxaaEnabled, sharpen;',
      'uniform int aoTaps;',
      '#ifdef USE_BLENDER_DISPLAY',
      'uniform highp sampler3D displayMap;uniform vec2 displayShape;uniform float displayResolution;',
      '#endif',
      'varying vec2 screenUv;',
      'vec3 viewPoint(vec2 uv,float depth){',
      ' if(useLogDepth > 0.5){',
      '  vec4 ray = inverseProjection * vec4(uv*2.-1.,.5,1.);',
      '  return ray.xyz * ((1.-exp2(depth*logDepthRange))/ray.z);',
      ' }',
      ' float z = depth * 2. - 1.;',
      ' vec4 clip = vec4(uv * 2. - 1., z, 1.);',
      ' vec4 view = inverseProjection * clip;',
      ' return view.xyz / max(1e-6, view.w);',
      '}',
      'vec3 fetchColor(vec2 uv){',
      ' if(fxaaEnabled < 0.5) return texture2D(image, uv).rgb;',
      ' vec2 inv = 1. / max(vec2(1.), extent);',
      ' vec3 rgbNW = texture2D(image, uv + vec2(-1., -1.) * inv).rgb;',
      ' vec3 rgbNE = texture2D(image, uv + vec2( 1., -1.) * inv).rgb;',
      ' vec3 rgbSW = texture2D(image, uv + vec2(-1.,  1.) * inv).rgb;',
      ' vec3 rgbSE = texture2D(image, uv + vec2( 1.,  1.) * inv).rgb;',
      ' vec3 rgbM  = texture2D(image, uv).rgb;',
      ' const vec3 luma = vec3(0.299, 0.587, 0.114);',
      ' float lumaNW = dot(rgbNW, luma);',
      ' float lumaNE = dot(rgbNE, luma);',
      ' float lumaSW = dot(rgbSW, luma);',
      ' float lumaSE = dot(rgbSE, luma);',
      ' float lumaM  = dot(rgbM,  luma);',
      ' float lumaMin = min(lumaM, min(min(lumaNW, lumaNE), min(lumaSW, lumaSE)));',
      ' float lumaMax = max(lumaM, max(max(lumaNW, lumaNE), max(lumaSW, lumaSE)));',
      ' if (lumaMax - lumaMin < max(0.045, lumaMax * 0.11)) return rgbM;',
      ' vec2 dir;',
      ' dir.x = -((lumaNW + lumaNE) - (lumaSW + lumaSE));',
      ' dir.y =  ((lumaNW + lumaSW) - (lumaNE + lumaSE));',
      ' float dirReduce = max((lumaNW + lumaNE + lumaSW + lumaSE) * 0.03125, 0.0078125);',
      ' float rcpDirMin = 1.0 / (min(abs(dir.x), abs(dir.y)) + dirReduce);',
      ' dir = clamp(dir * rcpDirMin, vec2(-3.5), vec2(3.5)) * inv;',
      ' vec3 rgbA = 0.5 * (texture2D(image, uv + dir * (1.0/3.0 - 0.5)).rgb + texture2D(image, uv + dir * (2.0/3.0 - 0.5)).rgb);',
      ' vec3 rgbB = rgbA * 0.5 + 0.25 * (texture2D(image, uv + dir * -0.5).rgb + texture2D(image, uv + dir * 0.5).rgb);',
      ' float lumaB = dot(rgbB, luma);',
      ' return (lumaB < lumaMin || lumaB > lumaMax) ? rgbA : rgbB;',
      '}',
      'float sampleOcclusion(vec2 baseUv, vec3 p, vec3 normal, float radius, int count, float rot, float bias){',
      ' float pixelReach=clamp(.5*extent.y*radius*projectionY/max(.08,-p.z),2.,72.);',
      ' float obscurance=0.;',
      ' float invCount=1./max(1.,float(count));',
      ' for(int i=0;i<18;i++){',
      '  if(i>=count) break;',
      '  float k=float(i); float phi=k*2.39996323+rot;',
      '  float r=sqrt((k+.55)*invCount);',
      '  vec2 uv=baseUv+vec2(cos(phi),sin(phi))*r*pixelReach/extent;',
      '  if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.)))) continue;',
      '  float tap=texture2D(sceneDepth,uv).x;',
      '  if(tap >= .999999) continue;',
      '  vec3 delta=viewPoint(uv,tap)-p;',
      '  float gap=length(delta);',
      '  float angular=(dot(normal,delta)-bias)/max(.035,gap);',
      '  obscurance+=smoothstep(.05,.72,angular)*(1.-smoothstep(radius*.22,radius,gap));',
      ' }',
      ' return obscurance * invCount * 2.15;',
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
      '  // Attenuate sharpening near very high-contrast edges to avoid halos & moiré ringing.',
      '  vec3 amp = clamp(min(mn, max(vec3(0.), 1. - mx)) / max(mx, vec3(0.0001)), 0., 1.);',
      '  float edgeGain = clamp(sqrt(dot(amp, vec3(0.299, 0.587, 0.114))), 0.15, 1.0);',
      '  baseColor = clamp(baseColor + detail * sharpen * edgeGain, mn, mx);',
      ' }',
      ' vec4 imageColor = vec4(baseColor, 1.);',
      ' if(aoTaps > 0 && aoStrength > 0.001){',
      '  float depth=texture2D(sceneDepth,screenUv).x;',
      '  vec3 p=viewPoint(screenUv,min(depth,.9999999));',
      '  if(depth<.999999 && -p.z<165.){',
      '   vec3 normal=normalize(cross(dFdx(p),dFdy(p)));',
      '   if(dot(normal,p)>0.) normal=-normal;',
      '   float rotation=fract(sin(dot(floor(gl_FragCoord.xy/2.),vec2(12.9898,78.233)))*43758.5453)*6.2831853;',
      '   float fine=sampleOcclusion(screenUv,p,normal,min(.68,aoRadius*.58),max(4,aoTaps/2),rotation,.024);',
      '   float broad=sampleOcclusion(screenUv,p,normal,aoRadius*2.1,max(4,aoTaps-aoTaps/2),rotation+1.5708,.055);',
      '   float distFade=1.-smoothstep(95.,165.,-p.z);',
      '   float occ=clamp(fine*.62+broad*.56,0.,1.)*distFade;',
      '   imageColor.rgb*=1.-aoStrength*occ;',
      '  }',
      ' }',
      ' #ifdef USE_BLENDER_DISPLAY',
      '  vec3 mapped=clamp(log2(1.+max(vec3(0.),imageColor.rgb)*displayShape.x)/displayShape.y,0.,1.);',
      '  vec3 address=(mapped*(displayResolution-1.)+.5)/displayResolution;',
      '  vec3 outColor=texture(displayMap,address).rgb;',
      ' #else',
      '  vec3 outColor=imageColor.rgb;',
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
    uniforms.sceneDepth.value = target.depthTexture;
  }

  return {
    quality(nextSamples) {
      const safe = Math.max(0, Math.min(4, nextSamples | 0));
      if (target.samples === safe) return;
      rebuildTarget(safe);
    },
    configureAO({ taps, strength, radius }) {
      uniforms.aoTaps.value = taps;
      uniforms.aoStrength.value = strength;
      uniforms.aoRadius.value = radius;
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
    resize() {
      renderer.getDrawingBufferSize(uniforms.extent.value);
      target.setSize(uniforms.extent.value.x, uniforms.extent.value.y);
    },
    render(scene, { fastBypass = false } = {}) {
      const needsPost = hasDisplay || uniforms.aoTaps.value > 0 || useFxaa || uniforms.sharpen.value > 0.005 || uniforms.vignette.value > 0.001;
      // Motion fast-path: skip offscreen HalfFloat render target & full-screen shader pass while moving on iGPU/low-mid tiers!
      if (fastBypass) {
        renderer.setRenderTarget(null);
        renderer.render(scene, camera);
        return { ...renderer.info.render };
      }
      if (!needsPost) {
        renderer.setRenderTarget(null);
        renderer.render(scene, camera);
        return { ...renderer.info.render };
      }
      uniforms.inverseProjection.value.copy(camera.projectionMatrixInverse);
      uniforms.projectionY.value = camera.projectionMatrix.elements[5];
      uniforms.logDepthRange.value = Math.log2(camera.far + 1);
      uniforms.cameraNear.value = camera.near;
      uniforms.cameraFar.value = camera.far;
      renderer.setRenderTarget(target);
      renderer.render(scene, camera);
      const geometryDraw = { ...renderer.info.render };
      renderer.setRenderTarget(null);
      quad.render(renderer);
      return geometryDraw;
    },
  };
}
