// Evaluate representative source sockets and bake reusable procedural material tiles.
const neutral = [0.5, 0.5, 0.5, 1];
const clamp = (value, min = 0, max = 1) => Math.min(max, Math.max(min, value));
const mix = (a, b, w) => a + (b - a) * w;
const number = value => Array.isArray(value) ? (value[0] * .2126 + value[1] * .7152 + value[2] * .0722) : Number(value || 0);
const rgba = value => Array.isArray(value) ? [value[0], value[1], value[2], value[3] ?? 1] : [value, value, value, 1];
const pair = (a, b, op) => rgba(a).map((v, i) => i > 2 ? 1 : op(v, rgba(b)[i]));
const fract = n => n - Math.floor(n);
const hash = (x, y, z) => fract(Math.sin(x*38.145 + y*71.99 + z*93.81 + 11.02)*43758.5453);
const smooth = x => x*x*(3-2*x);
function noise(p) {
  const i = p.map(Math.floor);
  const f = p.map(v => smooth(fract(v)));
  const h = (x, y, z) => hash(i[0]+x,i[1]+y,i[2]+z);
  return mix(mix(mix(h(0,0,0),h(1,0,0),f[0]),mix(h(0,1,0),h(1,1,0),f[0]),f[1]),
    mix(mix(h(0,0,1),h(1,0,1),f[0]),mix(h(0,1,1),h(1,1,1),f[0]),f[1]),f[2]);
}
const byName = (node, name) => node?.inputs.find(input => input.name === name);

export function authoredSurface(graph) {
  if (!graph?.root) return null;
  function root(socket) {
    const node = graph.nodes[socket?.link];
    if (!node) return null;
    if (node.type === 'BSDF_TRANSPARENT') return { transparent: true };
    if (node.type === 'BSDF_PRINCIPLED' || node.type === 'EMISSION' || node.type === 'BSDF_TRANSLUCENT') return { node };
    if (node.type === 'ADD_SHADER' || node.type === 'MIX_SHADER') {
      const mixShader = node.type === 'MIX_SHADER';
      const a = root(node.inputs[mixShader ? 1 : 0]), b = root(node.inputs[mixShader ? 2 : 1]);
      if (a?.transparent && b) return { ...b, opacity: node.inputs[0] };
      if (b?.transparent && a) return { ...a, opacity: node.inputs[0], inverse: true };
      if (a?.node?.type === 'BSDF_PRINCIPLED') return { ...a, foliage: b?.node?.type === 'BSDF_TRANSLUCENT' };
      if (b?.node?.type === 'BSDF_PRINCIPLED') return { ...b, foliage: a?.node?.type === 'BSDF_TRANSLUCENT' };
      return a || b;
    }
    return null;
  }
  const result = root(graph.root);
  if (!result?.node) return null;
  return { ...result, graph,
    color: byName(result.node, 'Base Color') || byName(result.node, 'Color'),
    alpha: result.opacity || byName(result.node, 'Alpha'),
    roughness: byName(result.node, 'Roughness'),
    metal: byName(result.node, 'Metallic'),
    emission: byName(result.node, 'Emission Color'),
    normal: byName(result.node, 'Normal'),
  };
}

