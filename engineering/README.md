# Engineering source and records

| Folder | Contents |
| --- | --- |
| [`scripts/`](scripts/) | Modeling and verification scripts from the incremental build stages |
| [`references/`](references/) | Reference images used for facades, signs, calligraphy and source checks |
| [`maps/`](maps/) | OpenStreetMap extract, conversion script input and campus plan |
| [`mesh-data/`](mesh-data/) | Intermediate binary mesh data for the build stages |
| [`asset-index/`](asset-index/index.txt) | List of the raw footage clips |
| [`verification/`](verification/) | Stage verification JSON files and historical check records |
| [`colmap/`](colmap/) | H2 COLMAP reconstruction data, camera poses and alignment records |
| [`generate-guides.py`](generate-guides.py) | Regenerates the two guide sheets in `gallery/review/` |
| [`../docs/production-and-review.md`](../docs/production-and-review.md) | Build stages, review method and maintenance notes |

The scripts are historical production records. They assume the repository root as the working directory and
were written for the file layout of their stage; do not run all of them in sequence on the current main file.
The current X5 verifier is [`scripts/verify_x5.py`](scripts/verify_x5.py).
