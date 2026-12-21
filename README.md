# JBM Math

**一套为数学排版打造的等宽 OpenType 字体。** 以 JetBrains Mono 为骨架，统一 600 单位字格，让公式、代码与正文对齐在同一张网格上。

[![Version](https://img.shields.io/badge/version-0.260-167663?style=flat-square)](https://github.com/abs-c/JBM-Math/releases)
[![Formats](https://img.shields.io/badge/OpenType-TTF-233744?style=flat-square)](#下载)
[![License](https://img.shields.io/badge/license-OFL--1.1-a44930?style=flat-square)](OFL.txt)

![JBM Math 宣传片封面](film/Cover.png)

[Regular](dist/JBMMath-Regular.ttf) · [Bold](dist/JBMMath-Bold.ttf) · [15 页样张](dist/Specimen.pdf) · [字符图册](dist/Atlas.pdf) · [宣传片](film/JBM-Math.mp4) · **[完整下载包](dist/JBMMath-0.260.zip)**

## 下载

| 文件 | 内容 |
| --- | --- |
| [JBMMath-Regular.ttf](dist/JBMMath-Regular.ttf) | Regular 字重，可直接安装 |
| [JBMMath-Bold.ttf](dist/JBMMath-Bold.ttf) | Bold 字重，含粗体光学校正轮廓 |
| [Specimen.pdf](dist/Specimen.pdf) | 15 页排版样张：网格、字母、符号、公式与应用 |
| [Atlas.pdf](dist/Atlas.pdf) | 21 页字符图册，按 Unicode 列出 2,472 个字符 |
| [Weights.pdf](dist/Weights.pdf) | Regular / Bold 同页实排对照 |
| [JBM-Math.mp4](film/JBM-Math.mp4) | 46 秒宣传片，1080p · 60 fps |
| [JBMMath-0.260.zip](dist/JBMMath-0.260.zip) | 一站式发布包：字体、样张、封面、宣传片与许可 |

## 设计一览

- **严格的等宽网格**：UPM 1000，数学轴 330，正文格宽 600；长箭头与展示型符号占整数格，组合记号保持零宽。
- **完整的数学覆盖**：3,420 个映射码位、12,040 个字形，覆盖 `unicode-math` 参考集中的 2,437 个码位。
- **为公式而校正**：可控的 `ssty` 上下标增重、MATH 伸缩构件、34 组手绘大算子，以及独立的 Regular / Bold 字重。
- **可重复构建**：字体生成、样张、检查脚本与上游输入均在仓库内；从干净源码重建的 TTF 与发布文件逐字节一致。

| 样张 · 拉丁与希腊字母 | Regular / Bold 对照 |
| :---: | :---: |
| [![拉丁与希腊字母样张](docs/images/specimen.png)](dist/Specimen.pdf) | [![Regular 与 Bold 对照](docs/images/weights.png)](dist/Weights.pdf) |

## 快速使用

安装 `dist/` 中的两个 TTF，或在 Typst 中用 `--font-path dist` 指向字体目录。

```typst
#show math.equation: set text(font: "JBM Math")

$ cal(F) quad scr(F) quad frak(F) quad bb(F) $
$ x_i^2 + y_i^2 = r_i^2 $
```

LuaLaTeX 配合 `unicode-math` 使用：

```tex
\usepackage{unicode-math}
\setmathfont{dist/JBMMath-Regular.ttf}
\setmathfont[range={cal,bfcal},StylisticSet=2]{dist/JBMMath-Regular.ttf}
```

数字 `0` 默认保留中心点，开启 `ss01` 可切换为无点零。更完整的设计、OpenType 特性与验证说明见 [设计文档](docs/DESIGN.md)。

## 从源码重建

需要 Python 3.11+ 与 Typst；重新生成 PDF 校验时另需 Poppler，运行 LuaLaTeX 示例需要 TeX Live。建议在虚拟环境中操作。

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS / Linux:       source .venv/bin/activate

python -m pip install -r requirements.txt

cd src
python build.py
python bold.py
python check_weights.py
typst compile --font-path . Specimen.typ
typst compile --font-path . Atlas.typ
typst compile --font-path . Weights.typ
cd ..

python src/pack.py
```

`src/pack.py` 会把重新生成的字体与样张同步到 `dist/`，并重建完整下载包。源码、上游字体、Typst 模板与检查脚本集中在 `src/`；它们的相对路径按现有布局设计，重建时先进入 `src/`。宣传片的重制步骤见 [film/README.md](film/README.md)。

## 仓库地图

```text
.
├── dist/       可直接使用的字体、样张、发布包
├── docs/       设计说明与 README 预览图
├── film/       宣传片成片、封面与可重制源码
├── src/        字体生成、排版模板、上游字体与验证脚本
├── OFL.txt      SIL Open Font License 1.1
└── requirements.txt
```

## 来源与许可

JBM Math 是独立制作的衍生字体：以 [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) 2.304 为基础，部分符号取自 [Noto Sans Math](https://github.com/notofonts/math) 3.000。字体与相关输出遵循 [SIL Open Font License 1.1](OFL.txt)。本项目与 JetBrains 官方无隶属关系。
