"""Original procedural campus e-bikes. Metres, right-handed, +Y forward.
Each return value is one shared Mesh. No object creation, imports or operators.
"""
import bpy
from math import sin, cos, tau, pi, copysign
from mathutils import Vector

def make_scooters():
    mats = []
    def finish(name, colour, rough=.54, metallic=.0, worn=False):
        m = bpy.data.materials.new('S4 · '+name)
        mats.append(m)
        c = tuple((v / 255)**2.2 for v in bytes.fromhex(colour))+(1,)
        m.diffuse_color = c
        m.use_nodes=True
        t=m.node_tree
        p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        p.inputs[0].default_value=c
        p.inputs['Roughness'].default_value=rough
        p.inputs['Metallic'].default_value=metallic
        if worn:
            a=t.nodes.new('ShaderNodeTexNoise');a.location=(-740,250)
            a.inputs['Scale'].default_value=17
            a.inputs['Detail'].default_value=5
            r=t.nodes.new('ShaderNodeValToRGB');r.location=(-470,330)
            for u,k,f in zip(r.color_ramp.elements,[.32,.68],[.69,1.08]):
                u.position=k
                u.color=tuple(v*f for v in c[:3])+(1,)
            t.links.new(a.outputs[0],r.inputs[0])
            t.links.new(r.outputs[0],p.inputs[0])
            bump=t.nodes.new('ShaderNodeBump');bump.location=(-485,0)
            bump.inputs['Strength'].default_value=.16
            bump.inputs['Distance'].default_value=.0009
            t.links.new(a.outputs[0],bump.inputs['Height'])
            t.links.new(bump.outputs[0],p.inputs['Normal'])
        return len(mats)-1
    tyre=finish('磨旧胎面','272728',.83,0,True)
    black=finish('哑黑护罩','333337',.61,.07,True)
    leather=finish('座面','3c3532',.62,0,True)
    chrome=finish('镀铬','b7b9b7',.34,.8)
    metal=finish('铸铝','727373',.52,.65)
    yellow=finish('转向灯','dc8c31',.27,.26)
    lamp=finish('灯罩','ece6cf',.28,.26)
    tail=finish('后灯','b82722',.33,.26)
    paint=[finish('车漆 '+n,c,.39,.19,True) for n,c in [('薄荷','77afa5'),('枣红','a33a39'),('象牙','e2d8c5')]]
    quilt=finish('防风被','485671',.87,0,True)
    piping=finish('防风滚边','97a0a6',.72)
    plate=finish('车牌','59836f',.58)
    def bike(k):
        key=['mint','red','quilt'][k]; big=k==1
        name='S4 · '+key
        if bpy.data.meshes.get(name):return bpy.data.meshes[name]
        v=[];f=[];idx=[];smooth=[]
        def face(row,m,sm=True):
            f.append(row);idx.append(m);smooth.append(sm)
        def surface(rings,m,closed=False,cap=True,sm=True):
            n=len(rings[0]);off=len(v)
            for ring in rings:v.extend(ring)
            for j in range(len(rings)-int(not closed)):
                a=off+j*n;b=off+((j+1)%len(rings))*n
                for i in range(n):
                    x=(i+1)%n
                    face((a+i,a+x,b+x,b+i),m,sm)
            if cap and not closed:
                face(tuple(range(off+n-1,off-1,-1)),m,False)
                face(tuple(range(len(v)-n,len(v))),m,False)
        def rod(A,B,r,m,n=7,end=None):
            a=Vector(A);b=Vector(B);d=(b-a).normalized()
            x=d.orthogonal().normalized();y=d.cross(x)
            surface([[p+R*(x*cos(i*tau/n)+y*sin(i*tau/n)) for i in range(n)] for p,R in [(a,r),(b,end or r)]],m)
        def path(points,r,m,n=6):
            for a,b in zip(points,points[1:]):rod(a,b,r,m,n)
        def ring(x,y,z,w,d,p=.48,n=16):
            def e(q):return copysign(abs(q)**p,q)
            return [(x+w*e(cos(i*tau/n)),y+d*e(sin(i*tau/n)),z) for i in range(n)]
        def mould(rows,m,p=.48,n=16):
            surface([ring(x,y,z,w,d,p,n) for z,y,w,d,x in rows],m)
        def cushion(x,y,z,w,d,h,m,p=.46,n=16):
            mould([(z+h*a,y,w*r,d*r,x) for a,r in [(-1,.78),(-.65,.975),(.42,1),(.9,.91),(1,.71)]],m,p,n)
        colour=paint[k]
        R=.237 if big else .213
        Y=.58 if big else .53
        # Tires, alloy rims, fork stanchions, front disc and rear hub motor.
        for sg in [-1,1]:
            y=sg*Y
            def radial(x,r,t):return (x,y+r*cos(t),R+r*sin(t))
            def revolve(profile,m,n=28):
                surface([[radial(x,r,tau*i/n) for i in range(n)] for x,r in profile],m,True,False)
            tr=.051 if big else .044
            revolve([(tr*cos(a),R-tr+tr*sin(a)) for a in [tau*i/8 for i in range(8)]],tyre)
            r=R-1.94*tr
            revolve([(-.031,r-.007),(-.026,r+.012),(.026,r+.012),(.031,r-.007)],chrome)
            for j in range(6):
                a=tau*j/6
                rod(radial(0,.03,a),radial(0,r,a+.29),.014,metal,5,.01)
            rod((-.062,y,R),(.062,y,R),.088 if sg<0 else .034,metal,18)
            rod((.035,y,R),(.042,y,R),.086 if sg>0 else .074,chrome,20)
            if sg>0:
                for j in range(10):
                    a=tau*j/10
                    rod(radial(.042,.071,a),radial(.044,.071,a),.007,black,5)
            for sign in [-1,1]:
                x=sign*.076
                rod((x,y,R),(x+sign*.016,y,R),.015,chrome)
                if sg==1:
                    rod((x,y-.002,R-.012),(x,y-.047,.479),.026,metal)
                    rod((x,y-.047,.479),(x,y-.091,.647),.016,chrome)
                else:
                    rod((x,y,R),(x,-.226,.277),.033,black)
                    rod((x,y,R),(x,-.435,.533),.022,chrome)
                    for i in range(7):
                        z=R+.057+.023*i
                        t=(z-R)/(.533-R)
                        yc=y+(-.435-y)*t
                        rod((x,yc,z),(x,yc+.004,z+.012),.027,black)
            # Curved sheet fenders, rolled edges
            profile=[(-.064,.001),(-.056,.019),(-.032,.034),(.032,.034),(.056,.019),(.064,.001),(.059,0),(.025,.022),(-.025,.022),(-.059,0)]
            surface([[radial(x,R+dr,.64+2.29*j/14) for x,dr in profile] for j in range(15)],colour if sg>0 else black)
        # Floorboard with rubber tread, battery cover and rear fairing
        cushion(0,.023,.216,.17,.358,.05,black)
        cushion(0,.065,.261,.159,.265,.019,colour)
        cushion(0,.086,.282,.149,.237,.009,black)
        for j in range(7):
            rod((-.135,.034*j-.056,.293),(.135,.034*j-.056,.293),.0042,tyre,5)
        mould([(.238,-.222,.124,.103,0),(.293,-.235,.163,.116,0),(.433,-.279,.169,.141,0),(.529,-.375,.194,.246,0),(.597,-.411,.206,.305,0),(.647,-.408,.199,.31,0),(.685,-.367,.173,.263,0)],colour)
        cushion(0,-.362,.665,.187,.31,.024,black)
        cushion(0,-.36,.693,.181,.301,.015,metal)
        cushion(0,-.355,.725,.186,.307,.052,leather)
        cushion(0,-.69,.584,.138,.045,.034,tail)
        cushion(0,-.739,.48,.089,.012,.052,plate,.23,8)
        rod((0,-.71,.56),(0,-.736,.485),.016,black)
        for s in [-1,1]:
            rod((.14*s,-.686,.574),(.177*s,-.687,.576),.023,yellow)
            rod((s*.191,-.513,.582),(s*.187,-.276,.55),.007,chrome)
            rod((s*.115,-.195,.27),(s*.19,-.195,.27),.019,chrome)
            rod((s*.19,-.195,.27),(s*.23,-.195,.27),.02,black)
        # Kickstand and brushed kick plate
        rod((-.115,-.207,.208),(-.244,-.247,.012),.012,metal)
        rod((-.252,-.271,.011),(-.241,-.226,.011),.011,black)
        # Front shield with contrasting inset and swept stem
        mould([(.234,.303,.122,.067,0),(.319,.318,.153,.085,0),(.602,.365,.19,.087,0),(.724,.37,.201,.093,0),(.79,.357,.164,.084,0),(.837,.348,.087,.061,0)],colour)
        mould([(.328,.251,.127,.025,0),(.68,.29,.174,.032,0),(.78,.29,.141,.024,0)],black)
        rod((0,.448,.575),(0,.33,1.017),.04,chrome,10)
        cushion(0,.437,.674,.085,.037,.071,black,.76)
        for s in [-1,1]:
            path([(0,.336,.999),(s*.174,.301,1.031),(s*.27,.253,1.025)],.0145,chrome)
            rod((s*.214,.278,1.028),(s*.329,.222,1.02),.021,black)
            rod((s*.201,.293,1.021),(s*.312,.289,.991),.008,metal)
            cushion(s*.202,.289,1.026,.025,.033,.026,black,n=8)
            path([(s*.171,.309,1.026),(s*.236,.342,1.188),(s*.28,.336,1.215)],.007,chrome)
            cushion(s*.284,.337,1.223,.062,.022,.038,black,.79,10)
            cushion(s*.284,.317,1.224,.054,.005,.032,chrome,.79,10)
            cushion(s*.142,.394,.985,.033,.034,.019,yellow,n=8)
        cushion(0,.348,.987,.153,.086,.074,colour,.65)
        cushion(0,.291,1.04,.076,.055,.014,black)
        rod((0,.423,.991),(0,.454,.991),.074,chrome,20)
        rod((0,.454,.991),(0,.466,.991),.063,lamp,20,.058)
        if big:
            for s in (-1,1):
                path([(s*.138,-.493,.621),(s*.147,-.746,.735),(s*.09,-.833,.733)],.015,chrome)
            cushion(0,-.746,.759,.177,.16,.027,black)
            cushion(0,-.752,.834,.193,.171,.082,colour)
            cushion(0,-.752,.881,.204,.177,.02,black)
            cushion(0,-.752,.927,.204,.177,.049,colour)
            cushion(0,-.928,.902,.153,.009,.018,tail)
            cushion(0,-.579,.888,.143,.017,.066,leather)
            # Side stand guard
            for s in [-1,1]:
                path([(s*.17,.303,.31),(s*.214,.359,.71),(s*.175,.4,.77)],.011,chrome)
        else:
            # Tapered wire basket with nested hoops
            cushion(0,.601,.643,.166,.127,.012,black,n=12)
            hoops=[ring(0,.601,.65+.196*t,.166+.028*t,.122+.024*t,.39,20) for t in [0,.27,.57,1]]
            for i,h in enumerate(hoops):path(h+h[:1],.006 if i==3 else .003,black,4)
            for pt,end in zip(hoops[0],hoops[-1]):rod(pt,end,.0034,black,4)
            for s in [-1,1]:
                rod((s*.072,.389,.656),(s*.072,.64,.637),.009,metal)
            cushion(0,.744,.773,.052,.005,.034,metal if k==0 else black,n=8)
        if k==2:
            # Quilted wind apron, irregular folds, sleeve covers
            rows=[]
            for j in range(18):
                t=j/17
                row=[]
                for i in range(17):
                    a=(i-8)/8
                    x=a*(.264+.057*t)
                    y=.298-.204*abs(a)**2-.241*(1-t)**4+.014*sin(14*a+t)+.013*sin(21*t)
                    z=.237+.793*t+.031*sin(a*8)*(1-t)
                    row.append((x,y,z))
                rows.append(row)
            for j in range(17):
                for i in range(16):
                    b=len(v);v.extend([rows[j][i],rows[j+1][i],rows[j+1][i+1],rows[j][i+1]])
                    face((b,b+1,b+2,b+3),quilt)
            for j in [0,17]:path(rows[j],.007,piping)
            for i in [0,-1]:path([r[i] for r in rows],.006,piping)
            for s in [-1,1]:
                rod((s*.249,.295,1.022),(s*.267,.064,1.002),.064,quilt,10,.089)
                rod((s*.267,.078,1.002),(s*.267,.066,1.002),.091,piping,10)
                rod((s*.267,.066,1.002),(s*.267,.061,1.002),.074,black,10)
        me=bpy.data.meshes.new(name)
        me.from_pydata(v,[],f)
        for m in mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',idx)
        me.polygons.foreach_set('use_smooth',smooth)
        me.update()
        return me
    return {key:bike(i) for i,key in enumerate(('mint','red','quilt'))}
