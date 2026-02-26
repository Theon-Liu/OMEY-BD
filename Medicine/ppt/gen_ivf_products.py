"""
IVF 7产品 产品介绍 PPT 生成脚本
每个产品2页：Slide1(临床未满足需求+作用原理) + Slide2(竞争格局+销售预测)
字体：楷体(中文) + Times New Roman(英文)
"""
import os
from pptx import Presentation
from pptx.util import Pt, Emu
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
ICONS = 'icons/'

# 销售预测数据（百万元）
YEARS = ['2025', '2026', '2027', '2028', '2029', '2030', '2031']
SALES = {
    '金赛恒': [530.3, 462.5, 451.4, 560.5, 535.8, 503.3, 493.0],
    '金赛佳': [7.8, 219.3, 506.7, 608.0, 719.1, 873.3, 1039.9],
    '金赛欣': [94.1, 159.6, 230.8, 188.3, 218.6, 263.4, 323.9],
    '赛增': [267.6, 77.4, 44.6, 35.1, 33.8, 29.6, 27.8],
    '金赛增': [22.8, 64.2, 87.4, 132.3, 150.8, 199.3, 250.3],
    '金磊&金赛捷': [40.0, 41.0, 42.0, 43.1, 44.2, 45.3, 46.4],
}


# === 工具函数（复用自 gen_142_ppt.py） ===

def _run(p, text, sz=14, bold=False, color=None, font=None, font_ea=None):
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
    box = slide.shapes.add_textbox(Emu(l), Emu(t), Emu(w), Emu(h))
    tf = box.text_frame
    tf.word_wrap = True
    _run(tf.paragraphs[0], text, sz, bold, color, font)
    tf.paragraphs[0].alignment = align
    return box


def title_bar(slide, text):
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
    b = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        Emu(0), Emu(6697586), SW, Emu(170685))
    b.fill.solid()
    b.fill.fore_color.rgb = BRAND_BLUE
    b.line.fill.background()


def section_box(slide, l, t, w, h, text, sz=16):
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
    icon_size = 400000
    if icon_path and os.path.exists(icon_path):
        slide.shapes.add_picture(
            icon_path, Emu(l), Emu(t), Emu(icon_size), Emu(icon_size))
    tb(slide, l + 480000, t, w - 480000, 260000,
       title, sz=14, bold=True, color=NAVY)
    tb(slide, l + 480000, t + 240000, w - 480000, h - 240000,
       desc, sz=11, color=TEXT_BLUE)


def fill_table(slide, tbl_data, left, top, width, height, col_widths):
    """通用竞争格局表格"""
    rows, cols = len(tbl_data), len(tbl_data[0])
    tbl_shape = slide.shapes.add_table(
        rows, cols, Emu(left), Emu(top), Emu(width), Emu(height))
    table = tbl_shape.table
    for i, cw in enumerate(col_widths):
        table.columns[i].width = Emu(cw)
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
                if ci == cols - 1:
                    r.font.bold = True
                    r.font.color.rgb = RED
                cell.fill.solid()
                cell.fill.fore_color.rgb = (
                    LIGHT_BG if ri % 2 == 1 else WHITE)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    return table


def add_sales_chart(slide, product_name, sales_key, rx, rw):
    """通用销售预测柱状图"""
    section_box(slide, rx, 900000, rw, 380000, '销售预测', 16)
    tb(slide, rx + 100000, 1350000, rw - 200000, 300000,
       f'{product_name} 销售收入预估（单位：百万元）',
       sz=14, bold=True, color=BLACK, font=FONT_EN)
    chart_data = CategoryChartData()
    chart_data.categories = YEARS
    chart_data.add_series('销售收入', SALES[sales_key])
    chart_frame = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Emu(rx + 100000), Emu(1700000),
        Emu(rw - 200000), Emu(3500000), chart_data)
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
    return chart


def slide_layout(prs, title_text):
    """创建标准布局slide：标题+底栏+中间分隔线"""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, title_text)
    bottom_bar(s)
    sep = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        Emu(5950000), Emu(900000), Emu(18000), Emu(5600000))
    sep.fill.solid()
    sep.fill.fore_color.rgb = LIGHT_BG
    sep.line.fill.background()
    return s


