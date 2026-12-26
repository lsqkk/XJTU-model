# 兴庆校区网页漫游

[项目记录](project-notes.md) · [制作与复核](production-and-review.md) · [许可](../NOTICE.md)

首页显示从总装第 1 帧离线渲染的校园总平面，提供地标搜索与定位。进入 3D 时下载正式总装的七个校区分区，初始模型资产共 214,889,396 字节。校外天际线在校区模型就绪后加载。建模用布局网格仅在后台用于地面高度查询。

点击视图中的自由飞行或地面视角，桌面鼠标锁定后移动鼠标转头。WASD 移动，飞行时 Q/E 升降，Shift 加速，Esc 释放鼠标。触屏使用拖动和方向按钮。用右下角画面设置或 T 键调节 FOV、鼠标灵敏度、帧率上限、渲染比例、阴影、远雾、环境反射和小地图。贴图 GPU 解码需要 WebGL 2 和 WebAssembly。

钱学森图书馆北馆、主楼南庭提供同工程、同灯光的 Cycles 360° 定点照片。每张原始渲染为 3072 × 1536，网页使用 WebP。全景可以自由转头和缩放，离开全景会回到先前的实时视角。

[钱学森图书馆 MaterialX + LightUSD 本地版](library-web-tour.md) · [原交接](web-materialx-handoff.md)

## 渲染路径

Blender 4.5.3 LTS 从 `campus-assembly.blend` 的可见对象导出网格、UV、材质及原有贴图。glTF 导出保留可表达的 PBR 参数，glTF 中不能直接表达的程序节点、材质混合、体积和 Cycles 多次反弹需要单独烘焙。实时场景使用源场景的太阳方向、AgX、近景阴影、天空反射和远雾。材质仍需通过通用导出路径复核，包括 GLSL 端的程序纹理和源场景光照。资产保留正式模型的树叶几何及透明遮罩，重复物体使用 GPU 实例化，较大的实例组按空间分块以便相机剔除。

原始 GLB 用 Meshopt 压缩网格，用 Basis KTX2 在 GPU 上保留压缩纹理。法线优先用 UASTC，原色和标量贴图用 ETC1S。模型资产保持七个校园分区加一个校外组。离线渲染和在线网格的源文件和贴图都按仓库原许可分发。

## 程序材质兼容性调查

