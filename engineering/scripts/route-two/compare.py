"""Local-only 0127 reference sheets. Do not distribute frame derivatives."""

from pathlib import Path

import cv2 as cv

root = Path(__file__).resolve().parents[3]
out = root / "gallery/review/route-two"
shots = {
    19: "商城与步道",
    39: "沿街开间",
    140: "艺术庭院",
    163: "水平窗带",
    245: "红黄步道",
    305: "材料学院",
    340: "西二楼",
    365: "中心三楼南翼",
    380: "硕士学院入口",
    410: "中三 1300",
}
v = cv.VideoCapture(str(next((root / "videos/actual-shooting").glob("*0127*.MP4"))))
html = """<!DOCTYPE html><meta charset=utf-8><title>梧桐西道 · 0127</title>
<style>body{background:#171c21;color:#e2e6ea;margin:4%;font:16px system-ui}article{display:grid;grid-template-columns:1fr 1fr;gap:5px}img{width:100%}h2{margin-top:2.5em}a{color:#9cd9c3}</style>
<h1>梧桐西道 · 0127 步行复核</h1>左为原片缩图，右为 Cycles 近似机位。光照与树冠季节不同。仅供本地核对。<p>"""
html += "　".join(f'<a href="#t{t}">{s}</a>' for t, s in shots.items())
for t, s in shots.items():
    v.set(0, t * 1000)
    frame = cv.resize(v.read()[1], (1280, 720), interpolation=cv.INTER_AREA)
    cv.imencode(".jpg", frame, [1, 94])[1].tofile(out / f"ref-{t:03}.jpg")
    html += f'<h2 id="t{t}">{t // 60:02}:{t % 60:02}　{s}</h2><article><img src="ref-{t:03}.jpg"><img src="{t:03}.jpg"></article>'
(out / "index.html").write_text(html, encoding="utf8")
