# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later
"""Assemble the editable figure from the scene, mesh libraries and PNGs."""
from pathlib import Path
import json
import shutil
import tempfile
import bpy

src = Path(__file__).resolve().parent
out = src.parent / "work"
out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src / "scene.blend"), load_ui=True)
data = bpy.data
control = next(o for o in data.objects if "Polish" in o)
for image in data.images:
    image.filepath = "//maps/" + image.name
    image.pack()
    assert image.packed_file
    image.filepath = "//source/maps/" + image.name

with tempfile.TemporaryDirectory(dir=out) as tmp:
    for name, parts in json.loads((src / "parts.json").read_text("utf8")).items():
        path = src / name
        if not path.exists():
            # The hair library is stored in three ordered chunks.
            chunks = sorted(path.parent.glob(path.name + ".0??"))
            assert len(chunks) == 3, name
            path = Path(tmp) / path.name
            with path.open("wb") as dest:
                for chunk in chunks:
                    with chunk.open("rb") as stream:
                        shutil.copyfileobj(stream, dest)
        with data.libraries.load(str(path), link=False) as (available, wanted):
            wanted.meshes = list(parts.values())
        for key, mesh in zip(parts, wanted.meshes, strict=True):
            obj = data.objects[key]
            slot = obj.data
            assert len(mesh.materials) == len(slot.materials)
            for j, mat in enumerate(slot.materials):
                mesh.materials[j] = mat
            obj.data = mesh
            data.meshes.remove(slot)
            for curve in mesh.shape_keys.animation_data.drivers:
                for variable in curve.driver.variables:
                    for target in variable.targets:
                        target.id = control
        for extra in list(data.objects):
            if extra.name not in bpy.context.scene.objects:
                data.objects.remove(extra, do_unlink=True)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Nabari_Anju_Chibi.blend"),
                            compress=True, relative_remap=False)
