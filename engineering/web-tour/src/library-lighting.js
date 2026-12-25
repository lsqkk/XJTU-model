import {
  DepthTexture, HalfFloatType, Matrix4, ShaderMaterial, Vector2, WebGLRenderTarget,
} from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

// Dual-scale screen-space ambient occlusion + Blender AgX display LUT + optional filmic vignette.
export function createContactLighting(renderer, camera, samples = 0) {
  let target = new WebGLRenderTarget(1, 1, {
    type: HalfFloatType,
    depthTexture: new DepthTexture(1, 1),
    samples,
  });
  const uniforms = {
    image: { value: target.texture },
    sceneDepth: { value: target.depthTexture },
    extent: { value: new Vector2(1, 1) },
    inverseProjection: { value: new Matrix4() },
    projectionY: { value: 1 },
    logDepthRange: { value: 1 },
    aoTaps: { value: 12 },
    aoStrength: { value: 0.36 },
    aoRadius: { value: 1.25 },
    vignette: { value: 0.0 },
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
      'uniform float projectionY, logDepthRange, aoStrength, aoRadius, vignette;',
      'uniform int aoTaps;',
      '#ifdef USE_BLENDER_DISPLAY',
      'uniform highp sampler3D displayMap;uniform vec2 displayShape;uniform float displayResolution;',
      '#endif',
      'varying vec2 screenUv;',
      'vec3 viewPoint(vec2 uv,float depth){',
      ' vec4 ray = inverseProjection * vec4(uv*2.-1.,.5,1.);',
      ' return ray.xyz * ((1.-exp2(depth*logDepthRange))/ray.z);',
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
      ' vec4 imageColor=texture2D(image,screenUv);',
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
    setVignette(amount) {
      uniforms.vignette.value = amount;
    },
    setDisplay(lut) {
      if (!lut) return;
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
    render(scene) {
      uniforms.inverseProjection.value.copy(camera.projectionMatrixInverse);
      uniforms.projectionY.value = camera.projectionMatrix.elements[5];
      uniforms.logDepthRange.value = Math.log2(camera.far + 1);
      renderer.setRenderTarget(target);
      renderer.render(scene, camera);
      const geometryDraw = { ...renderer.info.render };
      renderer.setRenderTarget(null);
      quad.render(renderer);
      return geometryDraw;
    },
  };
}
