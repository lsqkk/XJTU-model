"""Review cut from the exact Workbench frames. No retiming or camera effects."""

from pathlib import Path
import json, subprocess, shutil, wave
import cv2
import imageio_ffmpeg
from PIL import Image, ImageFont, ImageDraw
from film_score import score

work = Path("engineering/film-work")
film = Path("gallery/film")
archive = Path("archive/film-frames")
frames = archive / "solid-v2"
frames.mkdir(exist_ok=True, parents=True)
cut = json.loads((film / "motion-cut.json").read_text("utf8"))
count = sum(q["frames"] for q in cut)
fps = 24
assert count > 0 and cut[-1]["start"] + cut[-1]["frames"] == count + 1
for k in range(1, count + 1):
    dest = frames / f"{k:04}.png"
    source = work / "solid-v2" / dest.name
    if source.is_file():
        shutil.copyfile(source, dest)
    if not dest.is_file() or dest.stat().st_size < 1024:
        raise ValueError(f"Missing or corrupt frame {k}")
shutil.copyfile(film / "motion-cut.json", frames / "index.json")
work.mkdir(exist_ok=True, parents=True)
music = work / "music.wav"
score(
    music,
    count / fps + 4,
    [
        (q["start"] - 1) / fps
        for q in cut
        if q["name"]
        in [
            "roofline",
            "libturn",
            "teach3",
            "steps",
            "lift",
            "ringdrop",
            "cdwest",
            "skyexit",
            "north",
            "west",
            "front",
            "science",
            "atrium",
            "court",
            "passage",
            "hill",
            "south",
        ]
    ],
)
with wave.open(str(music)) as snd:
    assert snd.getnframes() / snd.getframerate() == count / fps + 4
end = archive / "end.png"
if not end.exists():
    im = Image.new("RGB", (1920, 816), "#080d12")
    ImageDraw.Draw(im).text(
        (960, 408),
        "github.com/lsqkk/XJTU-model",
        font=ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 43),
        fill="#faf9f5",
        anchor="mm",
    )
    im.save(end)
output = film / "xingqing-solid.mp4"
cmd = [
    imageio_ffmpeg.get_ffmpeg_exe(),
    "-v",
    "error",
    "-y",
    "-framerate",
    "24",
    "-start_number",
    "1",
    "-i",
    str(frames / "%04d.png"),
    "-loop",
    "1",
    "-framerate",
    "24",
    "-t",
    "4",
    "-i",
    str(end),
    "-i",
    str(music),
    "-filter_complex",
    "[0:v]setsar=1,format=yuv420p[a];[1:v]scale=960:408,setsar=1,format=yuv420p,fade=in:d=0.5,fade=out:st=3.4:d=0.6[b];[a][b]concat=n=2:v=1:a=0[v]",
    "-map",
    "[v]",
    "-map",
    "2:a",
    "-c:v",
    "libx264",
    "-preset",
    "veryfast",
    "-crf",
    "14",
    "-c:a",
    "aac",
    "-b:a",
    "224k",
    "-movflags",
    "+faststart",
    str(output),
]
subprocess.run(cmd, check=True)
cap = cv2.VideoCapture(str(output))
assert cap.get(5) == 24 and cap.get(7) == count + 96
ok_frames = 0
while True:
    ok, im = cap.read()
    if not ok:
        break
    if ok_frames < count and cv2.meanStdDev(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))[1].item() < 2:
        raise RuntimeError(f"Blank frame {ok_frames + 1}")
    ok_frames += 1
assert ok_frames == count + 96
print(output, ok_frames, output.stat().st_size)