function makeSample(graph, p, normal, imageValue) {
  const memo = new Map();
  function sample(socket) {
    if (!socket) return 0;
    if (socket.link === undefined) return socket.value ?? 0;
    const id = socket.link + '|' + socket.out;
    if (memo.has(id)) return memo.get(id);
    const node = graph.nodes[socket.link];
    const out = socket.out;
    if (!node) return 0;
    const read = (name, fallback = 0) => byName(node, name) ? sample(byName(node, name)) : fallback;
    const f = (name, fallback) => number(read(name, fallback));
    const at = i => sample(node.inputs[i]);
    const inputs = node.inputs;
    let value = 0;
    if (node.muted?.[out]) value = read(node.muted[out]);
    else switch (node.type) {
      case 'VALUE': case 'RGB': value = node.value; break;
      case 'REROUTE': value = at(0); break;
      case 'NEW_GEOMETRY': case 'TEX_COORD': case 'OBJECT_INFO':
        if (['Normal','True Normal'].includes(out)) value = normal;
        else if (['Pointiness','Random','Random Per Island'].includes(out)) value = .5;
        else if (['Backfacing','Parametric'].includes(out)) value = 0;
        else value = p;
        break;
      case 'VERTEX_COLOR': value = out === 'Alpha' ? 1 : [1,1,1,1]; break;
      case 'TEX_IMAGE': value = out === 'Alpha' ? rgba(imageValue(node.image?.path))[3] : imageValue(node.image?.path); break;
      case 'TEX_NOISE': {
        const xyz = byName(node, 'Vector')?.link !== undefined ? rgba(read('Vector')) : p;
        const scale = f('Scale', 5);
        let amplitude = 1, frequency = scale, total = 0, sum = 0;
        const rough = f('Roughness', .5);
        for (let octave = 0; octave < 3 && octave <= f('Detail', 2); octave++) {
          total += noise(xyz.map(v => v*frequency))*amplitude; sum += amplitude;
          amplitude *= rough; frequency *= f('Lacunarity', 2);
        }
        const result = total/Math.max(.01,sum);
        value = out === 'Color' ? [result,result,result,1] : result;
        break;
      }
      case 'TEX_BRICK': {
        const xyz = byName(node, 'Vector')?.link !== undefined ? rgba(read('Vector')) : p;
        const scale = f('Scale', 5), width = f('Brick Width', .5), height = f('Row Height', .25);
        const row = Math.floor(xyz[1]*scale/height);
        const u = xyz[0]*scale/width + (row % (node.offset_frequency || 2) === 0 ? node.offset : 0);
        const x = fract(u)*width, y = fract(xyz[1]*scale/height)*height;
        const joint = +(Math.min(x,width-x,y,height-y) < f('Mortar Size', .02));
        const fac = clamp(hash(Math.floor(u),row,0)+f('Bias',0));
        value = out === 'Fac' ? joint : joint ? read('Mortar', [0.05,0.05,0.05,1])
          : pair(read('Color1',neutral),read('Color2',neutral),(a,b)=>mix(a,b,fac));
        break;
      }
      case 'VALTORGB': {
        const stops = node.ramp.stops, x = clamp(f('Fac'));
        let color = stops[0][1];
        for (let i = 1; i < stops.length; i++) {
          const [a, x0] = stops[i-1], [b, x1] = stops[i];
          if (x > b) { color = x1; continue; }
          let w = clamp((x-a)/Math.max(.00001,b-a));
          if (node.ramp.mode === 'EASE') w = smooth(w);
          if (node.ramp.mode === 'CONSTANT') w = 0;
          color = x0.map((v,k)=>mix(v,x1[k],w));
          break;
        }
        value = out === 'Alpha' ? color[3] : color;
        break;
      }
      case 'MATH': {
        const [a,b,c] = Array.from({length:3},(_,i)=>number(at(i)));
        const operation = {
          ADD:()=>a+b, SUBTRACT:()=>a-b, MULTIPLY:()=>a*b, DIVIDE:()=>a/(Math.abs(b)>1e-8?b:1e-8),
          MULTIPLY_ADD:()=>a*b+c, MODULO:()=>a-b*Math.trunc(a/(b||1)), FLOORED_MODULO:()=>a-b*Math.floor(a/(b||1)),
          POWER:()=>Math.max(a,0)**b, MINIMUM:()=>Math.min(a,b), MAXIMUM:()=>Math.max(a,b), ABSOLUTE:()=>Math.abs(a),
          LESS_THAN:()=>+(a<b), GREATER_THAN:()=>+(a>b), COMPARE:()=>+(Math.abs(a-b)<=Math.max(.00001,c)),
          SINE:()=>Math.sin(a), COSINE:()=>Math.cos(a), FLOOR:()=>Math.floor(a), CEIL:()=>Math.ceil(a), FRACT:()=>fract(a),
        }[node.operation];
        value = operation ? operation() : a;
        if (node.use_clamp) value = clamp(value);
        break;
      }
      case 'VECT_MATH': {
        const a=rgba(at(0)), b=rgba(at(1));
        switch(node.operation) {
          case 'ADD': value=pair(a,b,(x,y)=>x+y); break;
          case 'SUBTRACT': value=pair(a,b,(x,y)=>x-y); break;
          case 'MULTIPLY': value=pair(a,b,(x,y)=>x*y); break;
          case 'DIVIDE': value=pair(a,b,(x,y)=>x/(Math.abs(y)>1e-8?y:1e-8)); break;
          case 'SCALE': value=a.map(x=>x*f('Scale',1)); break;
          case 'DOT_PRODUCT': value=a.slice(0,3).reduce((sum,x,i)=>sum+x*b[i],0); break;
          case 'LENGTH': value=Math.hypot(...a.slice(0,3)); break;
          case 'NORMALIZE': value=a.map(x=>x/(Math.hypot(...a.slice(0,3))||1)); break;
          case 'ABSOLUTE': value=a.map(Math.abs); break;
          default: value=a;
        }
        break;
      }
      case 'SEPXYZ': case 'SEPARATE_COLOR':
        value = rgba(at(0))[['X','Red'].includes(out)?0:['Y','Green'].includes(out)?1:2];
        break;
      case 'COMBXYZ': value = [f('X'),f('Y'),f('Z'),1]; break;
      case 'MIX': case 'MIX_RGB': {
        const legacy = node.type === 'MIX_RGB', a = rgba(legacy ? at(1) : read('A')), b = rgba(legacy ? at(2) : read('B'));
        const factor = clamp((legacy ? f('Fac') : f('Factor')) * (node.use_alpha ? b[3] : 1));
        const op = {
          MULTIPLY:(x,y)=>x*y, ADD:(x,y)=>x+y,SUBTRACT:(x,y)=>x-y, DIVIDE:(x,y)=>x/Math.max(.00001,y),
          OVERLAY:(x,y)=>x<.5?2*x*y:1-2*(1-x)*(1-y), DARKEN:Math.min,LIGHTEN:Math.max,
          SCREEN:(x,y)=>1-(1-x)*(1-y), DIFFERENCE:(x,y)=>Math.abs(x-y), LINEAR_LIGHT:(x,y)=>x+2*y-1,
        }[node.blend_type] || ((x,y)=>y);
        value = a.map((x,i)=>mix(x,op(x,b[i]),factor));
        if (node.use_clamp || node.clamp_result) value = value.map(v=>clamp(v));
        break;
      }
      case 'MAP_RANGE': {
        const lo=f('From Min'), hi=f('From Max',1);
        let w=(f('Value')-lo)/(hi-lo||1);
        if(node.clamp) w=clamp(w);
        if(node.interpolation_type==='SMOOTHSTEP') w=smooth(clamp(w));
        value=mix(f('To Min'),f('To Max',1),w);
        break;
      }
      case 'MAPPING': {
        const xyz=rgba(read('Vector')), scale=rgba(read('Scale',[1,1,1])), shift=rgba(read('Location',[0,0,0]));
        value=xyz.map((x,i)=>x*scale[i]+shift[i]); break;
      }
      case 'GAMMA': value=rgba(read('Color')).map(v=>Math.max(0,v)**f('Gamma',1)); break;
      case 'HUE_SAT': {
        const c=rgba(read('Color')), gray=number(c), sat=f('Saturation',1), brightness=f('Value',1), weight=f('Fac',1);
        value=c.map((v,k)=>k===3?v:mix(v,mix(gray,v,sat)*brightness,weight)); break;
      }
      case 'AMBIENT_OCCLUSION': value=out==='Color'?read('Color',[1,1,1,1]):1; break;
      case 'CAMERA': value=out.includes('Distance')?20: [0,0,1,1]; break;
      default: value=inputs?.[0] ? at(0) : 0;
    }
    memo.set(id,value);
    return value;
  }
  return sample;
}

