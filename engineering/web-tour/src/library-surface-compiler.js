// GLSL for the source sockets Blender cannot express completely in USD.
const glsl = [
  'float sgSafe(float x){return (x < 0. ? -1. : 1.) * max(abs(x), .000001);}',
  'vec4 sgScalar(float x){return vec4(x,x,x,1.);}',
  'float sgHash(vec3 p){p=fract(p*.3183099+.17); return fract(17.*(p.x+p.y+p.z)*p.x*p.y*p.z);}',
  'uniform highp sampler3D sgNoiseGrid;',
  'float sgValueNoise(vec3 p){',
  ' vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);',
  ' return texture(sgNoiseGrid,(i+f+.5)/128.).r;',
  '}',
  'float sgFbm(vec3 p,float detail,float rough,float lacunarity,float distortion){',
  ' if(abs(distortion)>.0001) p+=distortion*(vec3(sgValueNoise(p+vec3(3,7,17)),sgValueNoise(p+vec3(19,2,11)),sgValueNoise(p+vec3(9,13,5)))-.5);',
  ' float total=0., weight=1., sum=0.;',
  ' for(int k=0;k<4;k++){float included=clamp(detail+1.-float(k),0.,1.);',
  '  if(included<=0.) break;',
  '  total += sgValueNoise(p)*weight*included; sum += weight*included;',
  '  p*=max(1.,lacunarity); weight*=clamp(rough,0.,1.);',
  ' } return total/max(sum,.0001);',
  '}',
  'vec3 sgRotate(vec3 p,vec3 a){',
  ' vec3 c=cos(a),s=sin(a);',
  ' p.yz=mat2(c.x,s.x,-s.x,c.x)*p.yz; p.xz=mat2(c.y,-s.y,s.y,c.y)*p.xz;',
  ' p.xy=mat2(c.z,s.z,-s.z,c.z)*p.xy; return p;',
  '}',
  'vec3 sgBrickData(vec2 p, vec2 size, float offset, float offsetEvery, float squash, float squashEvery){',
  ' float row=floor(p.y/size.y);',
  ' if(mod(row,max(1.,squashEvery))==0.) size.x*=max(.001,squash);',
  ' if(mod(row,max(1.,offsetEvery))==0.) p.x+=size.x*offset;',
  ' vec2 grid=p/max(size,vec2(.0001)), tile=fract(grid)*size, edge=min(tile,size-tile);',
  ' return vec3(min(edge.x,edge.y),sgHash(vec3(floor(grid),3.3)),max(length(dFdx(p)),length(dFdy(p))));',
  '}',
  'vec3 sgHue(vec3 rgb,float hue,float sat,float value){',
  ' vec4 K=vec4(0.,-1./3.,2./3.,-1.);',
  ' vec4 p=mix(vec4(rgb.bg,K.wz),vec4(rgb.gb,K.xy),step(rgb.b,rgb.g));',
  ' vec4 q=mix(vec4(p.xyw,rgb.r),vec4(rgb.r,p.yzx),step(p.x,rgb.r));',
  ' float d=q.x-min(q.w,q.y);',
  ' float h=fract(abs(q.z+(q.w-q.y)/(6.*d+1.e-10))+hue-.5);',
  ' float s=clamp(d/(q.x+1.e-10)*sat,0.,1.);',
  ' vec3 c=abs(fract(vec3(h)+vec3(0.,2./3.,1./3.))*6.-3.);',
  ' return q.x*value*mix(vec3(1.),clamp(c-1.,0.,1.),s);',
  '}',
  'vec3 sgOverlay(vec3 a,vec3 b){return mix(2.*a*b,1.-2.*(1.-a)*(1.-b),step(.5,a));}',
].join('\n');

const blend = {
  MIX: (x, y) => y,
  ADD: (x, y) => x + '+' + y,
  SUBTRACT: (x, y) => x + '-' + y,
  MULTIPLY: (x, y) => x + '*' + y,
  DIVIDE: (x, y) => x + '/max(abs(' + y + '),vec3(.000001))',
  SCREEN: (x, y) => '1.-(1.-' + x + ')*(1.-' + y + ')',
  OVERLAY: (x, y) => 'sgOverlay(' + x + ',' + y + ')',
  DARKEN: (x, y) => 'min(' + x + ',' + y + ')',
  LIGHTEN: (x, y) => 'max(' + x + ',' + y + ')',
  DIFFERENCE: (x, y) => 'abs(' + x + '-' + y + ')',
  LINEAR_LIGHT: (x, y) => x + '+2.*' + y + '-1.',
  SOFT_LIGHT: (x, y) => '(1.-2.*' + y + ')*' + x + '*' + x + '+2.*' + y + '*' + x,
};

