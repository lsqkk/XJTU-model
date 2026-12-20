# 校园布局预览与渲染模式

[分区维护](modular-campus.md) · [项目记录](project-notes.md) · [试渲与打开计时](../engineering/verification/campus-preview.json)

## 快速看校园

- [Campus Preview](../engineering/campus-workspace/campus-preview.blend) 是本地生成的全校布局入口。双击或从 Blender 打开即可，默认显示斜俯视全校。小键盘 `0` 切出相机视图，随后可缩放、平移和转动。
- 相机 `Campus Plan` 是北朝上的校园平面，`Campus and Park` 把兴庆宫和校园放进同一画幅，`View · …` 是按生成时的总装机位复制的静态参考相机。[校园平面图](../gallery/review/campus-layout/campus-plan.png)
- 预览保留建筑、道路、场地与湖面的形状和相对位置。树冠、车辆、立面细节使用简化形体和分类配色。精修仍从对应的 `zones/` 文件开始，材质与正式输出由完整的 `campus-assembly.blend` 提供。Workbench 适合快速检查空间和构图。 [Blender Workbench](https://docs.blender.org/manual/en/4.5/render/workbench/introduction.html)

本机交替后台重开三次，总装中位数 16.903 秒，布局中位数 0.38 秒。单次独立打开布局约 0.10 秒。布局文件约 14.9 MiB。

## 出图模式

| 模式 | 默认输入 | 参数与用途 |
| --- | --- | --- |
| `layout` | 校园布局预览 | Workbench，1440 × 1000。快速看全校布局、场地和构图。 |
| `draft` | 完整总装 | Cycles，画幅比例为保存值的 35%，采样上限 6。检查遮挡、机位和主要明暗。 |
| `review` | 完整总装 | Cycles，画幅比例为保存值的 65%，采样上限 24。检查材质、反射与场地接缝。 |
| `final` | 完整总装 | 使用工程保存的引擎、分辨率、采样、色彩和输出格式。用于正式静帧和连续帧。 |

本机 Blender 4.5.3 用 Cycles CPU 从 `X5 · YifuAir` 渲染第 1 帧。草稿 672 × 420、6 采样用时 20.28 秒，审片 1248 × 780、24 采样用时 69.05 秒，正式 1920 × 1200、64 采样用时 369.49 秒。以上为出帧时间，三档各自额外用约 17 秒打开总装。

草稿和审片模式沿用源文件的降噪、材质、灯光及合成。渲染设置只应用于当前 Blender 进程。可用 `--input` 为某个分区工程、总装或电影工作副本指定输入。

~~~powershell
$blender = (Get-Item ../大连建模/blender-4.5.3-windows-x64/blender.exe).FullName
$render = 'engineering/scripts/render-campus.py'

& $blender -b --python-exit-code 1 -P $render -- --mode layout --camera 'Campus Plan' --output 'engineering/film-work/layout' --frame 1
& $blender -b --python-exit-code 1 -P $render -- --mode draft --camera 'X5 · YifuAir' --output 'engineering/film-work/draft' --frame 1
& $blender -b --python-exit-code 1 -P $render -- --mode review --input 'engineering/campus-workspace/zones/qian-xuesen-library.blend' --camera 'X5 · Inside' --output 'engineering/film-work/library-review' --frame 1
& $blender -b --python-exit-code 1 -P $render -- --mode final --output 'engineering/film-work/final' --frames 1 432 --format PNG
~~~

`--frame` 指定单帧，`--frames START END` 指定闭区间，`--step N` 设间隔。指定 `--camera` 后，以指定机位代替时间轴的自动切机位。留空则按工程时间轴取景。可用 `--scale`、`--samples`、`--format` 和 `--device` 覆盖参数。若使用 GPU，先在 Blender 中配置 Cycles 设备。连续帧可追加 `--persistent-data` 复用同一进程中的渲染数据。输出按帧号命名，已有帧默认保留，`--overwrite` 允许重做相同帧。 [Blender 命令行渲染](https://docs.blender.org/manual/en/4.5/advanced/command_line/render.html) · [Cycles 持久数据](https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/performance.html)

## 更新布局

当分区的建筑或道路布局发生变化时，在保存分区文件后，从最新总装重新生成布局。预览是生成时的静态布局，独立打开不需要加载分区和贴图库。首次生成时去掉 `--replace` 也可以。

~~~powershell
$assembly = 'engineering/campus-workspace/campus-assembly.blend'
$preview = 'engineering/campus-workspace/campus-preview.blend'
& $blender -b $assembly --python-exit-code 1 -P engineering/scripts/build-campus-preview.py -- $preview --replace
~~~
