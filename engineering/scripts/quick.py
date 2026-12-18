import bpy as b, os
s=b.context.scene;s.render.resolution_percentage=50;s.cycles.samples=3;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.render.use_persistent_data=True
os.makedirs('film',exist_ok=True)
for i in [1,124,210,274,366,402,34,98,148,231,310,348,384,420,17,50,110,136,197,221,256,292,328,357,375,393,411,429,9,25,42,58,91,104,117,130,142,154,191,203,215,226,237,247,265,283,301,319,335]:
 s.frame_set(i);s.render.filepath=os.path.abspath('film/%03d.png'%i);b.ops.render.render(write_still=True)

