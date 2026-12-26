"""Run in Blender background from repository root. Work on a staged workspace."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabric import *
import facades
stage=root/'.cache/route-one'
zones=stage/'zones'
sources={'zhongying':'zhongying','kangqiao':'campus-canteens','main':'main-buildings','pengkang':'teaching-buildings','street':'wenzhi-street','court':'kangqiao-court','east3':'zhongying-east-three','east21':'zhongying-east-twenty-one','vending':'east21-vending','furniture':'wenzhi-furniture'}
def save(path):
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
def openfile(path):
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
def build(name):
    dst=zones/(sources[name]+'.blend')
    src=root/'archive/historical-projects/before-route-one/zones'/dst.name
    if src.exists():openfile(src)
    else:b.ops.wm.read_factory_settings(use_empty=True)
    r.seed(126)
    k=Kit(name)
    if name=='main':
        o=next(o for o in D.objects if o.name.startswith('文治路03 · 跨路'))
        for v in list(o.data.vertices)[:24]:v.co.z-=1.48
        side=next(o for o in D.objects if o.name.startswith('X5 · 双侧收阶'))
        for v in side.data.vertices:
            if -159<v.co.y<-148.3 and abs(v.co.x)>70:v.co.z=min(v.co.z,3.85)
        for o in D.objects:
            if o.name.startswith('列植乔木') and -169<(o.matrix_world@V(o.bound_box[0])).y<-153:
                o.hide_render=o.hide_viewport=True
    if name=='east3':
        import east_three
        east_three.west(k)
    elif name in ('east21','vending'):
        import east_twenty_one
        (east_twenty_one.entrance if name=='east21' else east_twenty_one.vending)(k)
    elif name=='furniture':
        import furniture
        furniture.make(k)
    elif name=='court':
        import plaza
        plaza.court(k)
    elif name=='street':
        import street
        street.make(k,zones)
    else:getattr(facades,name)(k)
    save(dst)
def core():
    openfile(zones/'campus-core.blend')
    for o in D.objects:
        if o.name.startswith('X4 · 文治路03') :o.hide_render=o.hide_viewport=True
        if o.name.startswith('乔木') and not o.library:
            x,y,z=o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
            if (-150<x<248 and -170<y<-144) or (215<x<265 and -156<y<-131) or (88<x<132 and -211<y<-167):o.hide_render=o.hide_viewport=True
    save(zones/'campus-core.blend')
def perimeter():
    openfile(zones/'perimeter-vegetation.blend')
    for ob in D.objects:
        if ob.name.startswith('乔木') and not ob.library:
            x,y,z=ob.matrix_world@(sum((V(v) for v in ob.bound_box),V())/8)
            if (202<x<307 and -177<y<-108) or (86<x<139 and -222<y<-165):
                ob.hide_render=ob.hide_viewport=True
    save(zones/'perimeter-vegetation.blend')
def assemble():

    # Reopen from staged directory to resolve shared libraries there.
    import shutil
    dst=stage/'campus-assembly.blend'
    shutil.copy2(root/'archive/historical-projects/before-route-one/campus-assembly.blend',dst)
    openfile(dst)
    s=b.context.scene
    for name,zone in sources.items():
        with D.libraries.load(str(zones/(zone+'.blend')),link=True,relative=True) as (src,out):
            out.collections=['R1 · '+name]
        s.collection.children.link(out.collections[0])
    import views
    views.cameras(s)
    save(dst)
for arg in sys.argv[sys.argv.index('--')+1:]:
    if arg=='core':core()
    elif arg=='perimeter':perimeter()
    elif arg=='assembly':assemble()
    else:build(arg)


