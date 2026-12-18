from pathlib import Path
p=Path('axis3/prep.py')
t=p.read_text(encoding='utf8').replace('101,423','110,301').replace('p=blend(p,71+rear*.32,(z-245)/9)',"""neck=sample('h3',np.clip(240+X*1.95,166,285),np.clip(532+1.75*(z-245),504,590))
p=blend(p,neck,(z-243)/10)
p=blend(p,side,np.clip((abs(u)-1.1)/.55,0,1)*np.clip((z-231)/14,0,1))
c.imwrite('axis3/ear.png',c.imread('axis3/h2.jpg')[226:375,102:204])""").replace('[.83,.89,.94]','[.70,.765,.823]')
p.write_text(t,encoding='utf8')
p=Path('axis3/build.py')
t=p.read_text(encoding='utf-8-sig');i=t.index('for sign in [-1,1]:\n ball(sign*.324');j=t.index('# rough split')
t=t[:i]+"""earmat=mat('铜像 · 耳甲细节','655448',10,.55,.23,.001,'ear')
for sign in [-1,1]:
 ev=[];euv=[]
 for j in range(33):
  a=j/32
  for i in range(65):
   t=tau*i/64;u=a*cos(t);v=a*sin(t)
   ev.append((sign*(.328+.025*exp(-((a-.82)/.11)**2)-.02*exp(-((a-.4)/.26)**2)-.045*a**10+.012*v),Y+.113-.084*u+.034*v,6.834+.145*v))
   euv.append((.52+.398*u-.12*v,.5+.465*v))
 mesh('耳廓',ev,grid(64,32),earmat,euv,True)
""" + t[j:]
t=t.replace('default_value=.42','default_value=.23').replace('for i in range(0):box','for i in range(0):box')
t=t.replace('for j in range(6):box(0,-225.79','''for sign in [-1,1]:
 for j in range(7):
  box(sign*16.41,-228-j*3.6,88.45,2.66,.21,5.58,frame)
 for j in range(6):box(sign*17.69,-239,92.04+j*.36,.17,26.6,.129,frame)
 box(sign*17.67,-225.86,88.4,.21,.22,5.72,frame)
for j in range(6):box(0,-225.79''')
p.write_text(t,encoding='utf8')
