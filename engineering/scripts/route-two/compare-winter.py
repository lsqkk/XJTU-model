"""Local contact sheets. Read checked observations from the latest handoff table."""

import json
import re
from pathlib import Path

import cv2 as cv
import numpy as np

root = Path(__file__).resolve().parents[3]
base = root / "gallery/review"
out = base / "route-two-parallax"
doc = (root / "docs/route-two-handoff.md").read_text(encoding="utf8")
notes = re.findall(r"^\| (\d{3}) \| ([^|]+) \| ([^|]+) \|$", doc, re.M)
assert len(notes) == len(set(t for t, _, _ in notes)) == 20
video = cv.VideoCapture(str(next((root / "videos/actual-shooting").glob("*0127*.MP4"))))
rows = []
for t, name, note in notes:
    f = t + ".jpg"
    ref = next(
        (
            base / k / ("ref-" + f)
            for k in ["route-two", "route-two-check"]
            if (base / k / ("ref-" + f)).exists()
        ),
        None,
    )
    if not ref:
        assert t in ("100", "120")
        video.set(0, int(t) * 1000)
        ok, a = video.read()
        assert ok and a.shape[:2] == (2160, 3840)
        ref = out / ("ref-" + f)
        cv.imencode(
            ".jpg", cv.resize(a, (1280, 720), interpolation=cv.INTER_AREA), [1, 95]
        )[1].tofile(ref)
    frames = []
    for path, label in [
        (ref, "0127 实拍"),
        (base / "route-two-check" / f, "阶段八"),
        (base / "route-two-winter" / f, "阶段十"),
        (out / f, "阶段十一"),
    ]:
        if label == "阶段八" and t in ("100", "120"):
            continue
        a = cv.imdecode(np.fromfile(path, np.uint8), 1)
        assert a is not None
        if label != "0127 实拍":
            assert a.shape[:2] == (360, 640)
        gray = cv.cvtColor(
            cv.resize(a, (640, 360), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY
        )
        values = np.percentile(gray, [10, 50, 90]).astype(int).tolist()
        frames.append(["../" + path.relative_to(base).as_posix(), label, values])
    rows.append([t, name, note, frames])
video.release()
page = """<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>梧桐西道 · 冬季复核</title>
<style>
body{margin:0;background:#121a1a;color:#edf1ee;font:16px/1.65 system-ui,sans-serif}
main{max-width:1580px;margin:auto;padding:2.5vw}
header,nav{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
h1{font-size:22px;margin:0 auto 0 0}button,select{font:inherit;color:inherit;padding:6px 12px;border:1px solid #53665f;border-radius:5px;background:#24312f;cursor:pointer}
button[aria-pressed=true]{background:#c5e6d7;color:#102720}button:disabled{opacity:.35}
section{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:16px}img{width:100%;display:block}figure{margin:0}
figcaption,footer{color:#b0c2bf;font-size:14px;padding:6px 0}p{color:#caeddd}nav{margin-top:18px}
@media(max-width:820px){section{grid-template-columns:1fr}h1{width:100%}}
</style><main><header><h1>路线二　梧桐西道至中心三楼</h1><span id=count></span><select id=shot aria-label=机位></select><button id=prev>←</button><button id=next>→</button></header>
<nav><span>右图</span><button id=latest>十一 · 返修</button><button id=winter>十 · 冬季</button><button id=check>八 · 基线</button></nav>
<section><figure><a target=_blank><img alt=实拍></a><figcaption></figcaption></figure><figure><a target=_blank><img alt=模型></a><figcaption></figcaption></figure></section>
<p id=note></p><footer>方向键切换机位，空格切换阶段，点击图片看原尺寸。100、120 秒为补充视角。<br>
Cycles 640 × 360，7 样本降噪。阶段十、十一的天空、太阳及显示参数与阶段八不同。灰度为画面第 10、50、90 百分位，供检查曝光。镜头未经标定，画幅内容有差异，不能据此评分。<br>仅限本地复核。雕像背面及室内尚待测量，未通过 90% 视觉验收。</footer></main>
<script>
const data=DATA, el=x=>document.getElementById(x),select=el('shot'),buttons=['latest','winter','check'].map(el);
let i=0,version=0;
data.forEach(([t,name],j)=>select.add(new Option(t+' s　'+name,j)));
function show(j,v=0){
 i=(j+data.length)%data.length;select.value=i;
 const [t,name,note,frames]=data[i];version=v%(frames.length-1);
 el('count').textContent=(i+1)+' / '+data.length;el('note').textContent=note;
 buttons.forEach((b,k)=>{b.disabled=k>=frames.length-1;b.setAttribute('aria-pressed',k===version)});
 document.querySelectorAll('figure').forEach((fig,k)=>{
 const [url,label,values]=frames[k?frames.length-1-version:0];
 fig.querySelector('a').href=url;fig.querySelector('img').src=url;
 fig.querySelector('figcaption').textContent=label+'　灰度 '+values.join(' / ')})}
buttons.forEach((b,k)=>b.onclick=()=>show(i,k));
select.onchange=()=>show(+select.value);el('prev').onclick=()=>show(i-1);el('next').onclick=()=>show(i+1);
document.onkeydown=e=>{if(e.target===select)return;if(e.key==='ArrowLeft')show(i-1);if(e.key==='ArrowRight')show(i+1);if(e.code==='Space'){e.preventDefault();show(i,version+1)}};show(0)
</script></html>"""
(out / "index.html").write_text(
    page.replace("DATA", json.dumps(rows, ensure_ascii=False)), encoding="utf8"
)
