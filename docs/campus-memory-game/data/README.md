# 游戏内容数据

[返回总览](../README.md) · [技术落地](../05-implementation-handoff.md) · [内容圣经](../02-content-bible.md)

- `game-content.json`: 章节、地点、24 个谜题、8 条支线、32 张卡、收集品、补给点、路线、声音、6 个航拍复拍候选、7 个时空地图层、每日挑战、成就。
- `sources.json`: 主要来源、URL、日期、可信级别。

## 关键约定

- 坐标系：`[x, y, z]`，单位米；+X 东、+Y 上、+Z 南，北 = -Z。Blender `[x,y,z]` → web `[x,z,-y]`。
- `solution.fov` 是**垂直视场角**（度），不是 35mm 焦距；不要混用。
- `solution.calibration` 目前都是 `"approx"`：数值是开发初值，必须在当前模型上用 authoring 模式补录/校验。只有完成“从 solution 拍一张，与目标图并排校验”后才把 `status` 改为 `ready`。
- `target.rights`: `project-cc-by-4.0`（项目自有渲染）、`xjtu-permission-pending`（待声明历史图）、`user-reference-pending`（用户提供，待确认）。`pending` 不得进入公开构建。
- `releaseWave`: `p0`（2 题技术原型）、`mvp`（8 题：序章 2 + 第一章 3 + 第二章 3）、`v1`（其余 16 题）。
- 24 题类型：A 12 / B 9 / C 2 / CREATE 1。
- `C` 类没有 `solution`，用 `choices` 与 `answer`；`CREATE` 没有 target/solution。
- 不把 `evidence` 标签 `传说` 写成史实；卡片和谜题的 `truth` 数组至少一个；`sourceIds` 必须能在 `sources.json` 找到。

## 最小示例

```json
{
  "id": "p0-siyuan-1981",
  "type": "B",
  "target": {"image": "videos/photos/xjtu-history/curated/targets/siyuan-current.jpg", "year": 1981, "aspect": 0.739, "rights": "project-cc-by-4.0"},
  "solution": {"position": [0, 4, -412], "lookAt": [0, 3, -399], "fov": 68, "positionTolerance": 8, "directionTolerance": 14, "fovTolerance": 12, "ignoreHeight": true, "calibration": "approx"},
  "hints": ["...", "...", "..."],
  "cardIds": ["c-p0-siyuan"],
  "sourceIds": ["S11"]
}
```

## 校验

建议把以下检查做成 `scripts/validate-content.mjs`：

- 唯一 ID；章节/谜题/卡片/地点引用闭合；来源引用闭合。
- A/B 有 target + solution；C 有 choices/answer；CREATE 无 target/solution。
- target/card 图片存在；`aspect` 与图片一致。
- 每个 `releaseWave` 的资源数字与 MVP 8 题一致。
- `rights` 为 `pending` 的资源不得在 `release=v1` 的构建中携带。
- `solution` 的机位不穿墙、可到达、朝向可解释（人工验证）。
- 没有把“传说”写成“史实”；没有宣称 AI 生成老照片。

## 当前状态

`p0` 和 `mvp` 的数据已经完整，但机位校准、部分旧照声明、声音录制尚未完成。不要把这三种“待办”误读为内容缺口；它们属于实施/声明阶段。
