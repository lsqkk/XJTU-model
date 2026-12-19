# 兴庆校区 · 展示片

## 高清 Cycles 成片

本地打开 [xingqing-motion.mp4](xingqing-motion.mp4)。成片为 1920 × 816、24 fps、H.264 视频与双声道 AAC，时长 02:47.5。使用单张 RTX 4090D，以 Cycles OptiX 和 16 采样渲染 49 个镜头，再加入 4 秒片尾。00:54.5 至 01:01.5 为教三楼规划示意。

## Blender 实体运镜样片

本地打开 [分镜审看页](review.html) 或 `xingqing-solid.mp4`。对应相机工程是 `xingqing-motion.blend`。新版共 49 镜，3,924 帧，24 fps，加 4 秒片尾共 02:47.5。南馆从 00:31 开始，教三楼规划示意从 00:54.5 开始，主楼 E 穿越从 01:59.5 开始。详见[交接文档与全片时间码](../../docs/film-handoff.md)。使用固定镜头焦距和逐帧相机变换。人物没有绑定动作，地面镜头用于检查沿路运动与近景视差。白模预览按各镜头范围隐藏部分远景和窗格细节。

从项目根目录重渲样片，在现有相机工程上运行以下命令。更新轨迹时先从主文件用 motion.py 的 `-- 1920 16 save` 生成新的独立相机工程，同步 cut.json 与分镜页。

```powershell
& (Get-Item ../大连建模/*/blender.exe).FullName -b gallery/film/xingqing-motion.blend --python-exit-code 1 -P engineering/scripts/solid.py -- all redo
.\.venv\Scripts\python.exe -B engineering/scripts/solid-edit.py
```

图片归档位于本地 `archive/film-frames/`。solid-v2 是新版白模全帧，solid 是上一版全帧，按 Blender 帧号从 0001 起排。first-cut 是首版成片解码后的选帧，从 0000 起排，无法恢复原始未裁切画面。cycles 和 scout 分别保留本机试渲与机位检查图。查看 [GPU 重渲说明](motion.md) 了解云端版本。

## 早期剪辑版

本地成片为 `gallery/film/xingqing.mp4`。宽银幕 1280 × 544，24 fps，H.264 与双声道 AAC。MP4 和中间帧不进入 Git。片尾显示 github.com/lsqkk/XJTU-model。视频只用模型渲染和程序合成的音乐，航拍用于核对场地。

## 复现早期剪辑版（不用于新版）

在仓库根目录使用 Windows PowerShell 和现有虚拟环境。依赖 Blender 4.5.3、OpenCV、NumPy、Pillow、imageio-ffmpeg 和 Consolas 字体。

```powershell
.\.venv\Scripts\python.exe -B engineering/scripts/film.py
.\.venv\Scripts\python.exe -B engineering/scripts/film.py --native --samples 32 --width 2400
```

第一条用于快速重剪。第二条在 Blender 里逐帧移动相机，输出 1920 × 816，需要较长渲染时间。两种模式默认写入 `gallery/film/xingqing-recut.mp4`，重复执行会替换该文件。可以指定 `--output` 和 `--blender`。模型、渲染脚本、机位文件、剪辑脚本或采样参数变更后会自动切换缓存目录。断点续渲时保留 `engineering/film-work/`，验收后可清理该次缓存。

- [镜头与剪辑](../../engineering/scripts/film-edit.py) 中的 shots 按播放顺序排列。每行依次为机位、半秒拍数、起止放大率、水平和垂直构图中心、最大滚转角。每拍 12 帧。调整节奏后音乐和片尾跟随总时长。
- [机位与轨迹](../../engineering/scripts/film-render.py) 的 pose 负责相机位置、方向、焦距和可见距离。数字机位从 december-review.py 读取，34 使用复测后的康桥苑东侧位置。Orbit 环绕主楼，Flight 从北向南穿过主楼 E 吊厅下方，AtriumRun 掠过康桥苑中庭。每次重剪都读当前主文件，临时相机和可见性设置不回写。
- [配乐](../../engineering/scripts/film_score.py) 用振荡器、包络、滤波噪声和延迟生成。重音跟随机位，合成过程不需要外部音频。
- [场地修整](../../engineering/scripts/film-polish.py) 与 [城市细节](../../engineering/scripts/film-city.py) 是从 v0.1.1 独立副本到本轮主文件的一次性建模记录。主文件已含相应改动，重剪时不要重复执行。

## 复核

[城市开口同机位对照](../review/film/city.jpg) · [椭圆田径场与东南足球场](../review/film/fields.jpg)

首剪使用不同批次的 Cycles 关键帧，源宽 864 至 1120 像素。短镜头采用裁切推拉和双机位估算的有限视差，主楼环绕采用光流过渡，穿越和扶梯采用连续三维帧。快速版和原生逐帧版的运动不同，重渲时还需检查近景遮挡和边缘。首剪的部分外景在场地修整前拍摄，主楼穿越使用城市更新后的工程。

本片保留模型展示用途。建筑背景、树冠、人物、室内表面和城市楼群仍可辨认出建模特征。尚未通过 97% 主观写实标准或观众盲测。火箭、人体雕塑特写、空餐区平视和远处缺少建筑的全景没有选用。
