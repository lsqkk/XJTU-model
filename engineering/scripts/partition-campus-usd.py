"""Package the campus warehouse as independently loadable USD spatial cells."""
from collections import defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import math
import sys

from pxr import Sdf, Usd, UsdGeom


spec = spec_from_file_location("usd_partition", Path(__file__).with_name("partition-library-usd.py"))
usd_partition = module_from_spec(spec)
spec.loader.exec_module(usd_partition)


def mesh_faces(prim):
    return sum(len(UsdGeom.Mesh(child).GetFaceVertexCountsAttr().Get())
               for child in Usd.PrimRange(prim) if child.IsA(UsdGeom.Mesh))


def write_cell(stage, dest, tag, prims, costs):
    layer = stage.GetRootLayer()
    root_path = stage.GetDefaultPrim().GetPath()
    material_scope = root_path.AppendChild("_materials")
    groups = []
    roots, budget = [], 0
    for prim in prims:
        if prim.IsA(UsdGeom.PointInstancer):
            prototypes = UsdGeom.PointInstancer(prim).GetPrototypesRel().GetTargets()
            cost = sum(costs.get(path, 0) for path in prototypes)
        else:
            prototypes = []
            cost = costs[prim.GetPath()]
        if roots and (budget + cost > usd_partition.FACE_LIMIT or len(roots) >= usd_partition.OBJECT_LIMIT):
            groups.append(roots)
            roots, budget = [], 0
        roots.append((prim, prototypes))
        budget += cost
    if roots:
        groups.append(roots)

    paths = []
    for number, group in enumerate(groups):
        filename = f"{tag}-part-{number:02d}.usdc"
        chunk = Usd.Stage.CreateNew(str(dest / filename))
        root = UsdGeom.Xform.Define(chunk, root_path).GetPrim()
        chunk.SetDefaultPrim(root)
        UsdGeom.SetStageUpAxis(chunk, UsdGeom.GetStageUpAxis(stage))
        UsdGeom.SetStageMetersPerUnit(chunk, UsdGeom.GetStageMetersPerUnit(stage))
        UsdGeom.Scope.Define(chunk, material_scope)
        target = chunk.GetRootLayer()
        materials = set()
        paths_to_copy = {prim.GetPath() for prim, _ in group}
        paths_to_copy.update(path for _, prototypes in group for path in prototypes)
        for source in sorted(paths_to_copy):
            if not Sdf.CopySpec(layer, source, target, source):
                raise RuntimeError(f"Could not copy {source} into {filename}")
            materials.update(usd_partition.bound_materials(stage.GetPrimAtPath(source)))
        for source in sorted(materials):
            if not Sdf.CopySpec(layer, source, target, source):
                raise RuntimeError(f"Could not copy material {source} into {filename}")
        for prim in chunk.Traverse():
            if prim.IsA(UsdGeom.Mesh):
                usd_partition.group_faces(UsdGeom.Mesh(prim))
        target.Save()
        paths.append(filename)
    return paths


def main():
    folder = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    layout = json.loads((folder / "spatial-layout.json").read_text(encoding="utf-8"))
    stage = Usd.Stage.Open(str(folder / "campus.usdc"))
    root = stage.GetDefaultPrim()
    cells = defaultdict(list)
    costs = {}
    for prim in root.GetChildren():
        key = str(prim.GetName())
        if prim.IsA(UsdGeom.Xform):
            costs[prim.GetPath()] = mesh_faces(prim)
        if key in layout["registered"]:
            cells[layout["registered"][key]].append(prim)
    if not cells or "global" not in cells:
        raise RuntimeError("Campus partition missing cells or continuous ground")

    tile_index = {}
    global_files = write_cell(stage, folder, "global", cells.pop("global"), costs)
    context_roots = {}
    context_prims = []
    for key in sorted([key for key in cells if key.startswith("context/")]):
        for prim in cells.pop(key):
            context_roots[str(prim.GetName())] = key.removeprefix("context/")
            context_prims.append(prim)
    context_files = write_cell(stage, folder, "context", context_prims, costs)
    boxes = UsdGeom.BBoxCache(Usd.TimeCode.Default(), [UsdGeom.Tokens.default_])
    for (x, y), prims in sorted(((tuple(map(int, key.split("/"))), p) for key, p in cells.items())):
        tile = f"{x}/{y}"
        key = f"tile-{x + 32:02d}-{y + 32:02d}"
        bounds = None
        for prim in prims:
            # Instancer BBoxes can trigger expensive prototype extent recomputation.
            if prim.IsA(UsdGeom.PointInstancer):
                continue
            box = boxes.ComputeWorldBound(prim).ComputeAlignedRange()
            if box.IsEmpty():
                continue
            lo, hi = box.GetMin(), box.GetMax()
            candidate = [lo[0], -hi[1], hi[0], -lo[1]]
            if not bounds:
                bounds = candidate
            else:
                bounds = [min(bounds[0], candidate[0]), min(bounds[1], candidate[1]),
                          max(bounds[2], candidate[2]), max(bounds[3], candidate[3])]
        files = write_cell(stage, folder, key, prims, costs)
        if files:
            tile_index[tile] = {"files": files, "bounds": bounds}
    if not tile_index or not global_files:
        raise RuntimeError("No campus parts generated")
    print(f"Campus: {len(tile_index)} cells, {sum(len(tile['files']) for tile in tile_index.values())} local parts and {len(global_files)} global parts", flush=True)
    (folder / "parts.json").write_text(json.dumps(global_files), encoding="utf-8")
    (folder / "tiles.json").write_text(json.dumps({
        "cellSize": layout["meters"], "tiles": tile_index,
        "context": {"files": context_files, "roots": context_roots},
    }), encoding="utf-8")


if __name__ == "__main__":
    main()
