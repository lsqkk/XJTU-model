# 项目记录与复核状态

[返回 README](../README.md)

本文件保留版本演进、逐轮复核状态和后续核对范围。构建流程与脚本说明见 [制作与复核](production-and-review.md)，H2 细节见 [历史质感与摄影测量](history-texture-photogrammetry.md)，PR 照片真实感复核见 [照片真实感复核](photo-pass.md)。

**当前本地建模从 [Blender 分区工作工程](modular-campus.md) 进入。** 根目录 [xingqing-campus.blend](../xingqing-campus.blend) 是含路线一、二的本地独立版，已打包分区与贴图。公开下载仍为 v0.1.3。早期版本效果见 [32 个机位与实拍对照](../gallery/x4/gallery.html) 或 [图录](../gallery/x4/catalog.md)。早期 15 秒演示片 `Xingqing.mp4` 及其制作中间素材未随本次整理保留。工程保留原有 432 帧相机时间轴。

## 2026-12-27 · 路线 2 网页漫游同步、画质对齐（88–95% Cycles）与远景调色板合批

- **根因定位与画质重大修复**：
  - 逐机位并排对照（`gallery/review/campus-web-align/`）发现 `library-materials.js` 的 `optimizeMaterialForRealtime` 在将 `MeshPhysicalMaterial` 降级为 `MeshStandardMaterial` 时丢失了 `onBeforeCompile` 与 `customProgramCacheKey`，导致钱学森图书馆塔楼外墙、屋顶草坪、北馆台阶与圆环连桥的三平面投影/程序纹理全部丢失（呈现深褐混凝土与土黄草地）。
  - 保留 `onBeforeCompile` / `customProgramCacheKey`（且**不**拷贝 `MeshPhysicalMaterial` 的 `PHYSICAL` define），同时为 `library-lighting.js` 的 Blender AgX 3D LUT 通道接入 `displayExposure` 并修复 D3D11 HLSL `X4000` 警告（`f_fetchColor`）。
  - 复拍核验：控制台 **0 报错 0 警告**；图书馆 5 机位（`interior` / `north` ~**95%**、`exterior` / `roof` ~**90%**、`ground` ~**88%**）及南门护卫室、校园总览色彩与风化纹理均已高度对齐 Blender Cycles 基准。
- **路线 2 同步与远景调色板图集优化**：
  - 基于含路线 2 的最新 `engineering/campus-workspace/campus-assembly.blend`（34 分区 + 共享库 + 总装共 36 个 `.blend`）导出并发布 `campus-3d4318ff4462f2de`（269 个 USD 分卷，保留 `campus-a2b42205f8b78059` 与 `-fast` 可回退）。
  - 提高 `export-campus-usd.py` 远景建筑减面保护下限（`min_ratio: 0.03 → 0.12`），消除远景高层尖刺畸变；修复 `optimize-campus-usd.py` 对复杂网格重复 `PlanarDissolve` 卡死的问题（改为快速 `COLLAPSE` + 树冠 NumPy 确定性抽样，全流程 **46.0s** 完成）。
  - 新增 **32×32 程序材质调色板图集**（`surface-maps/context-palette.png`，666 个纯程序材质 → 381 色块，1,959 字节），拆分核心 4 格为独立 `ContextCell_*` 组，并将 `global` 压至 **61.40 MB**、`context` 由 **223.96 MB（16 卷）→ 142.18 MB（8 个径向分卷，-36.5%）**、远景静态合并网格 **925 个**。
- **AMD Radeon(TM) 核显 D3D11 实测**：
  - 冷启动首屏可交互：**28.06s**；二次访问（Cache API）：**17.31s**；`vite build` 通过（19.00s），92 个《时镜 · 交大记忆》资源就绪。
  - 地面机位：`main-hall` **58.4 FPS / 212 DC**、`north-axis` **53.1 FPS / 214 DC**、`south-gate` **62.7 FPS / 77 DC**。
  - **`entrance`（四大发明广场）已修复并复拍验收**：定位到塔楼主体位于 `-1/0`（`tile-31-32`）、两翼与玻璃幕墙位于 `0/0` / `0/-1`，且 `entrance` 距塔楼中心约 200m 超过了原 `185m` 细节分卷剔除阈值；现已增强 `ContextCell` 深度偏置（`polygonOffset: 10 / 24`）、恢复 `cullByDistance` 作为 `ContextCell` 显隐唯一真相源、地面视角按视线前方焦点优先流式加载目标地标分卷，并将地面细节分卷显示阈值提升至 **`290m`**。复拍 `web-entrance.png`（0 报错）可见完整钟塔、塔身、红碑、广场铺装与人物树木。
  - 仍待下轮继续收尾：全校高空 `campus-overview`（因 `global` 约 384 组 + 阴影重绘双倍计数）及 `entrance` 远望 200m 处玻璃幕墙轻微深度锯齿。

## 2026-12-27 · 网页漫游导出层远景预合并与极速首屏优化

- **定位根因**：
  1. `export-campus-usd.py` 对远景建筑使用 `min_ratio=0.30` 硬下限，导致 100k–200k 面的空调外机、管线与阳台网格在 `context` 中仍保留 30k–112k 面（`context` 共 385.76 MB / 24 卷 / 1,381 份重复原型 / 161 个 `PointInstancer`，178 个 >10k 面原型占总面数 74.3%）。
  2. `library.js` 每次解析 `.usdc` 都新建并销毁 LightUSD WASM Worker，且首屏同步阻塞在 3 个巨大远景分卷（53.8 MB）与 222 个远景 MaterialX 着色器编译上。
