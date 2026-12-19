# 兴庆校区 · 展示片

本地成片为 `gallery/film/xingqing.mp4`。宽银幕 1280 × 544，24 fps，H.264 与双声道 AAC。MP4 和中间帧不进入 Git。片尾显示 github.com/lsqkk/XJTU-model。视频只用模型渲染和程序合成的音乐，航拍用于核对场地。

## 更新影片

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
