"""Local-only sparse reconstruction and high-resolution texture sources."""

from pathlib import Path
import sys
import json
import numpy as np
import cv2 as cv

base = Path(".cache/park")
frames = base / "frames"
frames.mkdir(exist_ok=True, parents=True)
sets = {
    831: [540, 615, 690, 750, 790, 822, 840],
    832: [3, 50, 103, 150, 200, 250, 300, 350, 400, 460, 530, 594, 663],
    901: [380, 415, 447, 470, 496, 519, 551, 595, 635],
    902: [3, 19, 70, 120, 180, 225],
    848: [49, 160, 265, 374, 470, 540, 600, 662, 720, 780],
}
for n, ids in sets.items():
    v = cv.VideoCapture(str(next(Path("videos/raw").glob(f"*/*0{n}.MP4"))))
    for f in ids:
        dest = frames / f"{n}-{f:04}.jpg"
        full = base / f"{n}-{f}.jpg"
        if dest.exists() and (
            f not in (822, 103, 519, 19, 374, 49, 350, 470) or full.exists()
        ):
            continue
        v.set(1, f)
        ok, a = v.read()
        if ok:
            cv.imwrite(str(dest), cv.resize(a, (1600, 900), interpolation=3), [1, 97])
            if f in (822, 103, 519, 19, 374, 49, 350, 470):
                cv.imwrite(str(base / f"{n}-{f}.jpg"), a, [1, 98])
    v.release()
sys.path.insert(0, str(base / "deps"))
import pycolmap as pc  # noqa: E402

for key, nums in [("park", [831, 832, 901, 902]), ("east", [848])]:
    db = str(base / (key + ".db"))
    out = base / key
    out.mkdir(exist_ok=True)
    if (out / "0.json").exists():
        continue
    ex = pc.FeatureExtractionOptions()
    ex.num_threads = 6
    ex.sift.max_num_features = 6500
    mt = pc.FeatureMatchingOptions()
    mt.num_threads = 6
    names = [f.name for f in frames.glob("*.jpg") if int(f.name[:3]) in nums]
    pc.extract_features(
        db,
        str(frames),
        image_names=names,
        camera_mode=pc.CameraMode.SINGLE,
        reader_options=pc.ImageReaderOptions(
            camera_model="SIMPLE_RADIAL", default_focal_length_factor=0.7
        ),
        extraction_options=ex,
        device=pc.Device.cpu,
    )
    pc.match_exhaustive(db, matching_options=mt, device=pc.Device.cpu)
    opt = pc.IncrementalPipelineOptions()
    opt.num_threads = 6
    opt.min_model_size = 4
    models = pc.incremental_mapping(db, str(frames), str(out), options=opt)
    for i, m in models.items():
        data = {
            "images": {},
            "error": m.compute_mean_reprojection_error(),
            "points": m.num_points3D(),
        }
        for image in m.images.values():
            cam = image.camera
            data["images"][image.name] = [
                image.cam_from_world().matrix().tolist(),
                cam.params.tolist(),
            ]
        print(key, i, len(data["images"]), data["points"], data["error"], flush=True)
        (out / f"{i}.json").write_text(json.dumps(data))
        np.save(
            out / f"{i}.npy",
            np.array(
                [
                    np.r_[p.xyz, p.color, p.error, p.track.length()]
                    for p in m.points3D.values()
                ]
            ),
        )
