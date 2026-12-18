# 兴庆校区材质库

本目录中的贴图来自 [Poly Haven](https://polyhaven.com/)，采用 [CC0](https://polyhaven.com/license)。每组完整下载的图像均经 Pillow 解码并核对像素尺寸。原始扫描宽度来自 Poly Haven 的公开资产目录。

目录结构：`materials/{id}/` 保存贴图，`previews/contact.jpg` 是材质预览，`scripts/` 保存下载、采样和预览脚本。材质路径均以 `materials/` 开头。

| 材质 | 原宽 | 用途 |
|---|---:|---|
| [granite_tile_03](https://polyhaven.com/a/granite_tile_03) | 1.802 m | 立面花岗岩。使用 `scripts/slab.py` 截取 4K 单块内部，保留约 1190 像素的独立石材纹理，物理宽度约 0.523 m |
| [concrete_pavement_02](https://polyhaven.com/a/concrete_pavement_02) | 1.8 m | 广场方砖，按实际砖宽调大至 3.6 m |
| [concrete_tiles_02](https://polyhaven.com/a/concrete_tiles_02) | 1.825 m | 长条步道砖 |
| [large_grey_tiles](https://polyhaven.com/a/large_grey_tiles) | 3.0 m | 公园石板路 |
| [asphalt_01](https://polyhaven.com/a/asphalt_01) | 2.08 m | 日常沥青 |
| [asphalt_02](https://polyhaven.com/a/asphalt_02) | 3.0 m | 有裂缝的沥青，局部使用 |
| [grass_ground](https://polyhaven.com/a/grass_ground) | 2.51 m | 校园草坪，底色偏黄 |
| [leafy_grass](https://polyhaven.com/a/leafy_grass) | 2.0 m | 林下草地与草屑 |

文件名规则为 `materials/{id}/{id}_{通道}_1k.jpg`。花岗岩另有 4k 版本。diff 使用 sRGB，rough、disp 和 nor_gl 使用 Non-Color。模型以米为单位。没有常规 UV 时建议用世界坐标和 BOX 投影，disp 连接 Bump 高度，按材质设定毫米级凹凸。比选用的单通道 diff 参考文件夹已在清理中移除。

## Blender 中调用单块花岗岩

在项目根目录执行以下代码，nt 指向材质节点树。

```python
import sys, os
sys.path.insert(0, os.getcwd())
from assets.surfaces.scripts.slab import maps
pos=nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
granite=maps(nt,pos)
```

返回的字典包含 diff、rough、disp 三个材质插槽。采样器从原始贴图中镜像重复 UV 0.021 至 0.311 区域，绕开原图横向及纵向砖缝，分缝可由模型独立控制。镜像后切线法线方向会变化，因此这里用高度通道产生微凹凸。函数会将加载的三个原图打包到当前工程。
