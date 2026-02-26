"""GenSci074 产品介绍 PPT 生成脚本 - 更年期血管舒缩症状(VMS)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ppt_common import *

IC = os.path.join(ICONS, '')


def build_slide1(prs):
    """Slide 1: 临床未满足需求 + 作用原理"""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, 'GenSci074：更年期VMS同类最佳NK3R拮抗剂')
    bottom_bar(s)
    sep_line(s)

    # ========== 左栏：临床未满足需求 ==========
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)

    metrics = [
        ('8亿', '全球\n更年期女性'),
        ('240万', '乳腺癌内分泌\n治疗患者可获益'),
        ('≥20亿$', '潜在\n市场规模'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        y = 1400000
        tb(s, x, y, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, y + 350000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)

    # 四个竞品痛点
    cards_left = [
        (IC + 'g142_Graphic_30.png', 'Veozah肝毒性',
         'FDA黑框警告，需常规肝功能监测，限制长期使用'),
        (IC + 'bp11_图形_23.png', 'Lynkuet神经副作用',
         '存在嗜睡、困倦和癫痫发作风险，'
         '影响驾驶和机械操作能力'),
        (IC + 'bp11_图形_11.png', 'Veozah疗效有限',
         '中国人群中重度潮热频率下降-0.55次/天(P>0.05)，'
         '未达统计学显著'),
        (IC + 'bp11_图形_17.png', '给药方案单一',
         'Lynkuet仅支持每日一次固定剂量，'
         '无法适配患者个体需求'),
    ]
    for i, (icon, title, desc) in enumerate(cards_left):
        y = 2250000 + i * 620000
        icon_card(s, LX + 100000, y, LW - 200000, 550000,
                  icon, title, desc)

    # ========== 右栏：作用原理与产品优势 ==========
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '作用原理与产品优势', 16)

    # MOA 说明框
    moa_bg = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(RX + 100000), Emu(1400000), Emu(RW - 200000), Emu(900000))
    moa_bg.fill.solid()
    moa_bg.fill.fore_color.rgb = LIGHT_BG
    moa_bg.line.fill.background()
    moa_text = ('GenSci074是新一代NK3受体(NK3R)拮抗剂，通过选择性阻断'
                '下丘脑KNDy神经元的NK3R信号通路，抑制异常激活的GnRH脉冲，'
                '从而减少更年期血管舒缩症状(VMS/潮热)的发生频率和严重程度。'
                'II期临床已取得阳性结果。')
    tb(s, RX + 200000, 1450000, RW - 400000, 800000,
       moa_text, sz=11, color=NAVY)

    # 四大产品优势
    cards_right = [
        (IC + 'g142_Graphic_11.png', '疗效更卓越',
         'Week12中重度潮热频率下降-82.3%，'
         '显著优于Veozah(-62.8%)和Lynkuet(-66.3%)'),
        (IC + 'bp11_图形_11.png', '肝毒性更低',
         '未发现肝毒性信号，有望无需黑框警告和常规肝功监测'),
        (IC + 'bp11_图形_23.png', '无NK1R副作用',
         '无嗜睡/困倦/癫痫风险，不影响驾驶和日常活动'),
        (IC + 'g142_Picture_2.png', '给药更灵活',
         '支持BID或QD两种方案，适配患者个体需求'),
    ]
    for i, (icon, title, desc) in enumerate(cards_right):
        y = 2500000 + i * 620000
        icon_card(s, RX + 100000, y, RW - 200000, 550000,
                  icon, title, desc)

    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：GenSci074路演资料(Jan.2026)；Veozah/Lynkuet FDA标签',
       sz=7, color=GRAY)
    return s


def build_slide2(prs):
    """Slide 2: 竞争格局 + 销售预测"""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, 'GenSci074：竞争格局与销售预测')
    bottom_bar(s)
    sep_line(s)

    # ========== 左栏：竞争格局 ==========
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局（疗效对比）', 16)

    tbl_data = [
        ['指标', 'GenSci074', 'Veozah', 'Lynkuet'],
        ['Wk4潮热↓', '-52.4%(BID)', '-52.8%', '-56.9%'],
        ['Wk12潮热↓', '-82.3%', '-62.8%', '-66.3%'],
        ['中国VMS↓', '-1.4(P<0.05)', '-0.55(ns)', '未启动III期'],
        ['肝毒性', '未发现信号', 'FDA黑框警告', '—'],
        ['NK1R副作用', '无', '—', '嗜睡/癫痫风险'],
        ['给药方案', 'BID或QD', 'QD', 'QD固定'],
    ]
    rows, cols = len(tbl_data), len(tbl_data[0])
    tbl_shape = s.shapes.add_table(
        rows, cols, Emu(LX + 50000), Emu(1400000),
        Emu(LW - 100000), Emu(3200000))
    table = tbl_shape.table
    table.columns[0].width = Emu(1200000)
    table.columns[1].width = Emu(1500000)
    table.columns[2].width = Emu(1300000)
    table.columns[3].width = Emu(1300000)
    fill_table(table, tbl_data)
    # GenSci074列高亮
    for ri in range(1, rows):
        cell = table.cell(ri, 1)
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.bold = True
                r.font.color.rgb = RED

    # 临床开发时间线
    section_box(s, LX, 4800000, LW, 340000, '临床开发计划', 14)
    timeline_bar(s, LX, 5250000, [
        ('II期CSR', '2025.Q3'),
        ('III期启动', '2026.Q2\nMRCT首例入组'),
        ('Wk12数据', '2027.Q4\n关键顶线'),
        ('NDA获批', '2029-2030\nFDA/EMA/CDE'),
    ])
    tb(s, LX + 80000, 5950000, 5000000, 250000,
       '预计获得1000+受试者关键疗效与安全性数据',
       sz=9, bold=True, color=NAVY)

    # ========== 右栏：销售预测 ==========
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '销售预测', 16)
    tb(s, RX + 100000, 1350000, RW - 200000, 300000,
       'GenSci074 VMS适应症全球净销售收入预估（单位：亿美元）',
       sz=13, bold=True, color=BLACK)

    add_chart(s, RX + 100000, 1700000, RW - 200000, 3500000,
              ['Y1','Y2','Y3','Y4','Y5','Y6','Y7','Y8','Y9','Y10'],
              (0.5, 1.5, 3.0, 5.0, 7.5, 10.0, 13.0, 16.0, 18.5, 20.0))

    kpi_items = [
        '全球更年期VMS市场规模：≥20亿美元',
        'II期中国人群4项主要终点全面获益',
        'Week12疗效显著优于Veozah和Lynkuet',
        '乳腺癌内分泌治疗VMS：额外240万患者',
    ]
    for i, item in enumerate(kpi_items):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000,
           f'• {item}', sz=9, color=TEXT_BLUE)

    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：GenSci074路演资料(Jan.2026)；公司内部财务评估',
       sz=7, color=GRAY)
    return s


def main():
    prs = new_prs()
    build_slide1(prs)
    build_slide2(prs)
    out = 'GenSci074_产品介绍_DataRoom.pptx'
    prs.save(out)
    print(f'PPT已生成: {out}')


if __name__ == '__main__':
    main()
