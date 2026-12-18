# 兴庆校区植物模型

`trees.blend`、`extra.blend`、`willow.blend` 可在 Blender 4.5 直接追加 Mesh 数据。所有模型已归一至 1 米高度，最低点对齐原点，原有材质保留并打包纹理。请在目标位置新建关联对象，独立设置高度和树冠横向比例。悬铃木等叶片使用透明遮罩，Cycles 透明反弹建议至少 16 次。

| 文件 | 网格 | 三角面 | 来源 |
|---|---|---:|---|
| trees.blend | Plane0 / Plane1 / Plane2 | 35,238 / 20,272 / 4,736 | [Tevy • Plane Tree](https://tevy.dev/models/plane-tree) |
| trees.blend | Shruba / Shrubb / Shrubc / Shrubd | 4,670 / 3,206 / 5,650 / 3,184 | [Rico Cilliers • Shrub 02](https://polyhaven.com/a/shrub_02) |
| extra.blend | Alder | 29,144 | [Tevy • Grey Alder](https://tevy.dev/models/grey-alder) |
| extra.blend | Beech | 38,648 | [Tevy • European Beech](https://tevy.dev/models/european-beech) |
| extra.blend | Chestnut | 169,400 | [Tevy • Horse Chestnut](https://tevy.dev/models/horse-chestnut) |
| extra.blend | Poplar | 74,038 | [Tevy • Lombardy Poplar](https://tevy.dev/models/lombardy-poplar) |
| willow.blend | Willow | 104,374 | 本项目自建垂柳，生成脚本 `scripts/willow.py` |

上述外部植物模型均按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 发布。Tevy 原始 GLB 采用 Meshopt 和 BasisU 压缩，需先执行 `scripts/decode.mjs` 和 `scripts/decode_more.mjs` 解码，再由 Blender 4.5 导入；解码结果写入 `tevy/plane-tree-lod*.glb` 与 `tevy/*-decoded.glb`。`scripts/pack.py` 与 `scripts/pack_more.py` 合并各组件、归一化高度，并利用实例随机值赋予树叶颜色差异。预览文件为 `previews/preview.png`、`previews/preview_more.png` 和 `previews/preview_willow.png`。

目录结构：

- `trees.blend`、`extra.blend`、`willow.blend`：可直接追加到工程的库；
- `polyhaven/`：Poly Haven 源文件（`shrub_02/`）；
- `tevy/`：Tevy 原始 GLB 与解码后的 GLB；
- `scripts/`：下载、解码、打包、预览脚本；Node 依赖的 `package.json` 也在其中，执行 `npm install` 后再运行 `.mjs`；
- `data/`：下载脚本使用的 Poly Haven / Tevy 元数据 JSON；
- `previews/`：预览图。

另备的 Jacaranda Tree 与 Tree Small 02 源文件未并入上述三个库，且未用于当前模型，已在本次清理中移除。

## Git 与大文件

`trees.blend`、`extra.blend`、`willow.blend` 及 `polyhaven/shrub_02/` 小灌木源文件由版本控制保留。Tevy 的 `*.glb` 源文件和 `.blend` 打包流程所需的脚本均保留。大文件策略见 [docs/large-files.md](../../docs/large-files.md)。
