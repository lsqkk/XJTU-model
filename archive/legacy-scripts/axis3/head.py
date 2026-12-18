from pathlib import Path
p=Path('axis3/prep.py')
t=p.read_text(encoding='utf-8-sig')
t=t[:t.index('[198,52')]+'''[198,54,-63,68],[213,49,-57,66],[226,44,-52,66],[237,39,-51,62],[244,36,-51,54],[250,34,-51,40],[257,32,-34,36],[268,28,-7,35],[279,23,14,34],[281,23,14,34]])
np.savetxt(D/'rows',rows)
y,x=np.mgrid[0:1300,0:2500];z=y/1300*238+43;u=(x/2500-.5)*np.pi*2
r,back,fore=profile(z)
X=r*np.sin(u);d=(fore+back)/2+(fore-back)/2*np.cos(u)
def sample(name,x,y):
 return c.remap(c.imread('axis3/'+name+'.jpg',0),x.astype('f'),y.astype('f'),c.INTER_CUBIC,borderMode=c.BORDER_REFLECT).astype('f')
def blend(a,b,f):
 f=np.clip(f,0,1);return a*(1-f)+b*f
center=np.interp(z,[43,110,160,211,246,281],[299,297,295,298,293,302])
xx=center+X*.94+(308-center)*np.maximum(np.cos(u),0)**3
front=sample('h3',(xx-200)*2.375,(z-28)*2.375)
rear=sample('h0',277-X*2.05,np.minimum(115+(z-43)*1.78,423))
side=sample('h2',np.clip(264+2.12*d+abs(X)*.78,101,423),np.clip(48+(z-43)*2.17,105,458))
side=blend(side,rear,(z-220)/30)
p=blend(front,side,(abs(u)-.73)/.51)
p=blend(p,rear,(abs(u)-1.82)/.7)
p=blend(p,rear,(62-z)/17)
p=blend(p,side,(z-244)/11)
p=blend(p,71+rear*.32,(z-245)/9)
p=p[:,:,None]*np.array([.83,.89,.94])+4
c.imwrite('axis3/skin.png',np.uint8(p))
'''+t[t.index("a=c.imread('axis3/t2"):]
p.write_text(t,encoding='utf8')
p=Path('axis3/build.py')
t=p.read_text(encoding='utf-8-sig').replace('10*g(24,129,18,11)','5*g(24,129,18,11)').replace('6*g(25,111,21,7)','3*g(25,111,21,10)').replace('5*g(25,132,11,4)','3*g(25,130,11,5)').replace('14*g(0,144,7,23)','10*g(0,144,7,23)').replace('21*g(0,162,9,8)','14*g(0,162,9,9)').replace('4*g(0,189,22,4)','2*g(0,189,22,4)').replace('5*g(0,198,20,5)','3*g(0,198,20,5)').replace('3*g(0,193,24,1.6)','1.4*g(0,193,24,1.6)').replace('12,.52,.38,.002','12,.6,.18,.001').replace('mesh(\'钱学森',"""nt=skin.node_tree
bs=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED')
nt.links.new(bs.inputs[0].links[0].from_socket,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.42
mesh('钱学森""").replace('Y-.005,6.814','Y+.127,6.814').replace('Y-.043,6.82','Y+.089,6.82').replace('Y-.05,6.81','Y+.082,6.81').replace('sign*.304','sign*.324').replace('sign*(.311','sign*(.331').replace('sign*.31,Y+.082','sign*.33,Y+.082').replace('-.16*i,stone','-.16*i,stone').replace('for i in range(38):','for i in range(0):').replace('for i in range(9):box(0,-225.714','for i in range(0):box(0,-225.714').replace('for i in range(6):box(a*(10.21','for i in range(0):box(a*(10.21').replace('for i in range(123):','for i in range(0):').replace('steel=mat','steel=mat')
p.write_text(t,encoding='utf8')
