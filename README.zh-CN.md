<p align="center">
  <img src="gallery/hero-zh.jpg" alt="兴庆校区 X5 渲染拼图" width="100%">
</p>

<h1 align="center">西安交通大学 · 兴庆校区三维模型</h1>

<p align="center">
  西安交通大学兴庆校区的精细 Blender 重建：建筑、纪念物、园林、道路、植被、车辆与人物。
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
  <a href="https://github.com/lsqkk/XJTU-model/releases/latest">
    <img src="https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD-X5%20%E7%89%88%E6%9C%AC-orange?style=for-the-badge&logo=github&logoColor=white" alt="下载 X5 版本">
  </a>
</p>

当前场景为 **X5**，使用 Blender 4.5.3 LTS，单位为米，北向为 +Y，保留原始 432 帧相机时间轴。171 张贴图已全部打包进主 `.blend`，不依赖外部库。模型是依据影像证据的视觉重建，不是测绘级数字孪生；已知限制与复核项记录在项目记录中。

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

- **自包含模型** — 171 张贴图已打包，无外部库；用 Blender 4.5.3 LTS 直接打开 `xingqing-campus.blend`，无需执行脚本。
- **为复核而建** — 39 个 X5 相机、944 个 X5 对象、约 940 万顶点，并保留原始 432 帧时间轴。
- **视觉证据齐全** — 32 张 X5 最终渲染、带实拍对照的 32 机位 X4 图集，以及 H2 与 PR 的专题对比图。
- **来源清晰** — 路网与建筑轮廓含 OpenStreetMap 数据，材质、植被和人物来自 CC0 资源；COLMAP 数据与核验记录均有保留。
- **可复现** — 建模脚本、按场景归档的参考照片索引、核验记录、Release 资产与大文件策略均有说明。

## 预览

| **校园鸟瞰** | **逸夫科学馆** | **东南门** | **南门** |
| --- | --- | --- | --- |
| ![校园鸟瞰](gallery/x5/doneCampus.png) | ![逸夫科学馆](gallery/x5/doneYifuAir.png) | ![东南门](gallery/x5/doneEast.png) | ![南门](gallery/x5/doneSouth.png) |
| **钱学森图书馆** | **腾飞塔与水池** | **腾飞塔 · 女神像** | **彭康像（西花园）** |
| ![钱学森图书馆](gallery/x5/doneLibrary.png) | ![腾飞塔与水池](gallery/x5/donePool.png) | ![腾飞塔 · 女神像](gallery/x5/doneGoddess.png) | ![彭康像](gallery/x5/donePeng.png) |
| **四大发明广场 · 指南针** | **四大发明广场 · 火药** | **四大发明广场 · 造纸术** | **四大发明广场 · 印刷术** |
| ![四大发明广场 · 指南针](gallery/x5/doneCompass.png) | ![四大发明广场 · 火药](gallery/x5/doneFire.png) | ![四大发明广场 · 造纸术](gallery/x5/donePaper.png) | ![四大发明广场 · 印刷术](gallery/x5/donePrint.png) |
| **数学楼** | **东花园** | **西花园** | **东花园桥** |
| ![数学楼](gallery/x5/doneMath.png) | ![东花园](gallery/x5/doneEastPark.png) | ![西花园](gallery/x5/doneWestPark.png) | ![东花园桥](gallery/x5/doneBridge.png) |

更多视图：[32 机位 X4 实拍对照图集](gallery/x4/gallery.html) · [X4 图录](gallery/x4/catalog.md) · [X5 最终渲染](gallery/x5/) · [图库总览](gallery/README.md)

## 快速开始

1. 从 [Releases](https://github.com/lsqkk/XJTU-model/releases/latest) 下载 `xingqing-campus.blend`，如需网页或实时查看，再下载 `xingqing-campus.glb`，放到仓库根目录。
2. 用 Blender 4.5.3 LTS 打开 `xingqing-campus.blend`。无需执行脚本，贴图已打包。
3. 网页或实时查看器使用 `xingqing-campus.glb`。
4. 回看历史版本时，打开 `archive/historical-projects/` 下对应阶段的 `.blend`。

主 `.blend` 与 `.glb` 属于 Release 资产，不进入 Git。raw 航拍、全景原图和历史 `.blend` 也不在仓库中，详见 [docs/large-files.md](docs/large-files.md)。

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
| [AGENTS.md](AGENTS.md) | 建模、参考照片、核验与发布规则，供贡献者与 AI 使用 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 如何提交 issue、PR 与参考素材 |
| [项目记录](docs/project-notes.md) | 版本演进、复核状态与后续检查项 |
| [制作与复核](docs/production-and-review.md) | 建模阶段、脚本组织与复核流程 |
| [历史质感与摄影测量](docs/history-texture-photogrammetry.md) | H2 历史质感、COLMAP 试验与限制 |
| [照片真实感复核](docs/photo-pass.md) | 图书馆 PR 照片真实感处理：方法、指标与差距 |
| [大文件与 Git](docs/large-files.md) | 模型为何不放进普通 Git 历史；Release 与 LFS 方案 |
| [视频与照片](videos/README.md) | 航拍素材与参考照片索引 |
| [图库说明](gallery/README.md) | 各图库目录内容 |
| [工程资料](engineering/README.md) | 脚本、参考、核验目录说明 |
| [资产库](assets/README.md) | CC0 人物、材质与植物资产 |

项目详细记录以中文撰写；资产与源码说明放在对应文件旁。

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
