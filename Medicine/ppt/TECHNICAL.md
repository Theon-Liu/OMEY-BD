# GenSci142 PPT 生成系统 - 技术文档

## 项目概述

使用 python-pptx 自动生成 GenSci142 产品介绍 PPT（2页），面向投资人 DataRoom 场景。
对标 `金赛肿瘤BP-20260213.pptx` 的排版风格（Slide 17-20）。

## 文件结构

```
ppt/
├── gen_142_ppt.py                    # 主生成脚本
├── icons/                            # 从参考PPT提取的图标
│   ├── g142_Graphic_30.png           # 趋势图（蓝色）
│   ├── g142_Graphic_11.png           # 地球（蓝色）
│   ├── g142_Picture_2.png            # 显微镜（蓝色）
│   ├── bp11_图形_11.png              # 盾牌（蓝色）
│   ├── bp11_图形_17.png              # 分子/DNA（蓝色）
│   └── bp11_图形_23.png              # 人形（蓝色）
├── ref/                              # 参考素材
│   ├── 金赛肿瘤BP-20260213.pptx      # 模板标准（38页）
│   ├── GenSci142路演.pptx             # 142产品素材（6页）
│   └── 金妍迪科BP初版20260202.pptx    # 142产品素材（31页）
└── GenSci142_产品介绍_DataRoom_v4.pptx # 生成输出
```

## 技术架构

### 依赖
- `python-pptx`：PPT 生成
- `lxml`（python-pptx 内置依赖）：XML 操作，修复东亚字体

### 设计参数

| 参数 | 值 | 来源 |
|------|-----|------|
| 幻灯片尺寸 | 12192000 x 6858000 EMU (13.33×7.50 in) | python-pptx 默认 |
| 中文字体 | 楷体 | 金赛肿瘤BP Slide 18 |
| 英文字体 | Times New Roman | 金赛肿瘤BP Slide 18 |
| 品牌蓝 | #3644AC | 金赛肿瘤BP 标题栏/装饰条 |
| 正文蓝 | #1C6894 | 金赛肿瘤BP 正文文字 |
| 深蓝 | #0B1D7A | 金赛肿瘤BP 强调文字 |
| 布局 | 左右分栏 + 中间竖线分隔 | 金赛肿瘤BP Slide 18-20 |

### 核心函数

| 函数 | 作用 |
|------|------|
| `_run(p, text, ...)` | 添加文本 run，同时设置 Latin + 东亚字体 |
| `tb(slide, l, t, w, h, text, ...)` | 快捷创建文本框 |
| `title_bar(slide, text)` | 顶部标题 + 蓝色分隔线 |
| `bottom_bar(slide)` | 底部品牌蓝装饰条 |
| `section_box(slide, ...)` | 蓝底白字小节标题框 |
| `icon_card(slide, ...)` | PNG图标 + 标题 + 描述卡片 |
| `build_slide1(prs)` | 第1页：临床未满足需求 + 作用原理 |
| `build_slide2(prs)` | 第2页：竞争格局表格 + 销售预测柱状图 |

### 页面内容

**Slide 1 — 临床未满足需求 + 作用原理**
- 左栏：3个流行病学大数字指标 + 4个图标卡片（高复发率/耐药/生物膜/HPV）
- 右栏：MOA说明框 + 4个产品优势卡片（快速起效/不易耐药/特异性/FIC）

**Slide 2 — 竞争格局 + 销售预测**
- 左栏：7×3竞争对比表格 + 临床开发时间线（Phase I → BLA）
- 右栏：2029-2038年柱状图 + 4个关键财务指标

## 踩坑记录

### 坑1：楷体设置了但不生效（最关键的坑）

**现象**：PowerPoint 中光标悬停显示"楷体"，但实际渲染不是楷体。必须选中文字重新点一次楷体才会变成真正的楷体。

**根因**：python-pptx 的 `font.name` 只设置 `<a:latin typeface="..."/>`（Latin 字体），不会自动添加 `<a:ea typeface="..."/>`（East Asian 字体）。中文字符需要 `<a:ea>` 元素才能正确渲染。

**生成的 XML（修复前）**：
```xml
<a:rPr sz="1600" b="1">
    <a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>
    <a:latin typeface="Times New Roman"/>
    <!-- 缺少 <a:ea typeface="楷体"/> -->
</a:rPr>
```

