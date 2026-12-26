# Engineering Scripts

Active production, export, and verification scripts for the modular Blender workspace (`engineering/campus-workspace/`) and MaterialX/OpenUSD web tour (`engineering/web-tour/`).

Finished one-off stage scripts (X4/X5 passes, film renders, exterior/park surveys, Route 1 modeling passes, and legacy GLB exporters) are archived in [`archive/legacy-scripts/`](../../archive/legacy-scripts/).

| Script | Purpose |
| --- | --- |
| `export-campus-usd.py` | Export full modular campus assembly to spatially partitioned OpenUSD/MaterialX |
| `export-library-usd.py` | Export Qian Xuesen Library hero OpenUSD/MaterialX bundle |
| `partition-campus-usd.py` / `partition-library-usd.py` | Split USD stages into spatial streaming tiles |
| `bake-library-irradiance.py` / `bake-display-lut.py` | Bake Cycles irradiance probes and AgX display LUT |
| `library-surface-graphs.py` / `audit-web-materialx.py` | Extract and audit Blender shader graphs for WebGL |
| `dedupe-surface-maps.py` | Deduplicate identical images across `surface-maps/` and `textures/` |
| `snapshot-campus.py` | Export a self-contained, compressed release `.blend` from the modular workspace |
| `split-campus.py` / `share-campus-assets.py` | Split standalone `.blend` into modular zones and deduplicate shared assets |
| `build-campus-preview.py` / `render-campus.py` | Build lightweight `campus-preview.blend` and render draft/review/final Cycles shots |
| `verify-modular-campus.py` / `verify_x5.py` | Verify modular workspace links, packed textures, cameras, and timeline |
| `geo.py` | Convert OpenStreetMap (`engineering/maps/area.osm`) coordinates to campus metres |
