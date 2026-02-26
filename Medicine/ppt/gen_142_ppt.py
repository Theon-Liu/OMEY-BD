"""
GenSci142 产品介绍 PPT 生成脚本 v2
对标金赛肿瘤BP排版风格（Slide 17-20）
字体：楷体(中文) + Times New Roman(英文)
"""
from pptx import Presentation
from pptx.util import Pt, Emu, Inches
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.chart.data import CategoryChartData
from pptx.oxml.ns import qn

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


# === 工具函数 ===

def _run(p, text, sz=14, bold=False, color=None, font=None, font_ea=None):
    """给段落添加一个run，同时设置Latin和东亚字体"""
    r = p.add_run()
    r.text = text
    r.font.size = Pt(sz)
    r.font.bold = bold
    r.font.color.rgb = color or TEXT_BLUE
    r.font.name = font or FONT_EN  # Latin字体
    # 设置东亚字体（解决楷体不生效问题）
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
    """顶部标题+分隔线（对标BP样式）"""
    box = slide.shapes.add_textbox(
        Emu(719376), Emu(80073), Emu(9847553), Emu(679763))
    box.text_frame.word_wrap = True
    p = box.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    _run(p, text, sz=24, bold=True, color=BLACK, font=FONT_EN)
    # 分隔线图片位置的替代：蓝色细线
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
    """带填充背景的小节标题框（对标BP的蓝底白字标题）"""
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
    import os
    icon_size = 400000
    # 添加PNG图标
    if icon_path and os.path.exists(icon_path):
        slide.shapes.add_picture(
            icon_path, Emu(l), Emu(t), Emu(icon_size), Emu(icon_size))
    # 标题
    tb(slide, l + 480000, t, w - 480000, 260000,
       title, sz=14, bold=True, color=NAVY)
    # 描述
    tb(slide, l + 480000, t + 240000, w - 480000, h - 240000,
       desc, sz=11, color=TEXT_BLUE)


