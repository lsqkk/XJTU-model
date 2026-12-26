<p align="center">
  <img src="gallery/hero-en.jpg" alt="Xingqing Campus X5 render collage" width="100%">
</p>

<h1 align="center">XJTU · Xingqing Campus 3D Model</h1>

<p align="center">
  A detailed Blender reconstruction of Xi'an Jiaotong University's Xingqing campus — its landmarks, gardens, gates and everyday campus life, ready to explore from any angle.
</p>

<p align="center">
  <a href="https://www.blender.org/"><img src="https://img.shields.io/badge/Blender-4.5.3_LTS-orange?logo=blender&logoColor=white" alt="Blender 4.5.3 LTS"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Code-MIT-yellow.svg" alt="Code: MIT"></a>
  <a href="LICENSE-MODEL"><img src="https://img.shields.io/badge/Model-CC_BY_4.0-blue.svg" alt="Model: CC BY 4.0"></a>
  <a href="https://github.com/lsqkk/XJTU-model/releases/latest"><img src="https://img.shields.io/github/v/release/lsqkk/XJTU-model?label=release" alt="Latest release"></a>
  <a href="https://github.com/lsqkk/XJTU-model/issues"><img src="https://img.shields.io/github/issues/lsqkk/XJTU-model" alt="Issues"></a>
  <a href="https://github.com/lsqkk/XJTU-model/pulls"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs welcome"></a>
  <a href="https://github.com/lsqkk/XJTU-model/stargazers"><img src="https://img.shields.io/github/stars/lsqkk/XJTU-model?style=social" alt="GitHub stars"></a>
</p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://lsqkk.github.io/XJTU-model/">
    <img src="https://img.shields.io/badge/Launch-Interactive%20Web%20Tour-f3a6bc?style=for-the-badge&logo=webgl&logoColor=white" alt="Launch interactive web tour">
  </a>
  &nbsp;
  <a href="https://github.com/lsqkk/XJTU-model/releases/latest">
    <img src="https://img.shields.io/badge/Download-X5%20release-orange?style=for-the-badge&logo=github&logoColor=white" alt="Download the X5 release">
  </a>
</p>

