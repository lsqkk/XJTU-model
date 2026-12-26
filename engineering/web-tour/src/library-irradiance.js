import {
  Data3DTexture, DataUtils, HalfFloatType, LinearFilter, RGBAFormat, Vector2, Vector3,
} from 'three';
import { fetchCachedBuffer, fetchCachedJson } from './library-cache.js';

function volumeRGB(data, domain) {
  const [nx, ny, nz] = domain.size;
  const expected = nx * ny * nz * 6;
  if (expected !== domain.count || (domain.offset + expected) * 3 > data.length) {
    throw new Error('Irradiance volume length does not match its grid');
  }
  const packed = new Uint16Array(expected * 4);
  for (let i = 0; i < expected; i++) {
    for (let c = 0; c < 3; c++) {
      const value = data[(domain.offset + i) * 3 + c];
      packed[i * 4 + c] = DataUtils.toHalfFloat(Math.max(0, Math.min(16, Number.isFinite(value) ? value : 0)));
    }
    packed[i * 4 + 3] = DataUtils.toHalfFloat(1);
  }
  const texture = new Data3DTexture(packed, nx, ny, nz * 6);
  texture.format = RGBAFormat;
  texture.type = HalfFloatType;
  texture.minFilter = texture.magFilter = LinearFilter;
  texture.needsUpdate = true;
  return { ...domain, texture, grid: new Vector3(nx, ny, nz), lower: new Vector2(...domain.min), upper: new Vector2(...domain.max) };
}

async function readVolumes(assetRoot, stem) {
  let config;
  try {
    config = await fetchCachedJson(new URL(stem + '.json', assetRoot));
  } catch {
    return null;
  }
  if (!config?.domains) return null;
  const data = new Float32Array(await fetchCachedBuffer(new URL(stem + '.bin', assetRoot)));
  return config.domains.map(item => volumeRGB(data, item));
}

