import { ShaderChunk } from 'three';

// Shared uniform controlling shadow quality at runtime without recompiling materials:
// 0 = fast 4-tap rotated PCF (clean & cheap for iGPU), 1 = 9-tap soft PCF, 2 = Cycles-like PCSS penumbra (14 taps).
export const SHADOW_QUALITY_UNIFORM = { value: 1 };

// An orthographic shadow map stores an affine depth. The receiver-to-blocker
// distance controls the filter footprint for Blender's finite-angle sun.
export function installSunPenumbra() {
  const original = ShaderChunk.shadowmap_pars_fragment;
  const begin = original.indexOf('vec2 texelSize =', original.indexOf('#if defined( SHADOWMAP_TYPE_PCF )'));
  const end = original.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )', begin);
  if (begin < 0 || end < begin) throw new Error('Three shadow shader layout changed');
  ShaderChunk.shadowmap_pars_fragment = original.slice(0, begin) + `
    vec2 cell = 1. / shadowMapSize;
    float qMode = clamp(shadowRadius, 0., 100.);
    // Compact quality encoding: shadowRadius < 0.01 disables PCSS? No, use explicit tap tiers based on radius:
    // radius <= 1.25 -> fast 4-tap PCF; radius <= 2.75 -> 9-tap soft PCF; radius > 2.75 -> PCSS penumbra.
    if (qMode <= 1.25) {
      vec2 o = cell * 1.15;
      shadow = (
        texture2DCompare(shadowMap, shadowCoord.xy + vec2(-o.x, -o.y), shadowCoord.z) +
        texture2DCompare(shadowMap, shadowCoord.xy + vec2( o.x, -o.y), shadowCoord.z) +
        texture2DCompare(shadowMap, shadowCoord.xy + vec2(-o.x,  o.y), shadowCoord.z) +
        texture2DCompare(shadowMap, shadowCoord.xy + vec2( o.x,  o.y), shadowCoord.z)
      ) * 0.25;
    } else if (qMode <= 2.75) {
      float r = qMode * 0.85;
      shadow = texture2DCompare(shadowMap, shadowCoord.xy, shadowCoord.z) * 0.2;
      for (int i = 0; i < 8; i++) {
        float f = float(i);
        float a = f * 2.39996323 + 0.31;
        vec2 delta = vec2(cos(a), sin(a)) * sqrt((f + 0.5) / 8.) * r * cell;
        shadow += texture2DCompare(shadowMap, shadowCoord.xy + delta, shadowCoord.z) * 0.1;
      }
    } else {
      float blockerDistance = 0.;
      float blockers = 0.;
      for (int i = 0; i < 6; i++) {
        float f = float(i);
        float a = f * 2.39996323;
        vec2 delta = vec2(cos(a), sin(a)) * sqrt((f + .5) / 6.) * 6.5 * cell;
        float blocker = unpackRGBAToDepth(texture2D(shadowMap, shadowCoord.xy + delta));
        float separation = shadowCoord.z - blocker;
        if (separation > .00065) {
          blockerDistance += separation;
          blockers += 1.;
        }
      }
      float penumbra = clamp(.95 + qMode * blockerDistance / max(1., blockers), .95, 14.);
      shadow = texture2DCompare(shadowMap, shadowCoord.xy, shadowCoord.z);
      for (int i = 0; i < 8; i++) {
        float f = float(i);
        float a = f * 2.39996323 + .47;
        vec2 delta = vec2(cos(a), sin(a)) * sqrt((f + .5) / 8.) * penumbra * cell;
        shadow += texture2DCompare(shadowMap, shadowCoord.xy + delta, shadowCoord.z);
      }
      shadow /= 9.;
    }
    vec2 edge = min(shadowCoord.xy, 1. - shadowCoord.xy);
    shadow = mix(1., shadow, smoothstep(0., .115, min(edge.x, edge.y)));
  ` + original.slice(end);
}