- **导出层改造**：
  - 修复 `engineering/scripts/export-campus-usd.py` 的远景 `simplify(..., min_ratio=0.03)` 上限并收紧超大 `global` 网格预算。
  - 新增 `engineering/scripts/optimize-campus-usd.py` 并接入 `engineering/web-tour/scripts/build-campus.mjs`：对 `context` 执行平面溶并 + `min_ratio=0.18` 温和减面（保护墙体与锐边），仅保留 `≥4` 次复用的高频原型（60 个，含树木与重复设施）为 `PointInstancer`，其余建筑按径向分卷预合并为带去重顶点索引的单材质静态 USD 网格。
  - 在 `campus-a2b42205f8b78059-fast` 实测：`global` 由 **76.84 MB → 59.93 MB（-22.0%）**；`context` 由 **385.76 MB（24 卷）→ 205.17 MB（10 个径向分卷，-46.8%）**，原型面数 **6,663,288 → 1,762,492（-72.5%）**。原始 `campus-a2b42205f8b78059` 完整保留可回退。
- **加载器改造**：
  - 新增 `engineering/web-tour/src/library-usd-pool.js` 持久化 LightUSD Worker 池（消除 24+ 次 WASM 重复初始化）；`sky.exr` 改走 Cache API 持久化缓存。
  - `library.js` 并行预取 `tiles.json` 与核心远景分卷 #0，首帧在 `global` 就绪后立即可交互（不再阻塞等待远景着色器编译），预合并静态网格跳过前端重复合批并保留世界变换（`archGroup.attach`）。
- **AMD Radeon(TM) 核显 Chromium 实测**：
  - **冷启动首屏可交互**：**21.63s**（较前次阻塞 65.8s 提速 **3×**）；**二次访问（Cache API）**：**12.78s**（提速 **4.7×**）。
  - **首屏帧率/DC**：**56 FPS / 246 DC / 985K 三角面**；**主楼地面**：**59.5 FPS / 158 DC**；**南门**：**38.2 FPS / 77 DC**；**0 报错**，`vite build` 通过。
- **待继续推进**：全校 10 个预合并分卷全部加载后高空俯瞰仍在后台材质编译与多材质树实例处存在瓶颈（`aerial` 约 10–12 FPS / 2,706 DC）；下一步建议按 `144m` 子格拆出核心 4 格并进一步合并远景 `MaterialX` 材质变体/图集以将全校高空稳定推向 25+ FPS，以及按需重新从路线 2 总装导出网页资源。

## 2026-12-27 · 路线 2 合入本地正式工程

用户确认采用阶段十一。正式源为 [校园总装](../engineering/campus-workspace/campus-assembly.blend)及其同级 zones、shared，34 个分区，35 个相对库。同步重建布局预览，独立版内嵌全部库。检查机位的冬季日照未写入正式灯光，保留原相机与时间轴。未改 GLB、网页导览或公开发布。阶段工程和实拍对照仅限本地。

[合入核验与文件哈希](../engineering/verification/route-two-promotion.json) · [独立版核验](../engineering/verification/x5.json) · [路线二交接](route-two-handoff.md) · [路线三任务提示词](route-three-prompt.md)

回退使用 archive/historical-projects/campus-workspace-before-route-two-promotion 整套目录和同级 xingqing-campus-v0.1.3.blend。以下为合入前历史记录。

## 2026-12-27 · 路线 2 第三轮，阶段十一

从 [route-two-parallax 总装](../archive/historical-projects/route-two-parallax/campus-assembly.blend)整套复制续作。[交接记录](route-two-handoff.md) · [18 个原机位与 2 个补视](../gallery/review/route-two-parallax/index.html) · [核验](../engineering/verification/route-two-parallax.json)。继承阶段八并保存三个完整阶段。修订雕像体量、工程馆西墙浮雕、入口分层与墙脚、窗反射、冬季枝冠和车辆。日照只用于复核。雕像背面、被遮浮雕、可进入室内与光度标定仍缺依据，未通过 90% 主观验收。日常分区及发布版未改。

## 2026-12-27 · 路线 2 第二轮，阶段八

本地续作入口为 [route-two-check](../archive/historical-projects/route-two-check/campus-assembly.blend)。详见[路线 2 交接](route-two-handoff.md)和[18 机位对照](../gallery/review/route-two-check/index.html)。阶段五至八补艺术庭院、连廊与转角、北段沿街面、入口及街景。相对库和使用中贴图通过重开检查。雕像背面、东墙长浮雕、门内空间、冬季树冠及光照仍待核，未通过 85% 视觉验收。路线 1 日常工程及独立发布文件保持原状。

[早期分区导览，供定位](../gallery/review/zone-guide.jpg)

## 2026-12-27 · 路线 2 梧桐西道至中心三楼

[交接与实拍时间码](route-two-handoff.md) · [阶段四分区总装](../archive/historical-projects/route-two-portals/campus-assembly.blend) · [本地十机位复核](../gallery/review/route-two/index.html)

继承路线 1 晋升后的分区。0127 原片 340 秒楼牌确认为西二楼，380 秒为中心三楼。八个新分区在独立总装复核，保留开工备份和四阶段存档。形体、材质、树阵和遮挡仍需继续核实，未通过 85% 视觉验收，未回写日常工作区或发布。