# ============================================================
# 1. 金赛恒（rFSH预充注射笔）
# ============================================================
def build_jinsaiheng_slide1(prs):
    s = slide_layout(prs, '金赛恒：rFSH预充注射笔——金质促排，孕用自如')
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)
    metrics = [
        ('56万', 'IVF周期/年\n中国辅助生殖'),
        ('7-12天', '每日注射\n促排卵疗程'),
        ('60%', '患者反馈\n注射疼痛不适'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        tb(s, x, 1400000, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, 1750000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
    cards = [
        (ICONS + 'bp11_图形_11.png', '剂量调节不精准',
         '传统粉针需手动配液，剂量误差大，影响促排效果'),
        (ICONS + 'bp11_图形_17.png', '注射痛苦',
         '粗针头肌注疼痛明显，长疗程患者依从性差'),
        (ICONS + 'bp11_图形_23.png', '返院次数多',
         'IVF流程复杂，频繁往返医院增加时间和经济负担'),
        (ICONS + 'g142_Graphic_30.png', '经济负担重',
         '进口rFSH价格高昂，国产替代需求迫切'),
    ]
    for i, (icon, title, desc) in enumerate(cards):
        icon_card(s, LX + 100000, 2250000 + i * 620000,
                  LW - 200000, 550000, icon, title, desc)
    # 右栏：作用原理与产品优势
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)
    moa = ('金赛恒为重组人促卵泡激素(rFSH)预充注射笔，通过促进卵泡发育和成熟，'
           '用于辅助生殖促排卵治疗。预充笔设计实现精准剂量调节，'
           '更细更短针头带来更舒适的注射体验。BE等效性已验证。')
    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    tb(s, RX + 200000, 1450000, RW - 400000, 800000,
       moa, sz=11, color=NAVY)
    cards_r = [
        (ICONS + 'g142_Graphic_11.png', '预充笔精准可调',
         '37.5IU精准调节，告别手动配液误差'),
        (ICONS + 'bp11_图形_24.png', '更细更短更舒适',
         '29G×12mm细针头，皮下注射疼痛感显著降低'),
        (ICONS + 'bp11_图形_25.png', 'BE等效性验证',
         '与原研果纳芬生物等效，疗效一致性有保障'),
        (ICONS + 'g142_Picture_2.png', '国产性价比',
         '国产替代进口，降低患者经济负担'),
    ]
    for i, (icon, title, desc) in enumerate(cards_r):
        icon_card(s, RX + 100000, 2500000 + i * 620000,
                  RW - 200000, 550000, icon, title, desc)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：金赛恒产品资料；IVF临床指南', sz=7, color=GRAY)
    return s


def build_jinsaiheng_slide2(prs):
    s = slide_layout(prs, '金赛恒：竞争格局与销售预测')
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)
    tbl = [
        ['对比维度', '进口rFSH(果纳芬)', '金赛恒(预充笔)'],
        ['剂型', '粉针/水针', '预充注射笔'],
        ['剂量调节', '手动配液', '37.5IU精准可调'],
        ['针头规格', '常规针头', '29G×12mm超细针'],
        ['BE等效', '原研', '已验证生物等效'],
        ['价格', '高（进口）', '国产性价比优势'],
    ]
    fill_table(s, tbl, LX + 50000, 1400000, LW - 100000, 2800000,
               [1300000, 1900000, 2100000])
    # 里程碑
    section_box(s, LX, 4400000, LW, 340000, '关键里程碑', 14)
    milestones = [
        ('已上市', '金赛恒预充笔\n获批上市'),
        ('2028集采', '预计降价60%\n以价换量'),
        ('持续放量', '国产替代\n市场渗透'),
    ]
    for i, (phase, detail) in enumerate(milestones):
        x = LX + 80000 + i * 1800000
        bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
            Emu(x), Emu(4850000), Emu(1550000), Emu(300000))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BLUE
        bg.line.fill.background()
        tf = bg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _run(p, phase, 9, True, WHITE, FONT_EN)
        tb(s, x, 5180000, 1550000, 500000, detail,
           sz=8, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
        if i < 2:
            tb(s, x + 1580000, 4900000, 150000, 250000,
               '→', sz=14, bold=True, color=BRAND_BLUE, align=PP_ALIGN.CENTER)
    # 右栏：销售预测
    RX, RW = 6150000, 5700000
    add_sales_chart(s, '金赛恒', '金赛恒', RX, RW)
    kpis = ['2028年集采降价60%，以价换量',
            '国产rFSH市场份额持续提升',
            '预充笔差异化竞争优势']
    for i, item in enumerate(kpis):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000, f'• {item}', sz=9, color=TEXT_BLUE)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：公司销售预估(2026.02)', sz=7, color=GRAY)
    return s


