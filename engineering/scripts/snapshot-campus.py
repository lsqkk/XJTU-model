"""Export a portable, frozen render copy of the modular campus."""
from pathlib import Path
import sys

import bpy


def main():
    destination, = sys.argv[sys.argv.index("--") + 1:]
    destination = Path(destination).resolve()
    if destination.suffix.lower() != ".blend" or destination.exists():
        raise ValueError("Choose a new .blend destination.")
    if not bpy.data.libraries or any(lib.is_missing for lib in bpy.data.libraries):
        raise RuntimeError("Open the assembly with all of its linked libraries available.")
    if any(im.source == "FILE" and im.users and not im.packed_file for im in bpy.data.images):
        raise RuntimeError("Pack the unpacked texture images in their source zones first.")
    bpy.ops.file.pack_libraries()
    if any(not lib.packed_file for lib in bpy.data.libraries):
        raise RuntimeError("An external library could not be packed.")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True)


if __name__ == "__main__":
    main()