## 2026-12-27 · 核显网页渲染深度优化（静态合批、半分辨率 SSAO 与高空 HLOD）

- **全材质静态几何合批**：新增 `engineering/web-tour/src/library-batcher.js`，支持单材质、多材质（按 `geometry.groups` 拆片）、孤立 USD 点实例以及物体局部坐标材质（通过 `sourceObjPos` 顶点属性保真）的世界空间静态合批，并将非植被 `InstancedMesh` 门槛提升至 ≥24 实例，让 2–23 次重复建筑构件直接归并入材质批次。
- **核显着色器与间接光减负**：在 `library-materials.js` 中将非玻璃/非水面的哑光 `MeshPhysicalMaterial` 降级为等价 `MeshStandardMaterial`，静态特化 `sourceSample` 消除片元动态分支；在 `library-irradiance.js` 中对远景与植被材质采用顶点级 Cycles 3D 辐照度采样（零片元 3D 纹理循环）；`sky.exr` 启动时经 `PMREMGenerator` 预滤波。
- **半分辨率高速 SSAO 与零模糊/零闪烁**：重构 `library-lighting.js`，将全分辨率 SSAO 升级为 1/2×1/2 半分辨率通道并消除循环内 `mat4*vec4` 反投影；移除移动期暴力 `0.72×` 降分辨率、移除移动/静止切换时的 `resize()` RenderTarget 重建，并全程保留 Blender AgX 3D LUT 与 CAS 锐化。
- **高空 HLOD 与智能阴影节流**：高空（>68m）自动展示合并后的全校 `context` 远景并暂停高开销地面细节流式拉取，远景分卷改为从校园中心向外单路合作式加载；太阳阴影改为位移 >22% 覆盖宽度才重绘（纯旋转零重绘）。在 AMD Radeon(TM) 核显本机实测：地面（南门/主楼）由 5–7 FPS 提升至 **22–48 FPS**（146–641 DC，0.85M–1.4M 三角面），高空总览由 4–7 FPS 提升至 **14–16 FPS**（启动空载首帧达 44 FPS / 125–193 DC），移动清晰度与跟手度显著改善。

## 2026-12-26 · 路线 1 晋升工作区、3D 渲染提速与《时镜 · 交大记忆》单页游戏上线

[交付与后续交接](campus-memory-game/06-delivery-and-handoff.md)

- **模型晋升与重导出**：将 `archive/historical-projects/route-one-main-buildings-review/` 的 22 个分区、共享库及总装正式晋升至 `engineering/campus-workspace/`（原工作区完整备份至 `archive/historical-projects/campus-workspace-before-route-one-promotion/`），修复 `xueyuan-east-road.blend` 相对库路径并重开核验通过（25,567 对象、0 缺失贴图）。基于新总装导出 OpenUSD / MaterialX 全校网页资产 `campus-a2b42205f8b78059`（274 分卷，去重 345 张贴图立省 148.51 MB）并打包 `.cache/web-tour/campus-web-pages.zip`。
- **画质与流畅度专项优化**：新增 3D 视锥剔除（覆盖远景分卷、细节分卷及 <4.2m 小物件）、静态世界矩阵冻结、中低配/核显移动直出快路径（跳过移动期 HalfFloat 离屏后处理）、弹窗全暂停与静止降频；定位并修复树木低空折纸大三角问题（运行时剔除退化树枝三角 + 高度/距离自适应球面树冠着色与平滑镂空，并同步修复 `export-campus-usd.py` 树干/叶片保留策略）。
- **《时镜 · 交大记忆》单页游戏升级**：与兴庆漫游整合为单一 `index.html` 零重载 SPA；支持鼠标锁定下左键/`Enter`/`Space` 拍照、滚轮变焦、`[`/`]` 调旧影透明度、右键/`Tab` 切鼠标；完整接入 7 章 24 主线（A/B/C/CREATE）、顶部方位罗盘、今昔卷帘对照、8 条支线、9 处补给点、唐/明考古地层时空地图、记忆馆、百卅寻踪、今日画面及 1080×1350/1920 明信片暗房，并压缩打包 45 张校史与校园图（90 张 WebP，6.63 MB）至 `engineering/web-tour/public/game/`。

## 2026-12-26 · 路线 1 真实性修订报告

[报告与工程入口](route-one-realism-report.md)。在独立复核工程中完成主 A 东侧连桥接门、仲英穿院通道和对景、主 E 门厅及沿线材质调整。按本轮最后要求停止出图和验收。此前渲染和核验属于修订过程中的版本。

## 2026-12-26 · 路线 1 主楼东侧与桥下复核

从暂停整套快照续作，复核工程位于 `archive/historical-projects/route-one-main-buildings-review/`。学苑东道、主 A 下沉庭院与蓝栏连桥、主 E 北接驳的报告厅门厅各有独立分区。用 0126 原片确认学苑东道红色竖牌与康桥苑西立面的朝向。路面修补、墙脚溅水、檐下雨迹、台阶和门把磨损按实拍位置处理。主 A 东侧按视频重做转角以及连桥尽端的玻璃门，补了仲英两条穿院通道、各内院立面、东 21 值班处、出门对景及西侧宿舍。空间尺寸、部分宿舍背面及报告厅门后区域仍有待核项。见[分区和复核记录](route-one-main-buildings-review.md)与[本地实拍对照](../gallery/review/route-one-main-buildings/index.html)。

