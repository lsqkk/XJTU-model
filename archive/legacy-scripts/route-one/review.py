"""Generate a local-only comparison contact sheet and a linked inspection page."""
import cv2 as cv
import numpy as np
from pathlib import Path
import json
import sys
root=Path('.')
out=root/'gallery/review/route-one'
renders=root/'gallery/route-one'
out.mkdir(exist_ok=True,parents=True)
names={3:'东 21 · 门厅向外',6:'东 21 · 阅读角',11:'东 21 · 门前小广场',18:'东 21 · 门楣',19:'东 21 · 弧窗与连廊',23:'东 21 · 双柜细节（局部）',24:'东 21 · 自动售货机',25:'东 3 · 校园卡管理中心',34:'东 3 · 医保与通信服务',43:'东 3 · 数字金融体验中心',49:'从东 3 看东 2',58:'东 2 · 西入口',62:'东 2 · 瓷砖与转角窗',70:'文治路 · 棕榈与过街线',75:'康桥苑 · 北立面',86:'康桥苑 · 北侧步道',144:'小广场 · 东北角',150:'康桥苑西 · 喷泉广场',165:'文治路 · 单车带',170:'文治路 · 分类垃圾桶',180:'靠右通行与银行东墙',207:'主楼 A · 中银慧谷',222:'文治路 · 天桥东口',235:'天桥下 · 人行通道',264:'主楼 B · 西向步道',300:'彭康楼 · 东北角',302:'彭康楼 · 铭牌与坡道',306:'彭康楼 · 北入口',323:'彭康楼 · 北立面',345:'西端花池与人行道'}
if '--extract' in sys.argv:
    cap=cv.VideoCapture(str(next((root/'videos/actual-shooting').glob('*0126*.MP4'))))
    for t in names:
        cap.set(0,t*1000);ok,im=cap.read()
        assert ok and im.shape[:2]==(2160,3840)
        assert cv.imwrite(str(out/f'dji-{t:03d}.jpg'),cv.resize(im,(1280,720),interpolation=cv.INTER_AREA),[1,95])
    cap.release()
items=[(t,f'{t//60:02d}:{t%60:02d}',name) for t,name in names.items()]
template="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>仲英至文治路 · 路线 1 实拍复核</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#121817;color:#f3f2ec;font:15px/1.55 system-ui,sans-serif}main{max-width:1920px;padding:3vw;margin:auto}header,nav,.tools{display:flex;align-items:center;justify-content:space-between;gap:.6em;flex-wrap:wrap}small,time{color:#b5c4bb;letter-spacing:.1em}h1{font-size:clamp(20px,2.3vw,36px);margin:.16em 0 .55em}select,button,a{font:inherit;color:inherit;background:#26332e;border:1px solid #42534d;border-radius:6px;padding:8px 13px;text-decoration:none;cursor:pointer}button:hover,a:hover,.on{background:#e7c07b;color:#162320}section{display:grid;grid-template-columns:1fr 1fr;gap:1vw;margin-top:1.4em}figure{margin:0}img{display:block;width:100%;aspect-ratio:16/9}figcaption{margin:.6em 0;color:#c5d2c7}p{color:#bac9bf}nav{justify-content:flex-start;margin-top:2em}nav a{font-size:13px}section.large{grid-template-columns:1fr;max-width:1280px;margin:auto}section.large figure{margin-top:14px}@media(max-width:850px){section{grid-template-columns:1fr}select{max-width:100%}}
</style><main><header><div><small>DJI 0126　/　兴庆校区　/　路线 1</small><h1 id="title"></h1></div><div class="tools"><button id="back">←</button><select id="pick" aria-label="机位"></select><button id="next">→</button><button id="mode">大图纵排</button></div></header>
<section id="pair"><figure><img id="ref" alt="实拍"><figcaption>01　实拍　·　2026 年 12 月 24 日</figcaption></figure><figure><img id="render" alt="总装渲染"><figcaption>02　Blender 总装　·　Cycles</figcaption></figure></section>
<p>按左右键切换。镜头取相近视角，未做像素配准。模型保留常绿树冠，光照与车流、人物位置有差异。仅供本地复核。</p><nav id="index"></nav></main>
<script>
const shots=DATA,el=id=>document.getElementById(id),pick=el('pick');
let i=0;
shots.forEach(([t,time,label],j)=>{pick.add(new Option(time+'　'+label,j));const a=document.createElement('a');a.href='#'+t;a.textContent=time+' '+label;el('index').append(a)});
function show(){i=Math.max(0,shots.findIndex(row=>row[0]===Number(location.hash.slice(1))));let [t,time,label]=shots[i],file=String(t).padStart(3,'0')+'.jpg';pick.value=i;el('title').textContent=time+'　'+label;el('ref').src='dji-'+file;el('render').src='../../route-one/'+file;[...el('index').children].forEach((a,j)=>a.classList.toggle('on',j===i))}
function jump(j){location.hash=shots[(j+shots.length)%shots.length][0]}
pick.onchange=()=>jump(+pick.value);el('back').onclick=()=>jump(i-1);el('next').onclick=()=>jump(i+1);el('mode').onclick=()=>el('mode').textContent=el('pair').classList.toggle('large')?'并排对照':'大图纵排';window.onhashchange=show;window.onkeydown=e=>{if(e.target===pick)return;if(e.key==='ArrowLeft')jump(i-1);if(e.key==='ArrowRight')jump(i+1)};show()
</script></html>"""
(out/'index.html').write_text(template.replace('DATA',json.dumps(items,ensure_ascii=False)),encoding='utf8')
if '--extract' in sys.argv:sys.exit()
rows=[]
for t in names:
    images=[cv.imread(str(p)) for p in (out/f'dji-{t:03d}.jpg',renders/f'{t:03d}.jpg')]
    assert all(im is not None and im.shape[1]*9==im.shape[0]*16 for im in images),t
    if t in (24,34,58,150,302,323):rows.append(np.hstack([cv.resize(im,(640,360),interpolation=cv.INTER_AREA) for im in images]))
cv.imwrite(str(out/'comparison.jpg'),np.vstack(rows),[1,94])
print('Verified',len(names),'pairs')

