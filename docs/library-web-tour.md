# 兴庆校区与钱学森图书馆本地漫游

[线上主页](https://lsqkk.github.io/XJTU-model/) · [本地预览](http://127.0.0.1:4176/) · [渲染交接](library-rendering-next-handoff.md)

## 产品化 UI 与交互

全校与图书馆漫游均已升级为一体化产品体验：

- **真实 OSM 蓝图加载屏**：启动时读取 `src/campus-blueprint.json`（521 栋建筑、194 条道路、水域与运动场）实时绘制扫描动画，并显示「下载 / 解析 / 贴图 / 渲染」四阶段进度条。
- **统一全屏指令中心（`Esc` 呼出，`Q`/`E` 切换页签）**：
  - **地图**：缩放/平移全屏校园矢量图，标注 26 处校内真实建筑/地标、实时绿色/粉色区块加载热力图、指南针与右上角比例尺，点击任意建筑或空地直接跳转。
  - **导览**：10 处核心机位卡片（含实时距离），一键前往或对九组基准机位唤起 **Blender Cycles 卷帘/并排对比**。
  - **设置**：双列毛玻璃面板。左列为画面与性能（`自动 / 流畅 / 均衡 / 高清 / 极高` 预设、渲染比例、帧率上限、日光阴影、植被细节、地面细节、双尺度环境遮蔽、大气散射、反射质量、抗锯齿 `关/FXAA/2×/4×`、画面锐化 `关/低/中/高`）；右列为视角与体验开关（FOV、灵敏度、静止超清、林间微风、暗角、自动降档保护、分区预加载、菜单音效、性能监控、校园小地图）。底部显示硬件探测结果、推荐档位与实时 FPS。
  - **快捷键**：三栏白底胶囊键帽矩阵，附「返回南门 `Home`」「回到原位 `R`」「同机位对照 `C`」快捷操作。
- **漫游反馈**：左下角雷达式跟随小地图（含最近地标距离、实时 FPS 胶囊与区块状态）；失锁时显示带发光粉线的「点击继续漫游」全宽玻璃条；内建无外部素材依赖的 Web Audio 柔和微音效（受「菜单音效」开关控制）。

操作键位：进场后可直接拖拽环视或按 `WASD` / `Q` / `E` 开始自由飞行，双击画布或点击「开始步行」锁定鼠标（高空切换步行会自动落地至**四大发明广场正中央**，低空原地平稳降落，无视角突变）。`Shift` 加速，双击空格或 `F` 切换飞行/降落，`M` 地图、`G` 导览、`O` 设置、`H` 快捷键、`P` 截图、`C` 同机位对照、`R` 回到原位、`Home` 返回南门、`1–0` 切换机位。

## 性能、清晰度与流式加载

- **开局 122m 视角 + 核心地标预加载**：默认鸟瞰降至 122m 正对主楼、四大发明广场与钱学森图书馆；启动时优先预加载 `0/0`、`-1/0`、`0/-1`、`-1/-1` 四个核心区块，其余外围 `context` 分卷在后台渐进补全。
- **去摩尔纹与写实哑光材质**：关闭 `logarithmicDepthBuffer` 恢复核显 Early-Z，并按高度动态调节 `near` 裁面；阴影偏移按 texel 尺寸动态缩放并分层采样（`4-tap PCF` / `9-tap 软 PCF` / `14-tap PCSS`），彻底消除草坪、道路与屋面弧形阴影条纹；提升各向异性过滤与屏幕空间 bump 距离/掠射角衰减；收敛建筑与平屋面反射，保持混凝土与砖石的真实哑光质感，保留玻璃与水面清晰反射。
- **静止超清 + CAS 自适应锐化**：移动/拖拽时动态降分辨率并暂停 AO 保持跟手；静止 ≥ 260ms 后自动以 ≥ 原生 `1.0×~1.25×` 像素比例绘制高清帧并叠加无光晕 CAS 锐化（默认开启，可在设置中自由调整）。
- **持久化缓存**：`library-cache.js` 与 `library-usd-worker.js` 通过浏览器 Cache API 持久化缓存 `.usdc` 分卷、`scene.json`、`tiles.json`、`parts.json` 与 `irradiance.bin`，二次访问秒开。
- **远景树木减面与自动去重**：`export-campus-usd.py` 将 `context` 远景树压至 **200 面**（放大叶片维持树冠轮廓并消除碎纸屑噪点），`build-campus.mjs` 自动调用 `dedupe-surface-maps.py` 清除 `surface-maps/` 与 `textures/` 的重复图片（单次构建立省约 **100 MB**）。

## 重建

使用 Blender 4.5.3 LTS 和工程分区总装。首次运行 `npm --prefix engineering/web-tour ci`，之后从仓库根目录执行相应命令。

~~~powershell
$b = 'D:/git/lsqkk/大连建模/blender-4.5.3-windows-x64/blender.exe'
npm --prefix engineering/web-tour run campus:build -- --blender "$b" --review
npm --prefix engineering/web-tour run library:build -- --blender "$b" --review
npm --prefix engineering/web-tour run library:serve
~~~

`campus:build` 已优化建筑远景简化策略：对 ≤ 4,500 面的建筑网格保留完整墙角与屋脊，4,500–18,000 面做共面 `DISSOLVE`（保留 UV/材质/锐边），超密网格做限幅折叠；同时复用匹配的 Cycles 间接光烘焙结果以缩短重建时间。产物经核验后才更新 `public/library-assets/campus-current.json` 或 `current.json`。

## 复核（当前版本 `campus-1d62b86706501b7c`）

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

- 全校当前版本 **`campus-1d62b86706501b7c`** 包含 **257 个 USD 分卷**（**23 个远景分卷 326.7 MB**、**4 个全局分卷 58.3 MB**、**230 个局部细节分卷 1,223.8 MB**），自动去除 246 份重复贴图（立省 **99.99 MB**，`surface-maps/` 仅剩 0.7 MB），总包体较去重前净减约 **214 MB**（-11.1%）。
- 网页端 `vite build` 已通过，默认开局 122m 视角预加载四大核心地标区块，并启用静止超清、CAS 自适应锐化、FXAA、哑光建筑反射修正及 Cache API 持久化缓存。

[原始交接](web-materialx-handoff.md) · [LightUSD MaterialX 支持](https://github.com/lighttransport/LightUSD/blob/main/doc/materialx.md)
