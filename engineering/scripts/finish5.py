from pathlib import Path
p=Path('ring5.py')
s=p.read_text(encoding='utf8').replace('3.77,29,20,5.59','3.77,29,20,5.52').replace('for j in range(6):\n  x=s*(1.51+j*3.11)','for j in range(3):\n  x=s*(1.3+j*2.97)').replace('8.632,1.52,.136,.062','8.648,1.52,.136,.045').replace('8.606,1.25,.073,.046','8.635,1.25,.073,.014').replace('box(s*19,-267,23.47','box(s*18.06,-267,9.36,3.7,8.1,14.15,\'tile\')\n   box(s*19,-267,23.47').replace("box(s*19,-267,23.47","box(s*19,-267,23.47").replace('box(x,y-.176,3.873,5.98,.353,z-3.873','box(x,y-.176,3.76,5.98,.353,z-3.76').replace('box(x,y-.328,z-.017','box(x,y-.328,z-.017')
s=s.replace('for j in range(10):\n  y=-229.92','for j in range(10):\n  y=-229.92')
p.write_text(s,encoding='utf8')
p=Path('apply5.py')
s=p.read_text(encoding='utf8').replace('for img in b.data.images:',"""for y,z,w,energy in [(-232,12.23,5,420),(-239,12.23,5,490),(-246,12.23,5,420),(-255,8.53,6,325)]:
 l=b.data.lights.new('环廊 · 顶棚反射','AREA');l.energy=energy;l.shape='RECTANGLE';l.size=w;l.size_y=4;l.color=(1,.922,.834)
 o=b.data.objects.new('廊灯',l);c.objects.link(o);o.location=(0,y,z)
for img in b.data.images:""")
p.write_text(s,encoding='utf8')
p=Path('pairs5.py')
s=p.read_text(encoding='utf8').replace("views={'Ring'","views={'Shop':((9,-252,5.65),(0,-259.5,6.8),28),'Ring'")
p.write_text(s,encoding='utf8')
