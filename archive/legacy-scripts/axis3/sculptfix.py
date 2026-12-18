from pathlib import Path
p=Path('axis3/detail.py')
t=p.read_text(encoding='utf8')
t=t.replace("for k in range(6):ball(X+.545+.098*cos(k),Y+.07,Z+.99+.088*k,.141,.143,.136,ivory)","""# raised, faceted cogwheel on the lower plinth
  rod((X+.55,Y-.087,Z+1.064),(X+.55,Y+.14,Z+1.064),.297,ivory,36)
  rod((X+.55,Y+.14,Z+1.064),(X+.55,Y+.18,Z+1.064),.108,ivory,20)
  for k in range(12):
   t=tau*k/12
   box(X+.55+.308*cos(t),Y+.05,Z+1.02+.308*sin(t),.091,.193,.099,ivory)
  flush('书册与齿轮',.012)""")
t=t.replace("box(X-.245,Y+.244,Z+2.17,.256,.092,.34,ivory,.24)","box(X-.245,Y+.244,Z+2.17,.256,.092,.34,ivory,.24);flush('石像 · 书本',.011)")
t=t.replace('for k in range(6):curve([(X-.35+.7*t,Y+.189-.062*(2*t-1)**2,Z+2.07+k*.061+.153*t+.037*sin(t*pi)) for t in np.linspace(0,1,15)],ivory,.021)',"""# diagonal pleated mantle
 for k in range(9):
  curve([(X-.387+.772*t,Y+.243-.143*(2*t-1)**2,Z+1.955+k*.043+.232*t-.06*sin(t*pi),.046+.009*sin(4*t+k)) for t in np.linspace(0,1,21)],ivory)
 sculpture([(1.718,0,0,.302,.246),(1.75,0,0,.318,.252),(1.814,0,0,.305,.248)],.023)
 if sign>0:
  for j in [-1,1]:
   sculpture([(.096,j*.196,.007,.173,.195),(.177,j*.193,0,.159,.184),(.87,j*.19,0,.213,.213),(1.424,j*.165,0,.207,.249),(1.71,j*.143,0,.169,.229),(1.793,j*.141,0,.138,.216)],.061)
 else:
  for j in range(17):
   a=tau*j/17
   curve([(X+u*sin(a+.14*z),Y+v*cos(a+.14*z),Z+z,r) for z,u,v,r in [(.63,.553,.385,.014),(.99,.47,.331,.028),(1.39,.338,.263,.021),(1.767,.268,.213,.013)]],ivory)
 for j in [-1,1]:
  sculpture([(2.226,j*.413,.042,.114,.109),(2.31,j*.39,.03,.168,.157),(2.438,j*.349,.019,.147,.164),(2.492,j*.281,.036,.103,.108)],.094)
""")
t=t.replace('ball(X+x,Y+y,Z+z,.078,.071,.107,ivory)','''ball(X+x,Y+y,Z+z,.078,.071,.107,ivory)
  if z<1.9:
   for i in range(4):curve([(X+x+.031*(i-1.5),Y+y+.033,Z+z-.056),(X+x+.031*(i-1.5),Y+y+.052,Z+z-.173+.008*i)],ivory,.017)''')
t=t.replace("subdiv(smooth(flush('北馆","smooth(flush('北馆").replace("else '书卷与花束'))))","else '书卷与花束')))")
t=t.replace('if abs','if abs').replace("o=obj('常绿灌木',old('北门黄杨').data)","o=obj('常绿灌木',old('馆前绿篱').data)")
p.write_text(t,encoding='utf8')
p=Path('axis3/show.py');p.write_text(p.read_text(encoding='utf8').replace('(22,-320,14)','(8,-297,14)'),encoding='utf8')
