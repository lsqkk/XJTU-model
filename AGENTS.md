# 兴庆校区模型 · 项目约束

本文件约束本仓库的建模、素材、文档和发布工作。与全局规则冲突时，以本文件和当前仓库实际结构为准。

## 项目事实

- 日常打开 `engineering/campus-workspace/zones/` 内对应分区。快速看布局用 `engineering/campus-workspace/campus-preview.blend`，完整场景检查、相机与动画走 `engineering/campus-workspace/campus-assembly.blend`。各入口及参数见 [布局预览与出图模式](docs/campus-preview-and-render.md)，链接按 [分区维护说明](docs/modular-campus.md) 管理。
- 独立发布文件为 [xingqing-campus.blend](xingqing-campus.blend)。Blender 4.5.3 LTS，单位米，北 +Y，原点在钱学森图书馆南馆附近。
- X5 独立发布基线为 v0.1.2，295 张在用文件贴图已打包。总装延续原 432 帧时间轴，区文件和 `engineering/campus-workspace/shared/campus-assets.blend` 使用相对链接。
- 目录分工：`assets/` 是 CC0 资产库；`engineering/` 是脚本、参考、地图、网格和核验；`gallery/` 是最终图和对照图；`videos/` 是素材；`docs/` 是开发记录；`archive/` 是历史。
- README 只做项目首页，不写逐轮工作记录。版本状态、待办和复核结论写入 [docs/project-notes.md](docs/project-notes.md)。
- 大型二进制（主 .blend、.glb、raw 视频、全景原图、历史 .blend、本地环境）不入 Git；见 [docs/large-files.md](docs/large-files.md)。
- 先确认当前版本和未完成项，再开始工作。不要假设主文件仍是上一次看到的状态。

## 开工前必读

1. 读本文件、README、`docs/project-notes.md` 和 `docs/production-and-review.md`。
2. 读地图与场地资料：`engineering/maps/area.osm`、`engineering/maps/campus-map.jpg`、`engineering/references/`，并核对建筑、道路、水域、广场和朝向。
3. 盘点 `videos/raw/` 中对应日期和区域的航拍素材；索引见 `videos/README.md` 和 `engineering/asset-index/index.txt`。
4. 读相关专题文档：H2 见 `docs/history-texture-photogrammetry.md`，PR 见 `docs/photo-pass.md`，发布见 `docs/large-files.md`。
5. 打开对应区域和总装，检查当前相机、集合、打包状态和未完成项。分区迁移用 `engineering/scripts/verify-modular-campus.py` 对照基线核验，独立版核验用 `engineering/scripts/verify_x5.py`。
6. 在现有模型、材质和参考图中寻找可复用对象，避免重复建模或重复贴图。
7. 先写清本轮范围、依据和验收方式，再修改。修改前备份本轮涉及的区域源文件或总装；阶段归档时保存整套可按相对路径重开的分区文件。

## 新照片与参考资料

- 原始照片统一放 `videos/photos/<scene>/`，直接按场景分，不建日期文件夹。
- 场景名用英文 kebab-case。文件名用英文描述性名称；同一场景需要编号时按 `xx-description.jpg`。
- 放入前先看地图、说明文档和文件名，确认建筑或地点。无法确认时放 `videos/photos/unverified-buildings/`，不要强行标错。
- 原图保持原样，不压缩、不覆盖、不改名丢失来源。必要时另存裁切到 `engineering/references/` 或 `archive/legacy-scripts/`，不要污染原图目录。
- 新图入库时同步更新 `videos/README.md` 和 `videos/photo-index.md`；记录地点、视角、季节、时间、来源和授权信息。
- 用户提供的中文名图片，先把文件名改成英文，再归入场景。不要在文件名里保留中文。
- 参考对比时，用同一机位、同一画幅或最近似的视角，把原图和渲染并排比较；记录还原度、材质、光线、年代和遮挡差异。
- 差异原因分三类记录：几何/位置、材质/纹理、光照/季节/镜头。不要把拍摄条件差异误判为模型错误。

## 航拍素材利用

- `videos/raw/` 的航拍是重要建模依据，不是可忽略的背景。每轮先盘点对应日期、航线和区域的素材。
- 用户提供的地面照片不足或缺少屋顶、背面、体量、道路关系时，必须到 `videos/raw/` 找航拍补充，不能只依赖单张地面照。
- 用航拍确定屋顶、层数、体量、朝向、道路/水域/广场边界和遮挡关系；用地面照片确定立面、材质、文字和近景细节。
- 抽查多段航线和多个时间帧，优先选择清晰、覆盖完整、光照接近目标的画面；必要时抽帧到 `engineering/references/`，并记录视频编号、时间码和用途。
- 同一地物至少用两个角度或两个航段交叉确认，避免把遮挡、透视、季节差异和不稳定帧当成事实。
- 用航拍校准光照方向、光照强度、天空环境光、焦距、曝光和大气散射；与地面照片冲突时记录原因，不要擅自取舍。
- 全景点和多季节素材用于补充远景、背立面、周边街区和植被季相；没有看清的内容标为待核。
- raw 视频不提交 Git；只保留必要的派生参考帧，使用后清理临时抽帧和截图。

## 建模与真实性

