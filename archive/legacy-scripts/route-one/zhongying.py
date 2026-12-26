"""West entrance surveyed from 0126 at 00:03, 00:18, 00:54–01:03."""
from fabric import *
from inscriptions import school
def entrance(k,tile,dark):
    box,rod=k.box,k.rod
    X,Y=245.24,-175.18
    def pt(u,v,z):return X-v,Y-u,z
    def slab(u,v,z,w,d,h,m):box(*pt(u,v,z),d,w,h,m)
    def bar(a,b,d=.024,m=None):rod(pt(*a),pt(*b),d,m or k.steel,16)
    def curve(u,v,R,t,z):return pt(u+R*sin(t),v+R*(cos(t)-1),z)
    def arc(u,v,R,a,b,z,h,d,m,N):
        step=(b-a)/N
        for i in range(N):
            t=a+step*(i+.5)
            box(*curve(u,v,R,t,z),(R+d*.5)*step+.003,d,h,m,pi/2+t)
    cold=mat('ceramic inset','b6bbc6',tile=(.066,.066,.003,0,(1,2)))
    warm=mat('satin aluminium','cdc6b8',.41,metal=.45)
    curtain=mat('celadon curtains','8b9990',.34)
    reveal=mat('rendered plaster','dcd7cf',.74)
    # One flight across the left opening. The right rail follows the raised landing.
    slab(-.17,.56,4.47,12.58,4.02,1.18,k.gr)
    slab(-.17,.56,5.06,12.66,4.11,.114,k.gr)
    for j in range(7):
        h=1.058-j*.15
        slab(-2.91,2.78+j*.328,4.05+h/2,5.02,.332,h,k.gr)
        slab(-2.91,2.946+j*.328,4.041+h,5.04,.036,.043,warm)
        for i in range(3):slab(-2.91,2.865+j*.328-i*.025,4.053+h,4.98,.009,.007,k.ink)
    for u in [-5.39,-.44]:
        for i in range(4):bar((u,2.68+i*.72,5.11-.33*i),(u,2.68+i*.72,6.04-.33*i),.026)
        bar((u,2.5,6.1),(u,5.18,4.87),.045)
        bar((u,2.52,5.63),(u,5.02,4.49),.017)
    for i in range(20):
        t=-.73+i*.078
        p=curve(2.81,3.39,4.42,t,5.07)
        rod(p,(*p[:2],6.11),.019,k.steel)
        if i:
            for z in [5.16,6.11]:rod(curve(2.81,3.39,4.42,t-.078,z),curve(2.81,3.39,4.42,t,z),.036 if z>6 else .016,k.steel)
    arc(2.81,3.01,4.42,-.735,.755,4.54,1.02,.8,k.gr,32)
    arc(2.81,3.09,4.42,-.735,.755,5.05,.122,.77,k.gr,32)
    for i in range(7):
        h=1.052-i*.151
        slab(6.24+i*.31,.8,4.05+h/2,.315,3.36,h,k.gr)
    bar((6.1,2.44,6.05),(8.38,2.44,4.97),.04)
    for i in range(4):bar((6.19+i*.67,2.44,5.1-i*.31),(6.19+i*.67,2.44,6.01-i*.31))
    k.flush('Entrance steps, landing and round balustrade')
    # Door recessed behind the centre support. Interior ends at the old dormitory wall.
    wood=mat('oak veneer','875039',tile=(.19,1.1,.002,0,(0,2)))
    light=mat('opal','fff8e8')
    bs=next(n for n in light.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Emission Color'].default_value=(1,.9,.76,1);bs.inputs['Emission Strength'].default_value=6
    for u in [-5.25,-.56]:
        slab(u,-.12,6.98,.19,2.56,3.81,reveal)
        slab(u,-.12,5.68,.21,2.56,1.16,wood)
    slab(-2.9,-.17,8.19,4.82,2.64,.19,reveal)
    for v in [-.97,.13,.96]:
        slab(-2.91,v,7.99,4.75,.24,.32,wood)
        for u in [-1.92,-3.9]:rod(pt(u,v,7.79),pt(u,v,7.84),.132,light,24)
    slab(-2.9,1.06,8.28,4.83,.23,1.19,reveal)
    for u in [-5.21,-4.49,-3.86,-1.92,-1.25,-.59]:
        slab(u,1.09,6.39,.061,.15,2.61,warm)
    for u in [-4.85,-4.17,-1.59,-.92]:
        slab(u,1.034,6.34,.645,.026,2.49,k.gl[2])
        slab(u,1.093,6.32,.653,.044,.036,k.red)
    for u in [-3.98,-1.81]:
        slab(u,1.18,6.26,.26,.041,2.33,k.gl[3])
        bar((u,1.32,5.89),(u,1.32,6.73),.021)
    for z in [7.49,7.8]:slab(-2.92,1.13,z,4.72,.14,.077,warm)
    slab(-2.91,1.075,7.65,4.68,.043,.28,k.gl[1])
    for u in [-5.66,0,6.16]:
        slab(u,.31 if u<6 else -.51,6.67,.68,2.68,3.22,tile)
    slab(3,-1.14,7.22,5.73,.49,4.43,reveal)
    for u,w in [(.71,.88),(5.29,1.35)]:slab(u,-.64,6.98,w,1.42,3.72,reveal)
    # Shallow, five-panel glazed ground-floor bay with curtains.
    for i in range(5):
        t=(i-2)*.206
        box(*curve(2.87,.62,3.71,t,6.5),.778,.067,2.8,curtain,pi/2+t)
        for j in range(8):
            box(*curve(2.87,.66,3.71,t+(j-3.5)*.024,6.48),.018,.018,2.72,warm,pi/2+t)
    for j in range(6):
        t=(j-2.5)*.206
        box(*curve(2.87,.72,3.71,t,6.51),.065,.084,2.83,warm,pi/2+t)
    for z in [5.16,7.28,7.9]:arc(2.87,.73,3.71,-.516,.516,z,.07,.086,warm,16)
    arc(2.87,.64,3.71,-.56,.56,8.24,.65,.37,reveal,24)
    k.flush('Recessed vestibule and curtained bay')
    # Flat upper ribbon at left; tangent from the centre pier into the right return.
    for i in range(8):
        z=12.99+i*2.87
        slab(-2.87,.38,z-1.54,6.24,2.18,1.75,tile)
        slab(-2.87,1.476,z-1.53,1.43,.009,.48,cold)
        for u,w in [(-5.77,.83),(-.24,.72)]:slab(u,.44,z,w,2.07,1.36,tile)
        slab(-2.91,1.3,z,4.94,.17,1.33,r.choice(k.gl))
        for j in range(7):slab(-5.39+j*.827,1.41,z,.048,.09,1.33,warm)
        for dz in [-.64,.43,.63]:slab(-2.91,1.44,z+dz,4.99,.118,.053,warm)
        for h,dz,m in [(1.76,-1.54,tile),(1.31,0,k.gl[i%3])]:
            v=1.46 if dz else 1.34
            slab(1.28,v-.15,z+dz,2.38,.3,h,m)
            arc(2.46,v-.15,3.95,0,1.29,z+dz,h,.3,m,36)
        slab(1.57,1.466,z-1.54,1.33,.009,.49,cold)
        arc(2.46,1.478,3.95,.465,.79,z-1.54,.49,.03,cold,12)
        for dz in [-.63,.63]:
            slab(1.28,1.412,z+dz,2.4,.136,.051,warm)
            arc(2.46,1.405,3.95,0,1.29,z+dz,.056,.114,warm,32)
        for j in range(3):slab(.13+j*.776,1.39,z,.048,.088,1.28,warm)
        for j in range(7):
            t=j*.214
            box(*curve(2.46,1.39,3.95,t,z),.053,.088,1.29,warm,pi/2+t)
        slab(6.2,-.92,z-.71,.47,1.29,3.06,tile)
    slab(-2.91,.36,34.43,6.46,2.21,1.45,tile)
    slab(1.28,1.26,34.43,2.43,.46,1.45,tile)
    arc(2.46,1.26,3.95,0,1.3,34.43,1.45,.45,tile,32)
    # Narrow offset glass stair drum at the far left only.
    for i in range(9):
        z=8.77+3.04*i
        arc(-6.92,1.54,1.12,-2.12,.84,z-1.47,1.16,.16,tile,24)
        arc(-6.92,1.49,1.12,-2.12,.84,z,1.87,.11,k.gl[3],24)
        for j in range(6):
            t=-2.1+.587*j
            box(*curve(-6.92,1.59,1.12,t,z),.053,.07,1.87,k.ink,pi/2+t)
        if i in (2,3,5):
            slab(-6.66,1.72,z-1.52,.74,.38,.49,warm)
            rod(pt(-6.78,1.923,z-1.52),pt(-6.78,1.96,z-1.52),.168,k.ink,32)
    k.flush('Ceramic cladding, six-light ribbons and stair tower',.004)
    # Fascia breaks at the last straight panel, then sweeps around the corner.
    yellow=mat('ochre anodised panels','dba337',.56)
    trim=mat('panel joint','956126')
    slab(-1.74,1.36,9.02,8.4,1.75,1.48,trim)
    for j in range(6):slab(-5.24+j*1.4,2.245,9.02,1.39,.062,1.47,yellow)
    arc(2.46,1.415,4.16,0,1.18,9.02,1.48,1.636,trim,36)
    arc(2.46,2.244,4.989,0,1.18,9.02,1.464,.071,yellow,44)
    for t in [.29,.58,.87,1.16]:box(*curve(2.46,2.288,4.989,t,9.02),.014,.012,1.44,trim,pi/2+t)
    for v,m in [(2.335,k.ink),(2.409,warm)]:
        school(k,*pt(-3.05,v,9.02),4.25,.99,m,pi/2,.043)
    emblem=mat('vermilion','a74038',.44)
    for j in range(4):
        t=pi*j/2
        for l in [-1,1]:
            def turn(u,z):return pt(u*cos(t)-z*sin(t),2.401,9.02+u*sin(t)+z*cos(t))
            bar1,bar2=turn(0,.133),turn(l*.347,.487)
            box(*((V(bar1)+V(bar2))/2),.119,.103,.55,emblem,pi/2)
            # Rotate the prism within the sign plane.
            mid=(V(bar1)+V(bar2))/2
            from mathutils import Matrix
            rot=Matrix.Rotation(atan2(bar1[1]-bar2[1],bar2[2]-bar1[2]),3,'X')
            k.v[-8:]=[mid+rot@(p-mid) for p in k.v[-8:]]
    for u in [-5.66,0,6.14]:slab(u,.391,9.901,.626,1.988,1.319,tile)
    slab(.005,.439,8.813,.662,2.011,2.864,tile)
    slab(.02,1.69,6.94,.455,.027,.218,k.ivory)
    slab(.02,1.717,6.891,.455,.028,.066,k.red)
    for i,s in enumerate('仲英书院'):
        u=1.41+i*1.34;t=max(0,(u-2.46)/4.989)
        for d,m in [(.058,k.ink),(.144,warm)]:
            p=pt(u,2.28+d,9.02) if not t else curve(2.46,2.28+d,4.989+d,t,9.02)
            k.label(s,*p,.858,.83,m,pi/2+t,'msyhbd.ttc',.047)
    k.flush('Segmented canopy and college emblem',.006)

