import bpy as b,numpy as np,csv
from collections import Counter
areas=Counter();cache={}
for o in b.context.scene.objects:
 if o.type!='MESH' or o.hide_render:continue
 m=o.data
 if not m.materials:continue
 size=np.round(np.abs(np.array(o.matrix_world.to_scale())),3)
 key=m.name,tuple(size)
 if key not in cache:
  a=np.empty(len(m.polygons),'f');i=np.empty(len(a),'i');m.polygons.foreach_get('area',a);m.polygons.foreach_get('material_index',i)
  if np.ptp(size)<.002:a*=size[0]**2
  else:
   n=np.empty(len(a)*3,'f');m.polygons.foreach_get('normal',n)
   a*=np.linalg.norm(n.reshape(-1,3)*np.roll(size,1)*np.roll(size,2),axis=1)
  cache[key]=np.bincount(i,a)
 for sl,w in zip(o.material_slots,cache[key]):
  if sl.material:areas[sl.material.name]+=float(w)
with open('photo_pass/materials.csv','w',encoding='utf-8-sig',newline='') as f:
 out=csv.writer(f);out.writerow(['原材质','原始面面积合计约 m²（含隐蔽面、透明卡片）','原有图像','底色输入','检查结论'])
 for m in sorted(b.data.materials,key=lambda m:-areas[m.name]):
  k=m.name;nodes=list(m.node_tree.nodes) if m.use_nodes else []
  p=next((n for n in nodes if n.type=='BSDF_PRINCIPLED'),None)
  im=[n.image.name for n in nodes if n.type=='TEX_IMAGE' and n.image]
  src=p.inputs[0].links[0].from_node.type if p and p.inputs[0].links else '常量或其他着色器'
  if k in 'tile stone beige ivory grey brick chalk cap entrytile travertine'.split():note='墙面与构件 · 遮蔽及雨痕，通用灰材质跨用途需拆分'
  elif k in 'roof road lawn grass pave drygrass turf'.split():note='地表与屋面 · 远距色差和接触'
  elif k in 'win lit shadeglass glass skyglass deepglass nightglass coolglass hallglass'.split():note='玻璃 · 分片响应，lit 兼用于远景'
  elif k in 'metal silver frame white blue'.split():note='构件 · 反射和色差'
  elif k.startswith(('leaf','WillowLeaf')) or 'leaves' in k:note='树冠 · 叶色及透射检查'
  elif k=='soil':note='仅南馆中央种植面做实拍映射'
  elif k in ['cyan','paint']:note='仅校门车架局部'
  elif k=='water':note='保留 · 缺少湖面波纹和反光校准视角'
  elif areas[k]>=1000:note='保留 · 未在本批机位单独校准'
  else:note='保留 · 局部或专用材质'
  out.writerow([k,round(areas[k],1),' / '.join(im),src,note])
