"""East 21 lobby, south courtyard entrance and a reusable dual vending cabinet."""
from fabric import *
from inscriptions import school
from mathutils import Matrix

def vending(k):
    box,rod=k.box,k.rod
    # Coordinates local to the base. Axis -X points toward the customer.
    grey=mat('powder coat','e2e3e2',.44,metal=.19)
    green=mat('payment panel','178958',.46)
    products=[k.gold,k.red,k.ivory,green,mat('bottle','4c7996',.31)]
    box(.03,0,1,.718,1.299,1.95,grey)
    box(-.345,0,1.852,.068,1.283,.246,k.red)
    box(.032,0,1.844,.715,1.318,.26,k.red)
    k.label('24  自动售货机',-.399,0,1.852,.848,.119,k.ivory,pi/2,'msyhbd.ttc',.006)
    for d in [-1,1]:
        y=.338*d
        box(-.336,y,.975,.056,.502,1.47,k.ink)
        for j in range(6):
            z=.396+j*.205
            box(-.38,y,z,.109,.475,.018,k.steel)
            for h in range(5):
                u=y+(h-2)*.09
                m=r.choice(products)
                rod((-.389,u,z+.014),(-.389,u,z+.142),.035,m)
                rod((-.389,u,z+.142),(-.389,u,z+.166),.02,k.ivory)
        box(-.393,y,.271,.076,.467,.13,k.ink)
        for i in [-1,1]:box(-.425,y+i*.244,.973,.067,.03,1.49,grey)
        box(-.449,y+d*.182,1.405,.078,.117,.251,k.ink)
        box(-.493,y+d*.182,1.416,.012,.097,.119,products[-1])
        box(-.448,y-d*.169,1.196,.023,.103,.254,green)
        box(-.464,y-d*.169,1.213,.011,.084,.092,k.ivory)
        for j in range(4):box(-.369,y,.091+j*.024,.036,.481,.008,k.ink)
    for j in range(4):rod((-.43,0,1.104+j*.149),(-.45,0,1.104+j*.149),.048,k.red,24)
    glass=mat('cabinet glass','bdd4db',.105)
    bs=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value=.129
    for d in [-1,1]:box(-.438,.338*d,.999,.006,.459,1.378,glass)
    body=k.flush('East 21 · dual vending machine',.003)
    pivot=D.objects.new('east21-vending-01',None)
    k.c.objects.link(pivot);pivot.empty_display_size=.18
    for ob in list(k.c.objects):
        if ob!=pivot:ob.parent=pivot
    pivot.location=(242.41,-236.72,4.576)
    pivot['asset_id']='east21-vending-01'
    pivot['role']='vending_machine'
    point=D.objects.new('east21-vending-01-interaction',None);point.parent=pivot
    point.empty_display_type='ARROWS';point.empty_display_size=.21
    point.location=(-1.17,0,.04)
    k.c.objects.link(point)

