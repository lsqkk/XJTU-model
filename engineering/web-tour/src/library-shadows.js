import { ShaderChunk } from 'three';

// An orthographic shadow map stores an affine depth. The receiver-to-blocker
// distance controls the filter footprint for Blender's finite-angle sun.
export function installSunPenumbra() {
  const original = ShaderChunk.shadowmap_pars_fragment;
  const begin = original.indexOf('vec2 texelSize =', original.indexOf('#if defined( SHADOWMAP_TYPE_PCF )'));
  const end = original.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )', begin);
  if (begin < 0 || end < begin) throw new Error('Three shadow shader layout changed');
  ShaderChunk.shadowmap_pars_fragment = original.slice(0, begin) + `
    vec2 cell = 1. / shadowMapSize;
    float blockerDistance = 0.;
    float blockers = 0.;
    for (int i = 0; i < 8; i++) {
      float f = float(i);
      float a = f * 2.39996323;
      vec2 delta = vec2(cos(a), sin(a)) * sqrt((f + .5) / 8.) * 7. * cell;
      float blocker = unpackRGBAToDepth(texture2D(shadowMap, shadowCoord.xy + delta));
      float separation = shadowCoord.z - blocker;
      if (separation > .00028) {
        blockerDistance += separation;
        blockers += 1.;
      }
    }
    float penumbra = clamp(.9 + shadowRadius * blockerDistance / max(1., blockers), .9, 17.);
    shadow = texture2DCompare(shadowMap, shadowCoord.xy, shadowCoord.z);
    for (int i = 0; i < 12; i++) {
      float f = float(i);
      float a = f * 2.39996323 + .47;
      vec2 delta = vec2(cos(a), sin(a)) * sqrt((f + .5) / 12.) * penumbra * cell;
      shadow += texture2DCompare(shadowMap, shadowCoord.xy + delta, shadowCoord.z);
    }
    shadow /= 13.;
    vec2 edge = min(shadowCoord.xy,1.-shadowCoord.xy);
    shadow = mix(1.,shadow,smoothstep(0.,.115,min(edge.x,edge.y)));
  ` + original.slice(end);
}
