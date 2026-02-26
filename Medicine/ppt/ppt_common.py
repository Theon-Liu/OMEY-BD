"""PPT 生成公共工具模块 - 对标金赛肿瘤BP排版风格"""
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.chart.data import CategoryChartData
from pptx.oxml.ns import qn
import os

# 颜色
BLACK = RGBColor(0x00, 0x00, 0x00)
DARK_BLUE = RGBColor(0x00, 0x20, 0x60)
BRAND_BLUE = RGBColor(0x36, 0x44, 0xAC)
TEXT_BLUE = RGBColor(0x1C, 0x68, 0x94)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xC0, 0x00, 0x00)
GRAY = RGBColor(0x80, 0x80, 0x80)
LIGHT_BG = RGBColor(0xE8, 0xEB, 0xF5)
NAVY = RGBColor(0x0B, 0x1D, 0x7A)

FONT_CN = '楷体'
FONT_EN = 'Times New Roman'
SW, SH = Emu(12192000), Emu(6858000)
ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons')


# === 工具函数 ===

def _run(p, text, sz=14, bold=False, color=None, font=None, font_ea=None):
    """给段落添加一个run，同时设置Latin和东亚字体"""
    r = p.add_run()
    r.text = text
    r.font.size = Pt(sz)
    r.font.bold = bold
    r.font.color.rgb = color or TEXT_BLUE
    r.font.name = font or FONT_EN
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {})
        rPr.append(ea)
    ea.set('typeface', font_ea or FONT_CN)
    return r


def tb(slide, l, t, w, h, text, sz=14, bold=False, color=None,
       align=PP_ALIGN.LEFT, font=None):
    """快捷文本框"""
    box = slide.shapes.add_textbox(Emu(l), Emu(t), Emu(w), Emu(h))
    tf = box.text_frame
    tf.word_wrap = True
    _run(tf.paragraphs[0], text, sz, bold, color, font)
    tf.paragraphs[0].alignment = align
    return box


def title_bar(slide, text):
    """顶部标题+分隔线"""
    box = slide.shapes.add_textbox(
        Emu(719376), Emu(80073), Emu(9847553), Emu(679763))
    box.text_frame.word_wrap = True
    p = box.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    _run(p, text, sz=24, bold=True, color=BLACK, font=FONT_EN)
    ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        Emu(164485), Emu(713694), Emu(11771939), Emu(105687))
    ln.fill.solid()
    ln.fill.fore_color.rgb = BRAND_BLUE
    ln.line.fill.background()


def bottom_bar(slide):
    """底部装饰条"""
    b = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        Emu(0), Emu(6697586), SW, Emu(170685))
    b.fill.solid()
    b.fill.fore_color.rgb = BRAND_BLUE
    b.line.fill.background()


def section_box(slide, l, t, w, h, text, sz=16):
    """蓝底白字小节标题框"""
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                               Emu(l), Emu(t), Emu(w), Emu(h))
    s.fill.solid()
    s.fill.fore_color.rgb = BRAND_BLUE
    s.line.fill.background()
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _run(p, text, sz, True, WHITE, FONT_EN)
    return s


def icon_card(slide, l, t, w, h, icon_path, title, desc):
    """PNG图标+标题+描述的卡片"""
    icon_size = 400000
    if icon_path and os.path.exists(icon_path):
        slide.shapes.add_picture(
            icon_path, Emu(l), Emu(t), Emu(icon_size), Emu(icon_size))
    tb(slide, l + 480000, t, w - 480000, 260000,
       title, sz=14, bold=True, color=NAVY)
    tb(slide, l + 480000, t + 240000, w - 480000, h - 240000,
       desc, sz=11, color=TEXT_BLUE)


def sep_line(slide):
    """中间竖线分隔"""
    sep = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        Emu(5950000), Emu(900000), Emu(18000), Emu(5600000))
    sep.fill.solid()
    sep.fill.fore_color.rgb = LIGHT_BG
    sep.line.fill.background()


def fill_table(table, tbl_data):
    """填充表格内容并设置样式"""
    for ri, row_data in enumerate(tbl_data):
        for ci, cell_text in enumerate(row_data):
            cell = table.cell(ri, ci)
            cell.text = ''
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = cell_text
            r.font.size = Pt(10)
            r.font.name = FONT_EN
            rPr = r._r.get_or_add_rPr()
            ea = rPr.find(qn('a:ea'))
            if ea is None:
                ea = rPr.makeelement(qn('a:ea'), {})
                rPr.append(ea)
            ea.set('typeface', FONT_CN)
            if ri == 0:
                r.font.bold = True
                r.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = BRAND_BLUE
            else:
                r.font.color.rgb = NAVY
                cell.fill.solid()
                cell.fill.fore_color.rgb = (
                    LIGHT_BG if ri % 2 == 1 else WHITE)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE


def add_chart(slide, x, y, w, h, categories, values, series_name='净销售收入'):
    """添加柱状图"""
    chart_data = CategoryChartData()
    chart_data.categories = categories
    chart_data.add_series(series_name, values)
    chart_frame = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Emu(x), Emu(y), Emu(w), Emu(h), chart_data)
    chart = chart_frame.chart
    chart.has_legend = False
    plot = chart.plots[0]
    plot.gap_width = 80
    series = plot.series[0]
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = BRAND_BLUE
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.font.size = Pt(9)
    dl.font.color.rgb = NAVY
    dl.font.bold = True
    dl.number_format = '0.0'
    dl.label_position = XL_LABEL_POSITION.OUTSIDE_END
    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.size = Pt(9)
    cat_axis.tick_labels.font.name = FONT_EN
    val_axis = chart.value_axis
    val_axis.visible = False
    val_axis.has_major_gridlines = False
    return chart_frame


def timeline_bar(slide, lx, y, items):
    """时间线条（阶段标签+详情+箭头）"""
    n = len(items)
    item_w = min(1350000, 5200000 // n)
    for i, (phase, detail) in enumerate(items):
        x = lx + 80000 + i * item_w
        bg = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
            Emu(x), Emu(y), Emu(item_w - 200000), Emu(300000))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BLUE
        bg.line.fill.background()
        tf = bg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _run(p, phase, 9, True, WHITE, FONT_EN)
        tb(slide, x, y + 330000, item_w - 200000, 500000,
           detail, sz=8, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
        if i < n - 1:
            tb(slide, x + item_w - 180000, y + 50000, 150000, 250000,
               '→', sz=14, bold=True, color=BRAND_BLUE,
               align=PP_ALIGN.CENTER)


def multi_tb(slide, l, t, w, h, lines, sz=12, color=None, bold=False,
             align=PP_ALIGN.LEFT, line_spacing=1.2):
    """多行文本框，每行自动处理中英文字体"""
    box = slide.shapes.add_textbox(Emu(l), Emu(t), Emu(w), Emu(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        if isinstance(line, tuple):
            txt, ln_sz, ln_bold, ln_color = line
            _run(p, txt, ln_sz, ln_bold, ln_color)
        else:
            _run(p, line, sz, bold, color or TEXT_BLUE)
    return box


def new_prs():
    """创建新的Presentation"""
    prs = Presentation()
    prs.slide_width = SW
    prs.slide_height = SH
    return prs