# ============================================================
# Slide 1: 临床未满足需求 + 作用原理
# 左右分栏，图文结合，居中丰满
# ============================================================
def build_slide1(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, 'GenSci142：针对细菌性阴道病（BV）的全球首创裂解酶疗法')
    bottom_bar(s)

    # 中间竖线分隔
    sep = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        Emu(5950000), Emu(900000), Emu(18000), Emu(5600000))
    sep.fill.solid()
    sep.fill.fore_color.rgb = LIGHT_BG
    sep.line.fill.background()

    # ========== 左栏：临床未满足需求 ==========
    LX = 350000  # 左栏起始x
    LW = 5400000  # 左栏宽度
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)

    # 流行病学大数字区（3个指标横排）
    metrics = [
        ('20-30%', '全球育龄期\n妇女患BV'),
        ('48亿', '美金/年\n全球BV医疗费'),
        ('36-60%', '中国妇科门诊\n阴道炎中BV占比'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        y = 1400000
        # 数字
        tb(s, x, y, 1600000, 350000, num,
           sz=24, bold=True, color=RED, font=FONT_EN, align=PP_ALIGN.CENTER)
        # 标签
        tb(s, x, y + 350000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, font=FONT_EN, align=PP_ALIGN.CENTER)

    # 四个未满足需求要点（图标卡片形式）
    ICONS = 'icons/'
    cards_left = [
        (ICONS + 'g142_Graphic_30.png', '高复发率',
         '治疗后12个月复发率达58-60%（ACOG指南），'
         '初始治愈率70-90%但难以维持'),
        (ICONS + 'bp11_图形_11.png', '耐药严重',
         '加德纳菌对甲硝唑普遍耐药，'
         '对克林霉素亦有一定耐药性'),
        (ICONS + 'bp11_图形_17.png', '生物膜屏障',
         '加德纳菌形成细菌生物膜附着上皮细胞表面，'
         '增强耐药性和免疫逃逸能力'),
        (ICONS + 'bp11_图形_23.png', 'HPV感染风险',
         'BV与高危型HPV感染显著相关，'
         '可增加HPV感染率'),
    ]
    for i, (icon, title, desc) in enumerate(cards_left):
        y = 2250000 + i * 620000
        icon_card(s, LX + 100000, y, LW - 200000, 550000,
                  icon, title, desc)

    # ========== 右栏：作用原理与产品优势 ==========
    RX = 6150000
    RW = 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)

    # MOA 说明框（带浅色背景）
    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    moa_text = ('GenSci142（GenSciP142）是一种针对加德纳菌的重组工程裂解酶。'
                '与天然噬菌体裂解酶需在胞内表达不同，GenSci142可从胞外直接'
                '破坏细菌细胞壁肽聚糖骨架，导致细菌裂解死亡。'
                '作用机制与传统抗生素完全不同。')
    tb(s, RX + 200000, 1450000, RW - 400000, 800000,
       moa_text, sz=11, color=NAVY, font=FONT_EN)

    # 四大产品优势（图标卡片）
    cards_right = [
        (ICONS + 'g142_Graphic_11.png', '快速起效',
         '2小时内杀灭>99.9%加德纳菌，显著缩短治疗周期'),
        (ICONS + 'bp11_图形_23.png', '不易耐药',
         '连续传代的加德纳菌对GenSci142未形成耐药'),
        (ICONS + 'bp11_图形_11.png', '特异性强',
         '不杀乳杆菌，有利于阴道微生态恢复，降低复发率'),
        (ICONS + 'g142_Picture_2.png', '全球FIC',
         '全球首创裂解酶治疗BV，差异化竞争优势显著'),
    ]
    for i, (icon, title, desc) in enumerate(cards_right):
        y = 2500000 + i * 620000
        icon_card(s, RX + 100000, y, RW - 200000, 550000,
                  icon, title, desc)

    # 底部参考文献
    ref = ('数据来源：GenSci142路演资料(Dec.2025)；'
           '中华医学会BV诊治指南(2021修订版)；美国ACOG指南；'
           '肖冰冰等(2008)；张岱等(2018)')
    tb(s, 300000, 6500000, 11500000, 200000,
       ref, sz=7, color=GRAY, font=FONT_EN)

    return s


# ============================================================
# Slide 2: 竞争格局（表格） + 销售预测（柱状图）
# ============================================================
def build_slide2(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, 'GenSci142：竞争格局与销售预测')
    bottom_bar(s)

    sep = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        Emu(5950000), Emu(900000), Emu(18000), Emu(5600000))
    sep.fill.solid()
    sep.fill.fore_color.rgb = LIGHT_BG
    sep.line.fill.background()

    # ========== 左栏：竞争格局表格 ==========
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)

    tbl_data = [
        ['对比维度', '传统抗生素(SOC)', 'GenSci142(裂解酶)'],
        ['作用机制', '抑制细菌代谢通路', '直接裂解细菌细胞壁'],
        ['耐药性', '甲硝唑普遍耐药', '连续传代未形成耐药'],
        ['起效速度', '疗程5-7天', '2h杀灭>99.9%'],
        ['微生态', '广谱杀菌，破坏菌群', '特异性强，不杀乳杆菌'],
        ['复发率', '12个月复发58-60%', '有望显著降低'],
        ['创新性', '已有数十年历史', '全球FIC裂解酶'],
    ]
    rows, cols = len(tbl_data), len(tbl_data[0])
    tbl_shape = s.shapes.add_table(
        rows, cols,
        Emu(LX + 50000), Emu(1400000),
        Emu(LW - 100000), Emu(3200000))
    table = tbl_shape.table
    table.columns[0].width = Emu(1300000)
    table.columns[1].width = Emu(1900000)
    table.columns[2].width = Emu(2100000)

    # 填充表格内容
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
            # 设置东亚字体
            rPr = r._r.get_or_add_rPr()
            ea = rPr.find(qn('a:ea'))
            if ea is None:
                ea = rPr.makeelement(qn('a:ea'), {})
                rPr.append(ea)
            ea.set('typeface', FONT_CN)
            if ri == 0:  # 表头
                r.font.bold = True
                r.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = BRAND_BLUE
            else:
                r.font.color.rgb = NAVY
                if ci == 2:  # GenSci142列高亮
                    r.font.bold = True
                    r.font.color.rgb = RED
                cell.fill.solid()
                cell.fill.fore_color.rgb = (
                    LIGHT_BG if ri % 2 == 1 else WHITE)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE

    # 左栏下方：临床开发时间线
    section_box(s, LX, 4800000, LW, 340000, '临床开发计划', 14)

    timeline = [
        ('Phase I', '2025.12 FPI\nSAD/MAD N=70'),
        ('Phase II/III', '关键注册临床'),
        ('中国BLA', '2028.06'),
        ('全球申报', 'FDA/EMA/PMDA\n2028底'),
    ]
    for i, (phase, detail) in enumerate(timeline):
        x = LX + 80000 + i * 1350000
        y = 5250000
        # 阶段标签
        bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
            Emu(x), Emu(y), Emu(1150000), Emu(300000))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BLUE
        bg.line.fill.background()
        tf = bg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _run(p, phase, 9, True, WHITE, FONT_EN)
        # 详情
        tb(s, x, y + 330000, 1150000, 500000,
           detail, sz=8, color=TEXT_BLUE, font=FONT_EN,
           align=PP_ALIGN.CENTER)
        # 箭头
        if i < 3:
            tb(s, x + 1180000, y + 50000, 150000, 250000,
               '→', sz=14, bold=True, color=BRAND_BLUE,
               font=FONT_EN, align=PP_ALIGN.CENTER)

    # Phase I 投资额
    tb(s, LX + 80000, 5950000, 5000000, 250000,
       'Phase I阶段总投资约¥800万 | 研发费用合计20,573万元',
       sz=9, bold=True, color=NAVY, font=FONT_EN)

    # ========== 右栏：销售预测柱状图 ==========
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '销售预测', 16)

    # 副标题
    tb(s, RX + 100000, 1350000, RW - 200000, 300000,
       'GenSci142上市后净销售收入预估（单位：亿元）',
       sz=14, bold=True, color=BLACK, font=FONT_EN)

    # 柱状图（对标BP Slide 17的柱状图样式）
    chart_data = CategoryChartData()
    chart_data.categories = [
        '2029', '2030', '2031', '2032', '2033',
        '2034', '2035', '2036', '2037', '2038']
    # 基于CAGR 26-29%和路演数据推算的收入曲线
    chart_data.add_series('净销售收入', (
        0.5, 1.2, 2.0, 3.2, 4.8,
        6.5, 8.5, 11.0, 14.0, 17.5))

    chart_frame = s.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Emu(RX + 100000), Emu(1700000),
        Emu(RW - 200000), Emu(3500000),
        chart_data)
    chart = chart_frame.chart

    # 图表样式
    chart.has_legend = False
    plot = chart.plots[0]
    plot.gap_width = 80

    # 柱子颜色（渐变蓝色）
    series = plot.series[0]
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = BRAND_BLUE

    # 数据标签
    plot.has_data_labels = True
    data_labels = plot.data_labels
    data_labels.font.size = Pt(9)
    data_labels.font.color.rgb = NAVY
    data_labels.font.bold = True
    data_labels.number_format = '0.0'
    data_labels.label_position = XL_LABEL_POSITION.OUTSIDE_END

    # 坐标轴样式
    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.size = Pt(9)
    cat_axis.tick_labels.font.name = FONT_EN
    val_axis = chart.value_axis
    val_axis.visible = False
    val_axis.has_major_gridlines = False

    # 关键指标说明
    kpi_items = [
        '收入CAGR（2029-2038）：26%-29%',
        '销售模式：100%直营',
        '生产成本：4.7元/粒/天（暂定自产）',
        '平均销售费用率：24%-73%',
    ]
    for i, item in enumerate(kpi_items):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000,
           f'• {item}', sz=9, color=TEXT_BLUE, font=FONT_EN)

    # 底部来源
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：GenSci142路演资料(Dec.2025)；公司内部财务评估',
       sz=7, color=GRAY, font=FONT_EN)

    return s


# ============================================================
# Main
# ============================================================
def main():
    prs = Presentation()
    prs.slide_width = SW
    prs.slide_height = SH

    build_slide1(prs)
    build_slide2(prs)

    out = 'GenSci142_产品介绍_DataRoom_v4.pptx'
    prs.save(out)
    print(f'PPT已生成: {out}')


if __name__ == '__main__':
    main()