export async function loadIrradiance(assetRoot, campus) {
  const local = await readVolumes(assetRoot, 'irradiance');
  if (!local) return null;
  const wide = campus ? await readVolumes(assetRoot, 'campus-irradiance') : null;
  const domains = [...local, ...(wide || [])];
  if (local.length !== 2 || domains.length > 3 || domains.some(volume => volume.levels.length !== 10)) {
    throw new Error('Unsupported irradiance grid layout');
  }
  return {
    domains,
    install(material) {
      if (!material.isMeshStandardMaterial || material.userData.irradiance) return;
      material.userData.irradiance = true;
      // Cycles baked irradiance is a smooth low-frequency volume field.
      // Evaluate it per-vertex on distant context & foliage meshes to eliminate 3-9x 3D texture lookups per fragment!
      const perVertex = Boolean(material.userData.distant || material.userData.category === 'vegetation');
      const base = material.onBeforeCompile.bind(material);
      const key = material.customProgramCacheKey();
      material.customProgramCacheKey = () => key + '|cycles-irradiance-v3-' + domains.length + (perVertex ? '-vtx' : '-frag');
      material.onBeforeCompile = (shader, renderer) => {
        base(shader, renderer);
        for (const [i, domain] of domains.entries()) {
          const prefix = 'irradiance' + i;
          shader.uniforms[prefix] = { value: domain.texture };
          shader.uniforms[prefix + 'Grid'] = { value: domain.grid };
          shader.uniforms[prefix + 'Min'] = { value: domain.lower };
          shader.uniforms[prefix + 'Max'] = { value: domain.upper };
          shader.uniforms[prefix + 'Levels'] = { value: domain.levels };
        }
        const volumeHelpers = [
          ...domains.flatMap((_, i) => [
            'uniform highp sampler3D irradiance' + i + ';',
            'uniform vec2 irradiance' + i + 'Min, irradiance' + i + 'Max;',
            'uniform vec3 irradiance' + i + 'Grid;',
            'uniform float irradiance' + i + 'Levels[10];',
          ]),
          'vec3 measurement(sampler3D volume,vec2 uv,float z,float depth,float direction){',
          ' return texture(volume,vec3(uv,(direction*depth+z+.5)/(depth*6.))).rgb;',
          '}',
          'vec3 evaluateIrradiance(sampler3D volume,vec3 p,vec3 n,vec2 lo,vec2 hi,vec3 grid,float levels[10]){',
          ' vec2 xy=clamp((p.xy-lo)/(hi-lo),0.,1.);',
          ' vec2 uv=(xy*(grid.xy-1.)+.5)/grid.xy;',
          ' float z=0.;',
          ' for(int j=1;j<10;j++) z+=clamp((p.z-levels[j-1])/(levels[j]-levels[j-1]),0.,1.);',
          ' float u=n.x>=0.?0.:1., v=n.y>=0.?2.:3., w=n.z>=0.?4.:5.;',
          ' vec3 weight=n*n;',
          ' return measurement(volume,uv,z,grid.z,u)*weight.x+measurement(volume,uv,z,grid.z,v)*weight.y+measurement(volume,uv,z,grid.z,w)*weight.z;',
          '}',
          'float edgeWeight(vec3 p,vec2 lo,vec2 hi,float bottom,float top,vec3 strip){',
          ' vec3 delta=min(p-vec3(lo,bottom),vec3(hi,top)-p);',
          ' vec3 f=smoothstep(vec3(0.),strip,delta);',
          ' return f.x*f.y*f.z;',
          '}',
        ].join('\n');

        if (perVertex) {
          shader.vertexShader = 'varying vec4 vIrradiancePacked;\n' + volumeHelpers + '\n' +
            shader.vertexShader.replace('#include <project_vertex>', [
              '#include <project_vertex>',
              'vec4 lightP=vec4(transformed,1.);vec3 lightN=normal;',
              '#ifdef USE_INSTANCING',
              'lightP=instanceMatrix*lightP;lightN=mat3(instanceMatrix)*lightN;',
              '#endif',
              'vec3 lightWorld=(modelMatrix*lightP).xyz;',
              'vec3 irrW=vec3(lightWorld.x,-lightWorld.z,lightWorld.y);',
              'vec3 wnV=normalize(mat3(modelMatrix)*lightN);',
              'vec3 irrN=normalize(vec3(wnV.x,-wnV.z,wnV.y));',
              'vec3 irrPt=irrW+irrN*.26;',
              'vec3 accIrr=vec3(0.);float accW=0.;',
              ...(wide ? [
                'float irrWide=edgeWeight(irrW,irradiance2Min,irradiance2Max,irradiance2Levels[0],irradiance2Levels[9],vec3(36.,36.,5.));',
                'if(irrWide>.001){',
                ' accIrr=evaluateIrradiance(irradiance2,irrPt,irrN,irradiance2Min,irradiance2Max,irradiance2Grid,irradiance2Levels);',
                ' accW=irrWide*.92;',
                '}',
              ] : []),
              'float irrOut=edgeWeight(irrW,irradiance0Min,irradiance0Max,irradiance0Levels[0],irradiance0Levels[9],vec3(12.,12.,2.));',
              'if(irrOut>.001){',
              ' vec3 localIrr=evaluateIrradiance(irradiance0,irrPt,irrN,irradiance0Min,irradiance0Max,irradiance0Grid,irradiance0Levels);',
              ' accIrr=mix(accIrr,localIrr,irrOut);',
              ' accW=max(accW,irrOut*.95);',
              '}',
              'vIrradiancePacked=vec4(accIrr,accW);',
            ].join('\n'));
          shader.fragmentShader = shader.fragmentShader
            .replace('#include <common>', '#include <common>\nvarying vec4 vIrradiancePacked;')
            .replace('#include <lights_fragment_end>', [
              '#include <lights_fragment_end>',
              'if(vIrradiancePacked.a > .001){',
              ' reflectedLight.indirectDiffuse=mix(reflectedLight.indirectDiffuse,material.diffuseColor*vIrradiancePacked.rgb,vIrradiancePacked.a);',
              '}',
            ].join('\n'));
          return;
        }

        shader.vertexShader = 'varying vec3 vIrradianceWorld;\n' +
          shader.vertexShader.replace('#include <project_vertex>', [
            '#include <project_vertex>',
            'vec4 lightP=vec4(transformed,1.);',
            '#ifdef USE_INSTANCING',
            'lightP=instanceMatrix*lightP;',
            '#endif',
            'vec3 lightWorld=(modelMatrix*lightP).xyz;',
            'vIrradianceWorld=vec3(lightWorld.x,-lightWorld.z,lightWorld.y);',
          ].join('\n'));
        shader.fragmentShader = shader.fragmentShader.replace('#include <common>', [
          '#include <common>',
          'varying vec3 vIrradianceWorld;',
          volumeHelpers,
        ].join('\n')).replace('#include <lights_fragment_end>', [
          '#include <lights_fragment_end>',
          'vec3 originalNormal=inverseTransformDirection(normal,viewMatrix);',
          'vec3 irrNormal=normalize(vec3(originalNormal.x,-originalNormal.z,originalNormal.y));',
          'vec3 irrPoint=vIrradianceWorld+irrNormal*.26;',
          ...(wide ? [
            'float irrWide=edgeWeight(vIrradianceWorld,irradiance2Min,irradiance2Max,irradiance2Levels[0],irradiance2Levels[9],vec3(36.,36.,5.));',
            'if(irrWide>.001){',
            ' vec3 wideLight=evaluateIrradiance(irradiance2,irrPoint,irrNormal,irradiance2Min,irradiance2Max,irradiance2Grid,irradiance2Levels);',
            ' reflectedLight.indirectDiffuse=mix(reflectedLight.indirectDiffuse,material.diffuseColor*wideLight,irrWide*.92);',
            '}',
          ] : []),
          'float irrOutside=edgeWeight(vIrradianceWorld,irradiance0Min,irradiance0Max,irradiance0Levels[0],irradiance0Levels[9],vec3(12.,12.,2.));',
          'float irrRoom=edgeWeight(vIrradianceWorld,irradiance1Min,irradiance1Max,irradiance1Levels[0],irradiance1Levels[9],vec3(2.,2.,1.));',
          'if(max(irrOutside,irrRoom)>.001){',
          ' vec3 irr=evaluateIrradiance(irradiance0,irrPoint,irrNormal,irradiance0Min,irradiance0Max,irradiance0Grid,irradiance0Levels);',
          ' if(irrRoom>.001) irr=mix(irr,evaluateIrradiance(irradiance1,irrPoint,irrNormal,irradiance1Min,irradiance1Max,irradiance1Grid,irradiance1Levels),irrRoom);',
          ' reflectedLight.indirectDiffuse=mix(reflectedLight.indirectDiffuse,material.diffuseColor*irr,max(irrOutside,irrRoom)*.95);',
          '}',
        ].join('\n'));
      };
      material.needsUpdate = true;
    },
  };
}