# ============================================================
# 2. 金赛佳（长效FSH-CTP）
# ============================================================
def build_jinsaijia_slide1(prs):
    s = slide_layout(prs, '金赛佳：长效FSH-CTP——极简即获益')
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)
    metrics = [
        ('7-12次', '短效FSH\n每日注射次数'),
        ('30%', '患者因注射\n依从性差'),
        ('4-6次', '促排期间\n返院监测'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        tb(s, x, 1400000, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, 1750000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
    cards = [
        (ICONS + 'bp11_图形_11.png', '每日注射负担重',
         '短效FSH需连续注射7-12天，患者身心疲惫'),
        (ICONS + 'bp11_图形_17.png', '依从性差',
         '频繁注射导致漏针、自行减量，影响促排效果'),
        (ICONS + 'bp11_图形_23.png', '频繁返院',
         '注射+监测需多次往返医院，时间经济成本高'),
        (ICONS + 'g142_Graphic_30.png', '进口垄断',
         '长效FSH仅有进口Elonva，价格昂贵且供应不稳'),
    ]
    for i, (icon, title, desc) in enumerate(cards):
        icon_card(s, LX + 100000, 2250000 + i * 620000,
                  LW - 200000, 550000, icon, title, desc)
    # 右栏
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)
    moa = ('金赛佳为FSH-CTP融合蛋白，通过CTP序列延长半衰期，'
           '单次注射即可替代多次短效FSH注射，实现极简促排。'
           '临床试验证实非劣效于短效rFSH方案。')
    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    tb(s, RX + 200000, 1450000, RW - 400000, 800000, moa, sz=11, color=NAVY)
    cards_r = [
        (ICONS + 'g142_Graphic_11.png', '极简促排',
         '单次注射替代7天短效FSH，大幅减少注射次数'),
        (ICONS + 'bp11_图形_24.png', '疗效非劣效',
         '临床试验证实获卵数、优胚率与短效方案一致'),
        (ICONS + 'bp11_图形_25.png', '患者体验好',
         '减少注射痛苦和返院次数，依从性显著提升'),
        (ICONS + 'g142_Picture_2.png', '国产首创',
         '国内首个长效FSH，打破进口垄断'),
    ]
    for i, (icon, title, desc) in enumerate(cards_r):
        icon_card(s, RX + 100000, 2500000 + i * 620000,
                  RW - 200000, 550000, icon, title, desc)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：金赛佳产品资料；IVF临床指南', sz=7, color=GRAY)
    return s


def build_jinsaijia_slide2(prs):
    s = slide_layout(prs, '金赛佳：竞争格局与销售预测')
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)
    tbl = [
        ['对比维度', '短效rFSH(每日注射)', '金赛佳(长效FSH-CTP)'],
        ['注射频次', '每日1次×7-12天', '单次注射替代多次'],
        ['半衰期', '约24小时', 'CTP延长，显著延长'],
        ['依从性', '漏针风险高', '极简方案，依从性好'],
        ['获卵数', '标准方案', '非劣效验证'],
        ['患者体验', '注射负担重', '大幅减轻'],
    ]
    fill_table(s, tbl, LX + 50000, 1400000, LW - 100000, 2800000,
               [1300000, 1900000, 2100000])
    section_box(s, LX, 4400000, LW, 340000, '关键里程碑', 14)
    milestones = [
        ('2025获批', '金赛佳\n获批上市'),
        ('快速放量', '2026-2027\n市场渗透'),
        ('峰值销售', '2031年\n10.4亿元'),
    ]
    for i, (phase, detail) in enumerate(milestones):
        x = LX + 80000 + i * 1800000
        bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
            Emu(x), Emu(4850000), Emu(1550000), Emu(300000))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BLUE
        bg.line.fill.background()
        tf = bg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _run(p, phase, 9, True, WHITE, FONT_EN)
        tb(s, x, 5180000, 1550000, 500000, detail,
           sz=8, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
        if i < 2:
            tb(s, x + 1580000, 4900000, 150000, 250000,
               '→', sz=14, bold=True, color=BRAND_BLUE, align=PP_ALIGN.CENTER)
    RX, RW = 6150000, 5700000
    add_sales_chart(s, '金赛佳', '金赛佳', RX, RW)
    kpis = ['2025年获批，快速放量',
            '极简促排差异化定位',
            '2031年峰值销售10.4亿元']
    for i, item in enumerate(kpis):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000, f'• {item}', sz=9, color=TEXT_BLUE)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：公司销售预估(2026.02)', sz=7, color=GRAY)
    return s


