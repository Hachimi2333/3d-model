# 隠 杏珠・春の私服 V0.1 · 再構築と検証

[中文](README.md) · **日本語** · [English](README.en.md) · [隠 杏珠・春の私服](../README.ja.md)

モデルのフォルダーで PowerShell を開き、Blender 5.3.0 のパスを設定します。再構築には Blender 付属の Python と NumPy を使用します。完成版のファイルは不要です。

~~~powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
~~~

元テクスチャ8点は source/maps にあります。必要に応じて Pillow と NumPy を導入した外部 Python で python source/maps.py を実行すると、元テクスチャが上書きされます。

## モデルの再構築

モデル、7種類のポーズ、サムネイルを順に生成します。最後の2段階はワークスペースの設定と検証のため、GUI が必要です。再実行すると同名のテストファイルが上書きされます。

~~~powershell
& $blender -b --factory-startup --python-exit-code 13 -P source/make.py -- testLocal --master --fast --mode fit --part body,face,hair,couture,blouse,skirt,shoes,rig,basecheck --views
& $blender -b --factory-startup work/versions/testLocal.blend --python-exit-code 13 -P source/poses.py -- testLocalPoses
$tempFile = 'work/versions/testLocalPoses.blend'
& $blender -b --factory-startup $tempFile --python-exit-code 13 -P source/export.py -- testLocalPoses --outfit --views asset --samples 32
& $blender -b --factory-startup $tempFile --python-exit-code 13 -P source/proof.py -- poseicon --mode 0123456 --views icon3 --samples 24 --test 2
& $blender --factory-startup --window-geometry 0 0 1620 946 $tempFile --python-exit-code 13 -P source/studio_ui.py -- testLocalUI uiLocal
& $blender --factory-startup --window-geometry 0 0 1620 946 work/versions/testLocalUI.blend --python-exit-code 13 -P source/inspect_ui.py -- uiCheck
~~~

**出力ファイル**  work/versions/testLocalUI.blend

## 任意の検証

完成版は現在のフォルダーに置きます。再構築したファイルを検証する場合は、下記のパスを ./work/versions/testLocalUI.blend に変更してください。

~~~powershell
$file = './Nabari_Anju.blend'
& $blender -b --factory-startup --disable-autoexec $file --python-exit-code 13 -P source/verify.py -- inspect
& $blender -b --factory-startup --disable-autoexec $file --python-exit-code 13 -P source/assetcheck.py -- icons
~~~

検証結果 · Errors 0 · POSE ASSETS OK · work/logs

制作スクリプト（`source/*.py`）のライセンスは [GPL-3.0-or-later](../LICENSES/GPL-3.0-or-later.txt)です。モデル、テクスチャ、プレビュー画像については [利用規約](../COPYRIGHT.txt)をご覧ください。