- 先根据地图、航拍和地面照片确定体量、位置、层高、朝向、坡度。没有依据的细节不要当作事实。
- 优先真实 PBR 纹理或照片投影；自建材质要有真实的底色、粗糙度、法线和凹凸关系。
- 加入多尺度色差、粗糙度变化和非周期性纹理。禁止大面积单色，禁止把同一块噪声平铺到整栋建筑。
- 风化必须有物理成因：雨水流痕、墙根积灰/返碱、屋檐滴水、屋顶老化、道路磨损与修补、材料接缝和色差。
- 禁止无差别叠加噪声、污渍或随机颗粒；每一种痕迹都要能对应到位置、朝向、遮挡、使用或年代。
- 细化建筑、道路、草地、树木之间的接缝、接触阴影、边缘过渡和遮挡关系，避免悬浮、穿插和硬切边。
- 打破车辆、自行车、窗户、窗帘、人物、树冠等重复元素的机械一致性；数量、位置、朝向、颜色和状态要自然变化。
- 照片纹理投影、局部摄影测量和材质取样是允许且推荐的手段；必须记录来源、范围和精度限制。
- 用真实航拍校准光照方向、光照强度、天空环境光、焦距、曝光和大气散射；不要只凭主观调色。
- 避免过度饱和、过度锐化、不自然景深和全局统一磨皮。季节、光线和天气必须和参考素材一致。
- 无法确认的楼号、雕塑、题字和年代标记不要乱标；保留观察说明和待核项。
- 修改材质和物体时保留原相机、时间轴和可回退结构；不要在主文件上无备份地反复叠加历史脚本。

## 文档与文件规则

- 文件名、目录名一律英文；小写，必要时用 kebab-case。禁止中文文件名。
- 不新增无语义的顶层目录；优先使用现有 `assets/`、`docs/`、`engineering/`、`gallery/`、`videos/`、`archive/`。
- 最终图放 `gallery/<stage>/`，对照图放 `gallery/review/`；不要把成品塞进项目根目录。
- 新文件完成前不要留下测试渲染、日志、缓存、重复工程或中间下载。临时文件用后删除。
- 大文件、发布资产和忽略规则以 `.gitignore` 和 `docs/large-files.md` 为准。不要擅自把大文件改成普通 Git 跟踪。
- 旧脚本保留在 `archive/legacy-scripts/`，当前核验脚本在 `engineering/scripts/verify_x5.py`。历史脚本不要依次在主文件上执行。

## 每轮工作流

1. 备份：修改主文件前复制到 `archive/historical-projects/`，文件名说明阶段。
2. 编辑：在独立副本上修改，保持主文件可独立打开；及时打包新贴图。
3. 核验：运行 Blender 后台核验，确认无未打包贴图、无外部库、相机数和时间轴符合版本。
4. 出图：用 Cycles 做低采样检查，再渲染必要的对照图；保存到 `gallery/`。
5. 对照：把渲染结果和原图并排检查，修正最明显的几何、材质、光照和接触问题。
6. 记录：更新 `docs/project-notes.md`、相关 `gallery/` 索引和必要的 README 链接。
7. 提交：只提交文本、脚本和小型资产；检查 diff 后再 commit。推送、打 tag、发版前获得用户确认。

## Git 与发布

- 当前默认分支 `main`；远端为 `https://github.com/lsqkk/XJTU-model`。
- 大二进制通过 GitHub Releases 发布：`xingqing-campus.blend`、`xingqing-campus.glb`。
- 不要 force-push，不要重写已发布的 Git 历史。
- 仓库现已公开；新增参考照片、raw 视频、全景或截图前必须确认再分发权限，不要导入受限第三方素材。现有参考媒体的许可状态见 `NOTICE.md`。
- 发布前核对 `.gitignore`、核验记录、README 的下载链接和 Release 资产名称。
- 更新主文件后同步更新 `docs/large-files.md` 中的 SHA-256 和 `engineering/verification/x5.json`。

## 开源与协作

- `README.md`（英文）与 `README.zh-CN.md`（中文）必须同步更新，内容保持一致。
- 代码/脚本用 MIT（`LICENSE`）；原始模型、项目渲染与项目文档用 CC BY 4.0（`LICENSE-MODEL`）；CC0 资产保持 CC0；OSM 衍生数据适用 ODbL 1.0；参考照片、raw 视频、全景与截图不重新许可。详见 `NOTICE.md`。
- 欢迎 issue 与 PR，流程和模板见 `CONTRIBUTING.md` 与 `.github/`。贡献者默认按上述许可提交自己的代码和内容。
- 发布使用 GitHub Releases；Release 前核对 tag、资产名称、README 下载链接、许可证文件和 `engineering/verification/` 核验记录。

## 禁止事项

- 禁止无依据编造地标、楼号、文字、年代和损伤；不确定就标为待核。
- 禁止无差别噪声、污渍、磨损、脏旧效果和全场景统一滤镜。
- 禁止用过度饱和、过度锐化或虚假景深掩盖建模缺陷。
- 禁止把原图、测试图、重复工程或临时缓存提交到 Git。
- 禁止无备份覆盖主文件，禁止删除现有源数据而不先归档或确认。
- 禁止把一次性测试脚本留在活动目录；保留价值的放到 `archive/legacy-scripts/`。