function imageSources(graph, socket) {
  const visited = new Map();
  const ranked = new Map();
  function walk(port, weight) {
    const node = graph.nodes[port?.link];
    if (!node || weight <= (visited.get(port.link + '|' + port.out) ?? 0) || weight < .003) return;
    visited.set(port.link + '|' + port.out, weight);
    if (node.type === 'TEX_IMAGE' && node.image) {
      const key = node.image.path + '|' + port.out;
      if (weight > (ranked.get(key)?.weight ?? 0)) ranked.set(key, { node, output: port.out, weight });
      return;
    }
    if (node.type === 'MIX' || node.type === 'MIX_RGB') {
      const legacy = node.type === 'MIX_RGB';
      const factor = legacy ? node.inputs[0] : byName(node, 'Factor');
      const mixWeight = factor?.link === undefined ? clamp(number(factor?.value ?? .5)) : .5;
      // Only interpolation can disconnect the first image at factor=1.
      // Multiply, Add, Overlay and the other blend operators still read it.
      const isInterpolation = !node.blend_type || node.blend_type === 'MIX';
      walk(legacy ? node.inputs[1] : byName(node, 'A'), weight * (isInterpolation ? 1 - mixWeight : 1));
      walk(legacy ? node.inputs[2] : byName(node, 'B'), weight * mixWeight);
      return;
    }
    for (const input of node.inputs) walk(input, weight);
  }
  walk(socket, 1);
  return [...ranked.values()].sort((a, b) => b.weight - a.weight);
}

