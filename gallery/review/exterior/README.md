# 兴庆宫与校外街区 · 航拍复核

本地对照图左侧为原片完整帧，右侧为 Blender 4.5.3 Cycles 16 采样，单幅 800 × 450。参考帧未投到模型或合成到渲染。图片仅供本地审看。相机依据地标约束拟合，未取得测绘级外参。单击图片链接查看原尺寸。

| 地点 | 原片与帧号（从 0 起） | 时间 | 灰度 SSIM |
| --- | --- | --- | --- |
| [兴庆湖与北侧楼群](901-79.jpg) | DJI_0901 · 519 | 17.317 s | 0.24875 |
| [西南水湾与椭圆池](832-15.jpg) | DJI_0832 · 103 | 3.437 s | 0.15769 |
| [南门与咸宁西路](831-97.jpg) | DJI_0831 · 822 | 27.427 s | 0.12172 |
| [兴庆路沿线](848-30.jpg) | DJI_0848 · 374 | 12.479 s | 0.14339 |
| [主楼向东侧街区](848-4.jpg) | DJI_0848 · 49 | 1.635 s | 0.11874 |

按 OpenCV 灰度、11 × 11 高斯窗、σ=1.5、8 位动态范围计算，排除窗口越界的 5 像素边缘，无二次配准。SSIM 对阴影和像素错位敏感，不能换算为模型还原百分比。五张均未达到 0.92。

- 几何与位置。主湖及岛岸沿用 OSM，椭圆池、门楼和主轴按 DJI_0831、0832、0901、0902 交叉检查。园路局部交叉和树带遮挡仍有偏差。东侧与北侧楼群的单体楼高、窗格和远端街区不完整。未核实楼名。
- 材质与纹理。湖水有法线和倒影，岸线仍偏规则。西湾浮叶、喷泉水柱、岛上建筑细部与岸边垂柳待复核。树木、车辆和游人是按区域分布的实例，位置并非逐一实测。
- 季节与镜头。9 月 22 日的 0831、0832、0848 和 11 月 30 日的 0901 分开设太阳和曝光，秋景另调三种树叶的材质。均为渲染时临时设置。天空、远景雾化和秋叶比例仍有明显差别。

## 本地复现

在根目录分别用 Python 运行 engineering/scripts/exterior-map.py 和 exterior-fit.py 生成临时 JSON。Blender 对 archive/historical-projects/xingqing-campus-before-lake.blend 执行 engineering/scripts/exterior.py，输出 lake-candidate.blend。不要对已更新的模型重复执行建模脚本。仅复拍时直接打开当前主文件，以下命令中的 blender 表示 Blender 4.5.3 可执行文件。

~~~powershell
blender -b xingqing-campus.blend --python-exit-code 1 -P engineering/scripts/exterior-render.py -- 800 16 848-30 901-79 832-15 831-97 848-4
python engineering/scripts/exterior-review.py
~~~

复拍依赖本地原片和微软雅黑字体。地图数据来自 © OpenStreetMap contributors，遵循 ODbL 1.0。素材权利见 [NOTICE](../../../NOTICE.md)。
