from pathlib import Path
from PIL import Image,ImageDraw,ImageOps,ImageFont
import json,html
D=Path('axis3')
v=sorted(Path('videos').glob('*.jpg'))
r=Path('engineering/references')
exec((D/'compare.py').read_text(encoding='utf-8-sig').split("font=lambda")[0])
refs.pop('E');refs.pop('Goddess')
refs['Pool']=('腾飞塔 · 南池与柳岸','23',None,'照片 23 · 斜侧')
refs['Front']=('北馆 · 入口立面','nb',(.177,.222,.844,.849),'DJI 0875 · 提亮')
refs['Letters']=('北馆 · 门厅与牌匾','5',None,'照片 05')
refs['Torch']=('北馆东侧 · 举火炬像','statues',(0,0,.5,1),'DJI 0875 · 局部')
refs['Books']=('北馆西侧 · 持书像','statues',(.5,0,1,1),'DJI 0875 · 局部')
refs['South']=('南门 · 旧金字','front3',(0,.261,1,1),'南门实拍')
refs['North']=('北门 · 弧梁与广场','gate',None,'北门实拍')
refs['Lib']=('南馆 · 退台和钟楼','823',None,'DJI 0823')
refs['Walk']=('南馆 · 环桥与入口','q6',None,'南门 13:37:19')
refs['Tip']=('塔冠 · 拱腹与扁长尖','c5645',(.331,0,.753,1),'DJI 0865')
refs['TipN']=('塔冠 · 回折翼面','c5688',(.269,0,.691,1),'DJI 0865')
refs['Muse']=('塔下女神 · 近景','3',(.474,.654,.74,.921),'照片 03 · 局部')
refs['Square']=('塔台与池岸','v86',None,'DJI 0895 · 停水')
refs['Museum']=('西迁博物馆 · 门头','mus3',None,'博物馆实拍')
refs['Hall']=('思源学生活动中心','center3',None,'南轴实拍')
refs['Bikes']=('北馆 · 非机动车停放区','n660',(.591,.681,.858,.888),'DJI 0875 · 局部')
refs['Parked']=('北馆 · 池南车位','n6953',None,'DJI 0878 · 俯视')
special={'gate':r/'gate.jpg','front3':r/'front3.png','823':Path('photo_pass/ref823-1.png'),'mus3':r/'mus3.jpg','center3':r/'center3.png','n660':D/'n660.png'}
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
bg='#131e23'
def pair(k):
 title,p,rect,label=refs[k]
 a=ImageOps.exif_transpose(Image.open(v[int(p)-1] if p.isdigit() and p not in special else special.get(p,D/(p+'.jpg')))).convert('RGB')
 if rect:a=a.crop(tuple(round(x*y) for x,y in zip(rect,a.size*2)))
 b=Image.open(D/('done'+k+'.png')).convert('RGB')
 w,h=b.size;out=Image.new('RGB',(w*2+12,h+70),bg);d=ImageDraw.Draw(out)
 a=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS);out.paste(a,((w-a.width)//2,70+(h-a.height)//2));out.paste(b,(w+12,70))
 d.text((19,15),'实拍   /   '+label,font=font(24),fill='#a6e2ce')
 d.text((w+31,15),'模型   /   '+title,font=font(24),fill='#ede4d5')
 out.save(D/(k+'.jpg'),quality=95,subsampling=0)
 return out
extras={'Riverside':'东园 · 桥边小径','Bench':'西园 · 长椅','Bikes2':'北馆 · 共享单车与电动车','Paint':'北门 · 标线与路桩','Garden':'西园 · 白色镂雕与星形绿篱'}
order=['Front','Letters','Torch','Books','Bikes2','Bikes','Parked','Head','Side','Q','Stone','Walk','Lib','Crown','Pool','Tip','TipN','Tower','Muse','Square','Park','Bridge','Riverside','East','West','Garden','Bench','North','Paint','South','Hall','Museum']
cards=[];md=[]
for j,k in enumerate(order):
 raw=D/f'done{k}.png'
 if not raw.exists():continue
 with Image.open(raw) as im:im.verify()
 name=extras.get(k) or refs[k][0]
 file=f'{k}.jpg'
 if k in refs:
  if not (D/file).exists() or (D/file).stat().st_mtime<raw.stat().st_mtime:pair(k)
  link=f'<a href="{file}">实拍对照 ↗</a>';ref=f'[对照]({file})'
 else:link='';ref=''
 md.append(f'|{j+1:02d}|[{name}]({raw.name})|{ref}|')
 cards.append(f'<figure><a target="_blank" href="{raw.name}"><img loading="lazy" src="{raw.name}" alt="{name}"></a><figcaption><span>{j+1:02d}　{name}</span>{link}</figcaption></figure>')
(D/'gallery.html').write_text("""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>兴庆校区 · 实拍与模型</title>
<style>body{max-width:1530px;margin:auto;padding:4vw;background:#121c21;color:#ece8db;font:16px/1.6 'Microsoft YaHei',sans-serif}h1{font-size:clamp(26px,3vw,56px);margin:8px 0}p{color:#b4c4c8}a{color:#a7dcc7;text-decoration:none}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(480px,100%),1fr));gap:28px}figure{margin:0}figcaption{display:flex;justify-content:space-between;padding:12px 0}img{width:100%;display:block;height:clamp(310px,36vw,575px);object-fit:contain;background:#0e1518}header{margin-bottom:38px;border-bottom:1px solid #506267}a:hover{color:white;text-decoration:underline}</style>
<header><a href="notes.md">西安交通大学　 /　 兴庆校区　 /　 2026.12</a><h1>从图书馆到校园南北轴</h1><p>点图看完整渲染，点右下角看实拍与模型并排对照。相机、季节和光线并非完全一致。北馆雕像及东园小桥的实拍来自航拍局部，清晰度有限。</p></header><main>"""+''.join(cards)+'</main></html>',encoding='utf8')
(D/'catalog.md').write_text('# 实拍与渲染图录\n\n|编号|模型原图|实拍对照|\n|---|---|---|\n'+'\n'.join(md)+'\n',encoding='utf8')
print(len(cards),len(refs))
def contact(name,keys,w,h,n):
 out=Image.new('RGB',(n*(w+8)+8,((len(keys)+n-1)//n)*(h+48)+8),bg)
 for j,k in enumerate(keys):
  path=D/('done'+k+'.png')
  if not path.exists():continue
  a=Image.open(path).convert('RGB');a=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS)
  x=8+(w+8)*(j%n);y=8+(h+48)*(j//n)
  out.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2))
  ImageDraw.Draw(out).text((x+6,y+h+7),extras.get(k) or refs[k][0],font=font(19 if w>380 else 14),fill='#e4e3db')
 out.save(D/(name+'.jpg'),quality=94)
contact('featured',['Front','Bikes2','Pool','Riverside','Crown','Muse','Head','Side','South','Paint'],600,406,2)
contact('overview',order,322,216,4)


contact('six-views',['Front','Bikes2','Pool','Riverside','South','Paint'],600,395,2)





