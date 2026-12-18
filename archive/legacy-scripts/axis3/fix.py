from pathlib import Path
p=Path('axis3/build.py')
t=p.read_text(encoding='utf8')
t=t.replace(" part(a,[(0,1,2,3,4,5,6,7,8)],oxide)",""" # close the concave recess in strips along the underside
 for j in range(4,8):
  def underside(k):
   x,y,z=a[k]
   return (x,Y-.289,H+3.24)
  part([a[j],a[j+1],underside(j+1),underside(j)],[(0,1,2,3)],oxide)
 part([a[0],a[1],a[2],a[3],a[4],underside(8)],[(0,1,2,3,4,5)],oxide)""")
t=t.replace("part([(x,Y+y,H)","box(0,Y-.485,H-.083,1.76,.51,.104,clad)\npart([(x,Y+y,H)")
t=t.replace(".52*(1-t)",".69*sqrt(1-t)").replace(".82*(1-t)",".94*sqrt(1-t)")
t=t.replace("if i%3==0:rod(rail(a,0),rail(a,.99),.081,stone)","if i%3==0:rod(rail(a,0),rail(a,.99),.081,stone)\n  if i==23:rod(rail(B,-.13),rail(B,.99),.086,stone)")
t=t.replace('-.23,2.3,.29,stone)','-.37,2.3,.43,stone)').replace('for i in range(-4,5):\n for j in range(11):','for i in []:\n for j in range(11):')
t=t.replace("for j in range(25):box(0,219+j,-1.7,35.9,.022,.009,clad)","for j in range(25):box(0,219+j,-1.7,35.9,.022,.009,clad)")
t=t.replace("for i in range(4):\n  a=section","for i in range(4):\n  a=section")
t=t.replace("p.inputs['Transmission Weight'].default_value=.27","p.inputs['Transmission Weight'].default_value=.18").replace("1.31,.35,.021","1.31,.49,.038").replace("3.8,.35,.009","3.8,.42,.013").replace("'.138,.078","'.138,.078")
p.write_text(t,encoding='utf8')
p=Path('axis3/render3.py');t=p.read_text(encoding='utf8')
t=t.replace('10 if tag','8 if tag').replace("1000 if tag=='final' else 560","(1000 if k in ['Head','Side','Pool','Square','Crown','Park'] else 864) if tag=='final' else 520")
p.write_text(t,encoding='utf8')
