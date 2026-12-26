from fabric import *

def zhongying(k):
    box,rod=k.box,k.rod
    tile=mat('porcelain','e1dfdd',tile=(.072,.072,.0035,0,(1,2)))
    dark=mat('dove','acaeb2',tile=(.072,.072,.0035,0,(1,2)))
    # West entry, looking east. Positive local u faces south in the image.
    from zhongying import entrance
    entrance(k,tile,dark)
    for i in range(8):
        z=12.99+i*2.87
        box(246.05,-183.49,z,1.69,3.9,2.87,dark)
        k.window(245.11,-183.66,z,2.78,1.24,k.steel,4,pi/2)
    box(246.05,-182.18,7.91,1.69,1.24,7.32,tile)
    box(246.63,-184.08,7.91,.22,2.6,7.32,dark)
    k.window(246.44,-184.08,7.44,2.45,5.9,k.steel,4,pi/2)
    box(245.901,-183.41,3.927,2.221,4.157,.426,k.gr)
    box(244.017,-183.31,4.04,6.431,4.29,.147,k.gr)
    box(248.4,-189.0,10.9,4.5,8.1,1.2,dark)
    for i in range(7):
        z=12+i*3.12
        box(248.6,-189,z,4.8,8.2,.85,tile)
        for j in range(32):box(246.23,-185.3-j*.24,z+1.55,.07,.032,2.25,k.ink)
    k.flush('East 2 · south return and passage')

def kangqiao(k):
    box,rod=k.box,k.rod
    panel=mat('sand limestone','b9a591',tile=(2.64,.91,.009,0,(0,2)),tex='granite_tile_03')
    stone=mat('split face','87928f',tile=(.69,.34,.012,.5,(0,2)),tex='concrete_pavement_02')
    box(188.75,-165.21,12.43,55.25,.46,16.92,panel)
    for x,w in [(168,13.7),(206.8,19.2)]:
        box(x,-164.94,5.32,w,.25,2.74,stone)
    for z in [8.04,13.04,18.04]:
        box(188.8,-164.97,z,54.6,.16,1.05,k.gl[1])
        for i in range(5):box(188.8,-164.77,z-.44+i*.219,54.7,.32,.048,k.ink)
        for i in range(42):box(162+i*1.31,-164.75,z,.042,.31,1.04,k.ink)
        for i in range(21):
            x=162.25+2.64*i
            box(x,-164.88,z+2.52,2.625,.26,3.895,panel)
    for j in range(18):k.window(175.3+j*1.21,-164.61,6.48,1.21,3.02,k.ink,1)
    box(185.6,-164.42,6.39,21.94,.032,.116,k.red)
    for i in range(7):
        box(185.85,-162.32-i*.335,4.04+i*.073,13,.354,.284+i*.146,k.gr)
    for x in [179.38,192.3]:
        for j in range(4):rod((x,-162.3-.68*j,4.1+.30*j),(x,-162.3-.68*j,5.1+.30*j),.029,k.steel)
        rod((x,-162.28,5.12),(x,-164.39,6.01),.045,k.steel)
    for i in range(17):
        x=175+i*1.92
        box(x,-163.53,8.58,.074,2.67,.14,k.steel)
        rod((x,-164.76,9.89),(x,-162.34,8.62),.023,k.steel)
        if i<16:box(x+.96,-163.53,8.51,1.9,2.63,.045,k.gl[3])
    k.flush('North windows and steps')
    panel=mat('sand limestone','b4a493',tile=(2.83,.994,.012,0,(1,2)),tex='granite_tile_03')
    stone=mat('split face','89988f',tile=(.702,.346,.012,.5,(1,2)),tex='concrete_pavement_02')
    box(217.98,-178.37,12.36,3.72,25.96,16.74,panel)
    box(219.89,-178.35,5.33,.25,25.97,2.73,stone)
    for z in [8.04,13.04,18.04]:
        box(219.86,-178.49,z,.117,25.84,.91,k.gl[1])
        for i in range(4):box(219.99,-178.52,z-.395+i*.244,.279,25.89,.053,k.ink)
        for i in range(17):box(219.998,-166.19-i*1.507,z,.29,.042,.887,k.ink)
        for j in range(9):box(219.94,-166.855-j*2.882,z+2.49,.38,2.862,4.044,panel)
    for j in range(3):
        y=-173.92-j*5.28
        box(220.152,y,8.018,.186,.782,.78,k.ink)
        for i in range(11):box(220.26,y,7.711+i*.059,.057,.671,.026,k.steel)
    for j in range(9):
        y=-173.12-j*2.083
        box(221.23,y,7.39,2.42,.074,.098,k.steel)
        rod((220.18,y,9.13),(222.37,y,7.44),.021,k.steel)
        if j<8:box(221.23,y-1.04,7.309,2.41,2.063,.042,k.gl[3])
    box(220.001,-170.54,7.13,.161,1.94,.898,k.gold)
    k.label('货运通道严禁停车',220.101,-170.54,6.986,1.757,.239,k.red,-pi/2,'simhei.ttf',depth=.009)
    k.label('P',220.101,-170.54,7.372,.171,.223,k.ink,-pi/2,'arialbd.ttf',.011)
    rod((220.15,-170.694,7.48),(220.15,-170.387,7.236),.019,k.red)
    for j in range(32):
        def rim(i):return (220.124,-170.54+.177*cos(i*pi/16),7.37+.177*sin(i*pi/16))
        rod(rim(j),rim(j+1),.012,k.red,6)
    rod((220.15,-172.4,7.666),(220.15,-167.22,7.666),.019,k.steel)
    box(220.29,-167.26,7.622,.245,.35,.158,k.ivory)
    k.flush('East freight entrance, grilles and warning sign')
    
