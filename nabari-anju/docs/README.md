# 隐杏珠 · 春私服 V0.1 · 重建与验证

**中文** · [日本語](README.ja.md) · [English](README.en.md) · [隐杏珠 · 春私服](../README.md)

在模型目录下打开 PowerShell，设置 Blender 5.3.0 路径。重建使用 Blender 自带的 Python 和 NumPy，无需成品文件。

~~~powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
~~~

八张源贴图已包含在 source/maps 中。可选操作：用装有 Pillow 和 NumPy 的独立 Python 运行 python source/maps.py，会覆盖源贴图。

## 重建模型

依次生成模型、七套姿势和缩略图。最后两步配置和检查工作区，需要图形桌面。重复运行会覆盖同名测试文件。

~~~powershell
& $blender -b --factory-startup --python-exit-code 13 -P source/make.py -- testLocal --master --fast --mode fit --part body,face,hair,couture,blouse,skirt,shoes,rig,basecheck --views
& $blender -b --factory-startup work/versions/testLocal.blend --python-exit-code 13 -P source/poses.py -- testLocalPoses
$tempFile = 'work/versions/testLocalPoses.blend'
& $blender -b --factory-startup $tempFile --python-exit-code 13 -P source/export.py -- testLocalPoses --outfit --views asset --samples 32
& $blender -b --factory-startup $tempFile --python-exit-code 13 -P source/proof.py -- poseicon --mode 0123456 --views icon3 --samples 24 --test 2
& $blender --factory-startup --window-geometry 0 0 1620 946 $tempFile --python-exit-code 13 -P source/studio_ui.py -- testLocalUI uiLocal
& $blender --factory-startup --window-geometry 0 0 1620 946 work/versions/testLocalUI.blend --python-exit-code 13 -P source/inspect_ui.py -- uiCheck
~~~

**输出文件**  work/versions/testLocalUI.blend

## 可选检查

如有成品，请放在当前目录。检查重建结果时，将下方文件路径改为 ./work/versions/testLocalUI.blend。

~~~powershell
$file = './Nabari_Anju.blend'
& $blender -b --factory-startup --disable-autoexec $file --python-exit-code 13 -P source/verify.py -- inspect
& $blender -b --factory-startup --disable-autoexec $file --python-exit-code 13 -P source/assetcheck.py -- icons
~~~

检查结果 · Errors 0 · POSE ASSETS OK · work/logs

建模脚本（`source/*.py`）采用 [GPL-3.0-or-later](../LICENSES/GPL-3.0-or-later.txt)。模型、贴图和预览图的使用范围见 [使用规范](../COPYRIGHT.txt)。