# ============================================================
# 3. 金赛欣（水溶性黄体酮）
# ============================================================
def build_jinsaixin_slide1(prs):
    s = slide_layout(prs, '金赛欣：水溶性黄体酮——黄体支持新时代')
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)
    metrics = [
        ('85%', 'IVF周期需\n黄体支持'),
        ('14-16天', '黄体支持\n持续时间'),
        ('40%', '油剂肌注\n硬结发生率'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        tb(s, x, 1400000, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, 1750000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
    cards = [
        (ICONS + 'bp11_图形_11.png', '油剂肌注疼痛/硬结',
         '传统黄体酮油剂肌注疼痛剧烈，注射部位硬结发生率高'),
        (ICONS + 'bp11_图形_17.png', '阴道给药不适',
         '阴道凝胶/栓剂分泌物多，患者接受度低'),
        (ICONS + 'bp11_图形_23.png', '需频繁返院',
         '肌注需医护操作，患者无法自行给药'),
        (ICONS + 'g142_Graphic_30.png', '给药方式有限',
         '缺乏兼顾疗效与舒适性的黄体支持方案'),
    ]
    for i, (icon, title, desc) in enumerate(cards):
        icon_card(s, LX + 100000, 2250000 + i * 620000,
                  LW - 200000, 550000, icon, title, desc)
    # 右栏
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)
    moa = ('金赛欣采用HPβCD包合物工艺，将黄体酮制成水溶性制剂，'
           '实现皮下注射给药。0.92h快速达峰，生物利用度高，'
           'ESHRE指南推荐皮下黄体酮用于黄体支持。')
    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    tb(s, RX + 200000, 1450000, RW - 400000, 800000, moa, sz=11, color=NAVY)
    cards_r = [
        (ICONS + 'g142_Graphic_11.png', '皮下自我注射',
         '患者可自行操作，无需医护协助，减少返院'),
        (ICONS + 'bp11_图形_24.png', '不良反应低',
         '水溶性制剂避免油剂硬结，注射部位反应轻微'),
        (ICONS + 'bp11_图形_25.png', 'ESHRE指南推荐',
         '欧洲生殖医学会指南推荐皮下黄体酮方案'),
        (ICONS + 'g142_Picture_2.png', 'BE等效验证',
         '与原研产品生物等效性已验证'),
    ]
    for i, (icon, title, desc) in enumerate(cards_r):
        icon_card(s, RX + 100000, 2500000 + i * 620000,
                  RW - 200000, 550000, icon, title, desc)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：金赛欣产品资料；ESHRE指南', sz=7, color=GRAY)
    return s


def build_jinsaixin_slide2(prs):
    s = slide_layout(prs, '金赛欣：竞争格局与销售预测')
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)
    tbl = [
        ['对比维度', '油剂肌注/阴道凝胶', '金赛欣(水溶性皮下)'],
        ['给药方式', '肌注/阴道', '皮下自我注射'],
        ['达峰时间', '油剂4-8h', '0.92h快速达峰'],
        ['不良反应', '硬结/分泌物', '注射部位反应轻微'],
        ['患者自主', '需医护/不适', '可自行操作'],
        ['指南推荐', '传统方案', 'ESHRE推荐'],
    ]
    fill_table(s, tbl, LX + 50000, 1400000, LW - 100000, 2800000,
               [1300000, 1900000, 2100000])
    section_box(s, LX, 4400000, LW, 340000, '关键里程碑', 14)
    milestones = [
        ('已上市', '金赛欣\n获批上市'),
        ('PFS上市', '2027.11\n预充注射器'),
        ('持续增长', '黄体支持\n市场渗透'),
    ]
    for i, (phase, detail) in enumerate(milestones):
        x = LX + 80000 + i * 1800000
        bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
            Emu(x), Emu(4850000), Emu(1550000), Emu(300000))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BLUE
        bg.line.fill.background()
        tf = bg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _run(p, phase, 9, True, WHITE, FONT_EN)
        tb(s, x, 5180000, 1550000, 500000, detail,
           sz=8, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
        if i < 2:
            tb(s, x + 1580000, 4900000, 150000, 250000,
               '→', sz=14, bold=True, color=BRAND_BLUE, align=PP_ALIGN.CENTER)
    RX, RW = 6150000, 5700000
    add_sales_chart(s, '金赛欣', '金赛欣', RX, RW)
    kpis = ['PFS预充注射器2027.11上市',
            '皮下注射差异化优势',
            '2031年峰值销售3.2亿元']
    for i, item in enumerate(kpis):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000, f'• {item}', sz=9, color=TEXT_BLUE)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：公司销售预估(2026.02)', sz=7, color=GRAY)
    return s


