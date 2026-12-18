p='upgrade2.py';s=open(p,encoding='utf8').read()
s=s[:s.index("group('E04")]+"""group('E04 · 场地')
box(0,-188,3.76,110,66,.11,'pave')
"""+s[s.index('def bay('):]
s=s.replace("print(len(data)","exec(open('wen.py',encoding='utf8').read())\nprint(len(data)")
open(p,'w',encoding='utf8').write(s)
p='apply2.py';s=open(p,encoding='utf8').read()
s=s.replace("k='主楼群' if","k='文治路天桥' if name.startswith('文治路') else '主楼群' if")
s=s.replace("if (-325<y","if (abs(x)<21 and -171<y<-123) or (-325<y")
s=s.replace(" for i in range(6):tree(t*13.87,-170-6.6*i,4,random.uniform(4.1,6.6),'主楼群')",""" for i in range(5):tree(t*15.4,-137-i*2.49,3.98,random.uniform(9,13),'主楼群')
 for i in range(5):tree(t*13.93,-282-6.6*i,4,random.uniform(4.1,6.6),'主楼群')""")
s=s.replace("for name in ['E01","""walkers=[a for a in s.objects if a.name.startswith('师生')]
for j in range(21):
 ob=random.choice(walkers).copy();coll['文治路天桥'].objects.link(ob)
 ob.location=(random.uniform(-6.3,6.3),random.uniform(-161,-145),8.65) if j<6 else (random.uniform(-10.7,10.7),random.uniform(-213,-171),9.39)
for name in ['E01""")
open(p,'w',encoding='utf8').write(s)

