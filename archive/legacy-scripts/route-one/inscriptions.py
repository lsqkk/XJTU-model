from fabric import *
import json

def school(k,x,y,z,w,h,m,a=0,depth=.042):
    t=D.curves.new('毛体校名','CURVE');t.dimensions='2D';t.fill_mode='BOTH'
    t.extrude=depth;t.materials.append(m)
    for path in json.loads((root/'.cache/r1-input/school.json').read_text()):
        s=t.splines.new('POLY');s.points.add(len(path)-1);s.use_cyclic_u=True
        for p,(u,v) in zip(s.points,path):p.co=((u-.5)*w,(.5-v)*h,0,1)
    o=D.objects.new('R1 · 西安交通大学 · 毛体',t);k.c.objects.link(o)
    o.location=(x,y,z);o.rotation_euler=(pi/2,0,pi+a)

def plate(k,name,x,y,z,w,h,circle=False):
    m=mat(name,'dbd4c6',.42,metal=.32)
    n=m.node_tree.nodes;tex=n.new('ShaderNodeTexImage')
    tex.image=D.images.load(str(root/'.cache/r1-input'/(name+'.png')));tex.image.pack()
    bs=next(o for o in n if o.type=='BSDF_PRINCIPLED')
    m.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    if circle:
        uv=[(.5+.495*cos(i*pi/48),.5+.495*sin(i*pi/48)) for i in range(96)]
    else:uv=[(0,0),(1,0),(1,1),(0,1)]
    me=D.meshes.new(name)
    me.from_pydata([(x+(.5-u)*w,y,z+(v-.5)*h) for u,v in uv],[],[list(range(len(uv)))])
    layer=me.uv_layers.new()
    for l in me.loops:layer.data[l.index].uv=uv[l.vertex_index]
    me.materials.append(m)
    ob=D.objects.new('R1 · '+name,me);k.c.objects.link(ob)

