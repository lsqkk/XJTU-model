"""Visible, photograph-located improvements for the strongest synthetic-looking shots."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabric import D, Kit, V, b, mat, r, sin, cos, pi

stage,reference=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
zones=stage/'zones'
r.seed(23831)


def open_zone(zone,collection):
    path=zones/(zone+'.blend')
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    parent=D.collections[collection]
    k=Kit('photo reference detail')
    parent.children.link(k.c)
    b.context.scene.collection.children.unlink(k.c)
    return path,k


def save(path):
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)


path,k=open_zone('main-e-auditorium','R1 · main-e-auditorium')
stone=D.materials['R1 · sheltered column facing']
side=D.materials['R1 · sheltered column returns']
shoe=D.materials['R1 · hall approach paving']
for x,y in [(2.34,-162.19),(-3.93,-162.17)]:
    k.box(x,y,5.960,1.19,1.25,3.73,stone)
    for sign in [-1,1]:
        k.box(x+sign*.594,y,5.96,.019,1.25,3.73,side)
    k.box(x,y,4.16,1.208,1.268,.12,shoe)
k.flush('Hall foreground support piers and ground contact',.007)

leaf=[mat('dry leaves in the sheltered entry '+str(i),h,.91) for i,h in enumerate(('6f5944','856a4b','ab8864'))]
for px,py in [(2.84,-162.76),(-4.31,-162.76),(7.45,-167.06),(10.03,-170.16)]:
    for j in range(9):
        p=V((px+r.gauss(0,.12),py+r.gauss(0,.06),4.102+r.uniform(0,.012)))
        angle=r.uniform(0,2*pi)
        side=V((sin(angle),cos(angle),.16))*r.uniform(.031,.071)
        width=V((-cos(angle),sin(angle),.04))*.027
        k.emit([p-side,p+width,p+side,p-width,p+V((0,0,.011))],
               [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],r.choice(leaf))
k.flush('Windblown material at column bases and risers',0)
save(path)

path,k=open_zone('main-a-sunken-court','R1 · main-a-sunken-court')
plants=[mat('bank leeward planting '+str(i),h,.78) for i,h in enumerate(
        ('37432c','566146','626e43','83704d','7e5f49'))]
soil=mat('bank planted edge trapped dust','64543b',.94)
for x0,x1,y0,y1 in [(54.82,59.28,-161.74,-161.29),(63.28,63.68,-184.73,-173.38),
                    (63.27,63.68,-195.96,-186.04),(58.15,62.65,-174.93,-174.04)]:
    height=4.562 if y1>-162 else 4.461
    retaining=D.materials['R1 · retaining brick, north–south']
    k.box((x0+x1)/2,(y0+y1)/2,(height+1.55)*.5,x1-x0,y1-y0,height-1.55,retaining)
    k.box((x0+x1)/2,(y0+y1)/2,height-.029,x1-x0-.047,y1-y0-.045,.061,soil)
    for j in range(round((x1-x0)*(y1-y0)*880)):
        p=V((r.uniform(x0,x1),r.uniform(y0,y1),height-.013))
        a=r.uniform(0,2*pi)
        u=V((cos(a),sin(a),.55))*r.uniform(.062,.137)
        wl=V((-sin(a),cos(a),0))*.035
        tip=p+u+V((0,0,r.uniform(.095,.29)))
        k.emit([p,p+u*.48+wl,tip,p+u*.48-wl],[(0,1,2,3)],r.choice(plants))
k.flush('Planting over the retained soil strip and curb contacts',0)
save(path)

path,k=open_zone('zhongying-east-three','R1 · east3')
mesh=D.meshes.new('East 3 actual bulletin face')
mesh.from_pydata([(247.25,-227.822,4.94),(252.41,-227.822,4.94),
                  (252.41,-227.822,7.321),(247.25,-227.822,7.321)],[],[(0,1,2,3)])
mesh.update()
uv=mesh.uv_layers.new(name='Rectified board')
for i,coord in enumerate(((0,0),(1,0),(1,1),(0,1))):
    uv.data[i].uv=coord
material=D.materials.new('R1 · East 3 physical notice board finish')
material.use_nodes=True
nodes=material.node_tree.nodes
image=nodes.new('ShaderNodeTexImage')
image.image=D.images.load(str(reference/'east-three-bulletin.jpg'))
image.image.pack()
shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
shader.inputs['Roughness'].default_value=.68
shader.inputs['Specular IOR Level'].default_value=.24
material.node_tree.links.new(image.outputs['Color'],shader.inputs['Base Color'])
mesh.materials.append(material)
k.c.objects.link(D.objects.new('R1 · East 3 photographed notice display',mesh))
save(path)
