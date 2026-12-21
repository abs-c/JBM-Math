# JBM Math 宣传片

46 秒 · 1920 × 1080 · 60 fps · H.264 High / AAC 48 kHz 双声道

- [JBM-Math.mp4](JBM-Math.mp4)：正式成片
- [Cover.png](Cover.png)：宣传片与 README 使用的封面

## 成片说明

影片依次展示等宽网格、字符瀑布、数学字母家族，以及三组公式从源码到排版的变形。三个公式落定时原本出现的底部基线闪线已移除，其余画面、节奏与音轨保持原设计。

目录只保留最终成片、封面和重制所需的源码。公式分片、合成音频、字幕渲染缓存、检查截图与旧版试验稿均由脚本按需生成，不纳入版本控制。

## 重新生成

除了 `requirements.txt` 中的 Python 库，还需安装 Typst、LuaLaTeX、Poppler 的 `pdftocairo` 和 FFmpeg。中文标题借用思源黑体 SC Bold，该字体不随仓库分发；请将它下载到本地，再把环境变量指向字体文件的绝对路径：

```powershell
# PowerShell
$env:JBM_CJK_FONT = 'D:\Fonts\SourceHanSansSC-Bold.otf'
python film/render.py
```

```sh
# macOS / Linux
export JBM_CJK_FONT=/path/to/SourceHanSansSC-Bold.otf
python film/render.py
```

脚本从 `dist/` 读取两个 JBM Math 字体，从 `src/JBM/` 读取等宽源码展示用字，并在 `film/` 中生成临时素材和新的成片。`film/*` 仅白名单保留源码与最终输出，重建产生的文件默认被 Git 忽略。

## 文件

| 文件 | 作用 |
| --- | --- |
| `render.py` | 一键重制：公式图、节奏音轨、画面、封面与封装 |
| `motion.py` | 全片时间线与逐帧绘制；公式落定动画在 `compose()` 中 |
| `rhythm.py` | 声画共用节拍表 |
| `score.py` | 生成配乐 `MixFinal.wav` |
| `cuts.py` | 按字形切分公式分片 |
| `cover.py` | 生成封面 `Cover.png` |
| `gaussian.tex` | 展示级积分公式的 LuaLaTeX 源 |