## 2026-12-26 · 路线 1 暂停，未验收

见 [路线 1 交接](route-one-handoff.md)。当前进度保存在 archive/historical-projects/route-one-paused/，未覆盖日常分区和发布版。第一批 29 个机位供本地复核。下轮先核学苑东道、主 A 下沉空间与连桥、主 E 报告厅及沿线宿舍。最新分区、脚本和复核图存在版本差异，详见交接。

## 2026-12-25 · 实拍前两条路线（暂停并交接）

已按用户要求暂停建模并整理交接文档：[routes-12-handoff.md](routes-12-handoff.md)。已备份 5 个相关分区文件至 `archive/historical-projects/campus-workspace-before-routes12/`，生成 11 张贴图至 `engineering/references/route12-signs/`，并在 `perimeter-vegetation.blend` 隐藏 108 个路线内重叠低模 `乔木`。`campus-core.blend` 中的 Pass 1 草稿集合尚未链接进 `campus-assembly.blend`，故上轮 `diag1` 渲染仍为修改前原状。

## 兴庆校区与钱学森图书馆 MaterialX 网页漫游

本地试玩从总装第 1 帧导出图书馆和全校（当前 `campus-7d220d92d0d6feb2`，259 个 USD 分卷，161 个细节区块与远景覆盖）。本轮修复了鸟瞰远景建筑塌陷破面（改用共面 `DISSOLVE` 并保留 ≤ 4,500 面建筑墙角与屋脊），升级双尺度 AO、太阳/天光重平衡与水体/玻璃/植被着色器，增加植被独立降密/阴影解耦与五档自适应画质预设（自动/流畅/均衡/高清/极高），并将加载体验升级为基于真实 `area.osm` 的蓝图扫描动画 + 全屏统一指令中心（`Esc` 呼出，`Q`/`E` 切换地图/导览/设置/快捷键）+ 雷达小地图 + Cycles 卷帘对比 + 柔和微音效。已校验 `index.html` 与 `library.html` 生产构建，并打包 `.cache/web-tour/web-tour-media.zip`（174.67 MB）用于 GitHub Release 与 Pages 部署。

[试玩、重建与复核](library-web-tour.md) · [后续交接](library-rendering-next-handoff.md)

## 展示片 V2 · AutoDL 高清成片

[本地成片](../gallery/film/xingqing-motion.mp4) · [运镜交接与时间码](film-handoff.md)

AutoDL 西北 B 区单张 RTX 4090D 使用 Blender 4.5.3 LTS、Cycles OptiX 和 16 采样渲染。四个试渲镜头在首帧之后为 0.779–1.118 秒/帧，试渲显存峰值 5,442 MiB。按交接分镜合成 3,924 张正片帧及 96 张片尾帧，输出 1920 × 816、24 fps、H.264 和双声道 AAC，时长 167.5 秒。

云端与本机均完整解码 4,020 帧。抽查开场、石桥、南馆题字、教三楼、文治路桥下、主 E 穿越、主 C/D 双梯、南端拉远和片尾。黑场检测仅命中片尾淡入淡出。成片 394,541,514 字节，SHA-256 为 `63a0376d2e90735a292c0ca4d82050d82b148a04e8d83327a13bb9c6bd7a66af`。实例回传后关机，本次结算 2.85 元。教三楼两镜为规划示意。

## 本地实体运镜样片

[审看与复拍说明](../gallery/film/README.md) · [分镜表](../gallery/film/motion-cut.json)

独立相机文件保留 25 段连续轨迹。主工程仍保留原始相机与 432 帧。复查后调整腾飞塔、东花园石桥、西迁之履、梧桐苑和主楼群的构图。当前为 Workbench 白模运镜样片，尚未在租用 GPU 上验证 Cycles 正片。素材归档位置见审看说明。

## 本地展示片与场地修整（v0.1.1 之后）

[影片、脚本与复拍方法](../gallery/film/README.md) · [城市同机位对照](../gallery/review/film/city.jpg) · [两处运动场](../gallery/review/film/fields.jpg) · [主文件核验](../engineering/verification/x5.json)

本轮以 v0.1.1 为起点。在独立副本上处理运动场、康桥苑、胭脂坡和城市背景，以主楼 E 的真实穿越和多场景连贯性为验收重点。原始工程和城市细化前的阶段副本分别在 `archive/historical-projects/xingqing-campus-before-film.blend` 和 `archive/historical-projects/xingqing-campus-before-city.blend`。未更新 GLB 或线上发布文件。

- 航拍抽查 2024-09-22 的 DJI_0828（25%、65%，钱图）、0840 和 0846（主楼与南侧庭院）、0841（6%、35%，街区和高层）、0844（68%、95%，足球场和南侧城市）、0845（21%、71%，思源周边）及 0846（2%、19%，林地与主楼南翼）。百分比为片段总帧数的相对位置。参考帧不随影片分发。
- **几何与位置**：原椭圆运动场跨越 Y = −130 和 −64 米两条坡度折线。将网格还原到相对标高后沿两线切分，重新贴合地形。复查红色跑道侵入内场的问题已消失。南边的矩形足球场单独保留。胭脂坡按航拍和用户指认补了缓坡、145 株乔木和林中亭子示意体。坡高、亭顶形式及林下路径仍待实测，近地步行需复查。
- **材质与使用痕迹**：康桥苑地砖、连体桌凳和中庭长桌增加局部粗糙度变化、细微凹凸与桌缘倒角，加入餐具与现有扫描人物的实例。人物没有动作，部分姿态和后排餐桌仍有重复感。剪辑舍去餐区平视、人体雕塑近景和待补拍的教一火箭。火箭原件未改。
- **城市背景与光照**：复用已有 OSM 衍生轮廓及历史远景体块，南侧新增 1,207 个树冠实例。按楼体拆分墙色和窗格，补充挑板、女儿墙、屋顶体块和随视距变化的空气透视。楼层、窗间距与屋顶细节为远景近似，非逐栋复原。不同批次的树木季相、光照和相机焦距尚有差异。影片不作测绘或实拍替代。

