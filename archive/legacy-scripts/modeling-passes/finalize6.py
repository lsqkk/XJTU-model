from pathlib import Path
p=Path('statue6.py')
s=p.read_text(encoding='utf8').replace('-.048*min(1,(x+.55)*7)','+(-.022+.079*t)*min(1,(x+.55)*7)').replace('for i,p in enumerate(pts):','''if len(pts)>=7:
  tube(pts,r,m);return
 for i,p in enumerate(pts):''')
s=s.replace('def stroke(','''def tube(pts,r,m):
 rows=[];pts=list(map(Vector,pts));last=None
 for i,p in enumerate(pts):
  a=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  v=a.orthogonal().normalized() if last is None else (last-a*last.dot(a)).normalized()
  last=v;u=a.cross(v)
  rows.append([tuple(p+r*(v*cos(t)+u*sin(t))) for t in angles(12)])
 surface(rows,m)
def stroke(''').replace('for a,bp in zip(row,row[1:]+row[:1]):rod(a,bp,.007,edge)','tube(row+[row[0]],.005,cast)').replace('for a,bp in zip(pts,pts[1:]+pts[:1]):rod(a,bp,.014,cast)','tube(pts,.014,cast)').replace('for a in angles(56)','for a in angles(72)')
p.write_text(s,encoding='utf8')
