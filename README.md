# Xi'an Jiaotong University · Xingqing Campus 3D Model

A detailed Blender reconstruction of the Xingqing campus of Xi'an Jiaotong University: the Qian Xuesen Library, main building E, the gates, the Four Inventions Plaza, the Tengfei Tower, gardens, sports grounds, street furniture, trees, vehicles and people.

The current scene is the **X5** revision. It is built for Blender 4.5.3 LTS, uses metres, places north on +Y, and keeps the original 432-frame camera timeline. All 171 textures are packed into the main file, which has no external library dependencies.

> **Model files:** `xingqing-campus.blend` (213 MB) and `xingqing-campus.glb` (1.1 GB) are release assets and are excluded from version control. Download them from the [Releases page](https://github.com/lsqkk/XJTU-model/releases/latest) and place them at the repository root. See [docs/large-files.md](docs/large-files.md) for the policy and for the raw-footage storage plan.

## Preview

| **Campus aerial** | **Yifu Science Building** | **Southeast Gate** | **South Gate** |
| --- | --- | --- | --- |
| ![Campus aerial](gallery/x5/doneCampus.png) | ![Yifu Science Building](gallery/x5/doneYifuAir.png) | ![Southeast Gate](gallery/x5/doneEast.png) | ![South Gate](gallery/x5/doneSouth.png) |
| **Qian Xuesen Library** | **Tengfei Tower and pool** | **Tengfei Tower · Goddess statue** | **Peng Kang statue, West Garden** |
| ![Qian Xuesen Library](gallery/x5/doneLibrary.png) | ![Tengfei Tower and pool](gallery/x5/donePool.png) | ![Tengfei Tower · Goddess statue](gallery/x5/doneGoddess.png) | ![Peng Kang statue](gallery/x5/donePeng.png) |
| **Four Inventions Plaza · Compass** | **Four Inventions Plaza · Gunpowder** | **Four Inventions Plaza · Papermaking** | **Four Inventions Plaza · Printing** |
| ![Four Inventions Plaza · Compass](gallery/x5/doneCompass.png) | ![Four Inventions Plaza · Gunpowder](gallery/x5/doneFire.png) | ![Four Inventions Plaza · Papermaking](gallery/x5/donePaper.png) | ![Four Inventions Plaza · Printing](gallery/x5/donePrint.png) |
| **Math building** | **East Garden** | **West Garden** | **East Garden bridge** |
| ![Math building](gallery/x5/doneMath.png) | ![East Garden](gallery/x5/doneEastPark.png) | ![West Garden](gallery/x5/doneWestPark.png) | ![East Garden bridge](gallery/x5/doneBridge.png) |

More views: [32-camera X4 gallery with reference photos](gallery/x4/gallery.html) · [X4 catalog](gallery/x4/catalog.md) · [X5 final renders](gallery/x5/) · [All galleries](gallery/README.md)

## Quick start

1. Download `xingqing-campus.blend` and, if needed, `xingqing-campus.glb` from the Releases page and put them in the repository root.
2. Open `xingqing-campus.blend` with Blender 4.5.3 LTS. No scripts are required; textures are packed.
3. For a web or real-time viewer, use `xingqing-campus.glb`.
4. To inspect a historical stage, open the corresponding file under `archive/historical-projects/`.

The reference photos, video sources and working files are intentionally kept outside the `.blend`; the main scene remains self-contained.

## Repository layout

| Path | Contents |
| --- | --- |
| `gallery/` | Final renders and comparison boards: `x5/`, `x4/`, `heritage/`, `photo-pass/`, `review/` |
| `assets/` | CC0 libraries: `people/`, `surfaces/`, `trees/` |
| `engineering/` | Modeling scripts, reference images, maps, mesh data, verification records and COLMAP data |
| `videos/` | Raw footage (excluded from Git) and reference photos grouped by scene |
| `archive/` | Historical project snapshots, legacy scripts and original documents |
| `docs/` | Detailed project notes, build records, photo-pass review and large-file policy |

## Documentation

| Document | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Modeling, reference-photo, verification and release rules for contributors and AI agents |
| [Project notes](docs/project-notes.md) | Version history, review status and remaining checks |
| [Production and review](docs/production-and-review.md) | Build stages, script organization and review workflow |
| [History, texture and photogrammetry](docs/history-texture-photogrammetry.md) | H2 heritage work, COLMAP experiments and limits |
| [Photo-pass review](docs/photo-pass.md) | Library photo-realism pass: method, metrics and remaining gaps |
| [Large files and Git](docs/large-files.md) | Why the model is not stored in normal Git history; release and LFS options |
| [Videos and photos](videos/README.md) | Footage and reference-photo index |
| [Gallery map](gallery/README.md) | What is in each gallery folder |
| [Engineering source](engineering/README.md) | Source, reference and verification folders |
| [Asset libraries](assets/README.md) | CC0 people, surfaces and trees |

The detailed project notes are written in Chinese; the asset and source notes are kept next to the files they describe.

## Data and licenses

Roads, building footprints and water bodies contain [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) data under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

Third-party assets are CC0: see [materials](assets/surfaces/README.md), [trees](assets/trees/README.md) and [people](assets/people/SOURCES.md). The aerial footage, panoramas, calligraphy photos and sand-table photos were provided by the project owner. The project-level license has not been selected yet.