const math = {
  ADD: (a, b) => a + '+' + b,
  SUBTRACT: (a, b) => a + '-' + b,
  MULTIPLY: (a, b) => a + '*' + b,
  DIVIDE: (a, b) => a + '/sgSafe(' + b + ')',
  MULTIPLY_ADD: (a, b, c) => a + '*' + b + '+' + c,
  MODULO: (a, b) => a + '-sgSafe(' + b + ')*trunc(' + a + '/sgSafe(' + b + '))',
  FLOORED_MODULO: (a, b) => 'mod(' + a + ',sgSafe(' + b + '))',
  POWER: (a, b) => 'pow(max(0.,' + a + '),' + b + ')',
  MINIMUM: (a, b) => 'min(' + a + ',' + b + ')',
  MAXIMUM: (a, b) => 'max(' + a + ',' + b + ')',
  ABSOLUTE: a => 'abs(' + a + ')',
  SINE: a => 'sin(' + a + ')',
  COSINE: a => 'cos(' + a + ')',
  SQRT: a => 'sqrt(max(0.,' + a + '))',
  FRACT: a => 'fract(' + a + ')',
  FLOOR: a => 'floor(' + a + ')',
  CEIL: a => 'ceil(' + a + ')',
  ROUND: a => 'floor(' + a + '+.5)',
  LESS_THAN: (a, b) => '(' + a + '<' + b + '?1.:0.)',
  GREATER_THAN: (a, b) => '(' + a + '>' + b + '?1.:0.)',
  COMPARE: (a, b, c) => '(abs(' + a + '-' + b + ')<=max(.00001,' + c + ')?1.:0.)',
  CLAMP: (a, b, c) => 'clamp(' + a + ',' + b + ',' + c + ')',
  SMOOTH_MIN: (a, b, c) => 'min(' + a + ',' + b + ')-pow(max(0.,' + c + '-abs(' + a + '-' + b + ')),2.)/max(.0001,4.*' + c + ')',
};

function inputs(node) {
  return Object.fromEntries(node.inputs.map(input => [input.name, input]));
}

