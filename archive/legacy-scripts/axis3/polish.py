from pathlib import Path
p=Path('axis3/build.py');t=p.read_text(encoding='utf8')
t=t.replace('v.append((x*.005,Y-d*.005','v.append((x*.00525,Y-d*.005').replace('14*g(0,162,9,9)','9*g(0,162,9,9)').replace('10*g(0,144,7,23)','8*g(0,144,7,23)').replace('(.327-.038*u','(.342-.039*u').replace('Y+.102-.067*u','Y+.102-.082*u').replace('6.834+.15*v','6.834+.157*v')
t=t.replace("bs.inputs['Emission Strength'].default_value=.23","""bs.inputs['Emission Strength'].default_value=.17
bs.inputs['Specular IOR Level'].default_value=.125
bs.inputs['Metallic'].default_value=.095""")
t=t.replace('earmat=mat','''for o in list(s.objects):
 if o.name.startswith('师生.') and 109<=int(o.name.split('.')[1])<=116:hide(o)
earmat=mat''')
t=t.replace('uv.append((i/N,j/K))','uv.append((i/N,j/K+.013*exp(-((z-136)/52)**2)))')
t=t.replace('for z in [25.1,36.04,48.1,60.5,65.37]:','for z in [25.1,37.9,51.44,64.65]:').replace('box(0,-227.98,z+.163*j,7.66,.24,.082,frame)','box(0,-226.81,z+.191*j,7.66,.24,.121,steel)')
t=t.replace('box(0,-225.09,91.13,1.24,1.48,2.96,tile)','box(0,-225.57,90.52,1.24,.44,1.44,frame)').replace('for k in range(14):\n  z=18.27','for k in range(14):\n  z=18.27')
t=t.replace('for i in range(4):\n  x=a*(2.45+i*5.02)','for i in range(4):\n  x=a*(2.45+i*5.02)')
t=t.replace('box(a*6.7,-225.95','box(a*6.7,-226.3')
t=t.replace('# rough split slab','''# rough split slab''')
p.write_text(t,encoding='utf8')
p=Path('axis3/render3.py');t=p.read_text(encoding='utf-8-sig').replace('(-2.86,-44.52,6.49)','(-2.63,-45.05,6.46)').replace('(8,-110,9)','(18,-110,9)').replace('(-.34,-46.6,6.49)','(-.4,-46.6,6.52)').replace('12 if tag','10 if tag')
t=t.replace("D.parent/'x3.blend'","D.parent/'x3-plus.blend'")
p.write_text(t,encoding='utf8')
p=Path('axis3/prep.py');t=p.read_text(encoding='utf-8-sig').replace('-.61*abs(X),108,334','-.61*abs(X),108,334').replace('p=p[:,:,None]*np.array([.70,.765,.823])+4','p=np.clip((p-112)*1.1+109,0,248)[:,:,None]*np.array([.72,.79,.849])+2')
p.write_text(t,encoding='utf8')
