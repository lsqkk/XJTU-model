def change(p,a,c):
 s=open(p,encoding='utf8').read();assert a in s,a
 open(p,'w',encoding='utf8').write(s.replace(a,c))
p='upgrade2.py'
change(p,'return side(u,.596','return side(-u,.596')
change(p,'def bay(A,B,h,n):','''def bay(A,B,h,n):
 if front:
  if (A[1]==B[1] and (B[0]-A[0])*(A[1]+190)>0) or (A[0]==B[0] and (B[1]-A[1])*(A[0]-36*s)<0):A,B=B,A
 elif s>0:A,B=B,A''')
change(p,"block(x,z,w-.43,.46,.61,'stone',.14)","block(x,z,w-.43,.46,.61,'stone',.14)\n   block(x,z+3.19,w-.46,.23,.81,'coolglass',.12)")
change(p,"for i in range(3):box(0,-74.56+i*.55,3.56,6,.56,.66+i*.137,'pave')","")
change(p,'box(0,-73.23,3.7,6,3.82,.795,\'pave\')','')
change(p,'1.14','1.14')
change(p,"box(0,-76.7,3.78,6,3.54,.304,'pave')","box(0,-76.7,3.78,6,3.54,.318,'pave')")
change(p,'cyl(0,-84,4.073','cyl(0,-84,4.096')
change(p,'4.175+.136','4.198+.136')
change(p,'4.481,.012','4.504,.012')
change(p,'cyl(0,-84,4.48','cyl(0,-84,4.506')
change(p,'-.73,-83.5,4.5','-.73,-83.5,4.52')
change(p,"for i in range(6):box(s*6.84,-84.47+i*.02,4.46+i*.141,1.65,.026,.017,'gold')","""for i in range(6):
  for j in range(20):
   x=s*6.84-.79+j*.081
   if j>14 and i==0:continue
   for k in range(3):box(x+.013*k,-84.48+i*.016,4.48+i*.127,.009,.012,U(.02,.06),'gold')""")
change(p,'def arch(u,d,h):return (u,-1.318+.148*h-d*.075,h)','def arch(u,d,h):return (u,-1.313+.148*h-d*.075,h)')
change(p,'mask=255-cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((4,4),np.uint8))','mask=255-cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))')
change(p,'for i in [0,1]:\n glyph(mask,0,2800,0,1040,0,2.7,.925,.654,135);break',"""glyph(mask,0,2800,0,1040,0,2.83,.973,.65,135)
for x in [-1.45,1.45]:
 bar(arch(x,.125,.147),arch(x,.125,1.15),.01,'metal')
for z in [.146,1.15]:
 bar(arch(-1.45,.125,z),arch(1.45,.125,z),.009,'metal')""")
change(p,'(3.259,0,-.033','(3.23,0,-.033')
change(p,"bar((s*.38,-.504,2.702)","bar((s*.38,-.504,2.702)")
change(p,"box(-.32,-.55,2.466,.43,.288,.041,'cast',.13)","""box(-.32,-.55,2.466,.43,.288,.041,'cast',.13)
for s in [-1,1]:
 bar((-.31,-.586,2.533),(-.312+s*.201,-.587,2.56),.02,'cast')
 for j in range(6):
  bar((-.54,-.616,2.556+j*.004),(-.73,-.588,2.686+j*.004),.012,'cast')
 bar((-.6,-.442,2.548),(-.73,-.445,2.703),.015,'cast')
bar((0,-.319,3.12),(0,-.387,2.46),.009,'blackbronze')
for i in range(4):cyl(0,-.065,3.183+.025*i,.176,.021,'cast',28)""")
p='apply2.py'
change(p," if k.startswith('10 '):",""" if k.startswith('28 '):
  for a in o.data.vertices:
   v=a.co
   if abs(v.x)<3.1 and -75.15<v.y<-75 and v.z>4.4:v.z=4.1
 if k.startswith('10 '):""")
change(p,'v.z+=1.14-.016*(-75-v.y)','''v.z+=1.15-.016*(-75-v.y)
   if abs(v.x)<30 and v.z>4.093:v.z=4.091+.1*(v.z-4.093)''')
change(p,'if math.hypot(x,y+84)<8','if math.hypot(x,y+84)<8 or (abs(x)<5 and -111<y<-84)')
change(p,"'jasper','853e32'","'jasper','693331'")
change(p,"'cast','917b5e'","'cast','897765'")
change(p,"[.48,1.57]","[.78,1.21] if name=='cast' else [.48,1.57]")
change(p,"'porphyry','a75542'","'porphyry','ad6755'")
change(p,"b.context.preferences.filepaths.save_version=0","""for name in ['E01 · 双向门框与核心筒','E02 · 顶部挑空 / 悬吊圆厅']:
 s.objects[name]['参考']='索引11、15、19–22号与 DJI_0837、0838、0840、0860'
s['优化说明']='使用新增照片和原航拍估算轮廓与标高。题字取自影像。雕塑为照片近似建模。'
b.context.preferences.filepaths.save_version=0""")

