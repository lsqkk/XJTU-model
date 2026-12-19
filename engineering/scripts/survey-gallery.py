"""Local contact sheets only. Keep complete frames and the historical camera errors visible."""

from pathlib import Path
import os, html
from PIL import Image, ImageOps, ImageDraw, ImageFont

out = Path("gallery/review/recheck")
before = out.parent / "december"
files = sorted(Path("videos/photos").glob("*/dec-??-*"), key=lambda p: p.name)
assert [p.name[4:6] for p in files] == [f"{i:02}" for i in range(1, 60)]
assert len(files) == 59 and files[53].suffix == ".txt"
sections = [
    (
        "康桥苑",
        [
            (30, "中庭与扶梯"),
            (29, "上下两段扶梯"),
            (32, "北偏东看采光顶"),
            (31, "一楼南侧餐厅"),
            (33, "东侧商业入口"),
            (34, "东侧折角与题字"),
            (28, "东侧凹廊与挑檐"),
        ],
        "按现场纠正，折角与凹廊从东侧拍摄。旧版 28、34 号机位误用西侧，不能用于量化比较。东侧店铺年代与原图不同。扶梯坡度约 35°。各层南北分区已建，二、三层内部排布、扶梯宽度与店面年代待核。",
    ),
    (
        "东南门",
        [
            (21, "校内取餐侧"),
            (13, "由校内看门区"),
            (15, "蓝篷闸机"),
            (5, "南楼与顶框"),
            (22, "仲英侧看南楼入口"),
            (11, "北侧弧楼"),
        ],
        "弧楼按杏黄墙面、角塔及设备重建，楼高及转角角度待测。架后留通道，架体两侧都能接触餐品。门区实际净宽、转角及塔楼高度按画面估计。",
    ),
    (
        "图书馆北馆",
        [(25, "门厅窗格与闸机"), (23, "半层平台回望"), (24, "转角楼梯与侧廊")],
        "楼梯、格扇和侧廊为三维结构，窗外反射来自局部采样。扶栏视差和值班台仍有差别。",
    ),
    (
        "梧桐苑与彭康路",
        [
            (42, "东门斜视 · 扶梯与步梯"),
            (46, "东门南侧斜梯"),
            (44, "东门正视"),
            (49, "东门斜视"),
            (55, "由东侧望彭康楼"),
            (40, "向北看梧桐苑"),
        ],
        "窗框、竖板、北侧梯段和西十一舍南墙已调整。玻璃反射、树形、人物姿态和密度仍不同。",
    ),
    (
        "东一、东二及附近",
        [
            (0, "电气工程学院立石"),
            (3, "东二西北角"),
            (1, "单排高窗低翼"),
            (2, "东一西南侧楼角"),
        ],
        "按原有轮廓分段。低翼与主楼的分界、屋脊和相邻楼体高度需要测量。",
    ),
    (
        "其他地点",
        [
            (35, "教一北台科技展品"),
            (36, "教一北台天线"),
            (37, "文治书院门廊"),
            (56, "西二西南石坊"),
            (58, "石坊背面"),
            (57, "西迁之履"),
        ],
        "展品及纪念物为轮廓复建，未确认的铭文、雕刻和精确位置保留待核。",
    ),
]
sections.insert(0, sections.pop(3))
extra = {21: (121, "从骑手一侧沿架后通道看"), 29: (129, "垂直于扶梯的侧视检查")}

priority = [42, 34, 28, 33, 11, 23, 25, 24, 44, 49, 46]
labels = {i: title for _, rows, _ in sections for i, title in rows}
assert len(labels) == 32
font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 24)


def make(i):
    r = out / f"{i}.png"
    source = files[i]
    old = before / r.name
    assert r.is_file()
    imgs = [(source, "实拍")]
    if old.is_file():
        imgs.append((old, "原工程 · 机位方向有误" if i in [28, 34] else "原工程"))
    imgs.append((r, "复测候选 · Cycles"))
    h = 926 if Image.open(r).height > Image.open(r).width else 604
    a = Image.new("RGB", (712 * len(imgs), h), "#11191e")
    for j, (p, k) in enumerate(imgs):
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        im.thumbnail((704, h - 66), Image.Resampling.LANCZOS)
        a.paste(im, (j * 712 + (712 - im.width) // 2, 54 + (h - 58 - im.height) // 2))
        ImageDraw.Draw(a).text((j * 712 + 16, 9), k, font=font, fill="white")
    a.save(out / f"check-{i:02d}.jpg", quality=94, subsampling=0)


for i in priority:
    make(i)


def rel(p):
    return html.escape(os.path.relpath(p, out).replace(os.sep, "/"), quote=True)


page = """<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>兴庆校区 · 主工程 v0.1.1复核</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{margin:auto;padding:2.6vw;max-width:1800px;color:#edf2f4;background:#11191e;font:16px/1.65 system-ui}small,p{color:#c5d4d9}h1{font-size:clamp(27px,4vw,52px);margin:0}h2{margin-top:2em;border-top:1px solid #586368;padding-top:1em}a{color:#9dddd1;text-decoration:none;margin-right:12px}nav{position:sticky;top:0;padding:14px 0;background:#11191eee}button{font:inherit;border:1px solid #9dddd1;background:#1f3133;color:white;padding:3px 12px;border-radius:5px;cursor:pointer}section{display:flex;gap:8px}section a{display:block;flex:1;min-width:0;margin:0}img{width:100%;object-fit:contain;background:#0b1014}section img{height:clamp(320px,40vw,820px)}.hide .old{display:none}article{margin-bottom:4em}@media(max-width:760px){section{display:block}nav{position:static}section img{height:auto}}</style>
<small>X5　/　LOCAL REVIEW</small><h1>兴庆校区 · 实拍复核</h1><p>主工程 v0.1.1。全画幅展示，点击查看原尺寸。机位与焦距由照片估计，人物、绿化、商铺年代、天气及局部纹理来源有差异。未作相似度打分。仅限本地复核。</p>
<nav><button onclick="document.body.classList.toggle('hide')">显示或隐藏原工程</button>　"""
for k, (name, _, _) in enumerate(sections):
    page += f'<a href="#s{k}">{name}</a>'
page += "</nav>"
for k, (name, rows, note) in enumerate(sections):
    page += f'<h2 id="s{k}">{name}</h2><p>{note}</p>'
    for i, title in sorted(
        rows, key=lambda q: priority.index(q[0]) if q[0] in priority else 99
    ):
        page += f"<article><h3>{title}</h3>"
        if i in priority:
            page += f'<a href="check-{i:02d}.jpg">打开并排对照图</a>'
        page += "<section>"
        for p, label, c in [
            (files[i], "实拍", ""),
            (
                before / f"{i}.png",
                "原工程 · 西侧误配" if i in (28, 34) else "原工程",
                "old",
            ),
            (out / f"{i}.png", "主工程 v0.1.1", ""),
        ]:
            if not p.is_file() and i == 24 and c == "old":
                continue
            assert p.is_file(), p
            page += f'<a class="{c}" href="{rel(p)}"><small>{label}</small><img loading="lazy" src="{rel(p)}" alt="{title} {label}"></a>'
        page += "</section>"
        if i in extra:
            j, caption = extra[i]
            page += f'<details><summary>{caption}</summary><img loading="lazy" src="{j}.png" alt="{caption}"></details>'
        page += "</article>"
(out / "index.html").write_text(page + "</html>", encoding="utf8")