# ============================================================
# 4. 赛增（短效重组人生长激素）
# ============================================================
def build_saizeng_slide1(prs):
    s = slide_layout(prs, '赛增：短效重组人生长激素——IVF预处理方案')
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)
    metrics = [
        ('12.7%', '高龄低预后\n患者活产率'),
        ('40岁+', '卵母细胞\n质量显著下降'),
        ('3-6周期', '平均IVF\n尝试次数'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        tb(s, x, 1400000, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, 1750000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
    cards = [
        (ICONS + 'bp11_图形_11.png', '高龄低预后活产率低',
         '≥40岁患者IVF活产率仅12.7%，临床获益有限'),
        (ICONS + 'bp11_图形_17.png', '卵母细胞质量差',
         '高龄导致线粒体功能下降，卵子质量显著降低'),
        (ICONS + 'bp11_图形_23.png', '缺乏有效预处理',
         'DHEA、辅酶Q10等方案证据不足，疗效不确切'),
        (ICONS + 'g142_Graphic_30.png', '反复失败',
         '多次IVF失败增加患者身心和经济负担'),
    ]
    for i, (icon, title, desc) in enumerate(cards):
        icon_card(s, LX + 100000, 2250000 + i * 620000,
                  LW - 200000, 550000, icon, title, desc)
    # 右栏
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)
    moa = ('赛增（重组人生长激素）通过促进颗粒细胞增殖、改善FSH/LH受体表达、'
           '提升线粒体功能，改善卵母细胞质量。6周预处理方案可将'
           '高龄低预后患者活产率提升3倍，是独立影响因素。')
    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    tb(s, RX + 200000, 1450000, RW - 400000, 800000, moa, sz=11, color=NAVY)
    cards_r = [
        (ICONS + 'g142_Graphic_11.png', '6周预处理方案',
         '促排前6周GH预处理，改善卵巢微环境'),
        (ICONS + 'bp11_图形_24.png', '3倍活产率提升',
         '高龄低预后患者活产率从12.7%提升至显著改善'),
        (ICONS + 'bp11_图形_25.png', '独立影响因素',
         '多因素分析证实GH预处理是活产的独立影响因素'),
        (ICONS + 'g142_Picture_2.png', '改善卵子质量',
         '促进颗粒细胞增殖，提升线粒体功能'),
    ]
    for i, (icon, title, desc) in enumerate(cards_r):
        icon_card(s, RX + 100000, 2500000 + i * 620000,
                  RW - 200000, 550000, icon, title, desc)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：赛增6周治疗临床资料', sz=7, color=GRAY)
    return s


def build_saizeng_slide2(prs):
    s = slide_layout(prs, '赛增：竞争格局与销售预测')
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)
    tbl = [
        ['对比维度', 'DHEA/辅酶Q10', '赛增(GH预处理)'],
        ['作用机制', '抗氧化/激素前体', '促颗粒细胞+线粒体'],
        ['证据等级', '证据不足', 'RCT验证，独立因素'],
        ['活产率', '改善不确切', '3倍提升'],
        ['预处理周期', '2-3个月', '6周'],
        ['指南推荐', '无明确推荐', '多中心临床支持'],
    ]
    fill_table(s, tbl, LX + 50000, 1400000, LW - 100000, 2800000,
               [1300000, 1900000, 2100000])
    section_box(s, LX, 4400000, LW, 340000, '关键里程碑', 14)
    milestones = [
        ('已上市', '赛增IVF\n适应症推广'),
        ('长效替代', '金赛增逐步\n替代短效'),
        ('市场转型', '短效→长效\n平稳过渡'),
    ]
    for i, (phase, detail) in enumerate(milestones):
        x = LX + 80000 + i * 1800000
        bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
            Emu(x), Emu(4850000), Emu(1550000), Emu(300000))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BLUE
        bg.line.fill.background()
        tf = bg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _run(p, phase, 9, True, WHITE, FONT_EN)
        tb(s, x, 5180000, 1550000, 500000, detail,
           sz=8, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
        if i < 2:
            tb(s, x + 1580000, 4900000, 150000, 250000,
               '→', sz=14, bold=True, color=BRAND_BLUE, align=PP_ALIGN.CENTER)
    RX, RW = 6150000, 5700000
    add_sales_chart(s, '赛增', '赛增', RX, RW)
    kpis = ['短效GH逐年下降，被长效金赛增替代',
            '2025年2.68亿→2031年0.28亿',
            '6周预处理方案持续学术推广']
    for i, item in enumerate(kpis):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000, f'• {item}', sz=9, color=TEXT_BLUE)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：公司销售预估(2026.02)', sz=7, color=GRAY)
    return s


