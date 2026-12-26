# Archive

Historical material that is useful for provenance but is not part of the active build. Historical `.blend`
files are excluded from Git by default; see [docs/large-files.md](../docs/large-files.md).

## Contents

| Path | Contents |
| --- | --- |
| [`historical-projects/`](historical-projects/) | One copy of each distinct historical `.blend` milestone |
| [`historical-docs/`](historical-docs/) | Superseded stage handoffs, paused reviews, and completed film/web notes |
| [`legacy-scripts/`](legacy-scripts/) | Stage scripts and working data moved out of active folders (`axis3/`, `x5/`, `heritage/`, `photo-pass/`, `route-one/`, `film/`, `exterior-park/`, `legacy-web-glb/`, `modeling-passes/`) |
| [`original-docs/`](original-docs/) | Pre-organization delivery notes and the one-off organization script |

The old `test-images/`, `logs/`, `frames-and-crops/`, `video-production/`, stale `file-index.csv` and exact
duplicate blends were removed during the 2026-12-18 cleanup. Final images are now in
[`gallery/`](../gallery/), and verification records in [`engineering/verification/`](../engineering/verification/).

## Historical project snapshots

13 unique milestones are kept (about 1.9 GB total):

| File | Size | Notes |
| --- | ---: | --- |
| `historical-projects/xingqing-campus_before-optimization.blend` | 118.4 MB | pre-optimization snapshot |
| `historical-projects/xingqing-campus_review.blend` | 120.1 MB | earlier review milestone |
| `historical-projects/xingqing-campus_before-football-field.blend` | 123.6 MB | before the football-field stage |
| `historical-projects/xingqing-campus_southeast-review.blend` | 127.7 MB | southeast review milestone |
| `historical-projects/xingqing-campus_before-statue.blend` | 128.5 MB | before the Sheng Xuanhuai statue revision |
| `historical-projects/xingqing-campus_before-h2.blend` | 130.1 MB | root file before the H2 merge |
| `historical-projects/xingqing-campus_pr-before.blend` | 130.1 MB | PR baseline with comparison cameras |
| `historical-projects/xingqing-campus_pr-after.blend` | 135.1 MB | PR library photo-realism result |
| `historical-projects/xingqing-campus_h2-final.blend` | 162.8 MB | H2 final, pre-X4 backup |
| `historical-projects/xingqing-campus_x3-draft.blend` | 175.8 MB | X3 process draft |
| `historical-projects/xingqing-campus_x3-plus-draft.blend` | 177.8 MB | X3 plus draft |
| `historical-projects/xingqing-campus_x4-draft.blend` | 188.3 MB | X4 process draft |
| `historical-projects/xingqing-campus_x4-final.blend` | 188.2 MB | X4 final, pre-X5 backup |

The active X5 file is [`xingqing-campus.blend`](../xingqing-campus.blend) at the repository root.

## Legacy scripts

These scripts and their working data are kept as historical records. Many expect the directory layout of
their stage; they are not maintained to run in the current tree.

| Folder | Contents |
| --- | --- |
| [`legacy-scripts/axis3/`](legacy-scripts/axis3/) | X4 build and gallery scripts, glyph data and shaders |
| [`legacy-scripts/x5/`](legacy-scripts/x5/) | X5 stage scripts, relief data and sign data |
| [`legacy-scripts/heritage/`](legacy-scripts/heritage/) | H2 scripts, reference data and reference crops |
| [`legacy-scripts/photo-pass/`](legacy-scripts/photo-pass/) | PR scripts, camera data and intermediate statistics |

The X4, H2 and PR verification scripts were updated to read archived inputs and write
`engineering/verification/` JSON files. The current X5 verifier is in
[`engineering/scripts/verify_x5.py`](../engineering/scripts/verify_x5.py).

## Original documents

[`original-docs/`](original-docs/) contains the earlier delivery notes and the one-off organization script.
Their paths and wording reflect the pre-2026-12-18 layout.
