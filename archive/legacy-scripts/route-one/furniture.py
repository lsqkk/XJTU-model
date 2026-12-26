"""Street elements from 0126 at 00:11, 00:24, 01:10, 02:45–03:00."""
from fabric import *
def make(k):
    box,rod=k.box,k.rod
    brown=mat('litter bin','693f31',.53,metal=.28)
    brick=mat('planter brick','797775',tile=(.248,.062,.004,.5,(0,2)))
    paving=mat('running bond','ba8278',tile=(.228,.114,.004,.5,(0,1)),tex='concrete_pavement_02')
    asphalt=mat('side street','847e77',tex='asphalt_02')
    blue=mat('traffic blue','255594',.52)
    green=[mat('broadleaf',h) for h in ['24431e','567538','597130','385327','405f28']]
    def shrub(x,y,z,radius=.76):
        for j in range(1450):
            t=r.uniform(-pi,pi);a=r.uniform(-.89,1.56);l=radius*r.uniform(.62,1)
            p=V((x+l*cos(a)*cos(t),y+l*cos(a)*sin(t),z+l*sin(a)))
            u=V((.084*cos(t),.084*sin(t),r.uniform(-.05,.037)))
            v=V((-.038*sin(t),.038*cos(t),.013))
            k.emit([p-u,p-v,p+u,p+v],[(0,1,2,3)],r.choice(green))
    for x,y in [(82.84,-160.01),(166,-160.64),(220,-147.34),(-54,-160.12),(229.8,-241.32)]:
        box(x,y,4.111,.627,1.019,.116,k.gr)
        box(x,y,4.61,.46,.087,1.078,k.gr)
        box(x,y,5.126,.551,1.017,.061,brown)
        for d in [-1,1]:
            u=y+d*.238
            box(x,u,4.496,.426,.398,.647,brown)
            box(x,u,4.821,.389,.362,.01,k.ink)
            for i in range(11):box(x,u+d*.203,4.21+i*.053,.431,.015,.012,k.ink)
            for j in range(3):
                def sym(i):
                    t=pi/2+i*2*pi/3
                    return x+.222,u+.091*cos(t),4.567+.091*sin(t)
                rod(sym(j),sym(j+1),.009,k.ink)
            k.label('可回收物' if d==1 else '其他垃圾',x+.222,u,4.391,.266,.052,k.ink,-pi/2,'simhei.ttf',.003)
        rod((x,y,5.159),(x,y,5.192),.105,k.ink,24)
    for j in range(10):box(78,-157.89+j*.956,3.951,4.76,.424,.014,k.ivory)
    for j in range(9):box(86+j*.912,-156.41,3.952,.436,4.18,.011,k.ivory)
    for x in [83,91,99,107,115,123,131,139]:
        box(x,-161.041,4.059,7.964,.061,.016,k.gold)
    for x,y in [(68,-168.3),(61,-167.71)]:
        rod((x,y,4.03),(x,y,7.57),.035,k.steel)
        box(x,y,7.05,.082,.662,1.072,blue)
        k.label('↑',x+.051,y,7.187,.359,.578,k.ivory,-pi/2,'simhei.ttf',.008)
        k.label('全段禁停',x+.051,y,6.681,.561,.123,k.ivory,-pi/2,'simhei.ttf',.006)
    for x in [235.41,179,108,15,-36,-105]:
        y=-158.93
        rod((x,y,4.02),(x,y,8.193),.068,k.ink,20,.044)
        for d in [-1,1]:rod((x,y,7.795),(x+d*.342,y,8.32),.021,k.ink)
        rod((x,y,8.289),(x,y,8.345),.391,k.ivory,32)
        rod((x,y,8.34),(x,y,8.433),.418,k.ink,32,.187)
    k.flush('Dual bins, lane signs and pedestrian lights',.006)
    box(222.13,-178.57,3.956,7.27,26.17,.13,paving)
    box(232.55,-239.91,3.861,11.62,24,.161,asphalt)
    box(242.63,-239.63,3.96,10.72,25.071,.178,paving)
    box(234.53,-241.096,3.961,5.69,20.96,.181,paving)
    box(248.66,-231.156,3.973,26.37,7.52,.121,asphalt)
    for j in range(10):box(236.34,-228.42-j*.347,4.011,8.67,.114,.091,k.gr)
    for x in [232.17,237.26]:
        box(x,-244.11,4.301,1.11,3.61,.54,brick)
        for i in range(5):shrub(x,-245.47+i*.648,4.929,.576)
    box(237.94,-248.89,4.256,3.93,1.47,.451,k.gr)
    for j in range(6):shrub(236.41+j*.631,-248.89,4.76,.503)
    rod((236.41,-249.96,4.02),(236.41,-249.96,6.43),.041,k.steel)
    box(236.41,-249.96,6.139,.071,1.5,.528,k.red)
    k.label('想你的风吹到了仲英',236.488,-249.96,6.139,1.367,.205,k.ivory,-pi/2,'simhei.ttf',.006)
    for j in range(3):
        x=240.4;y=-225.77+j*1.07
        rod((x,y,4.04),(x,y,4.067),.396,k.ink,48)
        for h in range(4):rod((x,y,4.073+h*.012),(x,y,4.079+h*.012),.351-h*.098,k.gr,36)
    box(236.41,-249.96,5.789,.077,1.493,.192,k.ivory)
    k.label('S     仲英书院     N',236.482,-249.96,5.789,1.286,.096,k.ink,-pi/2,'simhei.ttf',.004)
    box(65.87,-175.33,3.972,20.29,19.36,.16,paving)
    box(62.31,-179.4,4.364,8.54,2.13,.69,brick)
    for j in range(8):shrub(58.38+j*1.11,-179.4,5.067,.79)
    for j in range(5):shrub(65.11+j*.61,-164.78,4.512,.581)
    k.flush('East 21 forecourt and street furniture')
    for x,y in [(239,-199),(239,-204),(240,-213),(239,-218),(58,-161.4),(62,-161.4)]:
        for i in range(3):shrub(x+(i-1)*1.17,y,5.153,.734)
    for x in range(201,269,4):
        box(x,-141.21,4.53,4.001,1.73,1.21,brick)
        for i in range(4):shrub(x-1.5+i,-141.25,5.82,1.015)
    for j in range(9):
        x=202+j*7.24;y=-141.23;z=r.uniform(8.15,11.29)
        rod((x,y,4.65),(x,y,z),.202,brown,14,.129)
        for i in range(25):
            t=2*pi*i/25
            f=V((cos(t),sin(t),0));g=V((-sin(t),cos(t),0))
            p=V((x,y,z));q=p+f*r.uniform(.48,.961)+V((0,0,r.uniform(-.26,.7)))
            rod(p,q,.025,green[0],6)
            m=r.choice(green)
            for h in range(-7,8):
                tip=q+.78*f+g*.066*h-V((0,0,r.uniform(.18,.59)))
                k.emit([q,q+f*.452+g*(h-1)*.041,tip,q+f*.452+g*(h+1)*.041],[(0,1,2,3)],m)
    k.flush('Palm row and evergreen verge',0)