# ============================================================
# 5. 金赛增（长效PEG化生长激素）
# ============================================================
def build_jinsaizeng_slide1(prs):
    s = slide_layout(prs, '金赛增：长效PEG化生长激素——减少注射，长效获益')
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)
    metrics = [
        ('每日1次', '短效GH\n注射频次'),
        ('<50%', '长期治疗\n依从性'),
        ('6-12月', 'IVF预处理\nGH疗程'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        tb(s, x, 1400000, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, 1750000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
    cards = [
        (ICONS + 'bp11_图形_11.png', '每日注射负担',
         '短效GH需每日注射，长期治疗患者依从性差'),
        (ICONS + 'bp11_图形_17.png', '依从性不足',
         '频繁注射导致漏针、自行停药，影响治疗效果'),
        (ICONS + 'bp11_图形_23.png', '注射痛苦',
         '长期每日注射带来持续的身体和心理负担'),
        (ICONS + 'g142_Graphic_30.png', '缺乏长效选择',
         'IVF领域缺乏长效GH制剂，国产空白'),
    ]
    for i, (icon, title, desc) in enumerate(cards):
        icon_card(s, LX + 100000, 2250000 + i * 620000,
                  LW - 200000, 550000, icon, title, desc)
    # 右栏
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)
    moa = ('金赛增为PEG化重组人生长激素，通过PEG修饰延长半衰期，'
           '减少注射频次。全球唯一PEG化长效GH，'
           '国谈纳入后快速替换短效GH市场。')
    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    tb(s, RX + 200000, 1450000, RW - 400000, 800000, moa, sz=11, color=NAVY)
    cards_r = [
        (ICONS + 'g142_Graphic_11.png', '全球唯一PEG化长效GH',
         'PEG修饰延长半衰期，每周一次注射'),
        (ICONS + 'bp11_图形_24.png', '减少注射次数',
         '每周1次替代每日1次，依从性大幅提升'),
        (ICONS + 'bp11_图形_25.png', '国谈快速替换',
         '纳入国家医保谈判，加速短效→长效转换'),
        (ICONS + 'g142_Picture_2.png', '疗效一致',
         '长效与短效GH疗效一致，安全性良好'),
    ]
    for i, (icon, title, desc) in enumerate(cards_r):
        icon_card(s, RX + 100000, 2500000 + i * 620000,
                  RW - 200000, 550000, icon, title, desc)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：金赛增产品资料', sz=7, color=GRAY)
    return s


def build_jinsaizeng_slide2(prs):
    s = slide_layout(prs, '金赛增：竞争格局与销售预测')
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)
    tbl = [
        ['对比维度', '短效GH(赛增等)', '金赛增(PEG长效)'],
        ['注射频次', '每日1次', '每周1次'],
        ['半衰期', '约2-4小时', 'PEG延长，显著延长'],
        ['依从性', '长期依从性差', '大幅提升'],
        ['医保', '已纳入', '国谈纳入'],
        ['市场趋势', '逐年下降', '快速增长替代'],
    ]
    fill_table(s, tbl, LX + 50000, 1400000, LW - 100000, 2800000,
               [1300000, 1900000, 2100000])
    section_box(s, LX, 4400000, LW, 340000, '关键里程碑', 14)
    milestones = [
        ('国谈纳入', '金赛增\n医保覆盖'),
        ('快速替换', '短效→长效\n市场转换'),
        ('峰值销售', '2031年\n2.5亿元'),
    ]
    for i, (phase, detail) in enumerate(milestones):
        x = LX + 80000 + i * 1800000
        bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
            Emu(x), Emu(4850000), Emu(1550000), Emu(300000))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BLUE
        bg.line.fill.background()
        tf = bg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _run(p, phase, 9, True, WHITE, FONT_EN)
        tb(s, x, 5180000, 1550000, 500000, detail,
           sz=8, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
        if i < 2:
            tb(s, x + 1580000, 4900000, 150000, 250000,
               '→', sz=14, bold=True, color=BRAND_BLUE, align=PP_ALIGN.CENTER)
    RX, RW = 6150000, 5700000
    add_sales_chart(s, '金赛增', '金赛增', RX, RW)
    kpis = ['PEG化长效GH快速增长',
            '2025年0.23亿→2031年2.5亿',
            '国谈纳入加速短效替代']
    for i, item in enumerate(kpis):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000, f'• {item}', sz=9, color=TEXT_BLUE)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：公司销售预估(2026.02)', sz=7, color=GRAY)
    return s


