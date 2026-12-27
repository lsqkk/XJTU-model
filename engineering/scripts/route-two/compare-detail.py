"""Local only. Reuse earlier references, keep source footage out of version control."""

import json
from pathlib import Path

import cv2 as cv

root = Path(__file__).resolve().parents[3]
base = root / "gallery/review"
out = base / "route-two-check"
out.mkdir(parents=True, exist_ok=True)
names = {
    19: "商城南端与树池",
    39: "商城门面",
    109: "持矛立像",
    117: "持琴坐像",
    132: "绿色连廊与圆弧转角",
    140: "艺术庭院北端",
    163: "教学楼遮阳",
    179: "分拣箱与车道",
    198: "北端门廊",
    245: "步道与园边",
    305: "强度楼门厅",
    340: "西二楼东入口",
    365: "中心三楼南翼",
    380: "硕士学院门头",
    402: "软件学院",
    410: "中三 1300",
    440: "西一楼转角",
    487: "中心三楼北侧",
}
v = cv.VideoCapture(str(next((root / "videos/actual-shooting").glob("*0127*.MP4"))))
notes = {
    19: "看商城南端台阶与树池的接触。遮阳伞已补，花池弧线和步道接缝待核。",
    39: "看招牌与台阶的相对高度。门窗反光和伞下阴影仍偏一致。",
    109: "看持矛轮廓、基座和背墙距离。侧面厚度为估算，未测背面。",
    117: "看坐像与两幅壁板的前后关系。手部、乐器和树枝遮挡需补侧照。",
    132: "看连廊底标高、转角窗与支撑。实测净高和圆弧半径待核。",
    140: "看北端两组雕像、壁板与檐口。最后一幅用 137 与 139 秒拼接。",
    163: "看竖向遮阳与窗带。外机支架、冷媒管和东侧长浮雕遮挡处未核全。",
    179: "看双桶、路缘和车道。桶面标识、车位和树距待核。",
    198: "看北端入口与外机位置。后方塔楼仍待核。",
    245: "看步道纵坡、草缘与支路开口。镜头视差较大，树冠比冬季浓密。",
    305: "看门把手、竖牌和反光后的内景。后层为实拍取样，只适合当前角度附近。",
    340: "看西二楼东侧门廊、牌位与柱面。柱面偏冷，砖缝偏淡。",
    365: "看中心三楼南翼、非机动车和绿地交界。侧道宽度及停车数量待核。",
    380: "看门后层次、侧百叶与玻璃。半开门内为实拍局部，窗格反射仍重复。",
    402: "看软件学院入口、成对竖肋和沿街车辆。车辆轮廓偏方。",
    410: "看两跑踏步、坡面和平台边缘。侧翼旧窗、叶片密度和踏面色差待细化。",
    440: "看西一楼圆窗与南面遮阳的转折。树冠有块面感，楼梯间上部待核。",
    487: "看中心三楼北门与车列、步道的关系。树形、门洞、台阶与墙色仍有偏差。",
}
rows = []
for t, name in names.items():
    fn = f"{t:03}.jpg"
    prev = base / "route-two" / fn
    ref = prev.with_name("ref-" + fn)
    if not ref.exists():
        v.set(0, t * 1000)
        ok, a = v.read()
        assert ok
        ref = out / ("ref-" + fn)
        cv.imencode(
            ".jpg", cv.resize(a, (1280, 720), interpolation=cv.INTER_AREA), [1, 95]
        )[1].tofile(ref)
    rows.append(
        [
            f"{t // 60:02}:{t % 60:02}",
            name,
            "../" + ref.relative_to(base).as_posix(),
            fn,
            "../route-two/" + fn if prev.is_file() else "",
            notes[t],
        ]
    )
v.release()
page = """<!doctype html><html lang="zh-CN"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>梧桐西道 · 0127 对照</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#121b1e;color:#ecf0e9;font:16px system-ui}main{margin:3vw auto;width:94vw}header,nav{display:flex;align-items:center;gap:10px;flex-wrap:wrap}h1{font-size:23px;margin:0 auto 0 0}button,select{color:inherit;background:#203034;border:1px solid #405357;border-radius:5px;padding:.58em .9em;font:inherit;cursor:pointer}button:disabled{opacity:.38}button[aria-pressed=true]{color:#152425;background:#b5ded3}section{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:1em auto}figure{margin:0}img{display:block;width:100%;aspect-ratio:16/9;background:#233036}figcaption,p{color:#afc4c0;font-size:14px;padding:8px 0}h2{font-size:19px}nav{margin-top:1.2em}#count{font-variant-numeric:tabular-nums;color:#b5ded3}a{color:inherit} @media(max-width:850px){section{grid-template-columns:1fr}h1{width:100%}}
</style><main><header><h1>梧桐西道 · 0127 步行复核</h1><span id=count></span><select aria-label=机位 id=pick></select><button id=prev>←</button><button id=next>→</button></header>
<nav><button id=latest>第八阶段</button><button id=earlier>第四阶段</button><span id=note></span></nav>
<section><figure><a target=_blank><img alt=实拍></a><figcaption>0127 原片缩图</figcaption></figure><figure><a target=_blank><img alt=渲染></a><figcaption id=caption></figcaption></figure></section><p id=focus style="color:#b5ded3"></p>
<p>左右键切换机位，空格切换版本，点击图像查看原尺寸。原十机位沿用第四阶段相机，新增八个近似视角。实拍与虚拟镜头未经内外参标定。日照按拍摄时间估算，常绿树冠沿用路线 1。雕塑背面和门后空间待核。</p><p>本地复核使用，禁止再分发实拍素材。未通过 85% 视觉验收。</p></main>
<script>const rows=DATA;let index=0,old=false;
const el=id=>document.getElementById(id),sel=el('pick');
rows.forEach(([t,n],i)=>sel.add(new Option(t+'　'+n,i)));
function show(i,version=false){index=(i+rows.length)%rows.length;let[t,n,ref,current,previous,focus]=rows[index];el('focus').textContent=focus;old=!!previous&&version;sel.value=index;
el('count').textContent=(index+1)+' / '+rows.length;
el('earlier').disabled=!previous;el('earlier').setAttribute('aria-pressed',old);el('latest').setAttribute('aria-pressed',!old);el('note').textContent=previous?'原机位':'新增机位';
document.querySelectorAll('img').forEach((img,j)=>{img.src=j?(old?previous:current):ref;img.parentElement.href=img.src});
el('caption').textContent=(old?'第四阶段 · 5 样本':'第八阶段 · 7 样本')+'　Cycles　'+t+' '+n}
sel.onchange=()=>show(+sel.value);el('prev').onclick=()=>show(index-1);el('next').onclick=()=>show(index+1);el('earlier').onclick=()=>show(index,true);el('latest').onclick=()=>show(index);
document.onkeydown=e=>{if(e.target===sel)return;if(e.key==='ArrowLeft')show(index-1);if(e.key==='ArrowRight')show(index+1);if(e.code==='Space'){e.preventDefault();show(index,!old)}};show(0)</script></html>"""
(out / "index.html").write_text(
    page.replace("DATA", json.dumps(rows, ensure_ascii=False)), encoding="utf8"
)
