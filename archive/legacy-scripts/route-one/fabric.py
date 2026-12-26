"""Metric components. Local façade normal is +Y. Z is absolute campus elevation."""
import bpy as b
from math import sin, cos, pi, atan2, radians
from mathutils import Vector as V
from pathlib import Path
import random as r
root=Path(__file__).resolve().parents[3]
D=b.data
def color(hex):
    return tuple((c/255)**2.2 for c in bytes.fromhex(hex))+(1,)
def mat(name,hex,rough=.78,tile=None,tex=None,metal=0):
    m=D.materials.new('R1 · '+name)
    m.use_nodes=True
    m.diffuse_color=color(hex)
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    p.inputs['Base Color'].default_value=color(hex)
    if rough<.38:return m
    def node(kind,x,y):
        v=n.new('ShaderNode'+kind);v.location=(x,y);return v
    coord=node('TexCoord',-1500,40).outputs['Object']
    noise=node('TexNoise',-930,-300)
    link(coord,noise.inputs[0])
    noise.inputs['Scale'].default_value=48
    noise.inputs['Detail'].default_value=5
    base=color(hex)
    bump=node('Bump',-200,-390)
    bump.inputs['Strength'].default_value=.38
    bump.inputs['Distance'].default_value=.003
    link(noise.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],p.inputs['Normal'])
    def mix(a,z,f,y,mode='MIX'):
        v=node('MixRGB',-570,y);v.blend_type=mode
        for k,q in enumerate([f,a,z]):
            if isinstance(q,b.types.NodeSocket):link(q,v.inputs[k])
            else:v.inputs[k].default_value=q
        return v.outputs[0]
    link(mix((rough-.15,)*3+(1,),(min(rough+.14,1),)*3+(1,),noise.outputs[0],-650),p.inputs['Roughness'])
    if tile:
        w,h,g,offset,axis=tile
        sep=node('SeparateXYZ',-1310,610);link(coord,sep.inputs[0])
        comb=node('CombineXYZ',-1100,620)
        for i,j in enumerate(axis):link(sep.outputs[j],comb.inputs[i])
        a=node('TexBrick',-850,630);link(comb.outputs[0],a.inputs[0])
        a.offset=offset
        for key,val in [('Color1',base),('Color2',tuple(c*.72 for c in base[:3])+(1,)),('Mortar',tuple(c*.34 for c in base[:3])+(1,)),('Scale',1),('Mortar Size',g),('Mortar Smooth',.8),('Brick Width',w),('Row Height',h)]:
            a.inputs[key].default_value=val
        base=a.outputs[0]
        j=node('Bump',-30,-530);j.invert=True
        j.inputs['Strength'].default_value=.55;j.inputs['Distance'].default_value=g*.95
        link(a.outputs[1],j.inputs['Height']);link(bump.outputs[0],j.inputs['Normal']);link(j.outputs[0],p.inputs['Normal'])
    if tex:
        sc=node('VectorMath',-1210,50);sc.operation='SCALE'
        link(coord,sc.inputs[0]);sc.inputs['Scale'].default_value=.32
        for k,kind in enumerate(['diff','disp']):
            path=root/f'assets/surfaces/materials/{tex}/{tex}_{kind}_1k.jpg'
            if not path.exists():continue
            im=node('TexImage',-880,30-k*780);im.projection='BOX';im.projection_blend=.2
            im.image=D.images.load(str(path),check_existing=True)
            if not im.image.packed_file:im.image.pack()
            link(sc.outputs[0],im.inputs[0])
            if k:
                im.image.colorspace_settings.name='Non-Color'
                link(im.outputs[0],bump.inputs['Height']);bump.inputs['Distance'].default_value=.025
            else:base=mix(base,im.outputs[0],.54,160,'MULTIPLY')
    if name in ('sand limestone','pier returns','rose granite','split face'):
        # Vertical drainage below exposed joints. Vary the run lengths along the wall.
        stretch=node('VectorMath',-1500,-880);stretch.operation='MULTIPLY'
        link(coord,stretch.inputs[0]);stretch.inputs[1].default_value=(6,6,.39)
        runs=node('TexNoise',-1160,-930);runs.inputs['Scale'].default_value=1.65
        runs.inputs['Detail'].default_value=5;link(stretch.outputs[0],runs.inputs[0])
        shade=node('ValToRGB',-860,-1140)
        shade.color_ramp.elements[0].position=.25
        shade.color_ramp.elements[0].color=(.41,.37,.34,1)
        shade.color_ramp.elements[1].position=.57
        link(runs.outputs[0],shade.inputs[0])
        base=mix(base,shade.outputs[0],.75,-1040,'MULTIPLY')
    link(mix(base,noise.outputs[0],.22,400,'MULTIPLY'),p.inputs[0])
    return m

