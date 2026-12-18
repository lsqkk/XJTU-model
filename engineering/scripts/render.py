import bpy as b,os,sys,time
s=b.context.scene
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.cycles.samples=3;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
s.cycles.use_animated_seed=False;s.render.use_persistent_data=True
os.makedirs('frames',exist_ok=True)
for i in range(1,337,2):
 path=os.path.abspath('frames/%04d.png'%i)
 if os.path.isfile(path):continue
 s.frame_set(i);s.render.filepath=path;b.ops.render.render(write_still=True)
 print('DONE',i,time.time(),flush=True)

