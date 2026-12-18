import bpy as b,numpy as np
for n in ['10 四','09 北','南门 · 西','17 校园建筑 / 理学院','X3 · 折岸','X3 · 东园','文治路01','X4 · 北馆 · 五']:
 o=next(o for o in b.context.scene.objects if o.name.startswith(n));a=np.array([v.co[:] for v in o.data.vertices]);print(n,o.location[:],a[:8].round(2))
 if n=='09 北':
  for j in range(0,len(a),8):
   u=a[j:j+8]
   if u[:,1].max()>87 and u[:,0].min()<9 and u[:,0].max()>-9 and u[:,2].min()<9:print(j,u.min(0).round(1),u.max(0).round(1))
 if n.startswith('南'):print(np.unique(a[:,0].round(1)))
print([o.name for o in b.context.scene.objects if o.type=='LIGHT'][:10])