## v0.1.1 · 新增与细化场景

- 梧桐苑东门细化了并排的扶梯和步梯、玻璃门厅、树阵，以及西十一舍南墙和彭康楼内院停车区。
- 康桥苑修正了东侧折角与凹廊，细化了沿街商铺、中庭扶梯和三层南北餐区。
- 图书馆北馆细化了半层楼梯、侧廊、浮雕墙、五跨外窗和四机三通道闸机。
- 东南门细化了双面取餐架、闸机、北侧弧楼与南楼入口。
- 东一、东二细化了青砖立面、窗框、错缝铺装、棕榈步道和学院立石。
- 其他细化包括文治书院门廊与题字、教一北台火箭与天线、西二西南石坊和“西迁之履”。

## 历史版本 · X5 地标建筑、雕塑与使用痕迹

从根目录主文件续改，默认相机为 `X5 · YifuAir`。已重新打开核验，X5 有 39 个机位，全场景 171 张贴图已打包。[核验记录](../engineering/verification/x5.json) · [X4 备份](../archive/historical-projects/xingqing-campus_x4-final.blend)

### 本轮改动

- 对照航拍和地面照片细化四大发明广场、四座雕塑及基座，下沉方形草坪。调整腾飞塔下“不挂女神”、北馆两侧雕塑和东西花园，补入彭康像。
- 细化逸夫科学馆尖角与屋面污迹、教一楼网信中心、数学楼中一楼门廊和康桥苑东西立面。康桥苑西侧招牌改为逐字立体建模，北馆门厅补了闸机、服务台、书刊和读者。
- 补建东南门和逸夫工程馆东北圆厅。校门沿用项目毛体字样，工程馆铜字用华文行楷近似，补了幕墙分缝、雨篷挂灰、字下雨痕和错落停放的自行车。

### X5 工程馆与东南门复核

[四机位实拍与前后对照](../gallery/review/x5-entrances/README.md) · [修改前原件](../archive/historical-projects/xingqing-campus-x5-before-entrances.blend) · [重开核验](../engineering/verification/x5.json)

- 原件 SHA-256 为 `278248B3ADDEBE46030BAC7F5774EF859AB5000A461B118AA17A7E2F996E313B`。本地入口仍为根目录 `xingqing-campus.blend`，GLB 与已发布文件未同步。原有 `gallery/x5/` 为此前的 32 张图，本轮 East 以新对照为准。
- 调整铜字比例、门玻璃和弧幕墙反射、雨篷包板与檐底补光，校正 20 辆两轮车，减少北翼遮挡。东南门调整四字间距、停放车辆和棚后树冠。
- Blender 4.5.3 LTS 重开核验通过。39 个 X5 机位的位置、焦距、画幅比与原记录一致，默认 YifuAir，1–432 帧。171 张贴图全部打包，外部库和空 X5 网格均为零。40 个轮位复测嵌入铺装约 0.4 mm。

### 下轮优先复核

工程馆和东南门四机位已复核。机位名均带 `X5 · ` 前缀。

1. 工程馆待补北翼窗格与雨眉进深、门厅透视及冬季倒影。东南门待核精确落位与题字原稿。数学楼和康桥苑参考分别位于 `videos/photos/math-building/`、`videos/photos/kangqiao-canteen/`。
2. 近看四大发明基座风化与草坪高差、康桥苑西侧 `WestFood` 字距和比例、数学楼 `Math` 门廊进深与磨损、北馆 `Inside` 人物和家具是否穿插。
3. 用多角度航拍交叉核对东南门落位、科学馆与教一楼的屋顶轮廓。彭康像暂按西花园西侧朝东放置，朝向待确认。

## 历史版本 · X4 校园景观与日常使用痕迹

X4 默认相机为 X3 · Pool，朝向腾飞塔。主楼 E、钱学森像、图书馆南北馆、腾飞塔广场和东西花园已更新。两座校门及其他重点建筑补充表面风化，校内增添了行人和共享网格的车辆。请从根目录主文件续改。

[更新与局限](../gallery/x4/notes.md) · [精选](../gallery/x4/featured.jpg) · [主文件核验](../engineering/verification/x4.json) · [改动前备份](../archive/historical-projects/xingqing-campus_h2-final.blend)

## 历史版本 · H2 南北轴历史质感与摄影测量

**后续请从根目录 [xingqing-campus.blend](../xingqing-campus.blend) 续改。** 本版合并图书馆 PR 增强和南北轴 H2 修订。[archive/historical-projects/xingqing-campus_pr-after.blend](../archive/historical-projects/xingqing-campus_pr-after.blend) 是历史底稿。H2 当时的默认渲染机位为饮水思源碑正面，海棠池默认停泵。旧导览和影片均早于本次修改。

