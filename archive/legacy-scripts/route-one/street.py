from fabric import *
from mathutils import Matrix

def make(k,zones):
    box,rod=k.box,k.rod
    road=mat('road','868380',tex='asphalt_01')
    brick=mat('path','bd8273',tile=(.24,.12,.004,.5,(0,1)),tex='concrete_pavement_02')
    flag=mat('flag','c2b9ab',tile=(.74,.74,.005,0,(0,1)),tex='granite_tile_03')
    lawn=mat('lawn','819047',tex='grass_ground')
    box(52,-153.45,3.87,408,10.52,.13,road)
    box(52,-162.61,3.94,408,7.84,.21,brick)
    box(52,-144.44,3.94,408,7.54,.21,flag)
    box(233.1,-193,3.882,10,69.1,.13,road)
    box(241.18,-195,3.96,6.15,67,.21,brick)
    for x,w in [(188.4,56),(0,26),(234,11)]:box(x,-162.58,4.03,w,7.69,.051,flag)
    for j in range(408):
        x=255.5-j
        for y in [-158.78,-148.15]:box(x,y,3.98,.993,.175,.197,k.gr)
        if j%6<3:box(x,-153.45,3.944,1,.098,.009,k.ivory)
    for j in range(10):box(227.86+j*.95,-153.45,3.945,.435,9.27,.012,k.ivory)
    for j in range(73):box(-82.6-j*.91,-161.32,4.057,.899,.38,.04,k.gr)
    for j in range(345):box(-82.4-j*.194,-161.32,4.085,.038,.29,.024,k.gr)
    k.flush('Wenzhi carriageway and footways',.003)
    for x in [-128,-111]:
        box(x,-164.71,4.52,16.98,2.15,1.02,k.gr)
        box(x,-164.71,5.04,17,2.28,.145,k.gr)
        box(x,-164.71,5.136,16.96,1.95,.074,lawn)
    greens=[mat('leaf',h) for h in ('476532','617d37','789242','324f27')]
    def planting(x,y,z,w,d,count):
        for i in range(count):
            a=r.uniform(-pi,pi);u=x+r.uniform(-w,w)/2;v=y+r.uniform(-d,d)/2
            l=r.uniform(.115,.32);p=V((u,v,z));q=p+V((l*cos(a),l*sin(a),r.uniform(.12,.42)))
            side=V((-sin(a),cos(a),0))*.027
            mid=(p+q)/2+V((0,0,.092))
            k.emit([p,mid+side,q,mid-side],[(0,1,2,3)],r.choice(greens))
    planting(-119.5,-164.7,5.17,33.7,1.87,26000)
    k.flush('Garden and planting',0)
    for x in [154,161,214,227]:
        for j in range(5):
            y=-158.98-j*1.3
            rod((x,y,4.05),(x,y,4.17),.24,k.gr)
            for i in range(12):
                a,beta=(i-6)*pi/12,(i-5)*pi/12
                rod((x,y,4.37+.272*sin(a)),(x,y,4.37+.272*sin(beta)),.272*cos(a),k.gold,24,.272*cos(beta))
    for x in [66]:
        rod((x,-163.4,4),(x,-163.4,7.8),.048,k.steel)
        for z,m in [(7.6,k.red),(6.41,k.ivory)]:
            rod((x,-163.4,z),(x+.085,-163.4,z),.427,m,48)
            rod((x+.086,-163.4,z),(x+.099,-163.4,z),.36,k.ivory if z>7 else mat('blue sign','24548a'),48)
        box(x+.076,-163.4,7.014,.082,1.15,.205,k.ivory)
        k.label('靠右侧道路行驶',x+.13,-163.4,7.014,1.07,.137,k.ink,-pi/2,'simhei.ttf',.003)
        k.label('30',x+.11,-163.4,7.6,.52,.42,k.ink,-pi/2,'arialbd.ttf',.006)
        k.label('↘',x+.11,-163.4,6.41,.41,.44,k.ivory,-pi/2,'simhei.ttf',.006)
    for x in range(-145,230,25):
        rod((x,-148.8,3.9),(x,-148.8,11.5),.103,k.ink,16,.056)
        rod((x,-148.8,11.2),(x,-150.8,11.88),.052,k.ink)
        box(x,-150.88,11.85,.45,.86,.11,k.ink)
    k.flush('Traffic and furniture')
    # Normalize existing surveyed mesh instances at their bases.
    def get(zone,names):
        with D.libraries.load(str(zones/(zone+'.blend')),link=False) as (src,out):
            out.objects=names
        res=[]
        for ob in out.objects:
            me=ob.data.copy();me.transform(ob.matrix_world)
            bottom=min(p.co.z for p in me.vertices)
            low=[p.co for p in me.vertices if p.co.z<bottom+.14]
            u,v,_=sum(low,V())/len(low)
            me.transform(Matrix.Translation((-u,-v,-bottom)))
            res.append(me)
        return res
    tree,=get('campus-core',['Survey · 路侧法桐 · 分枝与透光树冠.004'])
    import bmesh
    bm=bmesh.new();bm.from_mesh(tree)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,0,1.46),plane_no=(0,0,1))
    tree.materials.append(mat('limewash','dad8ce',tex='concrete_pavement_02'))
    for f in bm.faces:
        if f.calc_center_median().z<1.46:f.material_index=len(tree.materials)-1
    for f in list(bm.faces):
        if f.material_index in [0,6]:
            f.smooth=True
        elif 1<=f.material_index<=5:
            p=f.calc_center_median()
            for j in range(2):
                u=V((r.uniform(-.13,.13),r.uniform(-.13,.13),r.uniform(-.075,.075)))
                v=u.cross(V((r.uniform(-1,1),r.uniform(-1,1),1))).normalized()*.069
                q=p+u*1.55
                leaf=bm.faces.new([bm.verts.new(t) for t in (q-u,q+v,q+u,q-v)])
                leaf.material_index=r.randint(1,5)
    bm.to_mesh(tree);bm.free()
    bike=get('campus-canteens',['X5 · X4 · 停车 · blue','X5 · X4 · 停车 · mint.010'])
    yellow=bike[0].copy()

    for i,m in enumerate(yellow.materials):
        if any(w in m.name.lower() for w in ['蓝','blue','cyan']):yellow.materials[i]=k.gold
    def instance(me,x,y,z,a,s):
        o=D.objects.new('R1 · '+me.name,me);k.c.objects.link(o)
        o.location=x,y,z;o.rotation_euler.z=a;o.scale=(s,s,s)
    for y in [-159.63,-147.02]:
        for j in range(46):
            x=-145+8.47*j+r.uniform(-.45,.45)
            if y<-150 and (30<x<44 or 205<x<219 or 73<x<80):continue
            if abs(x)<12 or 223<x<240 or (y>-150 and 213<x<252) or 174<x<195:continue
            instance(tree,x,y,4,r.random()*6.28,r.uniform(.79,1.04))
            box(x,y,4.06,1.57,1.58,.045,road)
            for d in (-.76,.76):
                box(x+d,y,4.086,.065,1.58,.05,k.gr)
                box(x,y+d,4.086,1.58,.065,.05,k.gr)
            for i in range(12):
                for j in range(6):
                    if abs(i-5.5)<3 and abs(j-2.5)<2:continue
                    box(x+(i-5.5)*.116,y+(j-2.5)*.23,4.087,.017,.171,.012,k.ink)
    k.flush('Tree pits and limewash')
    # West entry forecourt extends to the edge of the service lane.
    box(232.1,-173.02,3.99,12.41,20.02,.153,brick)
    for i in range(13):
        instance(yellow,235.08+r.uniform(-.06,.06),-160.31-i*.76,4.075,r.uniform(-.21,.21),1)
    for i in range(16):
        instance(r.choice([yellow,*bike]),221.08+r.uniform(-.18,.18),-173.1-i*.794,4.02,r.uniform(-.25,.25),1)
    for i in range(12):box(226.53+i,-183.05,4.024,.989,.16,.137,k.gr)
    for i in range(18):box(226,-182.42+i,4.027,.14,.986,.134,k.gr)
    for i in range(7):box(236.4,-172.41+i,4.28,.58,.975,.449,k.gr)
    planting(236.4,-169.51,4.516,.51,6.86,3200)
    k.flush('Raised forecourt',.006)
    for x,y,count,a in [(97,-159.85,12,0),(217,-160,14,0),(197,-159.7,14,0),(174,-160,17,0),(65,-162,18,0),(-24,-162,48,0),(-73,-159.5,14,0),(240,-166,6,pi/2),(240,-174.7,10,pi/2),(234.1,-165.9,16,pi/2),(232.2,-166.4,17,pi/2),(233.16,-175.6,8,pi/2),(230.1,-167.7,15,pi/2),(240,-193,22,pi/2),(218,-147,13,0),(150,-160,26,0)]:
        for i in range(count):
            u=x-i*.79*cos(a);v=y-i*.79*sin(a)
            if abs(v+159.63)<1 and any((o.location-V((u,v,4))).length<1.24 for o in k.c.objects if o.data==tree):continue
            instance(r.choice([yellow,yellow,bike[0]] if 229<x<236 else [yellow,yellow,*bike]),u+r.uniform(-.28,.28),v+r.uniform(-.13,.13),4.06,a+pi/2+r.uniform(-.36,.36)+r.choice([0,pi]),r.uniform(.93,1.07))
    people=get('campus-canteens',['X5 · X4 · 师生 · '+suffix for suffix in ['young-woman-in-white-t-shirt.002','walking-pedestrian-man.001','realistic-young-woman-in-hoodie.003','man-in-varsity-jacket.006']])
    for i,(x,y,a) in enumerate([(243.3,-173.16,1.4),(173,-161.5,.1),(152,-161,2),(96,-176.4,1.3),(13,-161.2,2),(-13,-161.8,1),(-58,-161.4,2.1),(-119,-162.2,3),(-121,-161.9,1)]):
        instance(people[i%4],x,y,5.125 if i==0 else 4.111 if i==3 else 4.056,a,1)
    car,=get('campus-core',['X5 · X4 · 驻车 · estate.001'])
    for x,y,a in [(221,-157.22,1.57),(172,-156.45,-1.56),(43,-150,1.6),(-63,-150,-1.55),(228,-188,0)]:
        instance(car,x,y,3.95,a,r.uniform(.94,1.02))
    for j in range(9):
        instance(tree,85.6+j*5.56,-196.74+r.uniform(-1.04,1.04),5.22,r.uniform(0,6.28),r.uniform(.48,.8))
    for j in range(8):
        instance(tree,225+7*j,-122+r.uniform(-2,2),3.94,r.uniform(0,6.28),r.uniform(.68,.91))
    for x,y in [(225,-231.8),(225,-240.16),(224,-249.1),(86,-147.42)]:
        instance(tree,x,y,3.941,r.uniform(0,6.28),r.uniform(.89,1.08))
    for i in range(4):
        instance(car,233.74,-251.69+i*3.398,4.068,pi/2+r.uniform(-.06,.06),.97)
    for j in range(13):
        instance(r.choice([yellow,*bike]),60+j*.768,-174.7+r.uniform(-.23,.23),4.061,pi/2+r.uniform(-.18,.18),1)
    for j in range(14):
        instance(r.choice([yellow,*bike]),246.66+j*.819,-228.73+r.uniform(-.24,.24),4.041,1.63+r.uniform(-.35,.35),1)
    for j in range(8):
        instance(r.choice([yellow,*bike]),233.23+j*.829,-225.54+r.uniform(-.21,.21),4.061,1.63+r.uniform(-.21,.27),1)
    for x,y in [(239,-199),(239,-204),(239,-215),(236,-164),(228,-177),(159,-160),(223,-172),(227,-188),(99,-168.48),(117,-168.54),(94,-177),(122,-178),(92,-190),(124,-191),(228,-155),(237,-153),(244,-152)]:
        instance(tree,x,y,4.02,r.uniform(0,6.28),r.uniform(.8,1.14))
    for x,y in [(196,-164),(200,-164),(204,-164),(208,-164),(212,-164),(239,-199),(239,-204),(240,-213),(239,-218),(58,-161.4),(62,-161.4)]:
        box(x,y,4.252,3.98,1.21,.772,k.gr)
        planting(x,y,4.58,3.8,1.08,1300)
    # Rectified fieldstone strips from the actual planted retaining wall.
    stones=[]
    for t in (343,345):
        m=mat('fieldstone '+str(t),'978879')
        n=m.node_tree.nodes;img=n.new('ShaderNodeTexImage')
        img.image=D.images.load(str(root/'.cache/r1-input'/f'stone-{t}.jpg'));img.image.pack()
        p=next(a for a in n if a.type=='BSDF_PRINCIPLED')
        bump=next(a for a in n if a.type=='BUMP')
        bump.inputs['Distance'].default_value=.034
        m.node_tree.links.new(img.outputs[0],p.inputs[0])
        m.node_tree.links.new(img.outputs[0],bump.inputs['Height'])
        stones.append(m)
    for j in range(13):
        x=-102.5-j*34/13
        me=D.meshes.new('Rubble')
        me.from_pydata([(x-u*34/13,-163.626,4.031+.953*v) for u,v in [(0,0),(1,0),(1,1),(0,1)]],[],[[0,1,2,3]])
        uv=me.uv_layers.new()
        for i,(u,v) in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=((1-u if j%3==0 else u),v)
        me.materials.append(stones[j%2])
        k.c.objects.link(D.objects.new('R1 · Random rubble',me))
    for j in range(7800):
        p=V((r.uniform(-136.41,-102.59),r.uniform(-163.99,-163.721),5.136))
        t=r.uniform(-pi,pi)
        u=V((.16*sin(t),.16*cos(t),0))
        side=V((.009*cos(t),-.009*sin(t),0))
        mid=p+u*.52+V((0,0,r.uniform(.138,.267)))
        k.emit([p-side,p+side,mid+side,mid-side,p+u+V((0,0,.095))],[(0,1,2,3),(3,2,4)],r.choice(greens))
    k.flush('Liriope edge',0)
    for x in [-62,-70,-78,132,151]:
        box(x,-159.35,4.28,1.84,.49,.46,k.gr)
    k.flush('Hedges, benches and rubble facing',.006)
    for lib in D.libraries:
        if lib.name=='campus-assets.blend':lib.filepath='//../shared/campus-assets.blend'
    for im in D.images:
        if im.source=='FILE' and not im.packed_file and not im.library:im.pack()

