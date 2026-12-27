# Blender 分区工作工程

[项目记录](project-notes.md) · [制作与复核](production-and-review.md) · [共享版核验](../engineering/verification/campus-shared-assets.json) · [初次拆分核验](../engineering/verification/modular-campus.json)

## 从哪个文件开始

本地工作目录为 `engineering/campus-workspace/`。改模型时直接打开 `zones/` 里的源文件，Blender 会加载它引用的共享资源。快速看校园空间用 [布局预览](campus-preview-and-render.md)。换全校机位、检查交界、布置整场景灯光或出片时打开总装。根目录 `xingqing-campus.blend` 是路线二合入后的本地独立快照。正式工作区有 34 个分区和 1 个共享库。路线一、二的细节分区可能没有活动相机，可在总装中复核。[合入核验](../engineering/verification/route-two-promotion.json)

| 本地入口 | 内容 |
| --- | --- |
| `campus-assembly.blend` | 全校总装。持有全局世界、灯光、合成、交付相机和原 1–432 帧时间轴。测绘复核相机随各自的源文件管理。 |
| `zones/qian-xuesen-library.blend` | 钱学森图书馆南北馆、书库退台、钟塔、门楣题字、阅览区、北馆门厅和馆前园林。 |
| `zones/main-buildings.blend` | 主楼 A–E、文治路天桥和侧阶、主 E 环廊、幕墙及连桥。 |
| `zones/campus-canteens.blend` | 康桥苑、梧桐苑和已识别的沿街、餐区、扶梯等改动。 |
| `zones/teaching-buildings.blend` | 已识别的中一楼及数学楼、东一东二、教一楼及网信中心、逸夫科学馆和工程馆。 |
| 路线二沿街 | zones 下的 wutong-west、wutong-shops、street-life、art-court、engineering-crossing、teaching-west。 |
| 路线二北段与入口 | zones 下的 strength-east、west-two、centre-three、centre-hall、north-turn、entry-returns。 |
| `zones/campus-core.blend` | 其他校园建筑、校内路面、沿道路和广场的通用设施、地形和混合历史批次。原场景根节点的公共模型纳入 `Campus base geometry`。 |
| `zones/campus-south.blend` | `Film · South` 批次的南段运动场修整、胭脂坡和增补物件。南门、活动中心及其他既有南部对象仍按原集合归校园主体。 |
| `zones/xingqing-palace.blend` | `Park survey` 实景复核组，含宫苑建筑、桥岸、近景植被及该批复核相机。 |
| `zones/city-exterior.blend` | `Exterior` 批次的校外道路、街区、背景、水域和实景修整。兴庆宫与周边道路一起改时，用总装确认两个批次的交界。 |
| `zones/perimeter-vegetation.blend` | `外围植被` 基础实例。园区复建树木和校内树阵仍由相应集合持有。 |

共享后，工作区由 686.3 MiB 降到 314.8 MiB，总装文件由 61.2 MiB 降到 3.2 MiB。图书馆、主楼群、食堂和重点教学楼馆的区文件本身分别约 17.8、2.5、4.9 和 13.2 MiB，共用资源保存在同目录下约 99.6 MiB 的共享库中。同机交替后台重开，总装三次中位数由 21.11 秒降至 17.98 秒，四个建筑区的单独打开时间增加约 0.05–0.12 秒。全景渲染仍会评估完整场景。

## 共享资源怎样改

