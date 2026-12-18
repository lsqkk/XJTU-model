# CC0 asset libraries

Three small asset libraries are kept in this repository:

| Folder | Contents | Details |
| --- | --- | --- |
| [`people/`](people/) | Ten Mint CC0 people, 512 px lite copies, preview and `people.blend` | [SOURCES.md](people/SOURCES.md) |
| [`surfaces/`](surfaces/) | Eight Poly Haven PBR material sets, preview, download/sampling scripts | [README.md](surfaces/README.md) |
| [`trees/`](trees/) | Plane, shrub, alder, beech, chestnut, poplar and self-built willow libraries | [README.md](trees/README.md) |

Each folder keeps its own `scripts/` and `previews/`. Source blends, GLBs, textures and data are grouped by
provenance (`people/glb/`, `surfaces/materials/`, `trees/polyhaven/`, `trees/tevy/`, `trees/data/`).

The main campus `.blend` already has its textures packed, so these libraries are only needed when a model is
reused or rebuilt. Some very large unused source `.blend` files are deliberately excluded from Git; see
[docs/large-files.md](../docs/large-files.md).
