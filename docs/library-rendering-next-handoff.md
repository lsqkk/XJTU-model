# 兴庆校区网页渲染交接

[全校试玩](http://127.0.0.1:4176/library.html?scope=campus) · [图书馆试玩](http://127.0.0.1:4176/library.html) · [构建、九组对照与 UI 说明](library-web-tour.md)

## 当前版本与完成度

当前发布版本为 `campus-7d220d92d0d6feb2`（259 个 USD 分卷，161 个细节区块 + 161 个同范围远景覆盖，250 项源图像零缺失，材质零告警）。本轮完成了光影材质调优、鸟瞰远景破面修复、植被性能解耦与自适应画质、渐进流式加载以及一体化产品 UI 升级：

1. **鸟瞰远景与几何修复**：修正 [export-campus-usd.py](../engineering/scripts/export-campus-usd.py) 中导致远景建筑塌陷扭曲的简化逻辑，对 ≤ 4,500 面的建筑保留完整墙角与屋脊，4,500–18,000 面做共面 `DISSOLVE`，超密网格做限幅折叠。新版 `web-campus-overview.png` 中宿舍区、教学楼、天窗科研楼与兴庆宫林冠/湖面已完全消除三角破面，绘制调用降至 54,302（主楼 879 DC，南门 962 DC）。
2. **光影与材质增强**：[library-lighting.js](../engineering/web-tour/src/library-lighting.js) 升级双尺度环境遮蔽（细部接触 + 大尺度遮挡）与可选暗角；[library-irradiance.js](../engineering/web-tour/src/library-irradiance.js) 提高 Cycles 方向性间接光混合权重；[library.js](../engineering/web-tour/src/library.js) 重新平衡太阳光与半球天光/环境填充；[library-materials.js](../engineering/web-tour/src/library-materials.js) 增加植被/水体/玻璃分类、远景叶片 mipmap Alpha 覆盖度保护、微风摆动、水面波纹与反射增强及凹凸限幅。图书馆五机位复拍零报错（403/403 源材质生效）。
3. **植被降耗与自适应画质**：新增 [quality.js](../engineering/web-tour/src/quality.js)，支持 `自动 / 流畅 / 均衡 / 高清 / 极高` 五档预设与分项调节；建筑阴影与植被阴影解耦，植被支持按预设均匀降密与更宽的实例化分箱（72 米 / 远景整格合并）；内置 FPS 自适应降档保护器（持续低于 23 FPS 自动下调渲染比例与植被/AO 档位，高于 52 FPS 恢复）。
4. **流式加载与无空洞底座**：[library-spatial.js](../engineering/web-tour/src/library-spatial.js) 改为 2–3 并发队列、视线方向加权排序与二级预读；开局渲染真实 OSM 校园底座贴图，25 个远景 `context` 分卷逐块完成即显示，杜绝空白缺口。
5. **产品化 UI 与创新交互**：
   - 基于真实 `area.osm` 矢量数据的全屏蓝图雷达加载动画与四阶段进度条（[library-blueprint.js](../engineering/web-tour/src/library-blueprint.js)）。
   - 全屏统一指令中心（`Esc` 呼出，`Q`/`E` 切换）：**地图**（缩放/平移 + 26 处真实建筑地标 + 实时区块热力图 + 点击传送）、**导览**（10 处机位卡片 + 实时距离 + 一键唤起 Cycles 卷帘/并排对比）、**设置**（双列毛玻璃面板 + 硬件探测 + 实时 FPS）、**快捷键**（三栏白底胶囊键帽矩阵）。
   - 左下角雷达式跟随小地图（含最近地标距离与 FPS 胶囊）、失锁时「点击继续漫游」全宽玻璃条、无外部素材依赖的 Web Audio 柔和微音效（[library-audio.js](../engineering/web-tour/src/library-audio.js)）、高清截图与深链分享。

## 部署状态（GitHub Pages）

- `.github/workflows/web-tour.yml` 已配置为推送 `main` 时自动构建 `engineering/web-tour`（同时产出 `index.html` 与 `library.html`）并部署 GitHub Pages。
- 本机已验证 `npm --prefix engineering/web-tour run check`（20 项资源，214,889,396 字节初始 3D 模型）并生成 `.cache/web-tour/web-tour-media.zip`（174.67 MB）。
- **需用户手动补齐的发布步骤（因本地 `gh` CLI 未登录）**：
  1. 将 `.cache/web-tour/web-tour-media.zip` 上传至 GitHub Release（例如现有 `v0.1.2` 或新建 `web-tour-v1` 标签）。
  2. 在仓库 Settings → Secrets and variables → Actions → Variables 中设置 `WEB_TOUR_MEDIA_TAG` 为对应 Release tag。
  3. 手动重跑一次 `Campus web tour` workflow（或后续推送触发），即可正式上线 Pages。

## 后续可继续优化项

| 优先级 | 方向 | 建议做法 |
| --- | --- | --- |
| P0 | 压缩远景 `context` 分卷体积 | 当前 25 个远景分卷共 362.77 MB（冷启动较重）。建议按建筑/植被二次调优预算：对大面积平顶楼与远景树木使用更激进的代理网格/LOD 贴图烘焙，目标将 `context` 压回 120–160 MB 内同时保持轮廓不破面。 |
| P1 | 分块切换与阴影同步 | 在切换至远处机位（如主楼/南门/北轴）时，在 `selectCamera` 后立即刷新一次阴影贴图，并在细节区块就绪时平滑淡入替换远景体块。 |
| P1 | 玻璃与池水局部反射 | 为腾飞塔前池、海棠池、兴庆湖与图书馆北馆/主楼 E 座玻璃幕墙补设局部 `CubeCamera` 反射探针或平面反射，缩小与 Cycles 镜面反射差距。 |
| P2 | 远景门厅/室内与真机性能复测 | 在真实独显/核显与移动端浏览器分别记录冷启动首帧、平均 FPS 及自动降档表现，复核 9 组同机位与实际步行/飞行路线，并结合 `ui-compare-split.png` 做最终主观评分确认（目标 85–90 分）。 |

## 常用命令与排障

- 本地重建全校：`npm --prefix engineering/web-tour run campus:build -- --blender "<Blender 路径>" --review`
- 本地启动试玩：`npm --prefix engineering/web-tour run library:serve`（端口 `4176`）
- 生产构建校验：`npm --prefix engineering/web-tour run build`
- 调试接口：`window.libraryTour.cells`（区块状态）、`window.libraryTour.metrics`（材质/GPU/三角面/加载耗时）、`window.libraryTour.draw`（当前帧 DC）。日志位于 `.cache/web-tour/`。