[本轮工程记录和接续方法](history-texture-photogrammetry.md) · [七组三联图](../gallery/heritage/overview.jpg) · [碑体近景](../gallery/heritage/Stone.png) · [开泵斜侧](../gallery/heritage/Pool.png) · [前一轮图书馆](photo-pass.md) · [主文件核验](../engineering/verification/heritage.json)

本轮覆盖饮水思源碑、北门、活动中心、西迁博物馆与主楼局部。活动中心航拍已完成局部 COLMAP 配准和四坡屋面投影。碑体照片未建成稳定点云，改用分面取样和几何接缝。原件、喷泉、摄影测量和复核机位在 H2 集合中分开管理。

## 上一阶段 · 盛宣怀坐像

对照 [9 号正面](../videos/photos/sheng-xuanhuai/09-sheng-xuanhuai-front.jpg)、[13 号斜前方](../videos/photos/sheng-xuanhuai/13-sheng-xuanhuai-oblique.jpg) 和 [14 号铭牌](../videos/photos/sheng-xuanhuai/14-sheng-xuanhuai-plaque.jpg)，重塑面部、耳廓、立领对襟、宽袖、手指和翻开的书。外袍在膝前分开，下层袍摆延至鞋面。铜材增加灰绿氧化斑、细粒表面与边缘磨亮的差异。保留原有黑石基座、金色铭文和林下甬道。

[实拍核对](../gallery/review/sheng-xuanhuai-photo-check.jpg) · [三组同机位新旧对照](../gallery/review/sheng-xuanhuai-comparison.jpg) · [正面](../gallery/review/sheng-xuanhuai/afterShengFront.png) · [侧面](../gallery/review/sheng-xuanhuai/afterShengSide.png) · [局部](../gallery/review/sheng-xuanhuai/afterShengDetail.png)

人物五官、手部与衣纹为照片近似复原，后背和椅背仍需补拍。金色小字沿用旧版轮廓，放大后不能保证逐字可读。重开主工程后核验了五组铜像网格、84 张打包贴图和 72 个保留对象的几何与位置，详见 [核验记录](../engineering/verification/statue-verification.txt)。

## 已经重点推进的区域

| 区域               | 当前进度                                                                                                                               | 看图与精度限制                                                                                                                                                                                 |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 钱学森图书馆       | 中央书库、退台、室外楼梯、钟塔、玻璃肋、雨篷、屋顶绿化及设备。南馆门楣按实拍提取题字和落款，区分北馆踏步与南侧平台。                   | [门楣近景](../gallery/review/single-comparisons/Library.jpg) · [南广场](../gallery/review/zone-renders/afterTree.png)。内部只做了局部可见空间。                                                 |
| 北门与中轴纪念物   | 北门弧梁、端部、毛体题字、英文、晚秋梧桐。补建饮水思源碑、齿轮铁砧、海棠池、百年树人暗红石体和浮雕校徽、四级圆阶与题碑平台。           | [饮水思源](../gallery/review/zone-renders/afterNorth.png) · [百年树人](../gallery/review/zone-renders/afterTablet.png)。北门侧墙浮雕为浅浮雕近似，周总理题碑小字受源图限制。                    |
| 四大发明广场至主楼 | 处理北向降坡和广场南端分段楼梯，文治路桥下留车行净空，桥面接 A、B 和 E 的二层平台。主 E 有双向门框、顶部挑空圆厅、幕墙、设备带及门厅。 | [跨路桥](../gallery/review/single-comparisons/Bridge.jpg) · [主 E](../gallery/review/single-comparisons/E.jpg) · [顶部](../gallery/review/single-comparisons/Crown.jpg)。地势和层高由航拍推算。 |
| 主 E 南庭与 C、D   | 二层穿过 E 后接弧形环廊，圆凸下设咖啡店。一层东西向过道、中庭开口和南侧双梯已检查通行关系。                                            | [航拍核对](../gallery/review/ring-aerial-check.jpg) · [六组对照](../gallery/review/main-building-ring-comparison.jpg)。店面、楼梯级数与室内布局仍有推定。                                       |
| 南门与思源广场     | 南门校名墙、标准毛体、齿轮徽、闸机，环池与喷头、弧形看台、停车平台，活动中心四坡屋顶、交叉桁架、入口和实拍题字。                       | [南轴七组对照](../gallery/review/south-axis-comparison.jpg)。水柱为静态几何，旗杆遮挡的笔画和后立面需要更清晰素材。                                                                             |
| 交大西迁博物馆     | 以新装修照片为准重做西入口、偏置玻璃门、坡道及馆名，按航拍区分主馆和南伸低翼。                                                         | [新门头](../gallery/review/zone-renders/afterMuseum.png) · [字体核对](../gallery/review/museum-name-lettering.png)。华文行楷按字形比对选用，尚无官方字体确认。                                  |
| 东南运动区         | 修正成矩形人造草足球场，补网架、围栏、球门、篮球场及网球场，保留北侧田径场。细化南洋书院东 7、8 舍、部分东区宿舍和青年教师公寓。       | [五组对照](../gallery/review/southeast-district-comparison.jpg)。部分楼栋沿用重复开间，配楼用途和背立面仍需核对。                                                                               |

