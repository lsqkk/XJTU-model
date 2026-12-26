from fabric import *
from inscriptions import school

def west(k):
    box,rod=k.box,k.rod
    wall=mat('blue grey masonry','797c84',tile=(.36,.173,.005,.5,(1,2)))
    tile=mat('off white mosaic','e1dcd6',tile=(.076,.076,.0035,0,(1,2)))
    blue=mat('insurance','23588a',.5)
    orange=mat('mobile','e34f21',.47)
    bronze=mat('bronze','ad8755',.42,metal=.44)
    box(246.23,-209.92,18.93,.56,34.39,30.24,wall)
    for j in range(6):
        y=-195.55-j*5.72
        for d in [-1,1]:k.window(245.84,y+d*1.45,9.42,1.42,1.91,k.ivory,2,pi/2)
        for i in range(7):
            z=12.57+i*3.07
            # Flat central panes, quarter-round returns, tiled projecting aprons.
            for dz,h,m in [(0,1.57,r.choice(k.gl)),(-1.54,1.5,tile)]:
                box(244.64,y,z+dz,.21,3.33,h,m)
                for d in [-1,1]:
                    for l in range(9):
                        a=(l+.5)*pi/18
                        box(245.59-.95*cos(a),y+d*(1.665+.95*sin(a)),z+dz,.195,.205,h,m,pi/2-d*a)
                    box(245.81,y+d*2.61,z+dz,.49,.2,h,m)
            for l in range(5):box(244.49,y+(l-2)*.829,z,.08,.045,1.57,k.ink)
            for d in [-1,1]:
                for a in [.58,1.18]:
                    box(245.59-1.07*cos(a),y+d*(1.665+1.07*sin(a)),z,.044,.071,1.57,k.ink,pi/2-d*a)
            for dz in [-.76,.42,.76]:box(244.48,y,z+dz,.093,3.41,.055,k.ink)
            for d in [-1,1]:
                if r.random()<.16:continue
                u=y+d*.689
                box(244.23,u,z-.94,.51,.81,.527,k.ivory)
                rod((243.96,u+.095,z-.94),(243.98,u+.095,z-.94),.204,k.ink,32)
                for h in range(-5,6):box(243.947,u+.094,z-.94+h*.036,.014,.38,.011,k.steel)
                for x in [-.33,.33]:box(244.23,u+x,z-1.228,.68,.041,.053,k.ink)
        rod((244.36,y,10.95),(244.36,y,32.26),.042,k.ivory)
        rod((244.36,y,10.95),(245.85,y,10.65),.046,k.ivory)
    k.flush('East 3 · projecting bays, split AC and condensate pipes',.006)
    for y,w,m in [(-201.12,16.74,k.ivory),(-211.04,3.1,blue),(-216,6.77,k.ivory),(-223.26,7.73,k.ivory)]:
        box(244.96,y,7.732,2.22,w,1.55,m)
        for edge in [-1,1]:box(244.95,y+edge*(w/2-.19),5.49,1.87,.37,3.01,wall)
        k.window(245.73,y,5.54,w-.62,2.91,k.ink,round(w/1.12),pi/2)
        for d in [-1,1]:rod((245.51,y+.126*d,5.05),(245.51,y+.126*d,5.99),.022,k.steel)
    for j in range(141):box(243.83,-192.85-j*.117,7.73,.035,.016,1.51,k.ivory)
    k.label('数字金融体验中心 Digital Finance Experience Center',243.77,-201.12,7.72,15.34,.63,bronze,pi/2,'msyhbd.ttc')
    school(k,243.797,-211.04,8.034,1.92,.395,k.ivory,pi/2,.024)
    k.label('大学生基本医疗保险办公室',243.796,-211.04,7.481,2.91,.317,k.ivory,pi/2,'msyhbd.ttc')
    for dz in [-.727,.727]:box(243.79,-216,7.732+dz,.17,6.84,.152,orange)
    school(k,243.77,-214.19,7.92,1.88,.433,k.ink,pi/2)
    k.label('通信服务',243.77,-214.19,7.49,1.35,.233,k.ink,pi/2)
    k.label('中国移动',243.77,-216.34,7.82,1.811,.45,blue,pi/2)
    k.label('China Mobile',243.77,-216.34,7.391,1.71,.198,blue,pi/2,'arialbd.ttf')
    k.label('动感地带',243.77,-218.315,7.692,1.61,.503,orange,pi/2)
    k.label('西安交大校园卡管理中心',243.78,-223.26,7.711,6.61,.564,k.ink,pi/2,'simhei.ttf',.051)
    for j in range(8):box(245.45,-223.26,6.926-j*.076,.14,7.07,.073,k.gr)
    for y in [-210.47,-212.52,-218.65]:
        box(244.02,y,4.98,.19,.739,1.874,blue)
        box(243.91,y,5.04,.044,.673,1.61,k.ivory)
        for i in range(5):box(243.87,y,5.59-i*.245,.031,.49,.042,blue)
    box(244.296,-209.9,4.117,3.56,34.416,.154,k.gr)
    box(252.84,-227.28,18.92,13.33,.54,30.24,wall)
    box(247.25,-227.59,8.59,1.083,.084,.662,blue)
    k.label('东3宿舍',247.25,-227.65,8.59,.975,.26,k.ivory,pi)
    for i in range(2):
        x=249.88+5.38*i
        box(x,-227.63,6.115,5.34,.18,2.613,k.ink)
        box(x,-227.73,6.131,5.13,.071,2.411,k.gr)
        for j in range(9):
            for h in range(2):
                box(x-1.966+j*.51,-227.784,5.614+h*.61,.422,.032,.567,r.choice([k.ivory,blue,k.red]))
        box(x,-227.781,7.071,4.73,.063,.27,orange)
    for j in range(8):
        z=10.72+j*2.971
        box(248.84,-231.18,z,5.32,7.31,1.31,tile)
        for i in range(43):box(246.17,-227.66-i*.167,z+1.478,.046,.027,1.707,k.steel)
        box(246.135,-231.18,z+1.38,.064,7.3,.047,k.steel)
    k.flush('East 3 · campus services, south display and link')

