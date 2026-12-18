import bpy as b,os,sys
from mathutils import Vector
s=b.context.scene;c=s.camera
views=dict(Bridge=((14,-69,69),(0,-166,9),33),Under=((34,-153,5.75),(0,-153,6),34),Steps=((-17,-94,14),(0,-140,7),32),South=((4,-345,12),(0,-274,13),35),E=((53,-93,63),(0,-235,51),31),Crown=((-26,-160,71),(0,-239,78),45),Court=((-16,-128,48),(0,-200,12),28),Wings=((120,-401,157),(0,-253,26),33),SiYuan=((4,412, -1.7),(0,399,-1.38),29),Centenary=((3,-106,6.42),(0,-84,5.79),44),Sheng=((42,-238,6.14),(31,-239,5.8),47),Library=((-2,-62,12),(0,-38,13.3),60))
if __name__=='__main__':
 tag=sys.argv[sys.argv.index('--')+1]
 os.makedirs('review',exist_ok=True)
 c.animation_data_clear();c.data.animation_data_clear()
 s.render.resolution_x=960;s.render.resolution_y=630;s.render.resolution_percentage=100
 s.render.use_persistent_data=True;s.cycles.samples=5 if tag=='new' else 3
 s.cycles.max_bounces=3;s.render.image_settings.file_format='PNG'
 for i,(p,q,l) in views.items():
  if len(sys.argv)>sys.argv.index('--')+2 and i not in sys.argv[sys.argv.index('--')+2:]:continue
  s.view_settings.exposure=1.67 if i=='SiYuan' else -.38
  c.location=p;c.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=l
  s.render.filepath=os.path.abspath('gallery/review/'+tag+i+'.png');b.ops.render.render(write_still=True)

