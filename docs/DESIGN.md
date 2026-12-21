# JBM Math 0.260 · 设计说明

JBM Math 是一套以 **JetBrains Mono 2.304** 为骨架的等宽 OpenType 数学字体，提供 Regular 与 Bold 两个字重，每个字重各有 TrueType（`.ttf`）与 CFF（`.otf`）两种轮廓格式。设计目标很直接：让数学符号、公式与代码共享同一张等宽网格，同时保留数学排版需要的伸缩、定位与光学校正。

## 设计概览

| 项目 | 设定 |
| --- | --- |
| Units per em | 1000 |
| 数学轴高度 | 330 |
| 基础格宽 | 600 |
| 映射 | 3,420 个码位 / 12,040 个字形 |
| 数学字母 | Upright、Italic、Bold、Bold Italic 及 Cal、Scr、Frak、Double-struck |
| 上下标 | 70% 与 54% 两级；966 个基础字形含 `ssty` 候选 |
| 字重 | Regular 与 Bold；Bold 对数学字形单独校正 |

普通拉丁、希腊与数学字母按整格推进；组合记号为零宽，数学空格按用途分别设定。`U+2001` 与 `U+2003` 为 1200，`U+2002` 为 600，`U+2005` 为 300。长箭头、大型算子与伸缩构件通过 `MATH` 表提供变体与拼接规则，大小由排版引擎按上下文选择。

## 0.260 的主要状态

这一版的重点是统一与收尾，而不是扩展码位：

- **双线数字**：重画 3、6、8、9 的肩部与内白，统一描边和字重表现。[Weights.pdf](../dist/Weights.pdf) 给出 Regular / Bold 同页对照。
- **数学上下标**：普通数学斜体的右上与右下偏移统一为 +56 / −32 单位；Scr 为 +42 / −8，Cal 为 +28 / −12，不改变基础字宽。排版引擎需支持 OpenType `ssty` 与 `MATH`。
- **手写体系统**：小写 `f` 保留单环结构，Scr 的 `g`、`y` 与粗花体 `D` 保留独立轮廓；Frak、Cal 与大小写变体均沿用一格宽度。`ss02` 可在 Cal 与 Scr 之间切换，相关变体选择符成对提供。
- **算子与特殊符号**：34 组大算子分别针对行内与展示尺寸绘制；复合积分独立调整笔画间距；平行、双向与带尾箭头使用可增长的拼接构件。`ℏ` 默认使用短斜划，开启 `ss03` 可换成横划。
- **数字零**：默认字形保留中心点；`ss01` 提供普通无点零，适合作为代码字体使用。

## 来源与字形系统

### JetBrains Mono 骨架

`src/JBM/` 保存未修改的八个 JetBrains Mono 静态字重：Regular、Italic、Bold、Bold Italic、Medium、Medium Italic、ExtraBold、ExtraBold Italic。它们是生成 JBM Math 的上游输入，不应单独安装为 JBM Math。

- `src/build.py` 从 Regular / Italic / Bold / Bold Italic 建立网格、数学字母、算子、积分与伸缩构件。
- `src/optical.py` 结合其他上游字重生成 `ssty` 光学校正轮廓。
- `src/bold.py` 以已生成的 Regular 为骨架，混入 JBM 原生粗体与独立校正后的数学字形，输出 Bold。
- `src/build_otf.py` 将完成的 TTF 轮廓转换为 CFF 三次贝塞尔曲线，生成等价的 OTF；字形顺序、字宽、`cmap`、`GSUB` 与 `MATH` 表保持不变。

### 手绘与重绘

`src/calligraphic.py`、`src/scriptcaps.py`、`src/hands.py`、`src/operators.py`、`src/integrals.py` 与 `src/families.py` 保存数学字母、算子、积分、箭头与特殊符号的构造逻辑。大部分外源符号按 0.220 参考逐字复核：945 个参考轮廓中，852 个被重绘、由同源部件重组或改用 JBM 原生轮廓，其余 93 个保留经适配的原轮廓。`src/sources/Comparison-0.220.ttf` 仅用于对照与回归，不是运行所需字体。

