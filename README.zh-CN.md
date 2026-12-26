<p align="center">
  <img src="gallery/hero-zh.jpg" alt="兴庆校区 X5 渲染拼图" width="100%">
</p>

<h1 align="center">西安交通大学 · 兴庆校区三维模型</h1>

<p align="center">
  西安交通大学兴庆校区的精细 Blender 三维重建：从地标建筑、园林校门到日常校园生活，全部装进一个可以自由探索的场景。
</p>

<p align="center">
  <a href="https://www.blender.org/"><img src="https://img.shields.io/badge/Blender-4.5.3_LTS-orange?logo=blender&logoColor=white" alt="Blender 4.5.3 LTS"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/%E4%BB%A3%E7%A0%81-MIT-yellow.svg" alt="Code: MIT"></a>
  <a href="LICENSE-MODEL"><img src="https://img.shields.io/badge/%E6%A8%A1%E5%9E%8B-CC_BY_4.0-blue.svg" alt="Model: CC BY 4.0"></a>
  <a href="https://github.com/lsqkk/XJTU-model/releases/latest"><img src="https://img.shields.io/github/v/release/lsqkk/XJTU-model?label=release" alt="Latest release"></a>
  <a href="https://github.com/lsqkk/XJTU-model/issues"><img src="https://img.shields.io/github/issues/lsqkk/XJTU-model" alt="Issues"></a>
  <a href="https://github.com/lsqkk/XJTU-model/pulls"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs welcome"></a>
  <a href="https://github.com/lsqkk/XJTU-model/stargazers"><img src="https://img.shields.io/github/stars/lsqkk/XJTU-model?style=social" alt="GitHub stars"></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<p align="center">
  <a href="https://lsqkk.github.io/XJTU-model/">
    <img src="https://img.shields.io/badge/%E5%9C%A8%E7%BA%BF%E4%BD%93%E9%AA%8C-%E7%BD%91%E9%A1%B5%E4%B8%89%E7%BB%B4%E6%BC%AB%E6%B8%B8-f3a6bc?style=for-the-badge&logo=webgl&logoColor=white" alt="在线体验网页三维漫游">
  </a>
  &nbsp;
  <a href="https://github.com/lsqkk/XJTU-model/releases/latest">
    <img src="https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD-X5%20%E7%89%88%E6%9C%AC-orange?style=for-the-badge&logo=github&logoColor=white" alt="下载 X5 版本">
  </a>
</p>