> **Explore or play right in your browser** — No Blender required. Open the [interactive Xingqing Campus 3D Web Tour & ChronoLens Memory Game](https://lsqkk.github.io/XJTU-model/) — seamlessly switch with zero reload between free-roam 3D exploration (OSM blueprint loader, walking/flight, FXAA + CAS adaptive sharpening, Cycles comparison slider) and **ChronoLens (《时镜 · 交大记忆》)**, a 7-chapter, 24-puzzle campus photography-archaeology game with archaeological map layers and a 1080×1350/1920 Postcard Darkroom Studio. ([Web tour details](docs/library-web-tour.md) · [Game design & handoff](docs/campus-memory-game/06-delivery-and-handoff.md))

The current **X5 v0.1.3** release is built for Blender 4.5.3 LTS and packs all 23 modular libraries and textures into a single self-contained `.blend` (25,567 objects, 39 X5 cameras, and the original 432-frame camera timeline), including the promoted Route 1 refinements (Xueyuan East Road, Main Building A sunken court & footbridge, Main Building E north auditorium foyer, Zhongying courtyards, and Kangqiao west facade).

## Contents

- [Highlights](#highlights)
- [Preview](#preview)
- [Quick start](#quick-start)
- [Repository layout](#repository-layout)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgements](#acknowledgements)

## Highlights

- **Open it and explore** — `xingqing-campus.blend` is fully self-contained: 295 textures are packed, with no scripts, add-ons or external libraries required. A `.glb` export is available for web and real-time viewers.
- **Landmarks in detail** — the clock tower and terraces of the Qian Xuesen Library, Main Building E with its open crown, Yifu Science Building's glass atrium, the Westward Migration Museum, the north, south and southeast gates, Tengfei Tower, Four Inventions Plaza, and the East and West Gardens.
- **A campus with a pulse** — pedestrians, shared bikes, parked cars, canteen storefronts, readers and books in the library, plus worn steps, rain streaks and roof repairs that bring the scene to life.
- **A camera-ready tour** — 39 X5 cameras cover aerial, street-level and interior views, with the original 432-frame camera timeline intact. The gallery adds 32 final X5 renders and a 32-camera X4 set paired with reference photos.
- **Grounded in real references** — aerial and ground photography, OpenStreetMap footprints and roads, CC0 foliage and people, and local COLMAP and photo-projection work. Reference material is indexed scene by scene.
- **Open by design** — MIT-licensed scripts, a CC BY 4.0 model and documentation, and CC0 asset libraries. Modeling scripts, verification records and galleries are all here to build on.

## Preview

| **Campus aerial** | **Main Building E** | **Yifu Science Building** | **South Gate** |
| --- | --- | --- | --- |
| ![Campus aerial](gallery/x5/doneCampus.png) | ![Main Building E](gallery/x5/doneSpine.png) | ![Yifu Science Building](gallery/x5/doneYifuAir.png) | ![South Gate](gallery/x5/doneSouth.png) |
| **Qian Xuesen Library · South** | **Qian Xuesen Library · North** | **Westward Migration Museum** | **Tengfei Tower and pool** |
| ![Qian Xuesen Library · South](gallery/x4/doneLib.png) | ![Qian Xuesen Library · North](gallery/x4/doneFront.png) | ![Westward Migration Museum](gallery/x4/doneMuseum.png) | ![Tengfei Tower and pool](gallery/x5/donePool.png) |
| **Main Building E · steps** | **Math Building** | **East Garden** | **West Garden** |
| ![Main Building E · steps](gallery/x5/doneStairs.png) | ![Math Building](gallery/x5/doneMath.png) | ![East Garden](gallery/x5/doneEastPark.png) | ![West Garden](gallery/x5/doneWestPark.png) |
| **East Garden bridge** | **Four Inventions Plaza · Papermaking** | **Four Inventions Plaza · Printing** | **Southeast Gate** |
| ![East Garden bridge](gallery/x5/doneBridge.png) | ![Four Inventions Plaza · Papermaking](gallery/x5/donePaper.png) | ![Four Inventions Plaza · Printing](gallery/x5/donePrint.png) | ![Southeast Gate](gallery/x5/doneEast.png) |

Selected views from the X4 and X5 galleries. More: [32-camera X4 gallery with reference photos](gallery/x4/gallery.html) · [X4 catalog](gallery/x4/catalog.md) · [X5 final renders](gallery/x5/) · [All galleries](gallery/README.md)

## Quick start

1. Download [xingqing-campus.blend](https://github.com/lsqkk/XJTU-model/releases/download/v0.1.3/xingqing-campus.blend) from **v0.1.3** (411.7 MiB, self-contained) and place it in the repository root. The optional web and real-time export [xingqing-campus.glb](https://github.com/lsqkk/XJTU-model/releases/download/v0.1.0/xingqing-campus.glb) is from v0.1.0.
2. Open `xingqing-campus.blend` in Blender 4.5.3 LTS. Textures are packed, so no scripts are required. The scene is in metres with north on +Y.
3. For web, game or real-time viewers, load `xingqing-campus.glb`.
4. To look back at an earlier stage, open the matching file under [`archive/historical-projects/`](archive/historical-projects/).

The main `.blend` and `.glb` are published on the Releases page to keep the repository light; raw footage, panorama originals and historical snapshots are handled the same way. See [docs/large-files.md](docs/large-files.md).

## Repository layout

| Path | Contents |
| --- | --- |
| `gallery/` | Final renders and comparison boards: `x5/`, `x4/`, `heritage/`, `photo-pass/`, `review/` |
| `assets/` | CC0 libraries: `people/`, `surfaces/`, `trees/` |
| `engineering/` | Modeling scripts, reference images, maps, mesh data, verification records and COLMAP data |
| `videos/` | Raw footage (excluded from Git) and reference photos grouped by scene |
| `archive/` | Historical project snapshots, legacy scripts and original documents |
| `docs/` | Detailed project notes, build records, photo-pass review and large-file policy |
| `AGENTS.md` | Modeling, reference-photo, verification and release rules |

## Documentation

| Document | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Modeling, reference and release guidelines for contributors and AI agents |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to report issues, propose changes and contribute reference material |
| [Project notes](docs/project-notes.md) | Version history and what changed in each pass |
| [Production and review](docs/production-and-review.md) | Build stages, script organization and review workflow |
| [Modular Blender workspace](docs/modular-campus.md) | Local zone editing, full-scene rendering and portable snapshots |
| [Web tour & rendering](docs/library-web-tour.md) | MaterialX/OpenUSD web tour, performance optimization and local preview |
| [ChronoLens memory game](docs/campus-memory-game/README.md) | Campus photography-archaeology SPA game design, content and handoff |
| [Campus layout and render modes](docs/campus-preview-and-render.md) | Lightweight campus overview and render presets for editing and production |
| [History, texture and photogrammetry](docs/history-texture-photogrammetry.md) | Heritage-detail work, COLMAP experiments and photo-texture notes |
| [Photo-pass review](docs/photo-pass.md) | The library's photo-realism pass: method, results and lessons |
| [Large files and Git](docs/large-files.md) | How the release assets are published |
| [Videos and photos](videos/README.md) | Footage and reference-photo index |
| [Gallery map](gallery/README.md) | What is in each gallery folder |
| [Engineering source](engineering/README.md) | Source, reference and verification folders |
| [Asset libraries](assets/README.md) | CC0 people, surfaces and trees |

Detailed project notes are written in Chinese; source and license notes live beside the files they describe.

## Contributing

Issues and pull requests are welcome, in English or Chinese.

- **Found a mismatch?** Open an issue with the location, the reference photo or aerial clip, and a render or screenshot showing the problem. Use the [bug template](https://github.com/lsqkk/XJTU-model/issues/new/choose).
- **Have new reference material?** Place originals under `videos/photos/<scene>/`, update `videos/README.md` and `videos/photo-index.md`, and state where the material came from.
- **Ready to change the model?** Read [AGENTS.md](AGENTS.md) and [CONTRIBUTING.md](CONTRIBUTING.md) first. Keep the main file self-contained, avoid large binaries in pull requests, and attach a verification result or comparison render.
- **Questions or ideas?** A feature request or general issue is the best place to start.

[Open an issue](https://github.com/lsqkk/XJTU-model/issues/new/choose) · [Submit a pull request](https://github.com/lsqkk/XJTU-model/pulls)

## License

| Material | License |
| --- | --- |
| Source code and scripts | [MIT](LICENSE) |
| Original 3D model, project renders and project documentation | [CC BY 4.0](LICENSE-MODEL) |
| CC0 asset libraries | CC0 — see [assets/](assets/) and their source notes |
| OpenStreetMap-derived geographic data | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) |
| Reference photos, raw footage, panoramas and screenshots | Original rights; not relicensed by this project — see [NOTICE.md](NOTICE.md) |

The model and documentation are © 2026 lsqkk unless a file says otherwise. Reuse under CC BY 4.0 should credit “Xingqing Campus 3D Model” by lsqkk and indicate changes. The OpenStreetMap-derived parts remain under ODbL; see [NOTICE.md](NOTICE.md) for third-party details.

## Acknowledgements

Thanks to [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) for the geographic base, and to [Poly Haven](https://polyhaven.com/), [Tevy](https://tevy.dev/), and [Mint](https://mint.gg/) for the CC0 materials, tree models and figure models. Built with [Blender](https://www.blender.org/).

Created and maintained by [lsqkk](https://github.com/lsqkk). If this model is useful to you, a star, an issue or a pull request is always welcome.