export function collectImages(graph, socket) {
  return imageSources(graph, socket).map(item => item.node);
}

export function sourceOpacity(surface) {
  const { graph, alpha } = surface;
  const image = imageSources(graph, alpha)[0];
  if (!image) return null;
  const { node, output } = image;
  const channel = output === 'Alpha' ? 'alpha' : 'color';
  const observe = level => {
    const sampler = makeSample(graph, [0,0,0], [0,0,1], path =>
      path === node.image.path ? [level,level,level,level] : [1,1,1,1]);
    return clamp(number(sampler(alpha)));
  };
  const invert = (observe(0) > observe(1)) !== Boolean(surface.inverse);
  let cutoff = .42;
  if (Math.abs(observe(0) - observe(1)) > .4) {
    for (let i = 1; i < 100; i++) {
      const level = i / 100;
      const observed = surface.inverse ? 1 - observe(level) : observe(level);
      if ((!invert && observed >= .5) || (invert && observed < .5)) {
        cutoff = invert ? 1 - level : level;
        break;
      }
    }
  }
  return { node, channel, invert, cutoff: clamp(cutoff, .08, .85) };
}

export function previewValues(surface, imageNode) {
  const { graph, color, roughness, metal } = surface;
  const points = [[0,0,0],[.6,.3,1],[1.9,.15,0],[3.4,.87,1],[1.23,4,1.4],[.34,1.9,.15]];
  const probe = level => {
    const mean = [0,0,0];
    for (const point of points) {
      const sample = makeSample(graph, point, [0,0,1], path =>
        path === imageNode?.image.path ? [level,level,level,1] : neutral);
      const rgb = rgba(sample(color));
      for (let i = 0; i < 3; i++) mean[i] += rgb[i] / points.length;
    }
    return mean.map(value => clamp(value, 0, 2));
  };
  const white = probe(1), black = imageNode ? probe(0) : [0,0,0];
  const sample = makeSample(graph, [0,0,0], [0,0,1], () => neutral);
  return {
    color: white, bias: black, gain: white.map((value, i) => clamp(value - black[i], 0, 2)),
    roughness: roughness ? clamp(number(sample(roughness)), .025, 1) : .68,
    metal: metal ? clamp(number(sample(metal))) : 0,
    ior: clamp(number(byName(surface.node, 'IOR')?.value ?? 1.5), 1, 2.333),
    specular: clamp(number(byName(surface.node, 'Specular IOR Level')?.value ?? .5) * 2),
    coat: clamp(number(byName(surface.node, 'Coat Weight')?.value ?? 0)),
    coatRoughness: clamp(number(byName(surface.node, 'Coat Roughness')?.value ?? .03)),
  };
}