目前的浏览器版本只作本地交互预览，画质未验收。Blender 4.5.3 的原生 USD 导出可启用 MaterialX 网络。对图书馆分区中引用的 155 个材质数据块做材质单项导出，USD 内有 92 个连通的 MaterialX 材质，其中 87 个使用 OpenPBR Surface。导出器警告明确涉及旧版 Mix 和 Brick Texture，并报告部分着色端口缺失。材质网络计数只反映导出结果，不能直接作为外观还原率。 [Blender USD 说明](https://docs.blender.org/manual/nb/4.5/files/import_export/usd.html)

图书馆分区中，90 个材质使用了 220 个旧版 Mix 节点，5 个材质使用了 5 个 Brick Texture 节点。在导出过程中复制材质并将 220 个旧 Mix 改成现代 Mix，MaterialX 网络由 92 个增至 94 个，砖块程序纹理和若干着色端口警告仍在。只在导出副本分配唯一 ASCII 材质标识后，155 个源材质都写出了连通的 MaterialX 网络，是否迁移 Mix 不改变该计数。LightUSD 1.0.0 已在 Edge 中读取材质测试 USD 并生成 155 个测试网格，实际画质仍待同机位验证。原分区和共享库未保存修改。可用下面两条命令复查。

~~~powershell
& $blender -b engineering/campus-workspace/zones/qian-xuesen-library.blend --python-exit-code 1 -P engineering/scripts/audit-web-materialx.py -- .cache/web-tour/materialx-baseline
& $blender -b engineering/campus-workspace/zones/qian-xuesen-library.blend --python-exit-code 1 -P engineering/scripts/audit-web-materialx.py -- .cache/web-tour/materialx-modern --modern-mix
& $blender -b engineering/campus-workspace/zones/qian-xuesen-library.blend --python-exit-code 1 -P engineering/scripts/audit-web-materialx.py -- .cache/web-tour/materialx-ascii --ascii-ids
~~~

优先对照 **Armory3D Legacy** 的实际浏览器输出。它支持 Blender 4.5、链接工程资产和 HTML5，现有引擎直接读取 Blender 材质节点。Legacy SDK 26.12 已从图书馆副本成功构建 HTML5。浏览器运行在世界着色器加载阶段失败，ASCII 命名复测仍有该问题。构建器同时报告不支持若干环境遮蔽节点、顶点色和顶点域的树木风场。关闭世界背景绘制后，同机位图书馆试验在 Edge 中显示了石材砖缝和屋面阴影，但树木发白、立面偏暗，与 Cycles 参考仍有明显差异。世界背景复现和真实感均未通过验收。 [Blender 4.5 发行记录](https://github.com/armory3d/armory/releases/tag/25.09) · [Legacy SDK 和源码](https://github.com/armory3d/armory_legacy/releases/tag/26.12) · [材质说明](https://github.com/armory3d/armory/wiki/materials)

**OpenUSD + MaterialX + LightUSD** 是可替换浏览器运行时的开放格式路线。现有前端导览可通过 Three.js 继续使用，但要先解决 Blender 上游的节点缺失。比较时用实际源模型和同机位 Cycles/Eevee，而不是静态图像投影。 [LightUSD MaterialX 支持表](https://github.com/lighttransport/LightUSD/blob/main/doc/materialx.md) · [Three.js MaterialXLoader](https://threejs.org/docs/pages/MaterialXLoader.html)


## 本地运行

在仓库根目录准备 `engineering/web-tour/public/media/`。已有输出时直接启动。

```powershell
Set-Location engineering/web-tour
npm ci
npm run check
npm run dev -- --port 4173 --strictPort
```

重建网页素材时，从仓库根目录执行。使用支持 Basis 的原生 [gltfpack 1.3](https://github.com/zeux/meshoptimizer/releases/tag/v1.3) 压缩正式分区。

```powershell
$blender = 'C:/path/to/blender.exe'
$pack = 'C:/path/to/gltfpack.exe'
$work = '.cache/web-tour'
$media = 'engineering/web-tour/public/media'
$assembly = 'engineering/campus-workspace/campus-assembly.blend'
$layout = 'engineering/campus-workspace/campus-preview.blend'
$zones = @('campus-core','campus-canteens','campus-south','main-buildings','qian-xuesen-library','teaching-buildings','perimeter-vegetation','city-exterior')
New-Item -ItemType Directory -Force $work,$media | Out-Null

& $blender -b $assembly --python-exit-code 1 -P engineering/scripts/render-web-tour.py -- $work --samples 12
& $blender -b $layout --python-exit-code 1 -P engineering/scripts/export-web-tour.py -- $work --overview
& $blender -b $assembly --python-exit-code 1 -P engineering/scripts/export-web-tour.py -- $work --zones $zones
& $pack -i "$work/campus.raw.glb" -o "$media/campus.glb" -cc -kn -vp 15 -si 0.80

foreach ($zone in $zones) {
  $ratio = 0.72
  $error = 0.006
  $limit = 2048
  if ($zone -eq 'campus-core') { $ratio = 0.63; $error = 0.007 }
  if ($zone -eq 'campus-canteens') { $ratio = 0.66; $limit = 1536 }
  if ($zone -eq 'perimeter-vegetation') { $ratio = 0.80; $limit = 1536 }
  if ($zone -eq 'city-exterior') { $ratio = 0.55; $error = 0.013; $limit = 1024 }
  & $pack -i "$work/$zone.raw.glb" -o "$media/$zone.glb" -cc -tc -tu normal -tq 8 -tl $limit -tj 4 -si $ratio -se $error -mi -vpf
  if ($LASTEXITCODE) { throw "Failed to pack $zone" }
}
python engineering/scripts/prepare-web-tour-images.py $work
node engineering/web-tour/scripts/check-assets.mjs --write
npm --prefix engineering/web-tour run build
```

## GitHub Pages

本地验收后，把 `public/media` 中的文件装入 `web-tour-media.zip`，ZIP 内使用平铺的文件路径。上传成项目 GitHub Release 资产，然后将仓库 Actions 变量 `WEB_TOUR_MEDIA_TAG` 设为对应 tag。网页代码和文档走 Git，大模型包沿用 Releases 策略。合并到 main 或从 main 手动运行 Campus web tour 工作流后，Actions 会下载素材包、检查文件、构建并发布 Pages。发布由仓库现有的 Actions 模式承接。

```powershell
Compress-Archive -Path engineering/web-tour/public/media/* -DestinationPath .cache/web-tour/web-tour-media.zip
```

