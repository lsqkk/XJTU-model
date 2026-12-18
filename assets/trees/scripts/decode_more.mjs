import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
import {MeshoptDecoder as dec} from 'meshoptimizer';
import {BasisUniversal,TranscoderTextureFormat} from '@h00w/basis-universal-transcoder';
import {PNG} from 'pngjs';
import {createRequire} from 'module';

const here=path.dirname(fileURLToPath(import.meta.url));
const assetsRoot=path.resolve(here,'..');
const wasm=path.join(here,'node_modules/@h00w/basis-universal-transcoder/dist/basis_capi_transcoder.wasm');
globalThis.require=createRequire(import.meta.url);
globalThis.__dirname=path.dirname(wasm);
const basis=await BasisUniversal.getInstance(imports=>WebAssembly.instantiate(fs.readFileSync(wasm),imports));
await dec.ready;
for(const lod of ["european-beech","grey-alder","horse-chestnut","lombardy-poplar"]){
 const src=fs.readFileSync(path.join(assetsRoot,'tevy',lod+'.glb')),size=src.readUInt32LE(12),g=JSON.parse(src.subarray(20,size+20)),bin=src.subarray(size+28);
 const chunks=[];let len=0;
 for(let [i,v] of g.bufferViews.entries()){
   const e=v.extensions?.EXT_meshopt_compression;
   let buf;
   if(e){
     buf=Buffer.alloc(e.byteStride*e.count);
     dec.decodeGltfBuffer(buf,e.count,e.byteStride,bin.subarray(e.byteOffset,e.byteOffset+e.byteLength),e.mode,e.filter);
     delete v.extensions;
   } else {
     buf=bin.subarray(v.byteOffset,v.byteOffset+v.byteLength);
     const im=g.images.find(t=>t.bufferView===i);
     if(im&&im.mimeType==='image/ktx2'){
       const d=basis.createKTX2Transcoder();
       if(!d.init(buf)||!d.startTranscoding())throw Error('basis '+i);
       const {width,height,data}=d.transcodeImageLevel({level:0,format:TranscoderTextureFormat.cTFRGBA32});
       buf=PNG.sync.write({width,height,data:Buffer.from(data)});d.dispose();im.mimeType='image/png';
     }
   }
   v.buffer=0;v.byteOffset=len;v.byteLength=buf.length;const pad=(4-buf.length%4)%4;
   chunks.push(buf,Buffer.alloc(pad));len+=buf.length+pad;
 }
 g.buffers=[{byteLength:len}];
 for(const t of g.textures)if(t.extensions?.KHR_texture_basisu){t.source=t.extensions.KHR_texture_basisu.source;delete t.extensions}
 for(const k of ['extensionsRequired','extensionsUsed'])g[k]=g[k].filter(v=>!['KHR_texture_basisu','EXT_meshopt_compression'].includes(v));
 let str=Buffer.from(JSON.stringify(g));str=Buffer.concat([str,Buffer.alloc((4-str.length%4)%4,32)]);
 const h=Buffer.alloc(20);h.write('glTF');h.writeUInt32LE(2,4);h.writeUInt32LE(len+str.length+28,8);h.writeUInt32LE(str.length,12);h.write('JSON',16);
 const h2=Buffer.alloc(8);h2.writeUInt32LE(len);h2.write('BIN',4);
 fs.writeFileSync(path.join(assetsRoot,'tevy',lod+'-decoded.glb'),Buffer.concat([h,str,h2,...chunks]));
}