# ============================================================
# 6. 金磊（短效曲普瑞林0.1mg）
# ============================================================
def build_jinlei_slide1(prs):
    s = slide_layout(prs, '金磊：短效曲普瑞林0.1mg——灵活降调，精准可控')
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)
    metrics = [
        ('3.75mg', '长效GnRH-a\n单次剂量'),
        ('14-21天', '长效降调\n恢复时间'),
        ('30%↑', '长效方案\nGn用量增加'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        tb(s, x, 1400000, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, 1750000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
    cards = [
        (ICONS + 'bp11_图形_11.png', '垂体过度抑制',
         '长效GnRH-a导致垂体深度抑制，恢复慢'),
        (ICONS + 'bp11_图形_17.png', 'Gn用量大',
         '过度抑制后需更大剂量Gn刺激，增加成本'),
        (ICONS + 'bp11_图形_23.png', '恢复时间长',
         '长效制剂停药后垂体功能恢复需14-21天'),
        (ICONS + 'g142_Graphic_30.png', '进口依赖',
         '短效曲普瑞林市场以进口达必佳为主'),
    ]
    for i, (icon, title, desc) in enumerate(cards):
        icon_card(s, LX + 100000, 2250000 + i * 620000,
                  LW - 200000, 550000, icon, title, desc)
    # 右栏
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)
    moa = ('金磊（曲普瑞林0.1mg）为GnRH激动剂，与垂体GnRH受体结合，'
           '先产生flare up效应再降调节，抑制LH峰防止早排。'
           '短效制剂降调灵活，快速起效迅速恢复。')
    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    tb(s, RX + 200000, 1450000, RW - 400000, 800000, moa, sz=11, color=NAVY)
    cards_r = [
        (ICONS + 'g142_Graphic_11.png', '降调灵活',
         '短效制剂可灵活调整降调深度和时间'),
        (ICONS + 'bp11_图形_24.png', '快速起效迅速恢复',
         '停药后垂体功能快速恢复，缩短周期'),
        (ICONS + 'bp11_图形_25.png', 'Gn用量少',
         '避免过度抑制，促排卵药物用量减少'),
        (ICONS + 'g142_Picture_2.png', '国家标准品·性价比',
         '国产替代进口，国家标准品质量保障'),
    ]
    for i, (icon, title, desc) in enumerate(cards_r):
        icon_card(s, RX + 100000, 2500000 + i * 620000,
                  RW - 200000, 550000, icon, title, desc)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：金磊产品资料；IVF降调方案指南', sz=7, color=GRAY)
    return s


def build_jinlei_slide2(prs):
    s = slide_layout(prs, '金磊：竞争格局与销售预测')
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)
    tbl = [
        ['对比维度', '长效曲普瑞林(达菲林)', '金磊(短效0.1mg)'],
        ['剂型', '3.75mg长效', '0.1mg短效'],
        ['降调深度', '深度抑制', '灵活可控'],
        ['恢复时间', '14-21天', '快速恢复'],
        ['Gn用量', '增加30%+', '用量更少'],
        ['价格', '进口高价', '国产性价比'],
    ]
    fill_table(s, tbl, LX + 50000, 1400000, LW - 100000, 2800000,
               [1300000, 1900000, 2100000])
    section_box(s, LX, 4400000, LW, 340000, '关键里程碑', 14)
    milestones = [
        ('已上市', '金磊0.1mg\n获批上市'),
        ('学术推广', '短效降调\n方案推广'),
        ('稳定增长', '与金赛捷\n协同销售'),
    ]
    for i, (phase, detail) in enumerate(milestones):
        x = LX + 80000 + i * 1800000
        bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
            Emu(x), Emu(4850000), Emu(1550000), Emu(300000))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BLUE
        bg.line.fill.background()
        tf = bg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _run(p, phase, 9, True, WHITE, FONT_EN)
        tb(s, x, 5180000, 1550000, 500000, detail,
           sz=8, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
        if i < 2:
            tb(s, x + 1580000, 4900000, 150000, 250000,
               '→', sz=14, bold=True, color=BRAND_BLUE, align=PP_ALIGN.CENTER)
    RX, RW = 6150000, 5700000
    add_sales_chart(s, '金磊&金赛捷', '金磊&金赛捷', RX, RW)
    kpis = ['金磊与金赛捷合并销售数据',
            '2025年0.4亿→2031年0.46亿',
            '稳定增长，GnRH激动剂+拮抗剂协同']
    for i, item in enumerate(kpis):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000, f'• {item}', sz=9, color=TEXT_BLUE)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：公司销售预估(2026.02)', sz=7, color=GRAY)
    return s