**修复方案**：通过 `pptx.oxml.ns.qn` 手动操作 XML，在每个 run 的 `rPr` 中添加 `<a:ea>` 元素：
```python
from pptx.oxml.ns import qn

def _run(p, text, sz=14, bold=False, color=None, font=None, font_ea=None):
    r = p.add_run()
    r.font.name = font or FONT_EN        # Latin字体
    # 手动添加东亚字体
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {})
        rPr.append(ea)
    ea.set('typeface', font_ea or FONT_CN)  # 楷体
```

**教训**：python-pptx 对中文字体支持不完整，涉及中文必须直接操作 XML。

### 坑2：slide_layouts[0] 自带占位符控件

**现象**：每页幻灯片左上角出现"单击此处添加标题"的空白占位符，需要手动删除。

**根因**：`prs.slide_layouts[0]` 是"标题幻灯片"布局，自带标题和副标题两个 placeholder。

**修复**：改用 `prs.slide_layouts[6]`（空白布局），不带任何预置占位符。

### 坑3：PermissionError 写入 pptx 文件

**现象**：`PermissionError: [Errno 13] Permission denied: 'xxx.pptx'`

**根因**：输出文件正在被 PowerPoint 打开，Windows 下文件被占用无法覆盖写入。

**解决**：每次修改后更换输出文件名（v2 → v3 → v4），或关闭 PowerPoint 后再运行。

### 坑4：Windows 终端中文输出乱码

**现象**：`print()` 输出中文时报 `UnicodeEncodeError: 'gbk' codec can't encode character`。

**根因**：Windows 默认终端编码是 GBK，python-pptx 处理的文本含有 GBK 无法编码的字符。

**修复**：脚本开头包装 stdout：
```python
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
```

### 坑5：圆形图标+字母的方案效果差

**现象**：用 `MSO_SHAPE.OVAL` 画圆形，里面放单个字母/汉字作为图标，视觉效果粗糙，与模板的矢量图标差距大。

**根因**：python-pptx 无法绘制复杂矢量图形（趋势线、DNA双螺旋等），圆形+文字只是权宜之计。

**修复**：从参考 PPT 中提取真实 PNG 图标文件，用 `slide.shapes.add_picture()` 插入：
```python
# 提取图标
img = shape.image
with open('icons/xxx.png', 'wb') as f:
    f.write(img.blob)

# 使用图标
slide.shapes.add_picture(icon_path, Emu(l), Emu(t), Emu(w), Emu(h))
```

**图标来源**：
- `金妍迪科BP初版20260202.pptx` Slide 30：趋势图、地球、显微镜
- `金妍迪科BP初版20260202.pptx` Slide 11：盾牌、分子、人形
- `GenSci142路演.pptx` Slide 2：同类图标的另一版本

### 坑6：font.name 设为楷体导致英文也用楷体

**现象**：`r.font.name = '楷体'` 会把 `<a:latin typeface="楷体"/>` 写入 XML，导致英文字符也用楷体渲染，而不是 Times New Roman。

**修复**：`font.name` 始终设为 `FONT_EN`（Times New Roman），中文通过 `<a:ea>` 单独控制：
- Latin 字体（`<a:latin>`）→ Times New Roman（控制英文/数字）
- 东亚字体（`<a:ea>`）→ 楷体（控制中文）

### 坑7：表格单元格字体需要单独处理

**现象**：表格内的文字也存在楷体不生效的问题。

**根因**：表格单元格的 run 和普通文本框的 run 一样，都需要手动添加 `<a:ea>` 元素。但表格没有走 `_run()` 函数，而是直接 `p.add_run()` 后设置 `font.name`。

**修复**：表格填充逻辑中也加入 XML 操作：
```python
r.font.name = FONT_EN
rPr = r._r.get_or_add_rPr()
ea = rPr.find(qn('a:ea'))
if ea is None:
    ea = rPr.makeelement(qn('a:ea'), {})
    rPr.append(ea)
ea.set('typeface', FONT_CN)
```

## 版本迭代

| 版本 | 主要变更 |
|------|---------|
| v1 | 初版，横向布局，Times New Roman 全局字体，纯文本无图表 |
| v2 | 改为左右分栏布局，添加楷体+TNR混合字体，加入表格和柱状图，圆形图标卡片 |
| v3 | 修复楷体不生效（添加 `<a:ea>` XML 元素），修复 Latin 字体统一为 TNR |
| v4 | 改用空白布局消除占位符，用真实 PNG 图标替代圆形+字母 |
