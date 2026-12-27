# Large files and Git

The cleanup was completed and the ignore rules were confirmed before Git was initialized. The `.gitignore`
and `.gitattributes` files are part of the initial `main` commit and keep large binaries out from the very
first commit. There is no earlier Git history to rewrite.

## Why `.blend` is a problem for normal Git

`.blend` and `.glb` are binary files. Git stores a complete new blob for every changed version. A normal
Git workflow therefore stores the full 200 MB model again on each save, even though the visible diff is
small. A single 1.1 GB `.glb` also exceeds GitHub's 100 MB per-file limit for normal Git objects. Raw drone
video is about 25 GB.

Deleting a file later does not remove earlier blobs. History has to be rewritten (for example with
`git filter-repo` or BFG) or the repository has to be recreated. This cleanup keeps the current directory
free of the big binaries from the start.

## Default policy used here

The following large files stay in the working directory but are excluded from Git:

| Path | Size | Handling |
| --- | ---: | --- |
| `xingqing-campus.blend` | 499.8 MiB | Local Route 2 snapshot. Public release remains v0.1.3. |
| `xingqing-campus.glb` | 1.1 GB | GitHub Release v0.1.0 |
| `archive/historical-projects/*.blend` | 2.72 GiB (17 files) | historical snapshots; optional archive release |
| `videos/raw/` | about 25.7 GB | local source footage / external archive |
| `videos/photos/panoramas/` | 267.5 MB | local source panoramas / external archive |
| `.venv/`, `.python/` | about 1.1 GB | local Python environment |

Small CC0 asset libraries remain tracked, including `assets/people/people.blend`, `assets/trees/trees.blend`,
`assets/trees/extra.blend`, `assets/trees/willow.blend` and `assets/trees/polyhaven/shrub_02/shrub_02_1k.blend`.
The source `.glb` files and texture maps under the asset directories are also tracked.

Release checksums for the v0.1.1 Blender project and the previous v0.1.0 GLB export.

The local film revision of `xingqing-campus.blend` is 296,972,683 bytes. Its SHA-256 is `CED49D5E0C812C16434A2B98EB3457BE28A12F9A9A99879A3BF7BCA58E98DF86`. The release assets and GLB have not been replaced. The [film](../gallery/film/README.md) is kept locally.

- `xingqing-campus.blend` — SHA-256 `ADAF5DCB05CF8C017B9C5BD2F18777F0DC565CC1022E182A8CA2C29DFAF41339`
- `xingqing-campus.glb` — SHA-256 `6FD2FD22D644F556ABA45BC58A5C0A3A9B8DC65370F268B09EFD86F6D7B19A4C`

## Recommended publication workflow

1. Create the GitHub repository and push the cleaned Git history.
2. Create a release (for example `v0.1.0`) and attach `xingqing-campus.blend` and `xingqing-campus.glb`.
3. Optionally attach an archive ZIP containing the historical `.blend` snapshots, the 360-degree panoramas
   and the raw footage. GitHub Releases accepts individual assets up to 2 GB; the 25 GB raw footage is
   better kept in a separate object store or local archive.
4. Put the download link in the repository description and release notes. For clone users, download the
   release assets and place `xingqing-campus.blend` and `xingqing-campus.glb` back at the repository root.

The GitHub CLI can upload assets once it is installed:

```powershell
gh release create v0.1.0 --title "X5 campus model" --notes "First public release"
gh release upload v0.1.0 xingqing-campus.blend xingqing-campus.glb
```

## If you need versioned `.blend` files

Use Git LFS only for the files you really want in the repository:

```powershell
git lfs install
git lfs track "*.blend"
git add .gitattributes
# remove the corresponding .gitignore rule, then add the model
git add xingqing-campus.blend
git commit -m "Add model via Git LFS"
```

GitHub's free LFS quota is 1 GB of storage and 1 GB of monthly bandwidth (subject to change). A 213 MB
model uses a large part of that quota, and every edit adds another full snapshot. The 1.1 GB `.glb` does
not fit the free quota. For frequent edits, a dedicated model repository, a release-asset workflow or
DVC/object storage is usually cheaper and simpler.

## If a Git history already contains the big blobs

This directory had no `.git` folder when it was cleaned, but another copy might. Before pushing that copy,
rewrite the history with `git filter-repo` (recommended; install it separately):

```powershell
git filter-repo --strip-blobs-bigger-than 50M
```

or BFG:

```powershell
java -jar bfg.jar --strip-blobs-bigger-than 50M
git reflog expire --expire=now --all
git gc --prune=now --aggressive
```

A force-push is then required, and every collaborator has to re-clone. Do this before the first public
push, not after.

## Local exterior revision · 2026-12-20

The preceding exterior revision was 299,809,816 bytes. SHA-256 is `8804AF28EF511346A156570C4D4CDFFC2334D98F186E6FB687C547C0291803F7`. The previous film revision is archived as `archive/historical-projects/xingqing-campus-before-lake.blend`. Release assets and GLB remain unchanged.


## Xingqing Palace survey release · v0.1.2

The v0.1.2 `xingqing-campus.blend` is 326,562,446 bytes. SHA-256 is `0B252DB158F68D2BED43A43EC0A7968AEFA090126697D9DE67EE32FEE6A0FF8A`. The previous main file is preserved in `archive/historical-projects/xingqing-campus-before-park-survey.blend`. The project owner confirmed that the texture extracts packed in this release may be redistributed with the Blender file. Original reference photos and local comparison images are excluded from the release. The GLB remains available as a separate v0.1.0 asset.

## Route 1 & ChronoLens release · v0.1.3

The v0.1.3 `xingqing-campus.blend` is 431,713,561 bytes (411.7 MiB). SHA-256 is `FFF1B186765AA5AFD79B5C0EE85D9ED6C797F74B5E5BBF7710F69162F215C973`. Exported via `engineering/scripts/snapshot-campus.py` from the promoted Route 1 modular workspace (`engineering/campus-workspace/`, 23 packed libraries, 25,567 objects). The previous v0.1.2 release file is archived in `archive/historical-projects/xingqing-campus-v0.1.2.blend`. The companion web bundle `campus-web-pages.zip` (289.54 MiB, `campus-a2b42205f8b78059`) is published under Release `web-tour-v2`.

## Local Route 2 promotion · 2026-12-27

The local standalone file is 524,067,169 bytes. SHA-256 is `BA19E6F35455C22A4218F1348110D069CB542F8587F07D57F44B1ADD66F6567E`. It embeds 35 libraries and includes 25,889 scene objects. See the [comparison and file manifest](../engineering/verification/route-two-promotion.json). The photo-derived content stays local. The v0.1.3 file is preserved at `archive/historical-projects/xingqing-campus-v0.1.3.blend`, with the previous modular directory at `archive/historical-projects/campus-workspace-before-route-two-promotion/`. The public release and GLB are unchanged.

## Local modular workspace

`engineering/campus-workspace/` is the local authoring bundle with one scene assembly, editable zones and the linked asset library under `shared/`. All of its Blender files follow the existing ignore rules. The optional campus layout is generated from the assembly and can be rebuilt using [the layout workflow](campus-preview-and-render.md). Copy the directory as a unit for remote rendering, or export a frozen copy using [the modular workflow](modular-campus.md#动画云端及回退). The local root file is a frozen copy of the promoted workspace. The Blender files in the local authoring bundle must be backed up independently of Git.
