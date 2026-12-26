from pathlib import Path
p=Path('south_geo.py')
s=p.read_text(encoding='utf8').split('pickle.dump')[0]
s=s.replace('stamp(cn,7.5,1.42','stamp(np.pad(up(cv.imread("mao3.png",-1)[:,:,3],4),12),7.34,1.36').replace('stamp(en,7.39,1.42','from PIL import Image,ImageDraw,ImageFont\nexec(Path("museum_geo.py").read_text(encoding="utf8").split("group(")[0])\nstamp(word("XI’AN JIAOTONG UNIVERSITY","arialbd",200),7.32,.61').replace('box(0,Y,3.73','box(0,-592,3.79,53,16,.155,"road")\nbox(0,Y,3.73').replace('for k in range(5):\n   ang','for k in range(7):\n   ang').replace('dist=U(.54,1.19)','dist=U(.25,.85)').replace('U(.009,.032)','U(.005,.018)').replace('if sign>0:stamp','if sign>0:stamp')
s+="""
group('思源广场 · 两侧行车坡道')
for t in [-1,1]:
 mesh([(t*x,y,z) for h in (0,1) for x,y,z in [(22,-550,3.7+.26*h),(39,-550,3.7+.26*h),(39,-522.5,3.7+3.53*h),(22,-522.5,3.7+3.53*h)]],faces,'road')
 for x in [22,38.9]:bar((t*x,-550,4.01),(t*x,-522.5,7.3),.14,'grey')
 for j in range(7):
  x=t*(17.22+j*3.3)
  box(x,-517,7.23,.068,5,.009,'white')
exec(Path('museum_geo.py').read_text(encoding='utf8'))
pickle.dump(dict(data),open('south.bin','wb'))
"""
p.write_text(s,encoding='utf8')
p=Path('south_apply.py')
s=p.read_text(encoding='utf8').replace("'17 校园建筑 / 思源活动中心'","'17 校园建筑 / 西迁博物馆','17 校园建筑 / 思源活动中心'").replace('and abs(x)<42 and -589<y<-405','and (abs(x)<42 and -589<y<-405 or 41<x<91 and -542<y<-475)').replace("[('garnet'","[('travertine','d1c6ac',.03,.49),('newgold','e9a46e',.64,.26),('garnet'").replace("'8c503e'","'723e30'").replace('=.47','=.33').replace('=3200','=2280').replace('=.79','=.84').replace('walkers=[',"""for j in range(10):tree(79,-511-j*3.1,4,random.uniform(6,10),'Alder')
for j in range(7):tree(59,-522-j*2.54,4.05,random.uniform(3,5),'Beech')
for j in range(6):tree(59.5,-484-j*3,4.05,random.uniform(6,8),'Alder')
for j in range(9):tree(39,-418-j*6.1,3.96,random.uniform(9,14),'Plane0')
walkers=[""")
p.write_text(s,encoding='utf8')
p=Path('review3.py');p.write_text(p.read_text(encoding='utf8').replace('names=dict(North','names=dict(Museum="西迁博物馆 · 新门头",East="西迁博物馆 · 西南视角",North').replace('1360,2400','1360,3360'),encoding='utf8')