def main(k):
    box,rod=k.box,k.rod
    tile=mat('rose granite','d1bdaf',tile=(.84,.79,.007,0,(0,2)),tex='granite_tile_03')
    side=mat('pier returns','c7b5a8',tile=(.84,.79,.007,0,(1,2)))
    for sign in [1,-1]:
        for j in range(6):
            x=sign*(19.33+6.36*j)
            box(x,-165.17,15.95,6.36,.56,23.98,tile)
            box(x,-164.48,15.86,4.85,1.01,22,k.ink)
            for i in range(5):
                z=6.94+i*4.35
                k.window(x,-163.95,z,4.63,3.96,k.ink,4)
                for l in range(3):box(x,-163.69,z+1.43+l*.205,4.85,.28,.072,k.ink)
            box(x-sign*3.18,-164.41,15.76,1.54,2.18,23.38,tile)
            box(x,-163.78,8.99,6.35,1.07,1.51,tile)
            box(x,-163.86,4.67,4.92,.46,1.45,k.gr)
        box(sign*54.5,-164.7,15.72,1.66,2.76,23.78,tile)
    for x,s,sub in [(32.05,'中国银行','BANK OF CHINA'),(38.41,'中银慧谷',''),(44.77,'西安交通大学',"XI'AN JIAOTONG UNIVERSITY")]:
        ink=k.ink if x<44 else mat('blue','1f4675')
        from inscriptions import school,plate
        if x>44:
            school(k,x-.65,-163.18,9.18,3.53,.78,ink)
            plate(k,'seal',x+1.84,-163.05,9,1.11,1.11,True)
        else:k.label(s,x-.65,-163.18,9.21,3.49,.61,ink,font='msyhbd.ttc')
        if sub:k.label(sub,x-.65,-163.18,8.64,3.35,.23,ink,font='arialbd.ttf')
        u=x+1.84
        if x<35 or x>44:
            for i in range(36):
                p,q=i*pi/18,(i+1)*pi/18
                rod((u+.51*cos(p),-163.14,9+.51*sin(p)),(u+.51*cos(q),-163.14,9+.51*sin(q)),.066,k.red if x<35 else ink)
            if x<35:
                for i in [-1,1]:
                    box(u+i*.17,-163.14,9,.082,.11,.4,k.red)
                    box(u,-163.14,9+i*.17,.4,.11,.083,k.red)
                    box(u,-163.14,9+i*.34,.08,.11,.31,k.red)
        else:
            for j in [-1,1]:
                for i in range(22):
                    p,q=i*pi/11,(i+1)*pi/11
                    rod((u+j*.28+.28*cos(p),-163.14,9+.28*sin(p)),(u+j*.28+.28*cos(q),-163.14,9+.28*sin(q)),.084,k.red)
                box(u+j*.14,-163.15,9+j*.26,.13,.17,.64,k.red)
    # East wall of A, visible before the turn along the north facade.
    box(54.92,-181.9,15.52,.86,34.15,23.38,side)
    for y in [-166.76,-175.5,-187.96,-196.2]:
        box(55.62,y,15.57,.64,1.26,23.46,side)
    for y in [-173.44,-190]:
        for i in range(4):k.window(55.37,y,7.72+i*4.23,1.72,3.74,k.ink,2,-pi/2)
    for y,z,title in [(-170.51,7.47,'中国银行'),(-166.93,6.15,'中银慧谷')]:
        k.label(title,55.99,y,z,2.27,.52,k.ink,-pi/2,'msyhbd.ttc')
        if z>7:k.label('BANK OF CHINA',55.99,y,z-.47,2.29,.192,k.ink,-pi/2,'arialbd.ttf')
        for j in range(32):
            def ring(i):return (56,y-1.64+.364*cos(i*pi/16),z+.364*sin(i*pi/16))
            rod(ring(j),ring(j+1),.064,k.red)
        box(56,y-1.64,z,.095,.071,.69,k.red)
    for y in [-166,-174.9]:
        box(57.5,y,4.57,3.14,.4,1.17,side)
        rod((55.98,y,5.65),(59,y,5.65),.047,k.steel)
        for x in [56,57,58,59]:rod((x,y,5.1),(x,y,5.65),.024,k.steel)
    k.flush('A and B north bays')
    for x in [-7.27,0,7.27]:
        for y in [-146.95,-159.8,-164.34]:
            box(x,y,6.29,1.68,1.74,4.65,tile)
            for d in [-.85,.85]:box(x+d,y,6.29,.035,1.75,4.65,side)
    for x in [-8.21,8.21]:
        box(x,-154.6,9.07,.43,20.6,2.34,side)
        box(x,-154.6,10.27,.54,20.75,.1,k.gr)
        for y in [-144.95,-164.36]:box(x,y,6.2,1.3,1.4,4.39,side)
    for i in range(13):
        box(-7.8+i*1.3,-154.42,8.05,.22,20.62,.4,k.gr)
    box(0,-162.22,7.683,16.49,1.36,.19,k.gr)
    box(0,-154.6,8.27,16.35,20.51,.2,k.ink)
    for j in range(8):
        box(14,-157.2+j*1.02,3.943,16,.09,.012,k.gold,.55)
        box(14,-157.2+j*1.02,3.944,16,.09,.012,k.gold,-.55)
    for i in range(12):
        for y in [-162.13,-152.83]:
            rod((-7.15+i*1.3,y,8.127),(-7.15+i*1.3,y,8.25),.134,k.ivory,24)
    for x in [-8.49,8.49]:
        rod((x,-153.5,9.28),(x+.065,-153.5,9.28),.426,k.red,48)
        rod((x+.067,-153.5,9.28),(x+.083,-153.5,9.28),.357,k.ivory,48)
    k.label('3.8m',8.59,-153.5,9.28,.553,.253,k.ink,-pi/2,'arialbd.ttf',.006)
    for x in range(6,19,2):
        for j in range(6):
            p=j*.066
            rod((x,-148.84,3.95+p),(x,-148.84,4.016+p),.133-p*.229,k.ink if j%2==0 else k.gold,16,.118-p*.229)
    for x in range(-6,11,2):
        for d in [-1,1]:rod((x+d*.33,-158.39,3.96),(x+d*.101,-158.39,4.43),.029,k.steel)
        rod((x+.101,-158.39,4.43),(x-.101,-158.39,4.43),.029,k.steel)
    k.flush('Bridge piers and soffit')
    for x in [-5.5,0,5.5]:
        light=D.lights.new('Underpass','AREA');light.energy=39;light.shape='DISK';light.size=2.2
        ob=D.objects.new('R1 · Downlight',light);k.c.objects.link(ob);ob.location=(x,-162,7.68)

def pengkang(k):
    from pengkang import north
    north(k)
