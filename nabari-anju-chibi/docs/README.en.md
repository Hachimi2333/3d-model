# Build and verify · V0.1

[中文](README.md) · [日本語](README.ja.md) · **English**

[Anju Nabari · Yukata Chibi](../README.en.md) · [Terms of use](../COPYRIGHT.txt)

Run from the model directory with Blender 5.3 on PATH. Tested on Windows with Blender 5.3.0.

The build assembles the final scene from a template, mesh libraries and PNGs. Keep all three chunks of library 04 together. Rebuild after editing the maps. No private Git history, Tripo account or extra packages are required.

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/build.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 work/Nabari_Anju_Chibi.blend -P source/check.py -- --render
```

Checks cover the assembled state, shape key drivers, materials, palettes and packed images. There are no pose assets. Expected output for the supplied files follows.

```text
Assembly SHA256 6f05db669a5d0b35b0c741be7e2f544b94373ca1d12511fcc30b5cee26d48020
Parts 43 Vertices 3216995
Errors 0
```

The last command also renders a 480 px test image. The digest covers vertex indices, shape coordinates, UVs, material assignments, vertex group names and image data. Edits can change it.

[build.py](../source/build.py) · [check.py](../source/check.py) · [PNG](../source/maps/) · `work/check.png`
