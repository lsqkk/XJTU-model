<p align="center">
  <img src="gallery/hero-en.jpg" alt="Xingqing Campus X5 render collage" width="100%">
</p>

<h1 align="center">XJTU · Xingqing Campus 3D Model</h1>

<p align="center">
  A detailed Blender reconstruction of Xi'an Jiaotong University's Xingqing campus — buildings, monuments, gardens, roads, vegetation, vehicles and people.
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
  <a href="https://github.com/lsqkk/XJTU-model/releases/latest">
    <img src="https://img.shields.io/badge/Download-X5%20release-orange?style=for-the-badge&logo=github&logoColor=white" alt="Download the X5 release">
  </a>
</p>

The current scene is the **X5** revision, built for Blender 4.5.3 LTS, in metres, with north on +Y and the original 432-frame camera timeline. All 171 textures are packed into the main `.blend`; it has no external library dependencies. The model is an evidence-based visual reconstruction rather than a survey-grade digital twin; known limits and review items are tracked in the project notes.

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

- **Self-contained model** — 171 packed textures, no external libraries; open `xingqing-campus.blend` in Blender 4.5.3 LTS with no scripts required.
- **Built for review** — 39 X5 cameras, 944 X5 objects, 9.4M X5 mesh vertices and the original 432-frame timeline.
- **Visual evidence** — 32 final X5 renders, a 32-camera X4 gallery with reference photos, and heritage/photo-pass comparison boards.
- **Source-aware** — OpenStreetMap-derived campus geometry, CC0 PBR materials, vegetation and people; COLMAP data and verification records are retained.
- **Reproducible** — modeling scripts, a scene-based reference-photo index, verification records, release assets and a large-file policy are documented.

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

1. Download `xingqing-campus.blend` and, if needed, `xingqing-campus.glb` from the [Releases page](https://github.com/lsqkk/XJTU-model/releases/latest) and place them in the repository root.
2. Open `xingqing-campus.blend` with Blender 4.5.3 LTS. No scripts are required; textures are packed.
3. For a web or real-time viewer, use `xingqing-campus.glb`.
4. To inspect a historical stage, open the corresponding file under [`archive/historical-projects/`](archive/historical-projects/).

The main `.blend` and `.glb` are release assets and are intentionally excluded from Git. Raw footage, panorama originals and historical `.blend` snapshots are also outside the repository; see [docs/large-files.md](docs/large-files.md).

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
| [AGENTS.md](AGENTS.md) | Modeling, reference-photo, verification and release rules for contributors and AI agents |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to report issues, propose changes and contribute reference material |
| [Project notes](docs/project-notes.md) | Version history, review status and remaining checks |
| [Production and review](docs/production-and-review.md) | Build stages, script organization and review workflow |
| [History, texture and photogrammetry](docs/history-texture-photogrammetry.md) | H2 heritage work, COLMAP experiments and limits |
| [Photo-pass review](docs/photo-pass.md) | Library photo-realism pass: method, metrics and remaining gaps |
| [Large files and Git](docs/large-files.md) | Why the model is not stored in normal Git history; release and LFS options |
| [Videos and photos](videos/README.md) | Footage and reference-photo index |
| [Gallery map](gallery/README.md) | What is in each gallery folder |
| [Engineering source](engineering/README.md) | Source, reference and verification folders |
| [Asset libraries](assets/README.md) | CC0 people, surfaces and trees |

Detailed project records are written in Chinese; asset and source notes are kept next to the files they describe.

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
