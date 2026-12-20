# 制作与复核

[返回 README](../README.md) · [历史版本](../archive/historical-projects/) · [整理前说明](../archive/original-docs/delivery-notes.md)

## 当前工程与复核入口

2026 年 12 月 18 日的主文件已合并 PR 和 H2 两轮增强。[历史质感与摄影测量](history-texture-photogrammetry.md) 记录饮水思源碑和南北轴的处理原则、失败试验、相机与喷泉开关、局部 COLMAP 坐标及下一步。对照请看 [七联组图](../gallery/heritage/overview.jpg)。[上轮图书馆记录](photo-pass.md) 继续保留。当前团队的日常编辑入口见 [Blender 分区工作工程](modular-campus.md)，[根目录主工程](../xingqing-campus.blend) 用于历史对照和独立下载。旧版 verify6.py 针对铜像版本，不能据此覆盖当前工程。

## 历史批次

以下建模批次以当时的独立主工程为基础。旧工程按里程碑保留，部分复核文件与下一轮的修改前备份内容相同，便于追溯。archive/original-docs 和旧脚本中的相对路径反映当时目录，历史文件的说明见 [archive 说明](../archive/README.md)。

| 批次 | 主要代码 | 对照依据 |
| --- | --- | --- |
| 初建、图书馆及北门 | model.py、detail.py、library.py、gate.py、terrain.py、build.py、flight.py | 图书馆 DJI_0823、0826 至 0828、0850、0861，北门 DJI_0833、0903。sedum.jpg 取自屋顶草层。 |
| 主楼、文治路及纪念物 | upgrade2.py、wen.py、apply2.py | 新增照片索引，主楼各方向航拍。 |
| 南轴和校徽 | south_geo.py、museum_geo.py、south_apply.py | DJI_0845、校徽正稿、南门正侧照片、活动中心与博物馆新门头照片。 |
| 东南运动区 | field4.py、apply4.py、verify4.py | DJI_0844、0845。[场地核验](../engineering/verification/southeast-verification.txt) 包含跑道顶点和足球场采样。 |
| 主 E 南庭 | ring5.py、apply5.py、verify5.py | DJI_0840、0846。[通行核验](../engineering/verification/main-building-ring-verification.txt) 检查上下两层与楼梯标高。 |
| 盛宣怀像 | statue6.py、pairs6.py、present6.py、verify6.py | 9、13、14 号实拍。新版坐像按五个网格分组，材质包含氧化铜、深铜与磨亮棱线。 |

## 整理后的复核方式

- 在项目根目录运行 Blender 后台检查时，可使用 `blender -b xingqing-campus.blend --python-exit-code 1 -P engineering/scripts/verify6.py`。本机可执行文件位于上一级目录的 `大连建模/blender-4.5.3-windows-x64/blender.exe`。核验依赖铜像前备份，比较的是当时铜像批次的交付状态。后续有意修改场景后，差异需要按新版本解释。
- 运行 `.venv/Scripts/python.exe engineering/generate-guides.py` 会依据现有渲染与照片更新两张导览图。更新 Blender 工程后需先重新渲染相应静帧。
- [脚本](../engineering/scripts/) 和 [mesh-data](../engineering/mesh-data/) 是历史制作记录。各轮脚本按当时工程增量修改，有些包含固定输出名、临时图片路径和工作目录假设。不要把所有脚本依次在主工程上运行。要复现历史步骤，先在独立工作副本内恢复对应的历史文件与旧目录结构，保留 videos 和 assets 目录的相对位置，再选用对应的修改前工程。历史重建流程尚未整体复跑。
- 早期演示片的中间帧与配乐已随本次整理移除。原片采样、光流补帧与压缩可能影响细字和植被。

## 目录维护

新增实拍放在 videos 并补充索引。阶段成果保留一张专题对照与必要的单张渲染。构图试验与抽帧不再保留；日志已在 2026-12-18 清理中移除。保留每次修改前的工程副本，避免混淆交付版和试验版。

