# 兴庆校区与钱学森图书馆本地漫游

[全校试玩](http://127.0.0.1:4176/library.html?scope=campus) · [图书馆试玩](http://127.0.0.1:4176/library.html) · [渲染交接](library-rendering-next-handoff.md)

## 产品化 UI 与交互

全校与图书馆漫游均已升级为一体化产品体验：

- **真实 OSM 蓝图加载屏**：启动时读取 `src/campus-blueprint.json`（521 栋建筑、194 条道路、水域与运动场）实时绘制扫描动画，并显示「下载 / 解析 / 贴图 / 渲染」四阶段进度条。
- **统一全屏指令中心（`Esc` 呼出，`Q`/`E` 切换页签）**：
  - **地图**：缩放/平移全屏校园矢量图，标注 26 处校内真实建筑/地标、实时绿色/粉色区块加载热力图、指南针与右上角比例尺，点击任意建筑或空地直接跳转。
  - **导览**：10 处核心机位卡片（含实时距离），一键前往或对九组基准机位唤起 **Blender Cycles 卷帘/并排对比**。
  - **设置**：双列毛玻璃面板。左列为画面与性能（`自动 / 流畅 / 均衡 / 高清 / 极高` 预设、渲染比例、帧率上限、日光阴影、植被细节、地面细节、双尺度环境遮蔽、大气散射、反射质量、抗锯齿）；右列为视角与体验开关（FOV、灵敏度、林间微风、暗角、自动降档保护、分区预加载、菜单音效、性能监控、校园小地图）。底部显示硬件探测结果、推荐档位与实时 FPS。
  - **快捷键**：三栏白底胶囊键帽矩阵，附「返回南门 `Home`」「回到原位 `R`」「同机位对照 `C`」快捷操作。
- **漫游反馈**：左下角雷达式跟随小地图（含最近地标距离、实时 FPS 胶囊与区块状态）；失锁时显示带发光粉线的「点击继续漫游」全宽玻璃条；内建无外部素材依赖的 Web Audio 柔和微音效（受「菜单音效」开关控制）。

操作键位：点击「开始步行」锁定鼠标，WASD 移动，Shift 加速，双击空格或 F 切换飞行/降落，E/Q 升降，预览态支持鼠标拖拽环视和滚轮微调 FOV。`M` 地图、`G` 导览、`O` 设置、`H` 快捷键、`P` 截图、`C` 同机位对照、`R` 回到原位、`Home` 返回南门、`1–0` 切换机位。

## 性能与流式加载

- **植被独立分级**：按名称/图结构识别植被网格，与建筑解耦；建筑始终保留完整阴影，植被按预设均匀降密并独立控制投射阴影。合并实例化分箱由 22 米放大至 72 米（远景整格合并），降低绘制调用。
- **自适应画质调度**：启动时按 GPU/核心/内存自动匹配默认档位；「自动」预设下持续低于 23 FPS 时平滑下调渲染比例与植被/AO 档位，回升至 52 FPS 以上时自动恢复。
- **渐进流式加载与无空洞底座**：分区队列支持 2–3 并发和视线方向加权预读；开局铺设真实 OSM 校园平面底座，远景 `context` 分卷逐块就绪即显示，避免加载期间出现空白缺口。

## 重建

使用 Blender 4.5.3 LTS 和工程分区总装。首次运行 `npm --prefix engineering/web-tour ci`，之后从仓库根目录执行相应命令。

~~~powershell
$b = 'D:/git/lsqkk/大连建模/blender-4.5.3-windows-x64/blender.exe'
npm --prefix engineering/web-tour run campus:build -- --blender "$b" --review
npm --prefix engineering/web-tour run library:build -- --blender "$b" --review
npm --prefix engineering/web-tour run library:serve
~~~

`campus:build` 已优化建筑远景简化策略：对 ≤ 4,500 面的建筑网格保留完整墙角与屋脊，4,500–18,000 面做共面 `DISSOLVE`（保留 UV/材质/锐边），超密网格做限幅折叠；同时复用匹配的 Cycles 间接光烘焙结果以缩短重建时间。产物经核验后才更新 `public/library-assets/campus-current.json` 或 `current.json`。

## 复核（当前版本 `campus-7d220d92d0d6feb2`）

| 位置 | 网页 | Cycles |
| --- | --- | --- |
| 图书馆地面 | [网页](../gallery/review/library-web-v5/web-ground.png) | [Blender](../gallery/review/library-web-v5/blender-ground.png) |
| 图书馆北馆 | [网页](../gallery/review/library-web-v5/web-north.png) | [Blender](../gallery/review/library-web-v5/blender-north.png) |
| 图书馆门厅 | [网页](../gallery/review/library-web-v5/web-interior.png) | [Blender](../gallery/review/library-web-v5/blender-interior.png) |
| 图书馆外景 | [网页](../gallery/review/library-web-v5/web-exterior.png) | [Blender](../gallery/review/library-web-v5/blender-exterior.png) |
| 图书馆屋面 | [网页](../gallery/review/library-web-v5/web-roof.png) | [Blender](../gallery/review/library-web-v5/blender-roof.png) |
| 北轴 | [网页](../gallery/review/campus-web/web-north-axis.png) | [Blender](../gallery/review/campus-web/blender-north-axis.png) |
| 主楼 | [网页](../gallery/review/campus-web/web-main-hall.png) | [Blender](../gallery/review/campus-web/blender-main-hall.png) |
| 南门 | [网页](../gallery/review/campus-web/web-south-gate.png) | [Blender](../gallery/review/campus-web/blender-south-gate.png) |
| 校园总览 | [网页](../gallery/review/campus-web/web-campus-overview.png) | [Blender](../gallery/review/campus-web/blender-campus-overview.png) |

- 全校新版包含 **259 个 USD 分卷**（161 个细节区块与 161 个对应远景覆盖、25 个远景分卷、4 个全局分卷、230 个局部细节分卷），250 项源图像零缺失、材质绑定零告警（`issues: {}`）。
- 鸟瞰总览（`web-campus-overview.png`）中西南宿舍、中左侧教学楼与东南天窗科研楼的塌陷三角破面已彻底消除，兴庆宫林冠与湖面连续自然；绘制调用由 63,038 降至 **54,302**（主楼 879 DC，南门 962 DC）。
- 图书馆五机位（403/403 源材质生效）在双尺度 AO、太阳/天光重新平衡及玻璃/水面反射增强后，北馆立面、门厅梁下层次、地面幕墙反射与屋面阴影均明显贴近 Cycles，控制台零报错。
- 网页端 `vite build` 同时构建 `index.html`（轻量 GitHub Pages 入口）与 `library.html`（完整 MaterialX/OpenUSD 漫游入口），已生成 `.cache/web-tour/web-tour-media.zip`（174.67 MB，校验 20 项资源通过）供 Release 挂载。
- 在 headless Edge 软件光栅化（SwiftShader）下，新版 25 个远景分卷（362.77 MB）的冷启动总览首帧耗时较旧版更长，且连拍北轴/主楼/南门时因细节分块尚未全部载入完毕而出现等待超时（`ready=false`）；真机 GPU 上配合渐进加载和自动画质档位可获得更优体验，后续可重点压缩远景分卷体积。

[原始交接](web-materialx-handoff.md) · [LightUSD MaterialX 支持](https://github.com/lighttransport/LightUSD/blob/main/doc/materialx.md)
