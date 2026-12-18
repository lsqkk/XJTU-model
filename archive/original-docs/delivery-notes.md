> 历史快照：本文保留 2026-12-18 整理前的路径与文件名；当前入口见 [README](../../README.md)，大文件策略见 [docs/large-files](../../docs/large-files.md)。

# 西安交通大学 · 兴庆校区

用 Blender 4.5.3 LTS 打开「兴庆校区.blend」。场景以米为单位，北为 +Y，原点在钱学森图书馆南馆。相机有 432 帧关键帧，时间轴标记可切换广场、东立面、入口、南馆正面和北门。演示片 Xingqing.mp4 重新剪辑了镜头顺序，采用 Cycles 渲染及光流补帧、合成配乐。视频中梧桐秋色与夏季馆前绿化来自不同季节的参考。

## 如何核对

- DJI_0823、0826、0827、0828、0850、0861 对应入口、外楼梯、退台、钟楼、屋顶平面和正面高视角。南门厅的六字和落款按提供的近照提取轮廓并挤出。sedum.jpg 仅来自 DJI_0861 屋顶草层局部。
- DJI_0833 与 DJI_0903 用于拟合校门内弧、端面和摄影机角度。gatefit.py 可重算角点残差。毛体按来图分字描摹，英文按可见双行重排。两侧浮雕用航拍局部明暗估算浅浮雕起伏，具体人物与学科图案未逐件复刻。参考[交大校史资料](https://news.xjtu.edu.cn/info/1033/11067.htm)。
- 北门植被按晚秋抽枝重建，参见 plane.py。图书馆地形依照文治路北向降坡、桥下车道和北馆入口踏步估算，纵断面在 terrain.py。没有实测标高。南北馆内部仅表示局部可见空间和连接台阶。
- 广场西侧的教三楼是按用户提供的官方模型照片推算的规划效果。校园其他建筑、兴庆宫和远景是分级简化的航拍背景，未逐楼实测。建筑、树木与行人的精度依镜头距离而异。渲染采样和插帧限制可能使叶片及细密窗格出现闪动或变形。

## 数据和许可

路网、建筑轮廓及水域含 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 数据，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。随附原始 area.osm 和转换脚本 geo.py、model.py，衍生地理数据库适用同一许可。

外部素材均选用 CC0。石材等见 [Poly Haven 材质清单](assets_surfaces/README.md)，树木和灌木见 [Tevy 与 Poly Haven 模型来源](assets_trees/说明.md)，人物见 [Mint 素材清单](assets_people/SOURCES.md)。航拍、全景、题字及沙盘照片由用户提供。

## 工程结构

核心建模脚本 model.py 调用 detail.py、terrain.py、gate.py 和 library.py，写入 campus.bin。build.py 由 Blender 后台执行，加载 surface.py、assets.py、plane.py 与 flight.py 生成工程。已保存的 blend 可以直接打开，无需运行这些脚本。quick.py 渲染视频所用视角，score.py 和 movie.py 完成配乐和剪辑。

