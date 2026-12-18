"""Lightweight campus cycles. +Y forward; tyres on local Z=0. Link each returned Mesh to any number of objects."""
import bpy
from mathutils import Vector
from math import pi, sin, cos, tau, hypot

def make_bikes():
    def paint(label, hexval, rough=.62, metal=.22):
        name='B4 · '+label
        m=bpy.data.materials.get(name)
        if m:return m
        m=bpy.data.materials.new(name)
        m.use_nodes=True
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        c=tuple((x/255.)**2.2 for x in bytes.fromhex(hexval))+(1.,)
        p.inputs[0].default_value=c
        p.inputs['Roughness'].default_value=rough
        p.inputs['Metallic'].default_value=metal
        m.diffuse_color=c
        return m
    tire=paint('胎面','292928',.85,0)
    rubber=paint('橡胶','353435',.74,.02)
    ink=paint('篮网与锁','33373a')
    seat=paint('坐垫','242628',.81,.015)
    rim=paint('轮圈','adb1b1',.44,.73)
    wire=paint('辐条','797a74',.53,.69)
    cream=paint('象牙白','dedbd0')
    grey=paint('灰绿烤漆','506f6c')
    blue=paint('天蓝','1599dd')
    yellow=paint('明黄','f9bc16')
    red=paint('后反光片','c34432',.34,.05)
    amber=paint('侧反光片','e49a35',.41,.1)
    col={}
    for kind,color in [('blue',blue),('yellow',yellow),('city',grey)]:
        city=kind=='city'
        frame=cream if kind=='blue' else color
        mud=color if not city else wire
        V=[]; F=[]; S=[]; ML=[]; MI=[]
        def part(v,f,m,s=False):
            if m not in ML:ML.append(m)
            off=len(V)
            V.extend(v)
            for k in f:F.append(tuple(off+i for i in k));S.append(s);MI.append(ML.index(m))
        def rod(a,b,r,m,n=6,r1=None):
            A=Vector(a);B=Vector(b)
            T=(B-A).normalized(); U=T.orthogonal().normalized(); W=T.cross(U)
            verts=[p+R*(U*cos(i*tau/n)+W*sin(i*tau/n)) for p,R in [(A,r),(B,r1 or r)] for i in range(n)]
            part(verts,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],m,True)
            part([*reversed(verts[:n]),*verts[n:]],[tuple(range(n)),tuple(range(n,n*2))],m)
        def line(pts,r,m,n=6):
            for a,b in zip(pts,pts[1:]):rod(a,b,r,m,n)
        def box(x,y,z,w,d,h,m):
            v=[(x+i*w*.5,y+j*d*.5,z+k*h*.5) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            part(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
        def ring(y,z,R,x,r,m,k=36,n=6,start=0,end=tau):
            v=[]
            for i in range(k+1):
                a=start+(end-start)*i/k
                for j in range(n):
                    rad=R+r*cos(j*tau/n)
                    v.append((x+r*sin(j*tau/n),y+rad*cos(a),z+rad*sin(a)))
            part(v,[(i*n+j,n*(i+1)+j,n*(i+1)+(j+1)%n,n*i+(j+1)%n) for i in range(k) for j in range(n)],m,True)
        def oval(x,y,z,w,d,h,m,k=12):
            v=[]
            for i in range(7):
                a=-pi/2+.001+i*(pi-.002)/6
                for j in range(k):
                    b=j*tau/k
                    v.append((x+w*cos(b)*cos(a),y+d*sin(b)*cos(a),z+h*sin(a)))
            part(v,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(6) for j in range(k)],m,True)
        R=.333 if city else .318
        wheel=.535 if city else .521
        for sg in [-1,1]:
            y=sg*wheel
            ring(y,R,R-.022,0,.022,tire,44,8)
            ring(y,R,R-.049,0,.011,rim if city else color,40)
            rod((-.07,y,R),(.07,y,R),.024 if city else .032,wire,10)
            for i in range(20):
                a=tau*i/20
                rod((.029*(-1)**i,y+.016*cos(a+1.1),R+.016*sin(a+1.1)),(0,y+(R-.052)*cos(a),R+(R-.052)*sin(a)),.0017,wire,4)
            box(0,y-.17,R,.016,.069,.019,amber)
            # Formed sheet fenders leave breathing room around the tyre.
            start,end=(.73,3.54) if sg>0 else (.14,3.10)
            ring(y,R,R+.016,0,.021,mud,24,6,start,end)
            for side in [-1,1]:
                a=2.93 if sg<0 else 3.16
                rod((.04*side,y,R),(.018*side,y+(R+.023)*cos(a),R+(R+.023)*sin(a)),.0036,wire)
                rod((side*.052,y,R),(side*.065,y,R),.017,ink)
            if sg<0:
                box(0,y-R-.034,R+.035,.049,.017,.047,red)
                # rear hoop lock, reader and crossbar
                box(0,y+.093,R+R+.055,.112,.102,.063,ink)
                box(0,y+.092,R+R+.09,.045,.054,.008,cream)
                box(0,y+.092,R+R+.095,.031,.036,.004,ink)
                for side in (-1,1):rod((side*.042,y+.076,2*R+.058),(side*.042,y+.046,2*R-.056),.012,rubber)
        # seat stays, chain stays, curved fork
        bb=(0,-.092,.288)
        for side in (-1,1):
            p=(.048*side,-wheel,R)
            rod(p,(.035*side,-.092,.288),.013,frame)
            rod(p,(.018*side,-.221,.693),.012,frame)
            line([(.047*side,wheel,R),(.046*side,.458,.447),(.032*side,.393,.665),(0,.38,.688)],.017,mud,8)
            rod((.068*side,-wheel,R),(.079*side,-wheel,R),.014,wire)
        rod(bb,(0,-.239,.75),.026,frame,10)
        rod((0,-.237,.745),(0,-.275,.86),.016,rim,10)
        rod((0,-.224,.703),(0,-.241,.756),.029,ink,10)
        rod((0,.399,.635),(0,.33,.87),.031,color,10)
        rod((0,.331,.865),(0,.303,.985),.017,rim,10)
        if city:
            rod(bb,(0,.39,.676),.024,frame,9)
            rod((0,-.19,.619),(0,.354,.775),.018,frame,8)
            # luggage rack
            for side in (-1,1):
                rod((side*.049,-wheel,R),(side*.069,-.671,.737),.008,wire)
                rod((side*.067,-.72,.737),(side*.019,-.228,.699),.008,wire)
            for j in range(6):rod((-.066,-.713+j*.052,.731-j*.004),(.066,-.713+j*.052,.731-j*.004),.006,wire)
        else:
            line([bb,(0,.029,.354),(0,.161,.434),(0,.374,.728)],.037,frame,10)
            rod((0,.151,.421),(0,.237,.539),.039,color,10)
            rod((0,-.129,.403),(0,.094,.393),.022,color,8)
            rod((0,-.187,.589),(0,-.209,.656),.028,color,8)
        # Saddle and support
        oval(0,-.296,.878,.094,.094,.037,seat,16)
        oval(0,-.212,.875,.053,.101,.027,seat)
        rod((0,-.334,.85),(0,-.177,.853),.009,wire)
        # Head tube, handlebar and brake cable loops
        rod((0,.301,.984),(0,.335,1.013),.019,ink)
        for sg in (-1,1):
            line([(0,.334,1.014),(.127*sg,.326,1.018),(.179*sg,.294,1.041),(.279*sg,.22,1.064)],.012,wire,8)
            rod((.184*sg,.291,1.042),(.277*sg,.221,1.065),.019,rubber,8)
            rod((.155*sg,.313,1.03),(.26*sg,.27,1.021),.007,ink)
            line([(.155*sg,.312,1.033),(.19*sg,.365,.977),(.124*sg,.375,.794),(.023*sg,.374,.712)],.0036,ink,5)
        oval(-.148,.309,1.051,.026,.026,.02,ink)
        box(0,.404,.745,.069,.058,.062,ink)
        box(0,.436,.745,.055,.009,.046,cream)
        # perforated wire basket
        if not city:
            def corner(i,t):
                return ((.147+.032*t)*(-1 if i in [0,3] else 1),.556+(.103+.032*t)*(-1 if i<2 else 1),.752+.207*t)
            for j in range(4):
                line([(0,.368,.756),corner(j,0)],.008,ink)
                for t in [0,.35,.69,1]:
                    rod(corner(j,t),corner((j+1)%4,t),.006 if t==1 else .0038,ink,5)
                for k in range(8):
                    def post(t):return Vector(corner(j,t)).lerp(Vector(corner((j+1)%4,t)),k/8)
                    rod(post(0),post(1),.003,ink,5)
            box(0,.556,.751,.293,.209,.015,ink)
            box(0,.683,.889,.122,.022,.069,color)
            box(0,.699,.89,.087,.004,.019,cream)
        # Drivetrain, offset crank and pedals, kickstand
        rod((-.079,-.092,.288),(.079,-.092,.288),.036,wire,10)
        ring(-.092,.288,.082,.062,.011,ink,20)
        for i in range(5):
            a=i*tau/5
            rod((.062,-.092,.288),(.062,-.092+.081*cos(a),.288+.081*sin(a)),.008,wire)
        for sg in [-1,1]:
            rod((.06,-wheel,R+sg*.029),(.06,-.092,.288+sg*.081),.006,ink)
            p=(.081*sg,-.092+.066*sg,.288+.133*sg)
            rod((.081*sg,-.092,.288),p,.012,wire)
            box(.126*sg,p[1],p[2],.099,.072,.027,ink)
            box(.126*sg,p[1]-.037,p[2],.058,.005,.013,amber)
        if not city:
            rod((.062,-wheel,R+.031),(.062,-.092,.356),.021,color)
        rod((-.041,-.304,.312),(-.167,-.443,.014),.009,wire)
        box(-.168,-.44,.009,.039,.064,.018,ink)
        me=bpy.data.meshes.new('B4 · '+dict(blue='蓝白共享单车',yellow='明黄共享单车',city='城市通勤车')[kind])
        me.from_pydata(V,[],F)
        for m in ML:me.materials.append(m)
        me.polygons.foreach_set('material_index',MI)
        me.polygons.foreach_set('use_smooth',S)
        me.update()
        col[kind]=me
    return col

