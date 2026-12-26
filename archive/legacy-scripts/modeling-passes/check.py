import bpy as b
s=b.context.scene
print('Objects',len(s.objects),'frames',s.frame_end)
print('missing',[(i.name,i.filepath) for i in b.data.images if not i.packed_file and i.source=='FILE'])
print('packed',sum(1 for i in b.data.images if i.packed_file))
print('gate / inscription',[o.name for o in s.objects if o.name.startswith(('31 ','41 '))])

