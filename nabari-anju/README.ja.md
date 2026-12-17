# 隠 杏珠・春の私服 V0.1

[中文](README.md) · **日本語** · [English](README.en.md)

[使い方](README.txt) · [著作権と利用条件](COPYRIGHT.txt) · [再構築と検証](docs/README.ja.md)

![隠 杏珠・春の私服](preview/00_Overview.png)

[五方向からの全身図](preview/03_Turnaround.png) · [7種類のポーズ](preview/11_Poses.png) · [表情と手のしぐさ](preview/12_Expressions.png)

手動の FK ポージングとクローズアップのレンダリング向けのモデルです。63本のボーン、7種類のポーズ、15点の画像、撮影用スタジオを収録しています。

リポジトリには制作スクリプト、元テクスチャ、プレビュー画像を収録しています。完成版の Blender ファイルと ZIP は GitHub Releases で別途配布する予定です。

## 使い方

Blender 5.3 で **Nabari_Anju.blend** を開き、**F12** でレンダリングします。**Pose · 摆姿** で **ANJU · FK** を選び、**Ctrl+Tab** でポーズモードに切り替えます。**A** で全ボーンを選択し、サムネイルをダブルクリックしてください。

衣装と髪にはリアルタイムの衝突判定がありません。大きく動かした後は袖口、毛先、裾を確認してください。

制作スクリプト（`source/*.py`）のライセンスは [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt)です。モデル、テクスチャ、プレビュー画像については [利用規約](COPYRIGHT.txt)をご覧ください。

開発コミット `2b8f909`
