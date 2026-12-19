# SPDX-FileCopyrightText: 2026 Hachimi2333
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check assembly, shape drivers, packed textures and optional render."""
import bpy
import sys
import hashlib
from pathlib import Path
import numpy as np

d = bpy.data
s = bpy.context.scene
parts = [o for o in d.objects if o.type == 'MESH' and o.data.shape_keys]
assert len(parts) == 43 and len(d.objects) == 81
assert len(d.images) == 12 and not d.libraries and s.camera
assert len(d.materials) == 100 and len(d.palettes) == 8
assert not d.armatures
root = next(o for o in d.objects if "Polish" in o)
assert not root["Spread"] and not root["Joints"]
assert root["Polish"] == root["Finish"] == 1
h = hashlib.sha256()


def capture(items, prop, width, dtype=np.float32):
    a = np.empty(len(items) * width, dtype=dtype)
    items.foreach_get(prop, a)
    h.update(a.tobytes())


for image in d.images:
    assert image.packed_file and image.size[0] > 0
    h.update(image.packed_file.data)
for obj in sorted(parts, key=lambda o: o.name):
    m = obj.data
    assert obj.parent == root and len(m.shape_keys.key_blocks) == 3
    assert len(obj.vertex_groups) and all(m.materials)
    h.update(str((obj.name, m.materials.keys(), obj.vertex_groups.keys())).encode())
    capture(m.loops, "vertex_index", 1, np.int32)
    capture(m.polygons, "material_index", 1, np.int32)
    for layer in m.uv_layers:
        capture(layer.uv, "vector", 2)
    for key in m.shape_keys.key_blocks:
        capture(key.data, "co", 3)
    for f in m.shape_keys.animation_data.drivers:
        assert f.driver.is_valid
        for v in f.driver.variables:
            assert v.targets[0].id == root
print("Assembly SHA256", h.hexdigest(), flush=True)
print("Parts", len(parts), "Vertices", sum(len(o.data.vertices) for o in parts))
print("Errors 0", flush=True)
if "--render" in sys.argv:
    out = Path(__file__).resolve().parents[1] / "work"
    out.mkdir(exist_ok=True)
    s.render.resolution_x = s.render.resolution_y = 480
    s.render.resolution_percentage = 100
    s.render.filepath = str(out / "check.png")
    s.render.image_settings.file_format = 'PNG'
    s.cycles.samples = 3
    s.cycles.device = 'CPU'
    bpy.ops.render.render(write_still=True)
