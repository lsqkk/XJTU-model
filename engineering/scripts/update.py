def patch(p,a,z):
 s=open(p,encoding='utf8').read();assert a in s
 open(p,'w',encoding='utf8').write(s.replace(a,z))
patch('model.py',"poly(p,0,14,'glass')","poly(p,11.99,2.01,'tile')")
patch('model.py',"curtain(0,-38,0,26,13,16,8)","")
patch('model.py',"box(0,-38.34,12.86,26,.66,1.59,'tile')","")
patch('model.py',"for x in range(2,13,2)","for x in []")
patch('model.py',"for i in range(-3,4):box(i*1.37,-38.65,4.5,.09,.16,2.7,'cap')","")
patch('model.py',"box(0,-38.85,7.2,9,.85,.12,'metal')","")
patch('model.py',"exec(open('gate.py',encoding='utf8').read())","exec(open('gate.py',encoding='utf8').read())\nexec(open('library.py',encoding='utf8').read())")
patch('detail.py',"for i in range(5):\n   box(s*(6.1","for i in []:\n   box(s*(6.1")
patch('detail.py',"for j in range(6):box(s*(1.1","for j in []:box(s*(1.1")
patch('build.py',"('钱学森图书馆',-38.72,13.66,1.39,1),","")
patch('build.py',"380,432,290,185","380,185,290,337,432")
patch('flight.py',"((6,479,20),(0,428,-.2),32),((-4,467,6.8),(0,428,-.3),29)","((-8,484,27),(0,429,.2),34),((3,471,11),(0,429,.26),31)")

