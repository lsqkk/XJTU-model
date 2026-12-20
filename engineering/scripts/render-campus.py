"""Render campus layout, draft, review or final frames without saving scene changes."""
import argparse
from pathlib import Path
import sys
from time import perf_counter

import bpy


WORKSPACE = Path(__file__).resolve().parents[1] / "campus-workspace"
CYCLES_PRESETS = {"draft": (35, 6), "review": (65, 24)}
MODES = ("layout", *CYCLES_PRESETS, "final")


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=MODES, default="draft")
    parser.add_argument("--input", type=Path, help="Override the default preview or assembly file.")
    parser.add_argument("--output", type=Path, required=True, help="Directory for numbered output frames.")
    parser.add_argument("--camera", help="Camera object name. Takes precedence over timeline camera cuts.")
    frames = parser.add_mutually_exclusive_group()
    frames.add_argument("--frame", type=int)
    frames.add_argument("--frames", type=int, nargs=2, metavar=("START", "END"))
    parser.add_argument("--step", type=int, help="Render every Nth frame in a range.")
    parser.add_argument("--scale", type=int, help="Override the resolution percentage.")
    parser.add_argument("--samples", type=int, help="Override the Cycles sample limit.")
    parser.add_argument("--format", choices=("PNG", "OPEN_EXR"), help="Override the saved output format.")
    parser.add_argument("--device", choices=("CPU", "GPU"), help="Use the configured Cycles CPU or GPU.")
    parser.add_argument("--persistent-data", action="store_true", help="Keep Cycles render data between frames.")
    parser.add_argument("--overwrite", action="store_true", help="Allow existing numbered frames to be replaced.")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if any(n is not None and n < 1 for n in (args.step, args.samples)):
        parser.error("--step and --samples must be positive.")
    if args.scale is not None and not 1 <= args.scale <= 100:
        parser.error("--scale must be from 1 to 100.")
    if args.frames and args.frames[0] > args.frames[1]:
        parser.error("--frames requires START <= END.")
    if args.mode == "layout" and (args.samples or args.device or args.persistent_data):
        parser.error("The layout mode uses Workbench. Cycles options apply to the other modes.")
    return args


def settings(scene, args):
    render = scene.render
    preview = bool(scene.get("campus_layout_preview"))
    if preview != (args.mode == "layout"):
        raise ValueError("Use layout mode with the generated preview, or a Cycles mode with the full scene.")
    if args.mode in CYCLES_PRESETS:
        if render.engine != "CYCLES":
            raise ValueError("Draft and review require a Cycles scene.")
        scale, samples = CYCLES_PRESETS[args.mode]
        render.resolution_percentage = max(1, round(render.resolution_percentage * scale / 100))
        scene.cycles.samples = min(scene.cycles.samples, samples)
    if render.engine != "CYCLES" and (args.samples or args.device or args.persistent_data):
        raise ValueError("The input scene is not configured for Cycles.")
    if args.scale is not None:
        render.resolution_percentage = args.scale
    if args.samples is not None:
        scene.cycles.samples = args.samples
    if args.device:
        scene.cycles.device = args.device
    if args.persistent_data:
        render.use_persistent_data = True
    if args.format:
        render.image_settings.file_format = args.format
    if args.camera:
        selected = scene.objects.get(args.camera)
        if not selected or selected.type != "CAMERA":
            names = ", ".join(sorted(obj.name for obj in scene.objects if obj.type == "CAMERA"))
            raise ValueError(f"Camera {args.camera!r} not found. Available cameras: {names}")
        for marker in scene.timeline_markers:
            marker.camera = None
        scene.camera = selected
    first, last = args.frames or ((args.frame,) * 2 if args.frame is not None else (scene.frame_current,) * 2)
    scene.frame_start, scene.frame_end = first, last
    scene.frame_step = args.step if args.step is not None else scene.frame_step
    scene.frame_set(first)
    if not scene.camera:
        raise ValueError("The input scene has no active camera.")
    render.use_overwrite = args.overwrite
    render.filepath = str(args.output.resolve() / "frame-######")


def main():
    args = arguments()
    fallback = WORKSPACE / ("campus-preview.blend" if args.mode == "layout" else "campus-assembly.blend")
    source = (args.input or fallback).resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    start = perf_counter()
    bpy.ops.wm.open_mainfile(filepath=str(source))
    load_time = perf_counter() - start
    if any(lib.is_missing for lib in bpy.data.libraries):
        raise RuntimeError(f"One or more libraries are missing in {source}.")
    scene = bpy.context.scene
    settings(scene, args)
    args.output.mkdir(parents=True, exist_ok=True)
    render = scene.render
    print(
        f"CONFIG {args.mode} engine={render.engine} camera={scene.camera.name} "
        f"frames={scene.frame_start}..{scene.frame_end} step={scene.frame_step} "
        f"resolution={render.resolution_x}x{render.resolution_y}@{render.resolution_percentage}% "
        f"samples={scene.cycles.samples if render.engine == 'CYCLES' else 'workbench'} "
        f"format={render.image_settings.file_format} load_s={load_time:.2f}",
        flush=True,
    )
    start = perf_counter()
    bpy.ops.render.render(animation=True)
    print(f"RENDERED {args.mode} render_s={perf_counter() - start:.2f}", flush=True)


if __name__ == "__main__":
    main()
