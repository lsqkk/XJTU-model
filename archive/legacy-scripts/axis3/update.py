from pathlib import Path
import cv2 as c,numpy as np
D=Path('axis3')
for i,box,n in [(8,(.018,.716,.355,.992),'grain'),(9,(.57,.28,.88,.39),'chip')]:
 a=c.imread(str(D/f'q{i}.jpg'));h,w=a.shape[:2];x,y,X,Y=box
 a=a[int(h*y):int(h*Y),int(w*x):int(w*X)]
 a=c.cvtColor(a,c.COLOR_BGR2GRAY)
 a=c.equalizeHist(a);a=c.GaussianBlur(a,(3,3),.48)
 a=np.uint8(90+a*.64);a=np.hstack((a,a[:,::-1]));a=np.vstack((a,a[::-1]));c.imwrite(str(D/(n+'.png')),a)
p=D/'build.py';t=p.read_text(encoding='utf8')
t=t[:t.index('# twin stainless')]+(D/'spire.py').read_text(encoding='utf-8-sig')+t[t.index('ink=mat(\'校徽'):]
t=t[:t.index('water=mat(')]+(D/'water.py').read_text(encoding='utf-8-sig')+t[t.index('rose=mat('):]
t=t.replace("moss=mat('潮线','515335',2)","""moss=mat('潮线','514331',2)
patina(rose,'grain.png',.61,.57)
patina(stone,'grain.png',.71,.49)
patina(clad,'chip.png',.38,.52)
for m in marbles:patina(m,'chip.png',.29,.28)
patina(rock,'grain.png',1.17,.39)
patina(white,'grain.png',1.45,.15)""").replace('box(0,182,-2.87,35,72,.9,stone)','box(0,182,-2.87,35,72,.9,moss)').replace("box(0,Y,Z+.98,1.53,1.25,.38,stone)","box(0,Y,Z+.98,1.53,1.25,.38,stone);flush('女神 · 基石',.016)").replace("mod.strength=.095","mod.strength=.077")
p.write_text(t,encoding='utf8')
p=D/'render3.py';t=p.read_text(encoding='utf8').replace("views={","views={'Tip':((6,192,28),(0,208,27.1),57,3,4),'TipN':((-6,224,29),(0,208,27.1),57,3,4),'Square':((-22,235,28),(0,203,-1.4),31,4,3),").replace("251,1.4),(0,207,12),40","253,1.4),(0,207,13),39")
p.write_text(t,encoding='utf8')