export function previewProjection(graph, image) {
  const socket = byName(image,'Vector');
  if (socket?.link === undefined) return null;
  const stack = [socket];
  const visited = new Set();
  let projected = false, geographic = false, divide = false, distorted = false;
  while(stack.length) {
    const port=stack.pop();
    const node=graph.nodes[port?.link];
    if(!node || visited.has(node)) continue;
    visited.add(node);
    if(node.type==='TEX_COORD' && ['Object','Generated'].includes(port.out)) projected=true;
    if(node.type==='NEW_GEOMETRY' && port.out==='Position') projected=geographic=true;
    if(node.type==='MATH' && node.operation==='DIVIDE') divide=true;
    if(node.type==='TEX_NOISE') distorted=true;
    stack.push(...node.inputs);
  }
  if(!projected) return null;
  const evaluate = p => rgba(makeSample(graph,p,[0,0,1],()=>neutral)(socket));
  const origin = evaluate([0,0,0]);
  const span = distorted ? 16 : .5;
  const axes = [[1,0,0],[0,1,0],[0,0,1]];
  const gradients = axes.map(axis => {
    const a = evaluate(axis.map(x => -x * span)), b = evaluate(axis.map(x => x * span));
    return b.slice(0, 3).map((value, i) => (value - a[i]) / (2 * span));
  });
  const u = [...gradients.map(p=>p[0]),origin[0]];
  const v = [...gradients.map(p=>p[1]),origin[1]];
  const z = [...gradients.map(p=>p[2]),origin[2]];
  if(divide && geographic) {
    // Solve a planar homography from four evaluations of the actual source vector chain.
    const rows=[];
    const points=[[-30,-60],[30,-60],[30,10],[-30,10]];
    for (const [x,y] of points) {
      const [u,v]=evaluate([x,y,0]);
      rows.push([x,y,1,0,0,0,-x*u,-y*u,u],[0,0,0,x,y,1,-x*v,-y*v,v]);
    }
    for(let k=0;k<8;k++) {
      let largest=k;
      for(let i=k+1;i<8;i++) if(Math.abs(rows[i][k])>Math.abs(rows[largest][k])) largest=i;
      [rows[k],rows[largest]]=[rows[largest],rows[k]];
      const p=rows[k][k];
      if(Math.abs(p)<1e-8) return {u,v,world:geographic,box:image.projection==='BOX'};
      rows[k]=rows[k].map(x=>x/p);
      for(let i=0;i<8;i++) if(i!==k) {
        const r=rows[i][k]; rows[i]=rows[i].map((x,j)=>x-r*rows[k][j]);
      }
    }
    const c=rows.map(r=>r[8]);
    if(c.every(Number.isFinite)) return {u:[c[0],c[1],0,c[2]],v:[c[3],c[4],0,c[5]],w:[c[6],c[7],0,1],
      world:true,box:false,photo:true};
  }
  return {u,v,z,world:geographic,box:image.projection==='BOX'};
}

export function projectedBlendField(surface, primary, photo) {
  const { graph } = surface;
  const has = (port, image) => collectImages(graph, port).some(node => node.image.path === image.image.path);
  let blend = null;
  for (const node of graph.nodes) {
    if (!['MIX','MIX_RGB'].includes(node.type) || node.blend_type !== 'MIX') continue;
    const legacy = node.type === 'MIX_RGB';
    const a = legacy ? node.inputs[1] : byName(node,'A');
    const b = legacy ? node.inputs[2] : byName(node,'B');
    if (has(a,primary) && has(b,photo)) {
      blend = { factor: node.inputs[0], inverse:false };
      break;
    }
    if (has(b,primary) && has(a,photo)) {
      blend = { factor: node.inputs[0], inverse:true };
      break;
    }
  }
  if (!blend) return null;
  const size=[20,36,32], min=[-105,-125,0], max=[105,165,64];
  const values = new Uint8Array(size[0]*size[1]*size[2]);
  for(let k=0;k<size[2];k++) for(let j=0;j<size[1];j++) for(let i=0;i<size[0];i++) {
    const position = [i,j,k].map((n,d)=>mix(min[d],max[d],n/(size[d]-1)));
    const sample = makeSample(graph,position,[0,0,1],()=>neutral);
    const value=clamp(number(sample(blend.factor)));
    values[(k*size[1]+j)*size[0]+i]=Math.round((blend.inverse?1-value:value)*255);
  }
  return { size,min,max,values };
}

