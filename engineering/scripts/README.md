# Modeling scripts

These scripts record the incremental building of the campus model. They assume the repository root as the
working directory and often depend on the stage `.blend`, reference images or mesh data of their own stage.

- **Initial pipeline**: `model.py`, `detail.py`, `library.py`, `gate.py`, `terrain.py`, `build.py`,
  `flight.py`, `assets.py`, `surface.py`, `geo.py`, `plane.py`, `texture.py`.
- **Later batches**: `upgrade2.py`, `apply2.py`, `south_geo.py`, `south_apply.py`, `field4.py`, `apply4.py`,
  `ring5.py`, `apply5.py`, `statue6.py`, `present6.py` and related stage scripts.
- **Verification**: `verify_x5.py` checks the current X5 file. `verify.py`, `verify3.py`, `verify4.py`,
  `verify5.py`, `verify6.py` and `verify_scene.py` are stage-specific checks. The X4, H2 and PR verifiers
  are kept under [archive/legacy-scripts/](../../archive/legacy-scripts/).

Stage history and the expected review procedure are documented in
[docs/production-and-review.md](../../docs/production-and-review.md) and
[docs/history-texture-photogrammetry.md](../../docs/history-texture-photogrammetry.md).
