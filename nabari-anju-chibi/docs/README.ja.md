# 再構築と検証 · V0.1

[中文](README.md) · **日本語** · [English](README.en.md)

[隠 杏珠・浴衣デフォルメフィギュア](../README.ja.md) · [利用規約](../COPYRIGHT.txt)

Windows と Blender 5.3.0 で検証。Blender 5.3 にパスを通し、モデルのディレクトリで実行します。

シーン、パーツライブラリ、PNG から完成版を組み立てます。04 の分割ファイルは 3 個とも必要です。画像を編集したら再構築してください。開発履歴や外部パッケージは不要です。

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/build.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 work/Nabari_Anju_Chibi.blend -P source/check.py -- --render
```

初期状態、シェイプキーのドライバー、マテリアル、パレット、画像を検証します。ポーズ集はありません。未編集時の出力例です。

```text
Assembly SHA256 6f05db669a5d0b35b0c741be7e2f544b94373ca1d12511fcc30b5cee26d48020
Parts 43 Vertices 3216995
Errors 0
```

最後のコマンドで 480 px の確認画像を出力します。ハッシュには頂点インデックス、シェイプキー座標、UV、マテリアル割り当て、頂点グループ名、画像が含まれます。

[build.py](../source/build.py) · [check.py](../source/check.py) · [PNG](../source/maps/) · `work/check.png`
