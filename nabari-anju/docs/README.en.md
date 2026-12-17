# Anju Nabari · Spring Outfit V0.1 · Build and verify

[中文](README.md) · [日本語](README.ja.md) · **English** · [Anju Nabari · Spring Outfit](../README.en.md)

Open PowerShell in the model folder and set the path to Blender 5.3.0. The build uses its bundled Python and NumPy and requires no existing Blender project.

~~~powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
~~~

Eight source textures are included in source/maps. Optionally run python source/maps.py with a separate Python installation containing Pillow and NumPy to overwrite them.

## Rebuild the model

Generate the model, seven poses and thumbnails in order. The last two steps configure and inspect the workspaces and require a graphical desktop. Repeating the build overwrites the test files.

~~~powershell
& $blender -b --factory-startup --python-exit-code 13 -P source/make.py -- testLocal --master --fast --mode fit --part body,face,hair,couture,blouse,skirt,shoes,rig,basecheck --views
& $blender -b --factory-startup work/versions/testLocal.blend --python-exit-code 13 -P source/poses.py -- testLocalPoses
$tempFile = 'work/versions/testLocalPoses.blend'
& $blender -b --factory-startup $tempFile --python-exit-code 13 -P source/export.py -- testLocalPoses --outfit --views asset --samples 32
& $blender -b --factory-startup $tempFile --python-exit-code 13 -P source/proof.py -- poseicon --mode 0123456 --views icon3 --samples 24 --test 2
& $blender --factory-startup --window-geometry 0 0 1620 946 $tempFile --python-exit-code 13 -P source/studio_ui.py -- testLocalUI uiLocal
& $blender --factory-startup --window-geometry 0 0 1620 946 work/versions/testLocalUI.blend --python-exit-code 13 -P source/inspect_ui.py -- uiCheck
~~~

**Output**  work/versions/testLocalUI.blend

## Optional checks

Place the finished project in the current directory. To check your own build, change the path below to ./work/versions/testLocalUI.blend.

~~~powershell
$file = './Nabari_Anju.blend'
& $blender -b --factory-startup --disable-autoexec $file --python-exit-code 13 -P source/verify.py -- inspect
& $blender -b --factory-startup --disable-autoexec $file --python-exit-code 13 -P source/assetcheck.py -- icons
~~~

Expected results · Errors 0 · POSE ASSETS OK · work/logs

The modeling scripts (`source/*.py`) are licensed under [GPL-3.0-or-later](../LICENSES/GPL-3.0-or-later.txt). For the model, textures and preview images, see [Terms of use](../COPYRIGHT.txt).