def entrance(k):
    box,rod=k.box,k.rod
    tile=mat('ivory mosaic','eeebe4',tile=(.067,.067,.0035,0,(1,2)))
    warm=mat('oak','8d4835',tile=(.166,.98,.002,0,(0,1)))
    red=mat('wall red','b54c35',.51)
    pale=mat('porcelain floor','cac6bb',tile=(.64,.64,.003,0,(0,1)))
    # West front looking east. Left is north. Curvature is opposite East 2.
    def slab(u,v,z,w,d,h,m):box(245-v,-242.68-u,z,d,w,h,m)
    def pos(t,z,R=4.02):return (242.98+R*(1-cos(t)),-240.16+R*sin(t),z)
    def arc(z,h,m,depth=.19):
        for j in range(30):
            t=(j+.5)*.048
            box(*pos(t,z),.196,depth,h,m,pi/2-t)
    for i in range(8):
        z=11.95+i*2.955
        slab(2.886,1.44,z-1.429,6.39,1.16,1.725,tile)
        slab(-1.41,1.438,z-1.429,2.228,1.158,1.725,tile)
        arc(z-1.429,1.725,tile)
        arc(z,1.242,k.gl[2])
        for j in range(8):
            t=.202*j
            box(*pos(t,z),.058,.29,1.255,k.steel,pi/2-t)
        for u,w in [(2.89,5.34),(-1.41,2.22)]:
            k.window(243.13,-242.68-u,z,w,1.221,k.steel,round(w/.85),pi/2)
        for u in [0,5.85]:slab(u,1.4,z,.466,1.223,1.375,tile)
    for u in [0,5.77,-6.14]:slab(u,1.26,7.09,.63,1.64,5.14,tile)
    slab(0,1.35,9.385,.54,1.38,1.314,tile)
    slab(5.93,1.128,19.16,.62,1.7,29.69,tile)
    for j in range(7):
        slab(-1.92+j*1.209,2.076,8.547,1.2,1.153,1.471,k.gold)
    for j in range(32):
        t=.045*(j+.5)
        box(242.348+4.654*(1-cos(t))+.56*cos(t),-240.16+4.094*sin(t),8.547,.212,1.13,1.471,k.gold,pi/2-t)
    # Conform the calligraphic strokes to the actual curved fascia.
    for v,m in [(.084,k.ink),(.155,k.ivory)]:
        school(k,0,0,0,4.291,1.029,m,0,.039)
        obj=list(k.c.objects)[-1]
        b.context.view_layer.update()
        me=D.meshes.new_from_object(obj.evaluated_get(b.context.evaluated_depsgraph_get()))
        for p in me.vertices:
            u,z,d=p.co
            a=min(0,u-1.18)/4.654
            p.co=(242.348+4.654*(1-cos(a))-(v+d)*cos(a),-240.16-(4.654+v+d)*sin(a)-max(0,u-1.18),8.547+z)
        D.objects.remove(obj,do_unlink=True)
        ob=D.objects.new('R1 · East 21 · 毛体',me);k.c.objects.link(ob)
    for i,ch in enumerate('仲英书院'):
        for x,m in [(242.291,k.ink),(242.209,k.ivory)]:k.label(ch,x,-243.92-1.294*i,8.55,.844,.794,m,pi/2,'msyhbd.ttc',.043)
    for i in range(4):
        a=i*pi/2
        for d in [-1,1]:
            mid=V((242.19,-242.68,8.55))
            box(*mid,.127,.096,.545,k.red)
            k.v[-8:]=[mid+Matrix.Rotation(a,3,'X')@(Matrix.Rotation(d*.769,3,'X')@(p-mid)+V((0,-d*.194,.328))) for p in k.v[-8:]]
    slab(-.12,1.038,4.259,13.44,6.294,.619,pale)
    for i in range(3):slab(.066,4.37+i*.351,4.292-i*.084,11.76,.36,.534-i*.168,k.gr)
    for u in [5.42,6.61]:
        for x in range(5):rod((241.3-x*.87,-242.68-u,4.04),(241.3-x*.87,-242.68-u,5.421-.12*x),.029,k.steel)
        for h in [.0,.47]:rod((241.29,-242.68-u,5.422-h),(237.79,-242.68-u,4.94-h),.041,k.steel)
    k.flush('East 21 · mirrored corner canopy and three risers')
    # Hall with double glazing, ceiling bands, reception and reading corner.
    slab(0,.226,7.845,11.86,4.29,.115,k.ivory)
    slab(0,-1.94,6.161,12,.119,3.26,k.ivory)
    light=mat('ceiling disc','fef5dc')
    bs=next(n for n in light.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Emission Color'].default_value=(1,.935,.839,1);bs.inputs['Emission Strength'].default_value=6
    for u in [-4.63,-1.56,1.55,4.58]:
        slab(u,-.17,7.47,.436,3.43,.525,warm)
        for x in [243.95,245.91]:
            rod((x,-242.68-u,7.168),(x,-242.68-u,7.21),.178,light,24)
    for u in [-5.31,5.45]:
        slab(u,0,6.157,.121,4.11,3.155,red if u<0 else k.ivory)
        slab(u,0,5.09,.168,4.12,1.131,warm)
    for u in [-3.24]:
        k.window(243.73,-242.68-u,6.01,4.62,2.86,k.steel,5,pi/2)
    for u,w in [(.868,1.16),(5.149,.636)]:k.window(243.73,-242.68-u,6.01,w,2.8,k.steel,2,pi/2)
    # Leave a real clear opening, include sidelight glass, closers and push rails.
    for u in [1.54,2.64,3.74,4.82]:
        slab(u,1.426,6.051,.075,.19,2.948,k.ivory)
    for u in [1.841,4.518]:
        slab(u,1.47,5.94,.571,.036,2.623,k.gl[3])
        slab(u,1.449,5.773,.606,.091,.057,k.red)
    for u in [2.414,3.94]:
        rod((243.29,-242.68-u,5.13),(243.29,-242.68-u,6.15),.024,k.steel)
        slab(u,1.54,7.04,.401,.131,.107,k.steel)
    slab(3.16,1.49,7.35,3.68,.142,.235,k.ivory)
    # Counter, oak wainscot, book spines, notice panels and a shared table.
    slab(-3.03,-1.46,5.038,4.26,.669,.951,k.ivory)
    for i in range(56):
        h=r.uniform(.177,.33)
        slab(-5.047+i*.072,-1.14,5.521+h/2,.059,.25,h,r.choice([k.red,k.gold,k.ivory,k.ink]))
    slab(-2.88,-1.84,6.314,4.72,.088,1.88,red)
    k.label('Hello  英仔',246.73,-239.72,6.601,2.389,.544,k.ivory,pi/2,'msyhbd.ttc')
    for u in [-1.78,5.035]:
        slab(u,.46,5.079,.788,.65,1.019,warm)
        slab(u,.46,5.62,.832,.71,.054,k.gr)
    # Security desk and noticeboards, no personal information reproduced.
    for u in [-1.78,5.035]:
        slab(u,.006,6.364,.94,.076,1.203,k.ivory)
        slab(u,.051,6.364,.882,.012,1.149,k.red)
        for j in range(5):
            for i in range(4):slab(u+(i-1.5)*.207,.064,5.97+j*.18,.173,.013,.132,k.ivory)
    slab(-.012,2.099,6.658,.574,.024,.932,mat('notice','e391b7'))
    for j in range(9):slab(0,2.115,6.41+j*.063,.439,.007,.008,k.ink)
    for h in [5.432,6.304]:
        for u in [-4.04,-2.76,-1.48]:slab(u,1.473,h,1.26,.024,.049,k.gold)
    for x in [241.78]:
        rod((x,-240.21,4.55),(x,-240.21,5.26),.074,k.ink)
        rod((x,-240.21,5.26),(x,-240.21,5.32),.623,warm,36)
        for y in [-241.06,-239.37]:
            box(x,y,5.014,.513,.456,.07,warm)
            for dx in [-.2,.2]:
                for dy in [-.161,.161]:rod((x+dx,y+dy,4.564),(x+dx*.9,y+dy,5.002),.022,k.ink)
    k.flush('East 21 · hall, reading corner, table and glazing')
    from welcome import figures
    figures(k)