- `shared/campus-assets.blend` 持有 101 张共用贴图和 36 个经过比对的网格，以及这些网格使用的材质。迁移只合并内容与相关配置一致的副本。建筑形体和对象归各区，现有区内的材质槽及对象变换按原关系保留。
- 想全局修改某棵树的模板，打开共享库，在 `Shared mesh prototypes` 集合中找对应对象。贴图可从该文件的 Image Editor 选择。修改后保存共享库，再重开使用它的区域或总装。共享资源名是链接地址。
- 只改一个实例时，先在区文件里给该对象做本地的单用户网格副本。只需改颜色时可在对象的材质槽使用本地区自己的材质。普通建筑几何可继续直接编辑。
- 新区域使用已存在的公共资源时，可从共享文件 Link 所需的网格或贴图。共享文件应与 `zones/` 一起移动和备份，保持原相对目录。 [Blender 链接和创建本地副本](https://docs.blender.org/manual/en/4.5/files/linked_libraries/link_append.html)

每个区保持米制、北 +Y 和统一世界原点。所有区可单独打开。区域预览用本地灯光和相机，跨区阴影、反射、交通接缝以及镜头遮挡以总装为准。


定位陌生对象时，先从总装选中它，再在 Outliner 的 Blender File 模式查看链接库名。新建筑可先放进同区的导出集合。预计独立维护的大场景可直接在 `zones/` 建一个文件和一个稳定命名的导出集合，沿用项目坐标，再在总装用相对路径链接该集合。区域文件可以带独立的参考集合供编辑定位，供总装读取的集合只持有本区域应随之出画的内容。

## 日常编辑与局部渲染

1. 备份将要修改的区文件，打开它并在现有导出集合内工作。新增楼层或细节可放进该集合的新子集合。导出集合名是总装的引用地址，直接修改或移动文件路径前先规划重连。校园主体已有多个导出集合，新增顶层集合时需在总装用 `File → Link → Collection` 挂入一次。
2. 在区域文件内用 Solid 模式和小键盘 `/` 隔离选择。精调时用区域自带的预览相机，或另建局部相机。局部相机和补光可放编辑场景根节点，方便做试验。进入已有导出集合的物件会随该集合被总装加载。
3. 保存区文件后，重新打开总装，或在 Outliner 的 Blender File 模式按库 Reload。用原机位查看跨区阴影、道路标高、水边接缝及反射。正片配置留给总装。需要局部出画时，在总装的相机视图按 `Ctrl+B` 框选，`Ctrl+Alt+B` 清除。渲染动画前也可在 Output Properties 检查 Render Region。由于画外物体仍参与计算，渲染区域能保留跨区的光照和反射条件。 [Blender 渲染区域](https://docs.blender.org/manual/en/4.5/editors/3dview/navigate/regions.html)
4. 需要在总装里排查依赖时，可临时将集合移出一个预览 View Layer。排除会改变该视图层的可见性、阴影与反射。总装仍会读取它所链接的数据。省掉打开其他区的时间和内存，要直接打开区文件。 [Blender 视图层](https://docs.blender.org/manual/en/4.5/render/layers/introduction.html)

Link 读取外部 .blend 中指定的集合及其依赖。集合内对象由各区持有。共用网格和贴图由共享文件持有，重新载入时能看到源文件的更改。Append 会建立可本地编辑的副本，适合独立交付或一次性复用。全校总装使用相对路径和直接集合链接，所以能在 Outliner 找到对象、继续维护视图层，并整目录搬运。正式全景渲染依然要评估全部可见几何、贴图、灯光与 Cycles 加速结构，打开总装的 I/O 和显存不能直接由总装文件自身的大小推算。 [Blender Link & Append](https://docs.blender.org/manual/en/4.5/files/linked_libraries/link_append.html)

## 动画、云端及回退

- 新动画在总装制作。将总装、全部区文件和共享资产库一同作为一个版本冻结，整目录带到目标机器，或者导出单文件快照。保留帧号、帧率、采样、随机种子、输出色彩空间和相机设置。长片按镜头或帧号区间输出 PNG 或 EXR，检查缺帧后再编码。已有展示片和它的 3,924 帧独立相机文件可直接使用。 [Blender 命令行渲染](https://docs.blender.org/manual/en/4.5/advanced/command_line/render.html)
- 渲染快照把链接库完整打包进独立文件，适用于冻结版本、出片和传输。各区文件继续作为日常编辑来源。
- 共享前的整套工作区保存在 `archive/historical-projects/campus-workspace-before-shared-assets/`。原独立版的迁移前备份位于 `archive/historical-projects/xingqing-campus-before-modular.blend`。按整套目录备份分区，能保留相对路径并复现旧镜头。

从仓库根目录运行，`$blender` 取本机 Blender 4.5.3 可执行文件。为快照选择尚不存在的路径。

~~~powershell
$blender = (Get-Item ../大连建模/blender-4.5.3-windows-x64/blender.exe).FullName
$assembly = 'engineering/campus-workspace/campus-assembly.blend'
& $blender -b $assembly --python-exit-code 1 -P engineering/scripts/snapshot-campus.py -- archive/historical-projects/campus-render-snapshot.blend
& $blender -b archive/historical-projects/campus-render-snapshot.blend -o '//frames/shot-######' -F PNG -s 1 -e 432 -a
~~~

复看或重跑既有影片时使用其独立电影工程及 [运镜交接](film-handoff.md)。要沿用运镜并采用最新模型，可将独立电影工程中的 `Cinema • Xingqing` 相机附加到总装的制作副本，核对镜头范围、帧率和镜头级可见性后输出。旧脚本的 `save` 会重建相机文件，在独立的电影工作目录运行可保留原成片。

## 下一阶段怎么拆

- 这次已拆出四个常改的建筑区。混合批次按能明确识别的对象拆为同名源集合的分组，保留原可见性。跨楼的道路、林荫、广场和综合网格按完整部件维护。以后某栋楼积累了频繁返工的室内、立面或屋顶细节，再独立起一个文件并整体迁入。现有集合、地图和航拍用于核对边界，后台打开时间和场景重量用于判断收益。
- 后续共享改动以依赖方向归属：总装读取分区，分区读取共享库。季节或风格变体在确有共同维护需求时整理，建筑专属材质留在本区。
- 区域扩展后，以总装为验收关口。首先后台重开、检查缺失依赖和打包贴图，再用全景、一组区域近景和一小段连续动画确认。改动区域边界时额外检查贴合面、相机路径扫过接缝和镜头前方的临近区域。后续需要减小最终渲染显存时，再在实测瓶颈处复用实例、控制贴图分辨率或设置镜头级代理；保留高精几何供近景使用。

若从 v0.1.2 重建本地工作区，可运行下列命令。拆分脚本和共享迁移脚本各自输出新目录。共享迁移的输入为此前未共享的分区工程。日常更新应直接编辑现有分区文件，并用核验脚本检查有意变化之外的差异。

~~~powershell
& $blender -b archive/historical-projects/xingqing-campus-v0.1.2.blend --python-exit-code 1 -P engineering/scripts/split-campus.py -- .cache/campus-unshared
& $blender -b --python-exit-code 1 -P engineering/scripts/share-campus-assets.py -- .cache/campus-unshared .cache/campus-shared .cache/campus-sharing-sizes.json
& $blender -b --python-exit-code 1 -P engineering/scripts/verify-modular-campus.py -- archive/historical-projects/xingqing-campus-v0.1.2.blend .cache/campus-shared/campus-assembly.blend .cache/campus-sharing-verification.json --render
~~~