class Kit:
    def __init__(self,name):
        self.c=D.collections.new('R1 · '+name)
        b.context.scene.collection.children.link(self.c)
        self.v=[];self.f=[];self.ids=[];self.ms=[]
        self.ink=mat('charcoal','302f30',.47,metal=.38)
        self.steel=mat('brushed','b7b9b5',.39,metal=.68)
        self.ivory=mat('ivory','eee8db')
        self.gl=[mat('glazing',h,.065,metal=.42) for h in ('374449','273237','465556','536261')]
        self.gr=mat('granite','aaa399',tex='granite_tile_03')
        self.red=mat('enamel','912333',.45)
        self.gold=mat('ochre','e4a634',.47)
    def emit(self,v,f,m):
        if m not in self.ms:self.ms.append(m)
        i=len(self.v);self.v.extend(v);self.f.extend(tuple(i+j for j in a) for a in f);self.ids.extend([self.ms.index(m)]*len(f))
    def flush(self,name,edge=.009):
        if not self.f:return
        mesh=D.meshes.new(name);mesh.from_pydata(self.v,[],self.f);mesh.update()
        for m in self.ms:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.ids)
        o=D.objects.new('R1 · '+name,mesh);self.c.objects.link(o)
        if edge:
            mod=o.modifiers.new('Edge','BEVEL');mod.width=edge;mod.segments=2;mod.harden_normals=True
        self.v=[];self.f=[];self.ids=[];self.ms=[]
        return o
    def box(self,x,y,z,w,d,h,m,a=0):
        u=V((cos(a),sin(a),0))*w/2;v=V((-sin(a),cos(a),0))*d/2
        self.emit([V((x,y,z+t))+i*u+j*v for t in (-h/2,h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def rod(self,p,q,radius,m,n=12,end=None):
        p,q=V(p),V(q);w=(q-p).normalized();u=w.orthogonal().normalized();v=w.cross(u)
        ring=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
        self.emit([a+d*t for a,d in [(p,radius),(q,end or radius)] for t in ring],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
    def label(self,s,x,y,z,w,h,m,a=0,font='STZHONGS.TTF',depth=.025):
        path='C:/Windows/Fonts/'+font
        t=D.curves.new(s,'FONT');t.body=s;t.align_x=t.align_y='CENTER'
        t.font=next((f for f in D.fonts if f.filepath==path),None) or D.fonts.load(path)
        t.extrude=depth;t.bevel_depth=.003;t.bevel_resolution=1;t.resolution_u=6
        o=D.objects.new(s,t);self.c.objects.link(o);o.location=(x,y,z);o.rotation_euler=(pi/2,0,pi+a)
        t.materials.append(m);b.context.view_layer.update()
        o.scale=(w/max(.001,o.dimensions.x),h/max(.001,o.dimensions.y),1)
        dg=b.context.evaluated_depsgraph_get()
        mesh=D.meshes.new_from_object(o.evaluated_get(dg))
        D.objects.remove(o,do_unlink=True)
        ob=D.objects.new('R1 · '+s,mesh);self.c.objects.link(ob)
        ob.location=(x,y,z);ob.rotation_euler=(pi/2,0,pi+a)
        # Bake letters as geometry without shipping local font files.
        xs=[p.co.x for p in mesh.vertices];ys=[p.co.y for p in mesh.vertices]
        ob.scale=(w/(max(xs)-min(xs)),h/(max(ys)-min(ys)),1)
    def window(self,x,y,z,w,h,frame=None,n=3,a=0):
        frame=frame or self.ink
        def panel(u,d,v,l,t,k,m):
            self.box(x+cos(a)*u-sin(a)*d,y+sin(a)*u+cos(a)*d,z+v,l,t,k,m,a)
        panel(0,0,0,w,.11,h,self.ink)
        for i in range(n):
            panel((i+.5-n/2)*w/n,.06,0,w/n-.045,.035,h-.07,r.choice(self.gl))
        for i in range(n+1):panel((i-n/2)*w/n,.1,0,.06,.09,h,frame)
        for i in [-.5,.21,.5]:panel(0,.1,h*i,w,.092,.065,frame)
        panel(0,.064,-h*.5-.05,w+.14,.29,.09,self.gr)

