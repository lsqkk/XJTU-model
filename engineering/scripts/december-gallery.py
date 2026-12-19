"""Generate the local bilingual-source contact index and side-by-side review."""
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import os,html,json
out=Path('gallery/review/december');out.mkdir(parents=True,exist_ok=True)
files = sorted(Path("videos/photos").glob("*/dec-??-*"), key=lambda p: p.name)
assert [p.name[4:6] for p in files] == [f"{i:02}" for i in range(1, 60)]
assert len(files)==59 and files[53].suffix=='.txt'
source={i:p for i,p in enumerate(files) if p.suffix=='.jpg'}
assert len(source)==58
sections=[
('康桥苑',[(30,'中庭与扶梯'),(29,'上下两段扶梯'),(32,'北偏东看采光顶'),(31,'一楼南侧餐厅'),(33,'东侧商业入口'),(34,'东侧折角（旧模型误用西侧机位）'),(28,'东侧凹廊与挑檐（旧模型误用西侧机位）')],'扶梯坡度约 35°。各层南北分区已建，二、三层内部排布、扶梯宽度与店面年代待核。'),
('东南门',[(21,'校内取餐侧'),(13,'由校内看门区'),(15,'蓝篷闸机'),(5,'南楼与顶框'),(22,'仲英侧看南楼入口'),(11,'北侧弧楼')],'架后留通道，架体两侧都能接触餐品。门区实际净宽、转角及塔楼高度按画面估计。'),
('图书馆北馆',[(25,'门厅窗格与闸机'),(23,'半层平台回望')],'楼梯、格扇和侧廊为三维结构，窗外反射来自局部采样。扶栏视差和值班台仍有差别。'),
('梧桐苑与彭康路',[(42,'东门斜视 · 扶梯与步梯'),(46,'东门南侧斜梯'),(44,'东门正视'),(49,'东门斜视'),(55,'由东侧望彭康楼'),(40,'向北看梧桐苑')],'入口竖板、挑檐、台阶和停车带为重点。树冠、入口两侧店铺、沿路宿舍仍以背景体量为主。'),
('东一、东二及附近',[(0,'电气工程学院立石'),(3,'东二西北角'),(1,'单排高窗低翼'),(2,'东一西南侧楼角')],'按原有轮廓分段。低翼与主楼的分界、屋脊和相邻楼体高度需要测量。'),
('其他地点',[(35,'教一北台科技展品'),(36,'教一北台天线'),(37,'文治书院门廊'),(56,'西二西南石坊'),(58,'石坊背面'),(57,'西迁之履')],'展品及纪念物为轮廓复建，未确认的铭文、雕刻和精确位置保留待核。')]
sections.insert(0,sections.pop(3))
extra={21:(121,'从骑手一侧沿架后通道看'),29:(129,'垂直于扶梯的侧视检查')}
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>兴庆校区 · 实景复核</title>
<style>body{background:#10171b;color:#f4f2eb;font:16px/1.65 system-ui;margin:0 auto;max-width:1560px;padding:3vw}h1{font-size:clamp(30px,4vw,62px);margin:0}p,small{color:#bec9ce}h2{margin-top:3em;border-top:1px solid #506065;padding-top:1em}a{color:#9fd7c9;text-decoration:none;margin-right:1em}section{display:grid;grid-template-columns:1fr 1fr;gap:10px}section img{width:100%;height:clamp(300px,40vw,800px);object-fit:contain;background:#0c1013}details img{width:160px;vertical-align:middle;margin:6px}nav{background:#10171bf5;position:sticky;top:0;padding:15px 0}summary{cursor:pointer}article{margin-bottom:3em}@media(max-width:680px){section{display:block}nav{position:static}}</style>
<small>X5　 /　 DECEMBER　 /　 LOCAL REVIEW</small><h1>兴庆校区 · 实景复核</h1><p>左侧实拍，右侧 Cycles 渲染。点击图片打开原尺寸。保留原机位差异，冬季积雪与积水未加入模型。部分表面使用实拍局部纹理，画面不用于计算独立相似度。</p><nav>"""
page+=''.join(f'<a href="#g{k}">{name}</a>' for k,(name,_,_) in enumerate(sections))+'<a href="#all">全部原片</a></nav>'
def tag(p,title):
 link=os.path.relpath(p,out).replace(os.sep,'/')
 return f'<a href="{link}"><small>{title}</small><img loading="lazy" alt="{title}" src="{link}"></a>'
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
# Pass the original feedback screenshot as an optional argument for the local triptych.
import sys
board=out/'wutong-review.jpg'
if len(sys.argv)>1:
 a=Image.new('RGB',(2160,1030),'#10171b')
 for j,(p,label) in enumerate(zip([source[42],sys.argv[1],out/'42.png'],['实拍 · 梧桐苑东门','调整前 · 用户截图','调整后 · Cycles'])):
  im=ImageOps.exif_transpose(Image.open(p)).convert('RGB')
  im=ImageOps.contain(im,(712,954),Image.Resampling.LANCZOS)
  a.paste(im,(j*720+(720-im.width)//2,62+(954-im.height)//2))
  ImageDraw.Draw(a).text((j*720+18,12),label,font=font,fill='#eff3ef')
 a.save(board,quality=95,subsampling=0)
if board.exists():
 page+='<a href="wutong-review.jpg"><img style="width:100%" src="wutong-review.jpg" alt="实拍、用户反馈旧版和返工结果"></a>'
if (out/'lettering.jpg').exists():
 page+='<p><a href="lettering.jpg">文治书院题字选型</a></p>'
for k,(name,items,note) in enumerate(sections):
 page+=f'<h2 id="g{k}">{name}</h2><p>{note}</p>'
 for i,title in items:
  r=out/f'{i}.png'
  assert r.exists(),r
  page+=f'<article><h3>{title}</h3><section>'+tag(source[i],'实拍')+tag(r,'模型')+'</section>'
  imgs=[ImageOps.exif_transpose(Image.open(source[i])),Image.open(r)]
  a=Image.new('RGB',(1440,914 if imgs[0].height>imgs[0].width else 612),'#10171b')
  for j,im in enumerate(imgs):
   im.thumbnail((712,a.height-62),Image.Resampling.LANCZOS)
   a.paste(im,(j*720+(720-im.width)//2,58+(a.height-62-im.height)//2))
   ImageDraw.Draw(a).text((j*720+16,10),title+'    /    '+['实拍','模型'][j],font=font,fill='#eff3ef')
  a.save(out/f'pair-{i:02d}.jpg',quality=94)
  if i in extra:
   n,caption=extra[i];page+=f'<p>{caption}</p><img style="max-width:100%" src="{n}.png">'
  page+='</article>'
page+='<h2 id="all">全部原片 · 58 张</h2><p>未在上面并排展示的画面用于辅助核对，未逐张复现。</p>'
for folder in sorted(set(p.parent for p in source.values())):
 page+=f'<details open><summary>{folder.name}</summary>'+''.join(tag(p,str(i+1)) for i,p in source.items() if p.parent==folder)+'</details>'
(out/'index.html').write_text(page+'</html>',encoding='utf8')