# ============================================================
# 7. 金赛捷（注射用醋酸西曲瑞克）
# ============================================================
def build_jinsaijie_slide1(prs):
    s = slide_layout(prs, '金赛捷：注射用醋酸西曲瑞克——GnRH拮抗剂方案')
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)
    metrics = [
        ('14-28天', '激动剂方案\n周期时长'),
        ('5-10%', 'OHSS\n发生率'),
        ('30%↑', '激动剂方案\nGn用量增加'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        tb(s, x, 1400000, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, 1750000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
    cards = [
        (ICONS + 'bp11_图形_11.png', '激动剂方案周期长',
         'GnRH激动剂降调需14-28天，延长整体治疗周期'),
        (ICONS + 'bp11_图形_17.png', 'OHSS风险高',
         '激动剂方案卵巢过度刺激综合征发生率较高'),
        (ICONS + 'bp11_图形_23.png', 'Gn用量大',
         '深度降调后需更大剂量促排药物，增加费用'),
        (ICONS + 'g142_Graphic_30.png', '进口垄断',
         'GnRH拮抗剂市场以进口思则凯为主'),
    ]
    for i, (icon, title, desc) in enumerate(cards):
        icon_card(s, LX + 100000, 2250000 + i * 620000,
                  LW - 200000, 550000, icon, title, desc)
    # 右栏
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)
    moa = ('金赛捷（醋酸西曲瑞克）为GnRH拮抗剂，竞争性阻断垂体GnRH受体，'
           '快速抑制LH峰防止早排。无需降调期，缩短治疗周期，'
           'OHSS风险更低。已通过一致性评价。')
    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    tb(s, RX + 200000, 1450000, RW - 400000, 800000, moa, sz=11, color=NAVY)
    cards_r = [
        (ICONS + 'g142_Graphic_11.png', '快速起效高效抑制',
         '无需降调期，直接抑制LH峰，缩短周期'),
        (ICONS + 'bp11_图形_24.png', 'OHSS风险更低',
         '拮抗剂方案OHSS发生率显著低于激动剂方案'),
        (ICONS + 'bp11_图形_25.png', '更快达活产',
         '缩短治疗周期，更快进入取卵和移植阶段'),
        (ICONS + 'g142_Picture_2.png', '通过一致性评价',
         '国产替代进口，质量与疗效一致性有保障'),
    ]
    for i, (icon, title, desc) in enumerate(cards_r):
        icon_card(s, RX + 100000, 2500000 + i * 620000,
                  RW - 200000, 550000, icon, title, desc)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：金赛捷产品资料；GnRH拮抗剂临床指南', sz=7, color=GRAY)
    return s


def build_jinsaijie_slide2(prs):
    s = slide_layout(prs, '金赛捷：竞争格局与销售预测')
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)
    tbl = [
        ['对比维度', 'GnRH激动剂方案', '金赛捷(拮抗剂)'],
        ['降调时间', '14-28天', '无需降调'],
        ['OHSS风险', '较高(5-10%)', '显著降低'],
        ['Gn用量', '用量大', '用量更少'],
        ['周期时长', '长', '缩短'],
        ['一致性评价', '—', '已通过'],
    ]
    fill_table(s, tbl, LX + 50000, 1400000, LW - 100000, 2800000,
               [1300000, 1900000, 2100000])
    section_box(s, LX, 4400000, LW, 340000, '关键里程碑', 14)
    milestones = [
        ('一致性评价', '金赛捷\n通过评价'),
        ('国产替代', '替代进口\n思则凯'),
        ('协同增长', '与金磊\n协同推广'),
    ]
    for i, (phase, detail) in enumerate(milestones):
        x = LX + 80000 + i * 1800000
        bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
            Emu(x), Emu(4850000), Emu(1550000), Emu(300000))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BLUE
        bg.line.fill.background()
        tf = bg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _run(p, phase, 9, True, WHITE, FONT_EN)
        tb(s, x, 5180000, 1550000, 500000, detail,
           sz=8, color=TEXT_BLUE, align=PP_ALIGN.CENTER)
        if i < 2:
            tb(s, x + 1580000, 4900000, 150000, 250000,
               '→', sz=14, bold=True, color=BRAND_BLUE, align=PP_ALIGN.CENTER)
    RX, RW = 6150000, 5700000
    add_sales_chart(s, '金磊&金赛捷', '金磊&金赛捷', RX, RW)
    kpis = ['金磊与金赛捷合并销售数据',
            'GnRH激动剂+拮抗剂全覆盖',
            '2025年0.4亿→2031年0.46亿稳定增长']
    for i, item in enumerate(kpis):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000, f'• {item}', sz=9, color=TEXT_BLUE)
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：公司销售预估(2026.02)', sz=7, color=GRAY)
    return s


# ============================================================
# Main: 生成7个产品PPT
# ============================================================
PRODUCTS = [
    ('金赛恒', build_jinsaiheng_slide1, build_jinsaiheng_slide2),
    ('金赛佳', build_jinsaijia_slide1, build_jinsaijia_slide2),
    ('金赛欣', build_jinsaixin_slide1, build_jinsaixin_slide2),
    ('赛增', build_saizeng_slide1, build_saizeng_slide2),
    ('金赛增', build_jinsaizeng_slide1, build_jinsaizeng_slide2),
    ('金磊', build_jinlei_slide1, build_jinlei_slide2),
    ('金赛捷', build_jinsaijie_slide1, build_jinsaijie_slide2),
]


def main():
    out_dir = 'output/task0225'
    os.makedirs(out_dir, exist_ok=True)
    for name, fn1, fn2 in PRODUCTS:
        prs = Presentation()
        prs.slide_width = SW
        prs.slide_height = SH
        fn1(prs)
        fn2(prs)
        path = os.path.join(out_dir, f'{name}_产品介绍.pptx')
        prs.save(path)
        print(f'已生成: {path}')
    print(f'\n全部完成，共生成 {len(PRODUCTS)} 个PPT文件')


if __name__ == '__main__':
    main()