各组对照展示对应批次的修改，左图为当时的上一版。跨批次查看时，优先采用较新的区域图。模型同时参考了夏季与晚秋影像，植被季相尚未全校统一。

## 可继续核对的范围

| 建议顺序 | 范围                                           | 下一步可以核对的内容                                                                                                               |
| -------- | ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| 1        | 腾飞塔、北馆前池与四大发明广场                 | 已按照片和航拍重做塔冠、塔身、女神、喷池和广场。塔身浮雕、雕像背面和池缘细节仍可用近景校准。腾飞塔位于图书馆北侧，南侧是百年树人。 |
| 2        | 中轴东西两侧的教学、实验、行政建筑及各校门支路 | 除表内重点建筑外，多数依靠轮廓、估高和通用立面。先核对入口、连廊、屋顶和树冠下道路，再补窗型和设备。                               |
| 3        | 西区生活区、其余书院宿舍、食堂及运动场馆       | 尚未逐栋核准楼号、层数、阳台、围墙与沿街底层。北侧田径场保留了原形体，跑道和看台还需专项复核。                                     |
| 4        | 教三楼及周边施工区域                           | 现有造型来自用户拍摄的校方模型，代表规划方案。待竣工影像可用后再核对实际立面和场地。                                               |
| 5        | 兴庆宫、兴庆湖、校外街区及天际线               | 主要服务远景。湖岸、园林、临街商铺及城市建筑未做近景级精修。                                                                       |
| 持续     | 全校材质和环境                                 | 主干道以外的树种、绿篱、路灯、车辆、行人仍有重复。建议沿同一航线校准季节、光线、空气透视，并检查近景闪烁与穿插。                   |

## 文件与复核入口

- [gallery](../gallery/) 保留 X5 最终渲染、X4 32 机位对照、H2 与 PR 对比图、专题对照和分区渲染。
- [videos](../videos/) 保留原航拍、全景和照片。[素材目录说明](../videos/README.md) · [26 张照片索引](../videos/photo-index.md)。
- [engineering](../engineering/) 包含建模参考、脚本、网格数据、地图、历史核验与素材索引。技术说明见 [制作与复核](production-and-review.md)。
- [archive](../archive/) 保存历史工程、历史脚本与原始说明。旧的测试图、日志、抽帧、视频制作中间素材与重复工程已在 2026-12-18 清理中移除，详见 [archive 说明](../archive/README.md)。需要回看铜像修改前的状态，打开 [铜像前备份](../archive/historical-projects/xingqing-campus_before-statue.blend)。
- [assets](../assets/) 保留三组 CC0 资源和权利声明信息：[材质](../assets/surfaces/README.md) · [树木](../assets/trees/README.md) · [人物](../assets/people/SOURCES.md)。
- [docs](./) 收录生产与复核记录、H2 质感与摄影测量、PR 照片真实感复核和大文件策略。本地 Python 环境 `.venv`、`.python` 保留原位，不纳入版本控制。

路网、建筑轮廓及水域包含 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 数据，遵循 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。[原始地图](../engineering/maps/area.osm) 与 [转换脚本](../engineering/scripts/geo.py) 已随项目保留。航拍、全景、题字及沙盘照片由用户提供。

## 展示片 V2 运镜审看

独立时间轴由 25 镜扩为 49 镜，共 3,924 帧。补南馆、教三楼规划示意、教一楼、东一东二、文治书院、四大发明、天桥、主 E 和主 C/D 双梯等视角。主文件未改。下一步审看近景遮挡和运动速度，再做 Cycles 试帧。详见[运镜交接](film-handoff.md)。

## 2026-12-20 · 兴庆宫和校外道路

[五个航拍机位与复核方法](../gallery/review/exterior/README.md) · [修改前主文件](../archive/historical-projects/xingqing-campus-before-lake.blend)

主文件基于本地成片版本。与 gallery/film/xingqing-motion.blend 的 17,696 个同名对象比对，变换矩阵、网格顶点坐标和材质槽名一致。独立版多电影相机及运镜隐藏设置，原工程和视频未改。主文件保留 39 个 X5 机位、默认 YifuAir、1–432 帧。新建 Exterior 集合含 6 个复核机位。257 张在用文件贴图均已打包，无外部库，X5 空网格为零。

按 OSM 和 9 月、11 月原片重做椭圆池与门楼轴线、岸线、桥栏、行道树、道路和车流。扩展北侧街区，调整东侧五组楼体和窗格。新增 5,095 个植被、480 个车辆、102 个游人实例，原外围植被在园区范围隐藏。整帧灰度 SSIM 为 0.11874–0.24875，未达 0.92。优先继续核实东侧楼高、北岸建筑、林下覆盖、湖面浮叶和季相。

## 兴庆宫摄影测量与实景材质

从上一轮主工程的完整归档继续，保留电影工程、39 个 X5 机位与 432 帧时间轴。20 帧 9 月原片重建了 13,578 个稀疏点，南门、西湾与树冠布置使用地面控制点配准。11 月样本与 0848 东侧城市样本分别进行了重建。全局坐标受视差、镜头方向和季相变化限制，11 月模型未用于确定楼高。24 张用户提供的本地图片用于门匾、彩画、瓦当、栏板、木窗和同机位核对。

本轮分五次检查形体、材质、近景遮挡、城市天际线和北侧南望平台，先后补充南门、龙堂、绿瓦亭、亭廊和塔楼、北岸殿堂、白石拱桥以及咸宁西路北门路口。绿植按常态绿色。圆亭和塔楼落点、部分城市楼高和远山为视觉近似。主观 95% 验收仍有差距，逐机位图和差异见[本地对照](../gallery/review/park-survey/README.md)。

