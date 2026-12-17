# 隐杏珠 · 春私服 V0.1

**中文** · [日本語](README.ja.md) · [English](README.en.md)

[使用方法](README.txt) · [版权与使用规范](COPYRIGHT.txt) · [重建与验证](docs/README.md)

![隐杏珠 · 春私服](preview/00_Overview.png)

[五面转图](preview/03_Turnaround.png) · [七套姿势](preview/11_Poses.png) · [表情与手势](preview/12_Expressions.png)

这套模型适合手动 FK 摆姿和近景渲染。工程包含 63 根骨骼、7 套姿势、15 张内嵌图像和摄影棚。

仓库提供建模脚本、源贴图与预览图。成品工程和 ZIP 将通过 GitHub Releases 单独提供。

## 使用方法

用 Blender 5.3 打开 **Nabari_Anju.blend**，按 **F12** 渲染。切换到 **Pose · 摆姿**，选中 **ANJU · FK**，按 **Ctrl+Tab** 进入姿态模式。按 **A** 全选骨骼，双击缩略图应用姿势。

衣物和头发没有实时碰撞。大幅调整姿势后，请检查袖口、发梢和裙摆。

建模脚本（`source/*.py`）采用 [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt)。模型、贴图和预览图的使用范围见 [使用规范](COPYRIGHT.txt)。

开发提交 `2b8f909`