export function compileSurface(graph) {
  const constants = [];
  const textures = [];
  const variables = new Map();
  const errors = new Set();
  const lines = [];
  const flags = { generated: false, vertexColor: false };
  const typed = (code, type = 'scalar') => ({ code, type });

  function constant(value) {
    const array = Array.isArray(value) ? value.slice(0, 4) : [value, value, value, 1];
    while (array.length < 4) array.push(array.length === 3 ? 1 : 0);
    for (let i = 0; i < 4; i++) array[i] = Number.isFinite(Number(array[i])) ? Number(array[i]) : 0;
    const slot = constants.length;
    constants.push(array);
    return 'surfaceConst[' + slot + ']';
  }

  function value(socket, fallback = 0) {
    if (!socket) return typed(constant(fallback), Array.isArray(fallback) ? 'vector' : 'scalar');
    if ('link' in socket) return compile(socket.link, socket.out);
    const type = socket.socket === 'RGBA' ? 'color' : socket.socket === 'VECTOR' ? 'vector' : 'scalar';
    return typed(constant(socket.value ?? fallback), type);
  }

  function scalar(item) {
    if (item.type === 'color') return 'dot(' + item.code + '.rgb,vec3(.2126,.7152,.0722))';
    if (item.type === 'vector') return 'dot(' + item.code + '.xyz,vec3(.3333333))';
    return item.code + '.x';
  }

  function compile(index, output) {
    const id = index + '|' + output;
    if (variables.has(id)) return variables.get(id);
    const node = graph.nodes[index];
    if (!node) throw new Error('Missing socket');
    const port = inputs(node);
    const by = (name, fallback) => value(port[name], fallback).code;
    const number = (name, fallback) => scalar(value(port[name], fallback));
    const at = (slot, fallback) => value(node.inputs[slot], fallback).code;
    const one = expression => typed('sgScalar(' + expression + ')');
    const vector = expression => typed('vec4(' + expression + ',1.)', 'vector');
    const color = expression => typed('vec4(' + expression + ',1.)', 'color');
    let result;

    if (node.muted?.[output]) return value(port[node.muted[output]]);
    switch (node.type) {
      case 'RGB': result = typed(constant(node.value), 'color'); break;
      case 'VALUE': result = typed(constant(node.value)); break;
      case 'REROUTE': return value(node.inputs[0]);
      case 'TEX_COORD':
      case 'NEW_GEOMETRY':
        if (output === 'UV') result = vector('vec3(vSurfaceUv,0.)');
        else if (output === 'Object') result = vector('vSurfaceObject');
        else if (output === 'Generated') {
          flags.generated = true;
          result = vector('vSurfaceGenerated');
        } else if (output === 'Position') result = vector('vSurfaceWorld');
        else if (output === 'Normal' || output === 'True Normal') result = vector('normalize(vSurfaceNormal)');
        else if (output === 'Random Per Island') result = one('sgHash(floor(vSurfaceObject*2.57))');
        else if (output === 'Backfacing') result = one('(gl_FrontFacing ? 0. : 1.)');
        else if (output === 'Pointiness') result = one('.5');
        break;
      case 'VERTEX_COLOR':
        flags.vertexColor = true;
        result = output === 'Alpha' ? one('vSurfaceColor.a') : typed('vSurfaceColor', 'color');
        break;
      case 'OBJECT_INFO':
        if (output === 'Random') result = one('sgHash(vSurfaceOrigin)');
        else if (output === 'Location') result = vector('vSurfaceOrigin');
        else if (output === 'Color') result = typed('vec4(1.)', 'color');
        else result = one('0.');
        break;
      case 'TEX_IMAGE': {
        if (!node.image) throw new Error('Image unavailable');
        const vectorInput = port.Vector?.link !== undefined ? by('Vector') + '.xyz' : 'vec3(vSurfaceUv,0.)';
        if (node.projection && node.projection !== 'FLAT' && node.projection !== 'BOX') throw new Error('Image projection ' + node.projection);
        let slot = textures.findIndex(texture => texture.path === node.image.path && texture.extension === node.extension);
        if (slot < 0) {
          slot = textures.length;
          textures.push({ ...node.image, extension: node.extension, nearest: node.interpolation === 'Closest' });
        }
        const sampler = 'surfaceMap' + slot;
        const projection = '(' + vectorInput + ')';
        if (node.projection === 'BOX') {
          const weight = 'pow(abs(normalize(vSurfaceNormal)),vec3(8.))';
          const divisor = 'max(.001,dot(' + weight + ',vec3(1.)))';
          result = typed('(' + ['yz', 'xz', 'xy'].map((axis, i) =>
            'texture2D(' + sampler + ',' + projection + '.' + axis + ')*(' + weight + ')[' + i + ']'
          ).join('+') + ')/' + divisor, 'color');
        } else {
          const uv = '(' + projection + '.xy)';
          let sample = 'texture2D(' + sampler + ',' + uv + ')';
          if (node.extension === 'CLIP') {
            sample = '(' + sample + '*step(0.,' + uv + '.x)*step(' + uv + '.x,1.)*step(0.,' + uv + '.y)*step(' + uv + '.y,1.))';
          }
          result = typed(sample, 'color');
        }
        if (output === 'Alpha') result = one('(' + result.code + ').a');
        break;
      }
      case 'TEX_NOISE': {
        if (node.noise_type && node.noise_type !== 'FBM') errors.add('Noise ' + node.noise_type + ' approximated as fBM');
        const xyz = port.Vector?.link !== undefined ? by('Vector') + '.xyz' : 'vSurfaceGenerated';
        if (port.Vector?.link === undefined) flags.generated = true;
        const coordinate = '(' + xyz + '*' + number('Scale', 5) + ')';
        const args = [number('Detail', 2), number('Roughness', .5), number('Lacunarity', 2), number('Distortion', 0)].join(',');
        if (output === 'Fac') result = one('sgFbm(' + coordinate + ',' + args + ')');
        else if (output === 'Color') result = color('vec3(' + ['vec3(0.)', 'vec3(7,11,19)', 'vec3(23,5,2)']
          .map(offset => 'sgFbm(' + coordinate + '+' + offset + ',' + args + ')').join(',') + ')');
        break;
      }
      case 'TEX_BRICK': {
        const xyz = port.Vector?.link !== undefined ? by('Vector') + '.xyz' : 'vSurfaceGenerated';
        if (port.Vector?.link === undefined) flags.generated = true;
        const slot = 'sgBrick' + lines.length;
        const size = 'vec2(' + number('Brick Width', .5) + ',' + number('Row Height', .25) + ')';
        const settings = constant([node.offset, node.offset_frequency, node.squash, node.squash_frequency]);
        lines.push('vec3 ' + slot + '=sgBrickData(' + xyz + '.xy*' + number('Scale', 5) + ',' + size
          + ',' + [0, 1, 2, 3].map(i => settings + '[' + i + ']').join(',') + ');');
        const mortar = number('Mortar Size', .02);
        const blur = 'max(' + slot + '.z*.6,' + mortar + '*' + number('Mortar Smooth') + ')';
        const factor = '1.-smoothstep(' + mortar + '-' + blur + ',' + mortar + '+' + blur + '+.00001,' + slot + '.x)';
        if (output === 'Fac') result = one(factor);
        else result = typed('mix(mix(' + by('Color1') + ',' + by('Color2') + ',clamp(' + slot + '.y+'
          + number('Bias') + ',0.,1.)),' + by('Mortar') + ',' + factor + ')', 'color');
        break;
      }
      case 'VALTORGB': {
        const stops = node.ramp.stops;
        if (!stops.length) throw new Error('Empty color ramp');
        if (node.ramp.space !== 'RGB') errors.add('Non-RGB color ramp approximated in RGB');
        if (!['LINEAR', 'EASE', 'CONSTANT'].includes(node.ramp.mode)) errors.add('Spline color ramp approximated linearly');
        const factor = number('Fac');
        let current = constant(stops[0][1]);
        let previous = constant(stops[0][0]) + '.x';
        for (const [position, rgba] of stops.slice(1)) {
          const next = constant(position) + '.x';
          let weight = 'clamp((' + factor + '-' + previous + ')/max(.000001,' + next + '-' + previous + '),0.,1.)';
          if (node.ramp.mode === 'EASE') weight = 'smoothstep(' + previous + ',' + next + ',' + factor + ')';
          if (node.ramp.mode === 'CONSTANT') weight = 'step(' + next + ',' + factor + ')';
          current = 'mix(' + current + ',' + constant(rgba) + ',' + weight + ')';
          previous = next;
        }
        result = output === 'Alpha' ? one('(' + current + ').a') : typed(current, 'color');
        break;
      }
      case 'MATH': {
        const op = math[node.operation];
        if (!op) throw new Error('Math ' + node.operation);
        const parameters = node.inputs.map(socket => scalar(value(socket)));
        let expression = op(...parameters);
        if (node.use_clamp) expression = 'clamp(' + expression + ',0.,1.)';
        result = one(expression);
        break;
      }
      case 'VECT_MATH': {
        const a = at(0) + '.xyz';
        const b = at(1) + '.xyz';
        switch (node.operation) {
          case 'ADD': result = vector(a + '+' + b); break;
          case 'SUBTRACT': result = vector(a + '-' + b); break;
          case 'MULTIPLY': result = vector(a + '*' + b); break;
          case 'DIVIDE': result = vector(a + '/max(abs(' + b + '),vec3(.000001))'); break;
          case 'SCALE': result = vector(a + '*' + number('Scale', 1)); break;
          case 'DOT_PRODUCT': result = one('dot(' + a + ',' + b + ')'); break;
          case 'CROSS_PRODUCT': result = vector('cross(' + a + ',' + b + ')'); break;
          case 'NORMALIZE': result = vector('normalize(' + a + ')'); break;
          case 'MAXIMUM': result = vector('max(' + a + ',' + b + ')'); break;
          case 'MINIMUM': result = vector('min(' + a + ',' + b + ')'); break;
          case 'LENGTH': result = one('length(' + a + ')'); break;
          case 'DISTANCE': result = one('distance(' + a + ',' + b + ')'); break;
          case 'ABSOLUTE': result = vector('abs(' + a + ')'); break;
          case 'FRACTION': result = vector('fract(' + a + ')'); break;
          case 'FLOOR': result = vector('floor(' + a + ')'); break;
          case 'MODULO': result = vector('mod(' + a + ',max(abs(' + b + '),vec3(.000001)))'); break;
          default: throw new Error('Vector ' + node.operation);
        }
        break;
      }
      case 'SEPXYZ':
      case 'SEPARATE_COLOR': {
        const index = ['X', 'Red'].includes(output) ? 0 : ['Y', 'Green'].includes(output) ? 1 : 2;
        if (node.mode && node.mode !== 'RGB') throw new Error('Separate Color ' + node.mode);
        result = one(at(0) + '[' + index + ']');
        break;
      }
      case 'COMBXYZ': result = vector('vec3(' + ['X', 'Y', 'Z'].map(name => number(name)).join(',') + ')'); break;
      case 'MIX_RGB':
      case 'MIX': {
        const slots = node.inputs;
        const legacy = node.type === 'MIX_RGB';
        const [a, b] = legacy ? [at(1), at(2)] : [by('A'), by('B')];
        let factor = legacy ? number('Fac') : number('Factor');
        if (node.use_alpha) factor = '(' + factor + '*' + b + '.a)';
        if (legacy || node.clamp_factor) factor = 'clamp(' + factor + ',0.,1.)';
        const method = blend[node.blend_type || 'MIX'];
        if (!method) throw new Error('Blend ' + node.blend_type);
        let code = 'mix(' + a + '.rgb,' + method(a + '.rgb', b + '.rgb') + ',' + factor + ')';
        if (node.use_clamp || node.clamp_result) code = 'clamp(' + code + ',0.,1.)';
        const type = node.data_type === 'FLOAT' ? 'scalar' : node.data_type === 'VECTOR' ? 'vector' : 'color';
        result = typed('vec4(' + code + ',mix(' + a + '.a,' + b + '.a,' + factor + '))', type);
        break;
      }
      case 'MAP_RANGE': {
        const low = number('From Min');
        const high = number('From Max', 1);
        let factor = '(' + number('Value') + '-' + low + ')/sgSafe(' + high + '-' + low + ')';
        if (node.interpolation_type === 'SMOOTHSTEP') factor = 'smoothstep(0.,1.,' + factor + ')';
        if (node.clamp) factor = 'clamp(' + factor + ',0.,1.)';
        result = one('mix(' + number('To Min') + ',' + number('To Max', 1) + ',' + factor + ')');
        break;
      }
      case 'MAPPING': {
        const p = by('Vector') + '.xyz';
        const s = by('Scale', [1, 1, 1]) + '.xyz';
        const r = by('Rotation', [0, 0, 0]) + '.xyz';
        const t = by('Location', [0, 0, 0]) + '.xyz';
        if (node.vector_type === 'TEXTURE') result = vector('sgRotate(' + p + '-' + t + ',-' + r + ')/max(abs(' + s + '),vec3(.00001))');
        else result = vector('sgRotate(' + p + '*' + s + ',' + r + ')' + (node.vector_type === 'VECTOR' ? '' : '+' + t));
        break;
      }
      case 'CAUSTICS':
      case 'AMBIENT_OCCLUSION':
        // Geometry occlusion is evaluated in the viewer's depth pass.
        result = output === 'Color' && port.Color ? value(port.Color, [1, 1, 1, 1]) : one('1.');
        break;
      case 'HUE_SAT':
        result = typed('vec4(mix(' + by('Color') + '.rgb,sgHue(' + by('Color') + '.rgb,'
          + number('Hue', .5) + ',' + number('Saturation', 1) + ',' + number('Value', 1) + '),'
          + number('Fac', 1) + '),' + by('Color') + '.a)', 'color');
        break;
      case 'GAMMA': result = color('pow(max(vec3(0.),' + by('Color') + '.rgb),vec3(max(.00001,' + number('Gamma', 1) + ')))'); break;
      case 'CAMERA':
        if (output === 'View Distance') result = one('length(vSurfaceView)');
        else if (output === 'View Z Depth') result = one('vSurfaceView.z');
        else result = vector('normalize(vSurfaceView)');
        break;
      default: break;
    }

    if (!result) throw new Error(node.type + ' · ' + output);
    const variable = typed('sg' + lines.length, result.type);
    lines.push('vec4 ' + variable.code + '=' + result.code + ';');
    variables.set(id, variable);
    return variable;
  }

  function closure(socket) {
    const node = graph.nodes[socket?.link];
    if (!node) return {};
    const port = inputs(node);
    if (node.type === 'BSDF_TRANSPARENT') return { transparent: true };
    if (node.type === 'BSDF_PRINCIPLED') return { port };
    if (node.type === 'EMISSION') return { port: { 'Base Color': port.Color, 'Emission Color': port.Color, 'Emission Strength': port.Strength } };
    if (node.type === 'BSDF_TRANSLUCENT') return { port: { 'Base Color': port.Color }, foliage: true };
    if (node.type === 'ADD_SHADER') {
      const a = closure(node.inputs[0]);
      const b = closure(node.inputs[1]);
      if (a.port && b.port) return a.foliage ? { ...b, foliage: true } : { ...a, foliage: !!b.foliage };
      return a.port ? a : b;
    }
    if (node.type === 'MIX_SHADER') {
      const a = closure(node.inputs[1]);
      const b = closure(node.inputs[2]);
      if (a.transparent && b.port) return { ...b, alpha: node.inputs[0], invertAlpha: false };
      if (b.transparent && a.port) return { ...a, alpha: node.inputs[0], invertAlpha: true };
      if (a.port && b.port) return a.foliage ? { ...b, foliage: true } : { ...a, foliage: !!b.foliage };
      return a.port ? a : b;
    }
    errors.add('Surface · ' + node.type);
    return {};
  }

  const surface = closure(graph.root);
  if (!surface.port) return { errors: [...errors] };
  const output = {};
  for (const [key, label] of Object.entries({
    base: 'Base Color', roughness: 'Roughness', metallic: 'Metallic', alpha: 'Alpha',
    emission: 'Emission Color', emissionPower: 'Emission Strength',
  })) {
    const socket = surface.port[label];
    if (!socket || (key.startsWith('emission') && !('link' in socket) && socket.value === 0)) continue;
    // Constants already reach Three.js with their original source defaults.
    if (!('link' in socket) && !['base', 'alpha', 'emissionPower'].includes(key)) continue;
    try {
      const result = value(socket);
      output[key] = ['base', 'emission'].includes(key) ? result.code + '.rgb' : scalar(result);
    } catch (error) {
      errors.add(label + ' · ' + error.message);
    }
  }

  let alphaCutout = surface.alpha !== undefined || 'link' in (surface.port.Alpha || {});
  if (surface.alpha) {
    try {
      const factor = scalar(value(surface.alpha));
      output.alpha = '(' + (surface.invertAlpha ? '1.-' : '') + factor + ')';
    } catch (error) {
      errors.add('Opacity · ' + error.message);
      alphaCutout = false;
    }
  }

  const normal = graph.nodes[surface.port.Normal?.link];
  if (normal?.type === 'BUMP') {
    const port = inputs(normal);
    try {
      const height = scalar(value(port.Height));
      const amplitude = scalar(value(port.Distance, .001)) + '*' + scalar(value(port.Strength, 1));
      output.bump = '(' + height + ')*(' + amplitude + ')' + (normal.invert ? '*-1.' : '');
    } catch (error) {
      errors.add('Bump · ' + error.message);
    }
  }
  if (normal?.type === 'NORMAL_MAP') {
    const port = inputs(normal);
    try {
      output.normal = value(port.Color).code + '.rgb';
      output.normalStrength = scalar(value(port.Strength, 1));
    } catch (error) {
      errors.add('Normal · ' + error.message);
    }
  }
  const shader = lines.length || Object.keys(output).length
    ? { constants, textures, lines, output, flags, alphaCutout, foliage: surface.foliage, errors: [...errors] }
    : { errors: [...errors] };
  return shader;
}

export { glsl as surfaceFunctions };
