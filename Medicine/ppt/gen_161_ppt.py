"""GenSci161 产品介绍 PPT 生成脚本 - 子宫内膜异位症(EM) 抗IL-1α/β"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ppt_common import *

IC = os.path.join(ICONS, '')


def build_slide1(prs):
    """Slide 1: 临床未满足需求 + 作用原理"""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, 'GenSci161：双靶向IL-1α/β全人源抗体治疗EM')
    bottom_bar(s)
    sep_line(s)

    # ========== 左栏：临床未满足需求 ==========
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)

    metrics = [
        ('1.9亿', '全球育龄期\n女性患EM'),
        ('3千万', '中国\n受影响女性'),
        ('40%', 'NMPP对激素\n治疗不应答'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        y = 1400000
        tb(s, x, y, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, y + 350000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)

    cards_left = [
        (IC + 'g142_Graphic_30.png', '激素类药物局限',
         '现有药物均为激素类，MoA相似，'
         '对NMPP和疾病进展无明显效果'),
        (IC + 'bp11_图形_23.png', '停药高复发',
         '停药后12个月内25%-34%复发，'
         '巧囊术后2年复发率27%'),
        (IC + 'bp11_图形_11.png', '诊断严重延迟',
         '因症状不典型和缺乏无创诊断手段，'
         '存在4-13年诊断延迟'),
        (IC + 'bp11_图形_17.png', '低雌副作用',
         'GnRH类似物导致骨密度下降、潮热等，'
         '限制长期应用'),
    ]
    for i, (icon, title, desc) in enumerate(cards_left):
        y = 2250000 + i * 620000
        icon_card(s, LX + 100000, y, LW - 200000, 550000,
                  icon, title, desc)

    # ========== 右栏：作用原理与产品优势 ==========
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)

    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    moa_text = ('GenSci161是全人源IgG1抗体，同时靶向IL-1α和IL-1β。'
                'IL-1通路是炎症上游"启动因子"，双靶向策略实现更充分的'
                '炎症抑制。相比竞品鲁吉珠单抗(Lutikizumab)，'
                'GenSci161活性更优、半衰期更长（预估38天）。')
    tb(s, RX + 200000, 1450000, RW - 400000, 800000,
       moa_text, sz=11, color=NAVY)

    cards_right = [
        (IC + 'g142_Graphic_11.png', '双靶向IL-1α/β',
         '同时阻断IL-1α和IL-1β，比单靶向抗体炎症抑制更充分'),
        (IC + 'bp11_图形_23.png', '活性更优',
         '相比竞品鲁吉珠单抗，结合活性和中和活性均更优'),
        (IC + 'bp11_图形_11.png', '半衰期更长',
         '预估半衰期38天，给药间隔Q8W，患者依从性好'),
        (IC + 'g142_Picture_2.png', '防治控一体',
         '结合EM无创早诊断技术，突破现有临床路径'),
    ]
    for i, (icon, title, desc) in enumerate(cards_right):
        y = 2500000 + i * 620000
        icon_card(s, RX + 100000, y, RW - 200000, 550000,
                  icon, title, desc)

    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：GenSci161路演资料(Dec.2025)；ACOG/ESHRE EM诊治指南',
       sz=7, color=GRAY)
    return s


def build_slide2(prs):
    """Slide 2: 竞争格局 + 销售预测"""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, 'GenSci161：竞争格局与销售预测')
    bottom_bar(s)
    sep_line(s)

    # ========== 左栏：竞争格局 ==========
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)

    tbl_data = [
        ['对比维度', '激素类(SOC)', 'Lutikizumab', 'GenSci161'],
        ['靶点', '性腺轴', 'IL-1α/β', 'IL-1α/β'],
        ['抗体类型', '—', '人源化IgG4', '全人源IgG1'],
        ['NMPP疗效', '40%不应答', '待验证', '有望改善'],
        ['半衰期', '—', '约14天', '预估38天(Q8W)'],
        ['活性对比', '—', '基准', '结合/中和活性更优'],
        ['安全性', '低雌副作用', '待验证', '非激素，长期可管理'],
    ]
    rows, cols = len(tbl_data), len(tbl_data[0])
    tbl_shape = s.shapes.add_table(
        rows, cols, Emu(LX + 50000), Emu(1400000),
        Emu(LW - 100000), Emu(3200000))
    table = tbl_shape.table
    table.columns[0].width = Emu(1100000)
    table.columns[1].width = Emu(1300000)
    table.columns[2].width = Emu(1300000)
    table.columns[3].width = Emu(1600000)
    fill_table(table, tbl_data)
    for ri in range(1, rows):
        cell = table.cell(ri, 3)
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.bold = True
                r.font.color.rgb = RED

    # 临床开发时间线
    section_box(s, LX, 4800000, LW, 340000, '临床开发计划', 14)
    timeline_bar(s, LX, 5250000, [
        ('101 SAD', '2025.H2\n首例给药'),
        ('102 MAD', '2026\n多次给药'),
        ('EM-103 PoC', '2027-2028\n概念验证'),
        ('IIb/III MRCT', '2029-2033\n关键注册'),
    ])
    tb(s, LX + 80000, 5950000, 5000000, 250000,
       '预计总投入约$50Mn（中国+美国双报策略）',
       sz=9, bold=True, color=NAVY)

    # ========== 右栏：销售预测 ==========
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '销售预测', 16)
    tb(s, RX + 100000, 1350000, RW - 200000, 300000,
       'GenSci161 EM适应症净销售收入预估（单位：亿元）',
       sz=13, bold=True, color=BLACK)

    add_chart(s, RX + 100000, 1700000, RW - 200000, 3500000,
              ['Y1','Y2','Y3','Y4','Y5','Y6','Y7','Y8','Y9','Y10'],
              (0.5, 1.8, 4.0, 7.5, 12.0, 18.0, 25.0, 32.0, 38.0, 42.0))

    kpi_items = [
        'IRR：30.3% | NPV(10%)：29.67亿元',
        '投资回收期：3.3年（自上市起算）',
        '中国市场NPV：1.85亿 | 美国市场NPV：27.82亿',
        '生产成本：256.20元/支 | 管理费用占比5%',
    ]
    for i, item in enumerate(kpi_items):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000,
           f'• {item}', sz=9, color=TEXT_BLUE)

    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：GenSci161路演资料(Dec.2025)；公司内部财务评估',
       sz=7, color=GRAY)
    return s


def main():
    prs = new_prs()
    build_slide1(prs)
    build_slide2(prs)
    out = 'GenSci161_产品介绍_DataRoom.pptx'
    prs.save(out)
    print(f'PPT已生成: {out}')


if __name__ == '__main__':
    main()
