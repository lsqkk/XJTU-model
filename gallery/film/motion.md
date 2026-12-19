# Native camera cut / Blender 4.5.3

Open xingqing-motion.blend locally to inspect the camera and timeline. The GPU archive uses the original xingqing-campus.blend and generates the same camera from motion.py. No need to upload both files.

Linux prerequisites are Blender 4.5.3 available as blender, Python 3, NVIDIA driver with OptiX runtime, and FFmpeg with libx264. Run from the extracted folder. Check nvidia-smi and GPU count. No packages are installed by these scripts.

    mkdir -p engineering/film-work
    python3 motion-gpu.py test --cards 2
    python3 motion-gpu.py render --cards 2
    python3 motion-mux.py

Default output is 1920 x 816 at 24 fps, Cycles 16 samples, 49 shots and 3924 camera frames plus 96 frames for the end card. The four-shot test uses 10 frames per shot. Check RESULT lines and inspect files under engineering/film-work/bench before full rendering. Clear only the benchmark cache before repeating identical tests. Each worker loads its own scene. Allow at least 16 GB of system RAM per worker, preferably more. Select 1, 2, 3 or 4 visible GPUs. For a different quality use --width 1280 --samples 8 consistently and run python3 motion-mux.py 1280 8. Start a fresh output folder after changing trajectories. Inspect for collisions, occlusion, noise and flicker. This is an unapproved camera draft. Do not assume timings without a test.