> **无需安装 Blender，打开浏览器即可漫游与游玩** — 点击进入 [兴庆校区实时三维网页漫游 & 《时镜 · 交大记忆》](https://lsqkk.github.io/XJTU-model/)，在同一单页应用内零重载无缝切换自由漫游（真实 OSM 蓝图加载、步行/飞行、FXAA + CAS 自适应锐化、静止超清与 Cycles 卷帘对比）与 **《时镜 · 交大记忆》** 校园摄影考古游戏（7 章 24 主线底片、8 条支线、唐/明考古地层时空地图与 1080×1350/1920 明信片暗房）。（[网页漫游与优化说明](docs/library-web-tour.md) · [游戏交付与交接](docs/campus-memory-game/06-delivery-and-handoff.md)）

当前 **X5 v0.1.3** 版本基于 Blender 4.5.3 LTS，已将 23 个分区库与全部贴图打包进单个自包含 `.blend`（25,567 个对象、39 个 X5 机位与原始 432 帧相机时间轴），并正式合入路线 1 精细建模成果（学苑东道、主 A 下沉庭院与连桥、主 E 北接驳报告厅门厅、仲英穿院通道与宿舍、康桥苑西立面）。

## 目录

- [项目亮点](#项目亮点)
- [预览](#预览)
- [快速开始](#快速开始)
- [仓库结构](#仓库结构)
- [文档](#文档)
- [参与贡献](#参与贡献)
- [许可协议](#许可协议)
- [致谢](#致谢)

## 项目亮点

- **一个文件，打开即看** — `xingqing-campus.blend` 自带全部 295 张贴图，无需脚本、插件或外部库；另提供 `.glb`，可用于网页与实时展示。
- **熟悉的地标，逐处细化** — 钱学森图书馆的钟楼与退台、主楼 E 的挑空顶层、逸夫科学馆的玻璃中庭、西迁博物馆、北门/南门/东南门、腾飞塔、四大发明广场以及东西花园。
- **有生活气的校园** — 行人、共享单车、停放的车辆、食堂档口、图书馆里的读者与书刊，还有台阶磨损、墙面雨痕与屋顶补漏，让场景真正活起来。
- **像电影一样看校园** — 39 个 X5 机位覆盖航拍、街景与室内，保留原始 432 帧相机时间轴；图库另有 32 张 X5 成片，以及 32 个机位与实拍并排的 X4 对照图集。
- **细节都有依据** — 航拍与地面照片、OpenStreetMap 的建筑轮廓和道路、CC0 植被与人物，以及局部 COLMAP 与照片投影；参考素材按场景归档。
- **开放，可自由扩展** — 脚本 MIT，模型与文档 CC BY 4.0，通用资产为 CC0；建模脚本、核验记录和图库都在仓库里，方便在此基础上继续完善。

## 预览

| **校园鸟瞰** | **主楼 E** | **逸夫科学馆** | **南门** |
| --- | --- | --- | --- |
| ![校园鸟瞰](gallery/x5/doneCampus.png) | ![主楼 E](gallery/x5/doneSpine.png) | ![逸夫科学馆](gallery/x5/doneYifuAir.png) | ![南门](gallery/x5/doneSouth.png) |
| **钱学森图书馆 · 南馆** | **钱学森图书馆 · 北馆** | **西迁博物馆** | **腾飞塔与水池** |
| ![钱学森图书馆 · 南馆](gallery/x4/doneLib.png) | ![钱学森图书馆 · 北馆](gallery/x4/doneFront.png) | ![西迁博物馆](gallery/x4/doneMuseum.png) | ![腾飞塔与水池](gallery/x5/donePool.png) |
| **主楼 E · 台阶** | **数学楼** | **东花园** | **西花园** |
| ![主楼 E · 台阶](gallery/x5/doneStairs.png) | ![数学楼](gallery/x5/doneMath.png) | ![东花园](gallery/x5/doneEastPark.png) | ![西花园](gallery/x5/doneWestPark.png) |
| **东花园石桥** | **四大发明广场 · 造纸术** | **四大发明广场 · 印刷术** | **东南门** |
| ![东花园石桥](gallery/x5/doneBridge.png) | ![四大发明广场 · 造纸术](gallery/x5/donePaper.png) | ![四大发明广场 · 印刷术](gallery/x5/donePrint.png) | ![东南门](gallery/x5/doneEast.png) |

以上为 X4 与 X5 图库精选。更多视图：[32 机位 X4 实拍对照图集](gallery/x4/gallery.html) · [X4 图录](gallery/x4/catalog.md) · [X5 最终渲染](gallery/x5/) · [图库总览](gallery/README.md)

## 快速开始

1. 下载 **v0.1.3** 的 [xingqing-campus.blend](https://github.com/lsqkk/XJTU-model/releases/download/v0.1.3/xingqing-campus.blend)（411.7 MiB，自包含）并放到仓库根目录。网页和实时展示另保留 v0.1.0 的 [xingqing-campus.glb](https://github.com/lsqkk/XJTU-model/releases/download/v0.1.0/xingqing-campus.glb)。
2. 用 Blender 4.5.3 LTS 打开 `xingqing-campus.blend`。贴图已打包，无需运行脚本。场景单位为米，北向为 +Y。
3. 网页、游戏或实时查看器使用 `xingqing-campus.glb`。
4. 回看历史版本时，打开 `archive/historical-projects/` 下对应阶段的 `.blend`。

主 `.blend` 与 `.glb` 通过 Releases 发布，让仓库保持轻量；raw 航拍、全景原图和历史 `.blend` 同理，详见 [docs/large-files.md](docs/large-files.md)。

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| `gallery/` | 最终渲染与对照图：`x5/`、`x4/`、`heritage/`、`photo-pass/`、`review/` |
| `assets/` | CC0 资产库：`people/`、`surfaces/`、`trees/` |
| `engineering/` | 建模脚本、参考图、地图、网格数据、核验记录与 COLMAP 数据 |
| `videos/` | raw 航拍（不入 Git）与按场景分类的参考照片 |
| `archive/` | 历史工程、历史脚本与原始说明 |
| `docs/` | 项目记录、制作与复核、照片真实感复核与大文件策略 |
| `AGENTS.md` | 建模、参考照片、核验与发布的协作约束 |

## 文档

| 文档 | 用途 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 建模、参考照片与发布规范，供贡献者与 AI 使用 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 如何提交 issue、PR 与参考素材 |
| [项目记录](docs/project-notes.md) | 版本演进与各轮改动 |
| [制作与复核](docs/production-and-review.md) | 建模阶段、脚本组织与复核流程 |
| [Blender 分区工作工程](docs/modular-campus.md) | 本地分区建模、整场渲染与便携快照 |
| [网页三维漫游与渲染](docs/library-web-tour.md) | MaterialX/OpenUSD 网页漫游、性能与树木优化及本地预览 |
| [《时镜 · 交大记忆》游戏文档](docs/campus-memory-game/README.md) | 校园摄影考古单页游戏策划、史料、素材与交付交接 |
| [布局预览与出图模式](docs/campus-preview-and-render.md) | 轻量全校布局、日常试帧和正式渲染 |
| [历史质感与摄影测量](docs/history-texture-photogrammetry.md) | 历史细节处理、COLMAP 试验与照片纹理记录 |
| [照片真实感复核](docs/photo-pass.md) | 图书馆照片真实感处理：方法、结果与经验 |
| [大文件与 Git](docs/large-files.md) | Release 资产的发布方式 |
| [视频与照片](videos/README.md) | 航拍素材与参考照片索引 |
| [图库说明](gallery/README.md) | 各图库目录内容 |
| [工程资料](engineering/README.md) | 脚本、参考、核验目录说明 |
| [资产库](assets/README.md) | CC0 人物、材质与植物资产 |

详细项目记录以中文撰写；资产与源码说明放在对应文件旁。

## 参与贡献

欢迎提 issue 和 PR，中文、英文都可以。

- **发现还原度问题？** 请带地点、参考照片或航拍片段，以及渲染图/截图，使用 [bug 模板](https://github.com/lsqkk/XJTU-model/issues/new/choose) 提交。
- **有新参考素材？** 原图放到 `videos/photos/<scene>/`，同步更新 `videos/README.md` 与 `videos/photo-index.md`，并说明拍摄地点、时间、视角与来源。
- **准备修改模型？** 先读 [AGENTS.md](AGENTS.md) 与 [CONTRIBUTING.md](CONTRIBUTING.md)。保持主文件自包含，不要在 PR 中提交大二进制文件，并附上核验结果或前后对比渲染。
- **问题或想法？** 直接开 issue 或 feature request 都可以。

[提 issue](https://github.com/lsqkk/XJTU-model/issues/new/choose) · [提交 PR](https://github.com/lsqkk/XJTU-model/pulls)

## 许可协议

| 内容 | 协议 |
| --- | --- |
| 代码与脚本 | [MIT](LICENSE) |
| 原始三维模型、项目渲染与项目文档 | [CC BY 4.0](LICENSE-MODEL) |
| CC0 资产库 | CC0，详见 [assets/](assets/) 及各自的来源说明 |
| OpenStreetMap 衍生地理数据 | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) |
| 参考照片、原始航拍、全景与截图 | 保留原作者权利，不由本项目重新许可，详见 [NOTICE.md](NOTICE.md) |

模型与文档版权归 lsqkk（2026）所有，除非文件另有说明。按 CC BY 4.0 复用时应署名 “Xingqing Campus 3D Model” by lsqkk，并注明修改。OSM 衍生部分继续适用 ODbL；第三方素材细节见 [NOTICE.md](NOTICE.md)。

## 致谢

感谢 [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 提供地理底图，感谢 [Poly Haven](https://polyhaven.com/)、[Tevy](https://tevy.dev/)、[Mint](https://mint.gg/) 提供的 CC0 材质、树木与人物模型。项目使用 [Blender](https://www.blender.org/) 制作。

由 [lsqkk](https://github.com/lsqkk) 创建与维护。如果这个模型对你有帮助，欢迎点 star、提 issue 或 PR。
