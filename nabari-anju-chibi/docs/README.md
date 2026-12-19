# 重建与验证 · V0.1

**中文** · [日本語](README.ja.md) · [English](README.en.md)

[隐杏珠 · 浴衣粘土人](../README.md) · [使用规范](../COPYRIGHT.txt)

在角色目录运行，需 Blender 5.3，命令行可调用 blender。已在 Windows 上用 5.3.0 测试。

从场景模板、分件库和 PNG 重组定稿。保留 04 的三个分片，脚本会临时合并。修改贴图后重新构建即可。无需开发仓库、Tripo 账号或额外 Python 包。

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/build.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 work/Nabari_Anju_Chibi.blend -P source/check.py -- --render
```

检查默认组装状态、形态键驱动、材质、调色板和贴图。此模型没有姿势库。原始资源的预期输出如下。

```text
Assembly SHA256 6f05db669a5d0b35b0c741be7e2f544b94373ca1d12511fcc30b5cee26d48020
Parts 43 Vertices 3216995
Errors 0
```

最后一条命令另存 480 像素测试图。哈希覆盖拓扑索引、形态键坐标、UV、材质分配、顶点组名称及贴图。修改资源后数值会变化。

[build.py](../source/build.py) · [check.py](../source/check.py) · [PNG](../source/maps/) · `work/check.png`
