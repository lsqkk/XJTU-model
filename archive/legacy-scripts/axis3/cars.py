"""Lightweight procedural campus vehicles. Local nose +Y, Z=0 contact plane."""
import bpy, bmesh
from math import sin,cos,tau,sqrt,pi
from mathutils import Vector

def make_cars():
    out={}
    materials=[]
    def mat(n,c,r=.5,m=.03):
        name='C4 '+n
        a=bpy.data.materials.get(name) or bpy.data.materials.new(name)
        a.use_nodes=True
        p=next(v for v in a.node_tree.nodes if v.type=='BSDF_PRINCIPLED')
        a.diffuse_color=p.inputs[0].default_value=(*[(i/255)**2.2 for i in bytes.fromhex(c)],1)
        p.inputs['Roughness'].default_value=r
        p.inputs['Metallic'].default_value=m
        materials.append(a)
        return len(materials)-1
    tire=mat('橡胶','252528',.82)
    windows=mat('侧窗','263845',.235,.48)
    alum=mat('拉丝铝','a1a09e',.39,.74)
    black=mat('饰条','15191b',.53)
    lamp=mat('前灯','d2d8d6',.21,.35)
    rear=mat('尾灯','ad2122',.28,.24)
    plate=mat('号牌','215593')
    ev=mat('新能源牌','6aad83')
    dust=mat('底边积尘','494743',.77)
    def add(v,f,m):
        k=len(V);V.extend(v)
        for i,face in enumerate(f):
            F.append(tuple(k+j for j in face))
            M.append(m[i] if type(m)==list else m)
    def join(a,b,m,caps=False):
        n=len(a)
        faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        if caps:faces.extend([tuple(range(n)),tuple(range(n,n*2))])
        add(a+b,faces,m)
    def box(x,y,z,w,d,h,m):
        join(*[[(x+i*w/2,y+j*d/2,Z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for Z in (z-h/2,z+h/2)],m,True)
    def bar(a,b,r,m,n=6):
        q=(Vector(b)-Vector(a)).to_track_quat('Z','Y')
        join(*[[Vector(p)+q@Vector((r*cos(t*tau/n),r*sin(t*tau/n),0)) for t in range(n)] for p in (a,b)],m,True)
    for name,col,L,W,H,R,back in [('saloon','e0ded7',4.71,1.81,1.47,.317,-1.06),('compact','4c606e',4.16,1.758,1.49,.306,-1.51),('SUV','edeae1',4.66,1.885,1.743,.354,-1.82),('estate','999996',4.54,1.825,1.61,.334,-1.746),('fastback','292c31',4.85,1.874,1.457,.322,-1.25),('crossover','74413e',4.36,1.82,1.654,.342,-1.562)]:
        V=[];F=[];M=[]
        paint=mat(name,col,.347,.334)
        w=W*.5;l=L*.5;belt=.895+(H-1.45)*.64
        tracks=(-L*.298,L*.303)
        ys=sorted(set([-l,-l+.055,-l+.19,-l+.34,l,l-.06,l-.19,l-.37,0]+[t+s*(R+.065) for t in tracks for s in (-1,1)]+[t+(R+.046)*cos(tau*i/28) for t in tracks for i in range(15)]))
        def body(y):
            k=min(abs(y-t) for t in tracks)
            arc=sqrt(max(0,(R+.046)**2-k*k))
            z=R+arc if k<=R+.046001 else .168
            r=w-.118*max(0,1-(l-abs(y))/.35)**2
            b=belt-.136*max(0,(y-l+.925)/.925)**1.7+.047*(-y/l)
            return [(s*x,y,h) for s in (1,-1) for x,h in ([(r-.058,z),(r-.007,z+.03),(r,(b+z)*.5),(r-.015,b-.074),(r-.048,b-.017),(r*.7,b+.019)] if s==1 else [(r*.7,b+.019),(r-.048,b-.017),(r-.015,b-.074),(r,(b+z)*.5),(r-.007,z+.03),(r-.058,z)])]
        for a,b in zip(ys,ys[1:]):
            join(body(a),body(b),[dust,paint,paint,paint,paint,paint,paint,paint,paint,paint,dust,black])
        for s in (-1,1):
            add(body(s*l),[tuple(range(12))],paint)
        # curved roof, glass panels and pillars
        start=back-(.29 if back< -1.45 else .82)
        front=.49 if H<1.55 else .65
        end=front+(.935 if H<1.55 else .707)
        def cab(y):
            k=min(1,(y-start)/(back-start),(end-y)/(end-front))
            z=belt+.025-.046*y/l
            h=z+(H-z)*k-.03*(y/l)**2
            x=w-.067
            return [(s*r,y,v) for s in (1,-1) for r,v in ([(x,z-.052),(x-.111*k,h-.07*k),(x-.171*k,h-.022*k),(x*.49,h)] if s==1 else [(x*.49,h),(x-.171*k,h-.022*k),(x-.111*k,h-.07*k),(x,z-.052)])]
        seq=[start,start+.13,back-.06,back,back+.088,-.404,-.31,front-.067,front,end-.10,end]
        for i,(a,b) in enumerate(zip(seq,seq[1:])):
            side=[paint,windows,paint,paint,windows,black,windows,paint,windows,paint][i]
            top=windows if i in (1,8) else paint
            join(cab(a),cab(b),[side,paint,top,top,top,paint,side,black])
            for s in (-1,1):
                p=0 if s==1 else -1
                q=1 if s==1 else -2
                bar(cab(a)[p],cab(b)[p],.013,alum)
                bar(cab(a)[q],cab(b)[q],.019,paint)
        for s in (-1,1):
            if H>1.57:bar((s*.57,back+.1,H+.013),(s*.57,front-.033,H+.013),.024,alum)
            for y in (-.366,-1.22,1.016):
                bar((s*(w-.01),y,belt-.096),(s*w,y,.286),.005,dust)
            for y in (-1.02,-.201):
                box(s*w,y,belt-.097,.042,.173,.038,alum)
            box(s*(w-.014),0,.233,.052,L*.379,.081,black)
            bar((s*(w-.069),.839,belt+.035),(s*(w+.052),.839,belt+.109),.035,black)
            bar((s*(w+.002),.838,belt+.125),(s*(w+.141),.838,belt+.125),.066,paint,10)
            box(s*(w+.072),.776,belt+.115,.124,.015,.069,windows)
            for t in tracks:
                def ring(d,r):
                    return [(s*(w+d),t+r*cos(i*tau/32),R+r*sin(i*tau/32)) for i in range(32)]
                rr=[(-.209,R-.024),(-.187,R),(-.033,R),(-.003,R-.026),(-.007,R*.671),(-.038,R*.65)]
                for a,b in zip(rr,rr[1:]):join(ring(*a),ring(*b),tire)
                join(ring(-.038,R*.646),ring(-.006,R*.68),alum)
                bar((s*(w-.083),t,R),(s*(w-.035),t,R),R*.649,black,28)
                bar((s*(w-.035),t,R),(s*w,t,R),.057,alum,16)
                for i in range(9):
                    a=i*tau/9
                    bar((s*(w-.008),t,R),(s*(w-.017),t+R*.661*cos(a),R+R*.661*sin(a)),.017,alum)
            for direction in (-1,1):
                z=belt-(.245 if direction>0 else .106)
                y=direction*l
                box(s*.605,y,z,.383,.036,.106,lamp if direction>0 else rear)
                bar((s*.767,y,z),(s*(w-.029),y-.238*direction,z+.054),.054,lamp if direction>0 else rear)
                box(s*.593,y,.317,.214,.024,.062,black)
            box(0,s*l,.408,.95,.03,.207,black if s==1 else paint)
            box(0,s*(l+.021),.437,.442,.018,.14,ev if name=='crossover' else plate)
            box(0,s*l,.226,1.482,.042,.076,dust)
        box(0,l,belt-.249,.81,.04,.129,black)
        for i in (-1,0,1):box(0,l+.022,belt-.245+.037*i,.783,.008,.009,alum)
        box(0,-l,belt-.082,.97,.029,.029,alum)
        me=bpy.data.meshes.new('C4 '+name)
        me.from_pydata(V,[],F)
        used=sorted(set(M))
        for i in used:me.materials.append(materials[i])
        me.polygons.foreach_set('material_index',[used.index(i) for i in M])
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        me.update()
        out[name]=me
    return out

