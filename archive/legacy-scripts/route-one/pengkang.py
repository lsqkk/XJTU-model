"""North entrance elevations and details, DJI 0126 04:55–05:35."""
from fabric import *
from inscriptions import plate

def north(k):
    box,rod=k.box,k.rod
    red=mat('oxblood','75293b',.45,metal=.24)
    brick=mat('blue fired brick','868385',tile=(.248,.069,.004,.5,(0,2)),tex='granite_tile_03')
    end=mat('return brick','807d7d',tile=(.248,.069,.004,.5,(1,2)),tex='granite_tile_03')
    ivory=mat('mineral plaster','e3d4b9',tex='granite_tile_03')
    blind=mat('slat','b2b7ab',.58)
    pale=mat('granite plinth','c4bbae',tile=(1.25,.57,.007,0,(0,2)),tex='granite_tile_03')
    box(-117.21,-166.76,9.81,70,.64,11.85,brick)
    box(-117.21,-166.19,4.71,70.12,1.34,1.78,pale)
    box(-117.21,-166.12,5.635,70.26,1.45,.139,k.gr)
    box(-117.21,-166.14,5.544,70.18,1.36,.057,ivory)
    # Narrow side lights have staggered crossbars. Blinds are behind reflective glazing.
    def casement(x,z,h,y=-166.116,w=1.94):
        box(x,y-.15,z,w,.18,h,k.ink)
        for off,W in [(-.368,.244),(0,.491),(.368,.244)]:
            xc=x+off*w
            glass=r.choice(k.gl)
            box(xc,y,z,W*w,.047,h,glass)
            for i in range(round(W*w/.092)):
                box(xc-W*w*.5+.052+i*.092,y+.03,z,.008,.012,h-.04,blind)
            if r.random()<.63:
                for i in range(13):
                    box(xc,y+.036,z+.032+i*.053,W*w,.012,.012,blind)
            for f in ([-.235,.044,.33] if off else [-.17,.16]):
                box(xc,y+.078,z+h*f,W*w,.092,.082,red)
        for off in [-.5,-.252,.252,.5]:
            box(x+off*w,y+.082,z,.078,.123,h+.04,red)
        for d in [-.5,.5]:box(x,y+.082,z+h*d,w+.05,.13,.09,red)
    xs=[-86.1]+[-102.12-i*3.58 for i in range(14)]
    for x in xs:
        for z,h in [(7.21,2.995),(12.02,2.94)]:casement(x,z,h)
        box(x,-165.997,9.62,2.015,.387,1.81,ivory)
        box(x,-165.826,8.71,2.063,.155,.052,k.gr)
        box(x,-165.99,13.99,2.035,.415,.956,ivory)
    for a,b in [(-82.11,-85.1),(-87.1,-89.31),(-97.48,-101.12)]+[(x-1,x-2.58) for x in xs[1:-1]]+[(xs[-1]-1,-152.2)]:
        box((a+b)/2,-166.094,10.04,a-b,.835,8.81,brick)
    for i in range(19):
        x=-83.2-i*3.63
        box(x,-165.71,14.1,.042,.147,.719,k.gr)
    for z,d,h,m in [(14.49,2.23,.44,ivory),(14.76,2.53,.18,red),(14.91,2.77,.15,k.ink)]:
        box(-117.22,-166.24,z,70.77,d,h,m)
    box(-82.216,-177.01,9.62,.65,22.02,11.31,end)
    box(-82.11,-177,4.67,.93,22.17,1.97,k.gr)
    box(-82.05,-177,5.62,1.14,22.32,.18,k.gr)
    for j in range(5):
        for z in [7.24,12.12]:k.window(-81.82,-169-j*4,z,2,3.04,red,3,-pi/2)
        box(-81.8,-169-j*4,9.64,.24,2.06,1.79,ivory)
    k.flush('Pengkang masonry, splayed reveals and red casements',.006)
    for i in range(10):
        left=i<4
        x=(-83.424 if left else -87.684)-.99*(i%2)
        z=7.394-i//2*.709 if left else 7.644-(i-4)//2*.712
        box(x,-165.61,z,.951,.104,.67,k.ink)
        box(x,-165.55,z,.946,.042,.664,k.steel)
        plate(k,'plate-'+str(i),x,-165.524,z,.931,.655)
    # Deep entrance fins, stone threshold and unlit message board.
    for i in range(4):
        x=-89.62-i*2.53
        box(x,-165.14,9.88,.395,1.68,9.11,ivory)
        if i<3:
            for d in [-1,1]:
                u=x-1.262+d*.48
                box(u,-165.62,7.03,.963,.13,3.41,red)
                for z,h in [(6.36,1.63),(7.85,1.19),(8.78,.46)]:box(u,-165.51,z,.81,.036,h,k.gl[1])
                rod((u-d*.336,-165.41,6.28),(u-d*.336,-165.41,6.89),.019,k.steel)
            casement(x-1.265,11.74,3.63,-165.59,1.82)
    box(-93.43,-164.39,9.49,8.67,3.54,.456,k.gr)
    box(-93.43,-162.54,9.77,8.81,.17,.896,k.ink)
    box(-93.43,-162.44,9.77,8.616,.055,.748,mat('LED grid','373337',tile=(.05,.05,.004,0,(0,2))))
    for i in range(7):
        rod((-89.93-i*1.17,-163.36,9.228),(-89.93-i*1.17,-163.36,9.28),.124,k.ink,24)
    rod((-89.61,-163.47,9.72),(-89.61,-163.47,10.89),.038,k.steel)
    box(-89.61,-163.43,10.88,.18,.461,.136,k.ivory)
    box(-89.61,-163.186,10.88,.129,.035,.086,k.ink)
    box(-93.49,-164.36,4.694,8.88,3.26,1.35,k.gr)
    for j in range(8):
        h=.159*(j+1)
        box(-93.49,-160.27-j*.331,4.036+h/2,8.98,.333,h,k.gr)
        box(-93.49,-160.119-j*.331,4.034+h,9,.041,.042,pale)
        for i in range(3):box(-93.49,-160.174-j*.331-i*.027,4.039+h,8.91,.009,.008,k.ink)
    for y in [-165.08,-163.29]:
        for j in range(8):
            x=-80.68-j*1.217;z=4.101+j*.18
            rod((x,y,z),(x,y,z+.96),.028,k.steel,16)
            rod((x,y,z),(x,y,z+.057),.067,k.steel,16)
        for z in [4.59,5.06]:rod((-80.68,y,z),(-89.21,y,z+1.26),.039,k.steel,24)
    k.emit([(x,y,z) for x,h in [(-80.61,4.085),(-89.21,5.37)] for y,z in [(-165.17,3.82),(-163.19,3.82),(-163.19,h),(-165.17,h)]],
          [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k.gr)
    for x in [-98.42,-99.45]:
        for z in [7.84,8.85]:
            for j in range(8):
                t=pi*j/4
                box(x+.247*cos(t),-165.53,z+.247*sin(t),.078,.14,.52,ivory)
                mid=V((x+.247*cos(t),-165.53,z+.247*sin(t)))
                from mathutils import Matrix
                k.v[-8:]=[mid+Matrix.Rotation(-t,3,'Y')@(v-mid) for v in k.v[-8:]]
    k.flush('Pengkang north plaques, entrance, ramp and stainless rails',.008)

