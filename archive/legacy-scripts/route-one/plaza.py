"""Kangqiao west court. 0848 00:22 and DJI 0126 02:17–02:35."""
from fabric import *

def court(k):
    X,Y=108,-184.2
    box,rod=k.box,k.rod
    path=mat('buff setts','d1bba5',tile=(.215,.107,.004,.5,(0,1)),tex='concrete_pavement_02')
    trim=mat('border','a38471',tile=(.101,.22,.004,0,(0,1)))
    coping=mat('flamed granite','bbb1a2',tex='granite_tile_03')
    granite=mat('dark polished granite','655f58',.4,tex='granite_tile_03')
    block=mat('terrace','98917e',tile=(.74,.37,.012,.5,(0,2)),tex='granite_tile_03')
    soil=mat('under shrubs','574d37',tex='grass_ground')
    leaf=[mat('privet',v) for v in ['3a5423','66802a','4a6623','88a537','2f461b']]
    def arc(rad,width,z,h,start,end,m,count=32,gap=.008):
        step=(end-start)/count
        for j in range(count):
            t=start+(j+.5)*step
            pts=[(X+d*cos(a),Y+d*sin(a),Z) for Z in [z,z+h] for a,d in [(t-step/2+gap/(2*rad),rad-width/2),(t-step/2+gap/(2*rad),rad+width/2),(t+step/2-gap/(2*rad),rad+width/2),(t+step/2-gap/(2*rad),rad-width/2)]]
            k.emit(pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    box(X,Y,4,52,36,.204,path)
    for u in [-3,3]:box(X+u,Y+13.1,4.11,.28,13,.03,trim)
    for j in range(5):arc(2.22+.132*j,.127,4.097,.034,0,2*pi,trim if j in (0,4) else coping,96,.005)
    for R in [5.85,6.1,8.95]:arc(R,.174,4.096,.026,0,2*pi,trim,164)
    # Split, dry dome. The dark central slot is also visible from the air.
    for side in [-1,1]:
        def point(a,t):
            return (X+side*(.045+1.86*sin(a)*cos(t)),Y+1.86*sin(a)*sin(t),4.118+.825*cos(a))
        for i in range(18):
            for j in range(48):
                a=i*pi/36;b=(i+1)*pi/36;t=j*pi/48-pi/2
                pts=[point(a,t),point(b,t),point(b,t+pi/48),point(a,t+pi/48)]
                k.emit(pts if side==1 else pts[::-1],[(0,1,2,3)],granite)
        for i in range(24):
            t=i*pi/24
            box(X+side*.046,Y+1.86*cos(t),4.121+.398*sin(t),.022,.244,.806*sin(t)+.015,k.ink)
    for j in range(6):
        t=j*pi/3+.14
        arc(3.93,.648,4.11,.46,t,t+.47,granite,5)
        arc(3.93,.68,4.562,.067,t,t+.47,coping,5)
        arc(4.18,.16,4.603,.365,t,t+.25,granite,3)
        arc(4.18,.19,4.946,.055,t,t+.25,coping,3)
        arc(5.12,.55,4.105,.437,t+.66,t+.77,granite,1)
    k.flush('Split fountain, concentric paving and curved seats',.011)
    box(X,Y-14.6,4.63,52,11.23,1.29,path)
    for side in [-1,1]:
        box(X+side*14.28,Y-8.97,4.652,23,.41,1.217,block)
        box(X+side*14.28,Y-8.93,5.27,23,.53,.102,coping)
    for j in range(8):
        h=.145*(j+1)
        box(X,Y-6.47-j*.329,4.103+h/2,5.63,.334,h,k.gr)
        box(X,Y-6.313-j*.329,4.101+h,5.65,.056,.034,coping)
    for j in range(-3,4):
        x=X+5.2*j
        if j:
            for d in [-.92,.92]:box(x+d,Y-10.12,5.49,.27,.54,.42,k.gr)
            box(x,Y-10.12,5.74,2.55,.63,.13,coping)
    for x,y,z in [(x,Y-10.73,5.29) for x in [91,98,104,112,118,125]]+[(92,Y,4.12),(124,Y,4.12)]:
        rod((x,y,z),(x,y,z+2.91),.056,k.ink,16,.035)
        rod((x,y,z+2.9),(x,y,z+3.01),.067,k.steel,32,.265)
        rod((x,y,z+3.01),(x,y,z+3.09),.263,k.ivory,32,.32)
        rod((x,y,z+3.09),(x,y,z+3.164),.336,k.ink,32,.062)
    for a,b in [(.11,1.25),(1.89,3.03),(3.22,3.79),(5.62,6.22)]:
        arc(12.21,.55,4.11,.44,a,b,k.gr,18)
        arc(12.21,.58,4.54,.075,a,b,coping,18)
        arc(10.82,2.2,4.11,.061,a,b,soil,32,0)
    for x in [-10,10]:
        for y in [14.8,9]:
            box(X+x,Y+y,4.26,6.1,2.86,.316,soil)
            for d in [-1,1]:
                box(X+x,Y+y+d*1.48,4.302,6.4,.25,.388,k.gr)
                box(X+x+d*3.1,Y+y,4.302,.25,2.89,.388,k.gr)
    k.flush('Raised south terrace, stone steps and lamps')
    def shrub(x,y,z,a,b,c,count):
        for i in range(count):
            t=r.uniform(0,2*pi);h=r.uniform(-1,1);d=(1-h*h)**.5*r.uniform(.75,1.04)
            p=V((x+a*d*cos(t),y+b*d*sin(t),z+c*h))
            u=V((.077*cos(t),.077*sin(t),r.uniform(-.042,.06)))
            v=V((-.043*sin(t),.043*cos(t),r.uniform(-.034,.034)))
            k.emit([p-u,p-v,p+u,p+v],[(0,1,2,3)],r.choice(leaf))
    for side in [-1,1]:
        for j in range(14):
            t=.21+j*.079
            shrub(X+side*10.4*cos(t),Y+10.4*sin(t),4.51,.74,.76,.46,1150)
        for x,y in [(5.55,9.41),(9.68,5.68),(8.1,14.78),(14.54,-6.8),(18,2.33)]:
            shrub(X+side*x,Y+y,4.94,1.1,1.07,.94,4200)
        for i in range(13):shrub(X+side*(7+i*.76),Y-7.68,4.42,.69,.52,.39,800)
    k.flush('Clipped hedges and spherical privet',0)