export function authoredStreaks(surface) {
  const { graph } = surface;
  return graph.nodes.some(node => {
    if (node.type !== 'TEX_NOISE') return false;
    const vector = graph.nodes[byName(node, 'Vector')?.link];
    if (vector?.type !== 'VECT_MATH' || vector.operation !== 'MULTIPLY') return false;
    const position = vector.inputs.find(port => port.out === 'Position');
    const scale = vector.inputs.find(port => Array.isArray(port.value) && port.name === 'Vector')?.value;
    return graph.nodes[position?.link]?.type === 'NEW_GEOMETRY' && scale
      && Math.min(Math.abs(scale[0]), Math.abs(scale[1])) > 4 * Math.abs(scale[2]);
  });
}

export function makeProceduralTile(surface, width=40, channel = 'color', streaks = false) {
  const {graph}=surface;
  const socket = channel === 'height' ? byName(graph.nodes[surface.normal?.link], 'Height') : surface.color;
  if (!socket) return null;
  const types=new Set(graph.nodes.map(node=>node.type));
  if(!types.has('TEX_NOISE') && !types.has('TEX_BRICK')) return null;
  const brick=channel === 'color' ? graph.nodes.find(node=>node.type==='TEX_BRICK') : null;
  const vertical=streaks || (brick?.inputs.some(input=>input.name==='Vector' && input.link!==undefined)
    && graph.nodes.some(node=>node.type==='SEPXYZ' && graph.nodes.some(n=>n.type==='COMBXYZ' && n.inputs.some(i=>i.out==='Z'))));
  const scale = number(byName(brick,'Scale')?.value || 1);
  const widthM = brick ? Math.max(.35, number(byName(brick,'Brick Width')?.value || 1)*3/scale) : streaks ? 2.3 : 3.5;
  const heightM = brick ? Math.max(.35, number(byName(brick,'Row Height')?.value || 1)*3/scale) : streaks ? 6.3 : 3.5;
  const pixels=new Uint8Array(width*width*4);
  const encode=x=>Math.round(clamp(channel === 'height' ? x : x<=.0031308 ? x*12.92 : 1.055*Math.max(0,x)**(1/2.4)-.055)*255);
  const at=(x,y)=>rgba(makeSample(graph,vertical?[x,0,y]:[x,y,0],vertical?[0,1,0]:[0,0,1],()=>neutral)(socket));
  for(let row=0;row<width;row++) for(let column=0;column<width;column++) {
    const u=(column+.5)/width,v=(row+.5)/width;
    const x=u*widthM,y=v*heightM;
    const wrapU=smooth(clamp((u-.79)/.21)), wrapV=smooth(clamp((v-.79)/.21));
    const a=at(x,y);
    const b=wrapU ? at(x-widthM,y) : a;
    const c=wrapV ? at(x,y-heightM) : a;
    const d=wrapU && wrapV ? at(x-widthM,y-heightM) : c;
    const i=(row*width+column)*4;
    for(let k=0;k<3;k++) pixels[i+k]=encode(mix(mix(a[k],b[k],wrapU),mix(c[k],d[k],wrapU),wrapV));
    pixels[i+3]=255;
  }
  const basis = brick && previewProjection(graph, brick);
  return {
    pixels, width, world:true,
    u: basis ? basis.u.map(value=>value/widthM) : [1/widthM,0,0,0],
    v: basis ? basis.v.map(value=>value/heightM) : vertical && brick ? [0,0,1/heightM,0] : [0,1/widthM,0,0],
    z: [0,0,1/heightM,0], box: !brick,
  };
}
