"""Make local rectified detail materials. Coordinates reference 900px survey previews."""

from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageOps

src = sorted(Path("videos/photos").glob("*/dec-??-*"), key=lambda p: p.name)
assert [p.name[4:6] for p in src] == [f"{i:02}" for i in range(1, 60)]
out = Path("archive/survey-parts")
out.mkdir(exist_ok=True)


def crop(i, name, points, w, h):
    im = ImageOps.exif_transpose(Image.open(src[i])).convert("RGB")
    xy = np.float32(points).reshape(4, 2) * max(im.size) / 900
    H = cv2.getPerspectiveTransform(xy, np.float32([[0, 0], [w, 0], [w, h], [0, h]]))
    dst = cv2.warpPerspective(np.asarray(im), H, (w, h))
    Image.fromarray(dst).save(out / (name + ".jpg"), quality=96)


crop(23, "header", [186, 284, 291, 278, 293, 294, 188, 303], 432, 70)
crop(23, "reader", [352, 329, 382, 327, 391, 390, 360, 394], 125, 260)
crop(23, "event", [389, 327, 416, 324, 421, 386, 396, 388], 132, 264)
crop(23, "upper", [179, 158, 260, 152, 271, 229, 189, 236], 297, 287)
crop(10, "service", [254, 322, 309, 320, 344, 341, 258, 345], 276, 84)
crop(10, "notice", [230, 356, 253, 353, 255, 425, 230, 430], 115, 350)
crop(33, "plane", [655, 477, 684, 474, 699, 610, 673, 614], 176, 574)
crop(11, "air", [294, 744, 333, 748, 333, 774, 295, 770], 138, 96)

# Extract full-resolution UV textures from the local CC0 assets, not thumbnails.
import io, json, struct

for path in Path("assets/people/glb").glob("*.glb"):
    with path.open("rb") as f:
        f.seek(12)
        size, tag = struct.unpack("<II", f.read(8))
        meta = json.loads(f.read(size))
        f.read(8)
        base = f.tell()
        for k, idx in [
            (
                "albedo",
                meta["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"][
                    "index"
                ],
            ),
            ("normal", meta["materials"][0]["normalTexture"]["index"]),
        ]:
            idx = meta["textures"][idx]["source"]
            buf = meta["bufferViews"][meta["images"][idx]["bufferView"]]
            f.seek(base + buf.get("byteOffset", 0))
            im = Image.open(io.BytesIO(f.read(buf["byteLength"]))).convert("RGB")
            im.save(out / (path.stem + "-" + k + ".jpg"), quality=95, subsampling=0)

# Only landscape and glazing details from single panes, without any surrounding mullions.
crop(25, "canopy-view", [585, 209, 643, 212, 643, 245, 585, 241], 202, 123)
crop(25, "sky-view", [421, 149, 483, 152, 483, 183, 421, 178], 172, 94)
crop(25, "outside-view", [421, 384, 475, 384, 475, 441, 421, 441], 171, 198)
crop(25, "outside-top", [416, 338, 479, 339, 479, 367, 416, 367], 186, 87)
crop(10, "desk-sign", [260, 398, 339, 389, 339, 410, 260, 418], 289, 85)
crop(11, "steel-duct", [371, 583, 393, 581, 394, 637, 373, 641], 100, 245)
crop(11, "poster", [484, 779, 543, 781, 544, 821, 484, 825], 207, 159)

crop(22, "finance", [787, 260, 808, 258, 813, 366, 791, 365], 104, 504)
crop(22, "finance-left", [400, 266, 414, 268, 408, 357, 395, 355], 87, 504)
crop(22, "finance-mark", [59, 269, 155, 266, 153, 299, 57, 302], 394, 139)
