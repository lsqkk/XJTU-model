from pathlib import Path
p=Path('statue6.py')
s=p.read_text(encoding='utf8')
s=s.replace('  oval(*p,r,r,r,m)','  if len(pts)<8:oval(*p,r*.92,r*.92,r*.92,m)').replace('x+.04*sgn+a,-.673+.56*a*a','x+.037*sgn+a,-.648+4.9*a*a')
s=s.replace('1.02,.87,.09,dark','.88,.66,.09,dark').replace("box(sgn*.492,-.543,2.635,.121,.064,.065,edge)","box(sgn*.492,-.543,2.635,.121,.064,.065,dark)")
s=s.replace('.053*sgn*sin(t)', '.038*sgn*sin(t)*min(1,(10-j)/4)').replace('(.333,.029,3.16,.123,.151),(.262,.039,3.235,.077,.102),(.203,.045,3.257,.044,.077)','(.322,.029,3.153,.128,.151),(.28,.041,3.196,.119,.132),(.243,.047,3.224,.102,.109),(.21,.049,3.246,.076,.088),(.171,.052,3.253,.064,.072)')
s=s.replace('if False else [(.141*sin(a),.041-.157*cos(a),3.284+.031*j-.047*exp(-((a-.21*j)/.49)**2)) for a in angles(48)]','').replace('np.linspace(-pi,pi,40)','[pi*t/36 for t in range(-36,37)]').replace('rod(a,bp,.012,edge if j==2 else cast)','rod(a,bp,.014,cast)')
s=s.replace('z+.009*j+.024*sin(t*pi)-.014*t+.007*sin(t*6+x*12)','z+.005*j+.024*sin(t*pi)-.014*t+.007*sin(t*6+x*12)-.048*min(1,(x+.55)*7)').replace('z-.0077','z-.00498').replace('z-.009','z-.00498')
s=s.replace('(.393,-.536,2.711)','(.393,-.536,2.711)').replace('(-.469,-.501,2.79),(-.438,-.505,2.778)','(-.469,-.501,2.747),(-.438,-.505,2.724)').replace('(-.515,-.488,2.806)','(-.515,-.488,2.778)')
s=s.replace('(.009 if lid==1 else .006)','(.01 if lid==1 else .006)').replace('stroke(pts,.004,cast if lid<0 else edge)','stroke(pts,.0036,cast)').replace('.0037,dark)', '.0048,dark)').replace('.0054,dark)', '.0051,cast)').replace('oval(.138*sign,.009,3.437,.022,.032,.051)','oval(.131*sign,.009,3.437,.024,.032,.051)').replace('.153*sign','.145*sign').replace('.149*sign','.144*sign')
s=s.replace('oval(0,-.18,3.444,.024,.022,.022)','oval(0,-.181,3.444,.022,.019,.018)').replace('(.005,.0057,cast),(-.005,.0065,edge)','(.005,.0052,cast),(-.005,.0057,cast)').replace('3.341),(x*.6,-.126,3.293+abs(x)*.31)','3.341),(x*.6,-.146,3.304+abs(x)*.31)').replace('finish()\nfor o in s.objects:',"""V[:]=[(31+(x-31)*1.08,-239+(y+239)*1.092,7.23+(z-7.23)*1.082) for x,y,z in V]
finish()
for o in s.objects:""")
p.write_text(s,encoding='utf8')
