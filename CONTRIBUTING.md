# Contributing

Issues and pull requests are welcome. English and Chinese are both fine.

Before changing the model or the reference library, read [AGENTS.md](AGENTS.md). It lists the reference,
realism, verification and file-placement rules that keep the project consistent.

## Ways to help

- **Report a model issue** with the location, the reference photo or aerial clip, and a render or
  screenshot showing the problem. Use the bug template.
- **Provide new reference material** (photos, panoramas, map corrections, dates, or provenance). Place
  originals under `videos/photos/<scene>/`, update `videos/README.md` and `videos/photo-index.md`, and
  state where the material came from.
- **Propose a location or realism improvement** using the feature-request template. Include the physical
  cause of the effect you want (rain, wear, use, age), not only the desired look.
- **Improve documentation or tooling** with a focused pull request.

## Ground rules

- Do not commit `xingqing-campus.blend`, `xingqing-campus.glb`, raw video, panorama originals, historical
  `.blend` files, local environments or generated caches. Large model files are published through
  [Releases](https://github.com/lsqkk/XJTU-model/releases/latest).
- Do not overwrite the main file without a backup. Keep the main file self-contained and packed.
- Reference photos must keep their original provenance. Do not relabel an unverified building or place.
- Avoid indiscriminate noise, stains or global filters; every weathering effect must have a physical
  cause and a reference.
- Update the relevant gallery, verification record and documentation link with every visual change.

## Verification

The current X5 check is:

```powershell
blender -b xingqing-campus.blend --python-exit-code 1 -P engineering/scripts/verify_x5.py
```

For documentation-only changes, a link check and a diff review are enough.

## Licensing of contributions

By contributing code you agree that it is licensed under the MIT License. By contributing model,
render or documentation content you agree that it is licensed under CC BY 4.0. Third-party material
must keep its original license and attribution; see [NOTICE.md](NOTICE.md).

Please be respectful and specific in reviews and issues. Do not post private information or
third-party images you do not have the right to share.