### Noto Sans Math 补充

`src/supplement.py` 从 `src/sources/NotoSansMath-Regular.otf` 提取少量缺失符号，经网格对齐、数学轴调整与 TrueType 轮廓转换后并入字体。`src/sources/symbols.tsv` 记录 2,437 个 `unicode-math` 参考码位及其类别；这些映射构成覆盖与回归检查的基线。

## 交付物怎么读

- **[Specimen.pdf](../dist/Specimen.pdf)**：15 页。先看封面、网格和字母，再看符号家族、伸缩构件、公式排版与上下标应用。
- **[Atlas.pdf](../dist/Atlas.pdf)**：21 页字符图册，对应 2,472 个数学相关字符；绿色码位代表多格字形，组合记号以虚线圆为底。
- **[Weights.pdf](../dist/Weights.pdf)**：上 Regular、下 Bold，便于核对笔画、数学字母、上下标与大算子的实际排印效果。
- **OTF 版本**：`dist/JBMMath-Regular.otf` 与 `dist/JBMMath-Bold.otf` 是采用 CFF 轮廓的兼容版本，内容、字宽与 OpenType 数学表与对应 TTF 一致；安装时按软件链需要，在 TTF 与 OTF 两套中二选一。
- **[JBM-Math.mp4](../film/JBM-Math.mp4)**：46 秒宣传片，展示网格、字母、公式变形与字族能力。成片已去掉公式落定时底部的基线闪线。
- **[JBMMath-0.260.zip](https://github.com/abs-c/JBM-Math/releases/latest)**：面向使用者的完整发布包，不含构建中间文件，随 GitHub Release 发布。

仓库不包含各轮试验稿、旧版本安装包、日志、字体缓存或渲染中间帧。需要继续做验收时，可在 `src/` 中按下方命令重新生成对应文件。

## 从干净源码重建

环境要求：Python 3.11+、Typst；验证时按需安装 Poppler（`pdffonts`、`pdftoppm`、`pdftocairo`）与 TeX Live（`lualatex`）。Python 依赖固定在根目录的 [requirements.txt](../requirements.txt)。

```sh
python -m pip install -r requirements.txt
cd src

# 生成 Regular 与 Bold（TTF）
python build.py
python bold.py

# 排版交付样张（字体与模板都在 src/）
typst compile --font-path . Specimen.typ
typst compile --font-path . Atlas.typ
typst compile --font-path . Weights.typ

# 生成对应字重的 CFF / OpenType 版本（OTF）
python build_otf.py

cd ..
python src/pack.py
```

核心检查命令：

```sh
cd src
python check_weights.py   # 双线数字的光学与编码轮廓
python check_optical.py   # ssty 与斜体偏移
python verify.py          # 格宽、形状、变体、OpenType 特性与 PDF 字体
python regression.py      # 跨引擎、拼接与渲染回归
python check_otf.py       # OTF 与 TTF 的表结构、HarfBuzz 排版及 FreeType 加载一致性
```

其余脚本（`check_atlas.py`、`audit.py`、`review.py`、`coverage_grid.py`、`spacing.py`、`weights.py`）用于生成覆盖表、检查图册栅格、比较旧版和记录统计，默认从 `src/` 运行。它们写出的 CSV、SVG、PNG、PDF 等属于本地验证结果，已由 `.gitignore` 排除，不会混入发布树。

## 许可

字体遵循 [SIL Open Font License 1.1](../OFL.txt)。JetBrains Mono 与 Noto Sans Math 的版权与许可信息见随仓库分发的 `OFL.txt` 及各上游项目的授权文本。JBM Math 为独立衍生的数学字体，与 JetBrains 官方无隶属关系。
