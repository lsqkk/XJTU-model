"""Partition an assembled OpenUSD stage into viewport-sized crate files."""
import argparse
from pathlib import Path
import json
import sys
import zipfile

from pxr import Sdf, Usd, UsdGeom, Vt


FACE_LIMIT = 330_000
OBJECT_LIMIT = 52


def bound_materials(prim):
    paths = set()
    for child in Usd.PrimRange(prim):
        for relationship in child.GetRelationships():
            if relationship.GetName().startswith("material:binding"):
                paths.update(relationship.GetTargets())
    return paths


def group_faces(mesh):
    """Preserve UVs and normals while eliminating interleaved material runs."""
    subsets = UsdGeom.Subset.GetGeomSubsets(mesh, UsdGeom.Tokens.face)
    if len(subsets) < 2:
        return
    counts = mesh.GetFaceVertexCountsAttr().Get()
    if len(counts) < 10_000:
        return
    labels = [-1] * len(counts)
    for number, subset in enumerate(subsets):
        for face in subset.GetIndicesAttr().Get():
            labels[face] = number
    if sum(a != b for a, b in zip(labels, labels[1:])) < 8_000:
        return

    order = sorted(range(len(counts)), key=labels.__getitem__)
    reverse = [0] * len(order)
    for new, old in enumerate(order):
        reverse[old] = new
    offsets = [0]
    for count in counts:
        offsets.append(offsets[-1] + count)
    corners = [corner for face in order for corner in range(offsets[face], offsets[face + 1])]

    def reorder(attribute, permutation):
        values = attribute.Get()
        if values and len(values) == len(permutation):
            attribute.Set(type(values)([values[index] for index in permutation]))

    reorder(mesh.GetFaceVertexCountsAttr(), order)
    reorder(mesh.GetFaceVertexIndicesAttr(), corners)
    interpolation = mesh.GetNormalsInterpolation()
    if interpolation == UsdGeom.Tokens.faceVarying:
        reorder(mesh.GetNormalsAttr(), corners)
    elif interpolation == UsdGeom.Tokens.uniform:
        reorder(mesh.GetNormalsAttr(), order)
    for primvar in UsdGeom.PrimvarsAPI(mesh).GetPrimvars():
        interpolation = primvar.GetInterpolation()
        if interpolation in (UsdGeom.Tokens.faceVarying, UsdGeom.Tokens.uniform):
            attribute = primvar.GetIndicesAttr() if primvar.IsIndexed() else primvar.GetAttr()
            permutation = corners if interpolation == UsdGeom.Tokens.faceVarying else order
            reorder(attribute, permutation)
    for subset in subsets:
        attribute = subset.GetIndicesAttr()
        attribute.Set(Vt.IntArray(sorted(reverse[face] for face in attribute.Get())))
    holes = mesh.GetHoleIndicesAttr()
    if holes.Get():
        holes.Set(Vt.IntArray(sorted(reverse[face] for face in holes.Get())))


def partition(stage, output):
    layer = stage.GetRootLayer()
    root = stage.GetDefaultPrim()
    material_scope = root.GetPath().AppendChild("_materials")
    instancers = [prim for prim in root.GetChildren() if prim.IsA(UsdGeom.PointInstancer)]
    prototypes = {path for prim in instancers for path in UsdGeom.PointInstancer(prim).GetPrototypesRel().GetTargets()}
    special = [stage.GetPrimAtPath(path) for path in sorted(prototypes)] + instancers
    chunks, current = [], []
    faces = 0
    for prim in root.GetChildren():
        if prim.GetPath() in prototypes or not prim.IsA(UsdGeom.Xform):
            continue
        count = sum(len(UsdGeom.Mesh(child).GetFaceVertexCountsAttr().Get())
                    for child in Usd.PrimRange(prim) if child.IsA(UsdGeom.Mesh))
        if not count:
            continue
        if current and (faces + count > FACE_LIMIT or len(current) >= OBJECT_LIMIT):
            chunks.append(current)
            current, faces = [], 0
        current.append(prim)
        faces += count
    if current:
        chunks.append(current)
    if special:
        chunks.append(special)

    paths = []
    for index, prims in enumerate(chunks):
        filename = f"part-{index:02d}.usdc"
        path = output / filename
        chunk = Usd.Stage.CreateNew(str(path))
        chunk_root = UsdGeom.Xform.Define(chunk, root.GetPath()).GetPrim()
        chunk.SetDefaultPrim(chunk_root)
        UsdGeom.SetStageUpAxis(chunk, UsdGeom.GetStageUpAxis(stage))
        UsdGeom.SetStageMetersPerUnit(chunk, UsdGeom.GetStageMetersPerUnit(stage))
        UsdGeom.Scope.Define(chunk, material_scope)
        target = chunk.GetRootLayer()
        materials = set()
        for prim in prims:
            source = prim.GetPath()
            if not Sdf.CopySpec(layer, source, target, source):
                raise RuntimeError(f"Could not copy {source} into {filename}")
            materials.update(bound_materials(prim))
        for source in sorted(materials):
            if not Sdf.CopySpec(layer, source, target, source):
                raise RuntimeError(f"Could not copy material {source} into {filename}")
        for prim in chunk.Traverse():
            if prim.IsA(UsdGeom.Mesh):
                group_faces(UsdGeom.Mesh(prim))
        target.Save()
        paths.append(filename)
    if not paths:
        raise RuntimeError("No USD mesh partitions produced")
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    source = args.stage.resolve()
    if source.suffix == ".usdz":
        with zipfile.ZipFile(source) as archive:
            for item in archive.infolist():
                relative = Path(item.filename)
                if relative.is_absolute() or ".." in relative.parts:
                    raise RuntimeError(f"Invalid USDZ entry: {relative}")
                archive.extract(item, output)
        source = output / "library.usdc"
    stage = Usd.Stage.Open(str(source))
    parts = partition(stage, output)
    print(f"Partitioned {source.name} into {len(parts)} crates", flush=True)
    (output / "parts.json").write_text(json.dumps(parts), encoding="utf-8")


if __name__ == "__main__":
    main()