## 2026-12-20 · 总装与九个编辑区

[维护说明](modular-campus.md) · [核验记录](../engineering/verification/modular-campus.json)

以 v0.1.2 独立工程为基线迁移。校园内分出图书馆、主楼群、食堂和重点教学楼馆，单区约 41–89 MiB。拆建筑前的校园主体为 280.5 MiB。正式工作目录包含九个区域源文件和 61.2 MiB 的总装。每个区域单测可直接打开，图书馆独立渲染 320 × 200 的两采样试帧耗时 4.16 秒。总装首次后台打开仍需读齐九个库。本次带并行验证的测量为独立版 38.0 秒、总装 76.27 秒。工作区约 686.3 MiB，跨区共用贴图和网格目前仍有副本。

Blender 4.5.3 LTS 重开比对了 24,878 个对象的变换、网格、材质槽、可见性和收藏关系，以及打包图像内容、39 个 X5 机位和 1–432 帧时间轴。两张连续帧、图书馆内景、主楼台阶和兴庆宫共五张同机位 Cycles 低采样对照图，RGB 完全相同的像素占 99.87%–99.99%。将整个工作目录搬至另一处后，总装读到了测试分区的更新。渲染快照也在没有区域文件的目录中独立重开。根目录独立版和迁移前备份的 SHA-256 相同。

## 2026-12-20 · 分区共享资产

[共享库工作方式](modular-campus.md#共享资源怎样改) · [数据与渲染复核](../engineering/verification/campus-shared-assets.json)

把 101 张贴图和 36 个网格归入可独立打开的共享库。逐项比对打包内容、颜色空间、网格拓扑、UV、自定义法线、来源标记和材质配置。工作区由 686.3 MiB 降为 314.8 MiB，装入总装的打包贴图数据块由 693 个降为 295 个。单区仍可直接打开。搬迁副本中已验证图书馆可改、可试渲，修改可由总装读到。打包快照可独立重开。

两张连续帧各有 3 个像素的 RGB 值略有差异，图书馆内景、主楼台阶和兴庆宫三个机位逐像素相同。Cycles CPU 首帧在采样结束时记录的设备内存由 7,335.87 MiB 降为 4,507.33 MiB。24,878 个场景对象和原 1–432 帧相机时间轴复核一致。

同机交替后台重开，总装三次中位数为 21.11 秒和 17.981 秒。共享前工程已整目录归档。

## 2026-12-20 · 轻量校园布局与出图分档

[使用说明](campus-preview-and-render.md) · [平面图](../gallery/review/campus-layout/campus-plan.png) · [核验记录](../engineering/verification/campus-preview.json)

预览由完整总装第 1 帧派生。按区域汇总建筑与场地，保留田径场、足球场与兴庆湖的原始网格轮廓，树冠和车辆使用简化形体。文件有 52 个对象和 42 个机位，约 14.9 MiB，可独立打开。核对了北朝上的校园平面、斜俯视以及校园与兴庆宫同框。交替重开三次的中位数为总装 16.903 秒、布局 0.38 秒。布局首帧用时 0.55 秒，选择平面相机时完成了连续两帧输出。

同机位 Cycles CPU 实测。草稿 672 × 420、6 采样约 20.28 秒，审片 1248 × 780、24 采样约 69.05 秒，正式 1920 × 1200、64 采样约 369.49 秒。计时不含约 17 秒的总装打开时间。总装、分区和共享库这 11 个生产输入文件的 SHA-256 与基线一致。

剩余同字节贴图约 0.46 MiB。13 个同形网格数据块的顶点和拓扑共计约 13.9 MiB 原始数据，其中通过材质、UV 和法线条件的等价副本只有一个，顶点和拓扑约 0.13 MiB。蓝白与明黄单车等同形样本有各自的材质。现阶段的组件简化用在预览，正式模型继续沿用已有共享几何及外观变体。

## 兴庆校区网页漫游 · 本地预览

[构建与发布说明](web-tour.md)

首页以总装第 1 帧的 Cycles 总平面为入口，开始漫游后加载七个正式校园分区，共 214,889,396 字节。校外天际线独立加载。Meshopt 与 KTX2 分别压缩网格和贴图。交互支持鼠标锁定、WASD、地标飞行、中轴路线、分享机位与画质设置。主楼南庭、图书馆北馆另有 3072 × 1536 的定点 Cycles 全景。

本版 3D 画质未通过试玩验收。首页总平面和 360° 定点全景作为导航及独立浏览入口保留。实时模型使用随模型导出的贴图和动态光照，程序材质和源灯光需要进一步验证通用导出路径。

图书馆材质审计在独立副本完成。90 个材质用到 220 个旧版 Mix，5 个材质用到 Brick Texture。临时迁移旧 Mix 后，原生 USD 导出包含的连通 MaterialX 网络由 92 增至 94；在导出层分配唯一 ASCII 标识后达到 155，砖块和部分连接警告仍在。Armory Legacy 26.12 生成了 HTML5 文件，Edge 在加载世界着色器时黑屏；关闭世界背景绘制后可呈现同机位模型，但树木发白、立面和光照明显偏离 Cycles。本轮尚未通过实时画质验收，未部署 Pages。
