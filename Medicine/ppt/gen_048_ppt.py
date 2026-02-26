"""GenSci048 产品介绍 PPT 生成脚本 - 子宫内膜异位症(EM)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ppt_common import *

IC = os.path.join(ICONS, '')  # icons路径前缀


def build_slide1(prs):
    """Slide 1: 临床未满足需求 + 作用原理"""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, 'GenSci048：子宫内膜异位症（EM）非激素突破性疗法')
    bottom_bar(s)
    sep_line(s)

    # ========== 左栏：临床未满足需求 ==========
    LX, LW = 350000, 5400000
    section_box(s, LX, 900000, LW, 380000, '临床未满足需求', 16)

    # 流行病学大数字
    metrics = [
        ('1.9亿', '全球育龄期\n女性患EM'),
        ('3千万', '中国\n受影响女性'),
        ('4-13年', '平均\n诊断延迟'),
    ]
    for i, (num, label) in enumerate(metrics):
        x = LX + 100000 + i * 1800000
        y = 1400000
        tb(s, x, y, 1600000, 350000, num,
           sz=24, bold=True, color=RED, align=PP_ALIGN.CENTER)
        tb(s, x, y + 350000, 1600000, 350000, label,
           sz=10, color=TEXT_BLUE, align=PP_ALIGN.CENTER)

    # 四个未满足需求要点
    cards_left = [
        (IC + 'g142_Graphic_30.png', '激素类药物局限',
         '现有药物均为激素类，MoA相似，不良反应相似，'
         '难以实现长期管理'),
        (IC + 'bp11_图形_23.png', 'NMPP应答差',
         '约40%非经期慢性盆腔痛(NMPP)对激素治疗不应答，'
         '中枢敏化疼痛缓解不明显'),
        (IC + 'bp11_图形_11.png', '停药高复发',
         '停药后12个月内25%-34%复发，'
         '巧囊术后2年复发率27%'),
        (IC + 'bp11_图形_17.png', '青少年治疗空白',
         '缺乏预防和早期干预手段，'
         '约20%人群对激素有禁忌'),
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
    moa_text = ('GenSci048（伏欣奇拜单抗/Firsekibart）是抗人IL-1β全人源'
                'IgG4单克隆抗体。IL-1β是炎症反应核心调节因子，可诱导TNF、'
                'IL-6、VEGF、MMP等促炎介质释放。GenSci048特异性阻断'
                'IL-1β与受体IL-1R结合，从源头抑制EM慢性炎症级联反应。')
    tb(s, RX + 200000, 1450000, RW - 400000, 800000,
       moa_text, sz=11, color=NAVY)

    # 四大产品优势
    cards_right = [
        (IC + 'g142_Graphic_11.png', '非激素机制',
         '全球首个非激素类EM治疗药物，开启EM治疗新时代'),
        (IC + 'bp11_图形_23.png', '临床前验证',
         '小鼠EM模型中有效改善移植内膜生长、疼痛和纤维化'),
        (IC + 'bp11_图形_11.png', '已获批上市',
         '2025年6月已获批痛风性关节炎适应症，安全性数据充分'),
        (IC + 'g142_Picture_2.png', '广泛适用',
         '覆盖激素禁忌/不耐受人群，有望实现长期安全管理'),
    ]
    for i, (icon, title, desc) in enumerate(cards_right):
        y = 2500000 + i * 620000
        icon_card(s, RX + 100000, y, RW - 200000, 550000,
                  icon, title, desc)

    # 底部参考文献
    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：GenSci048路演资料(Dec.2025)；ACOG/ESHRE EM诊治指南',
       sz=7, color=GRAY)
    return s


def build_slide2(prs):
    """Slide 2: 竞争格局 + 销售预测"""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, 'GenSci048：竞争格局与销售预测')
    bottom_bar(s)
    sep_line(s)

    # ========== 左栏：竞争格局 ==========
    LX, LW = 300000, 5500000
    section_box(s, LX, 900000, LW, 380000, '竞争格局', 16)

    tbl_data = [
        ['对比维度', '现有激素类(SOC)', 'GenSci048(抗IL-1β)'],
        ['作用机制', '抑制性腺轴/排卵', '靶向IL-1β炎症通路'],
        ['NMPP疗效', '约40%不应答', '直接抗炎，有望改善'],
        ['长期安全性', '骨密度下降/潮热等', '非激素，长期可管理'],
        ['适用人群', '激素禁忌者无选择', '覆盖全部EM患者'],
        ['复发控制', '停药后高复发', '有望降低复发率'],
        ['创新性', '数十年老药', '全球首个非激素EM疗法'],
    ]
    rows, cols = len(tbl_data), len(tbl_data[0])
    tbl_shape = s.shapes.add_table(
        rows, cols, Emu(LX + 50000), Emu(1400000),
        Emu(LW - 100000), Emu(3200000))
    table = tbl_shape.table
    table.columns[0].width = Emu(1300000)
    table.columns[1].width = Emu(1900000)
    table.columns[2].width = Emu(2100000)
    fill_table(table, tbl_data)
    # GenSci048列高亮
    for ri in range(1, rows):
        cell = table.cell(ri, 2)
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.bold = True
                r.font.color.rgb = RED

    # 临床开发时间线
    section_box(s, LX, 4800000, LW, 340000, '临床开发计划', 14)
    timeline_bar(s, LX, 5250000, [
        ('IIa PoC', '2026.12\nW24期中分析'),
        ('IIb', '剂量探索\nN=300'),
        ('III期', '关键注册\nN=558'),
        ('NDA', '中国申报'),
    ])
    tb(s, LX + 80000, 5950000, 5000000, 250000,
       'EM适应症计划至2027年底投入约$7Mn',
       sz=9, bold=True, color=NAVY)

    # ========== 右栏：销售预测 ==========
    RX, RW = 6150000, 5700000
    section_box(s, RX, 900000, RW, 380000, '销售预测', 16)
    tb(s, RX + 100000, 1350000, RW - 200000, 300000,
       'GenSci048 EM适应症净销售收入预估（单位：亿元）',
       sz=14, bold=True, color=BLACK)

    add_chart(s, RX + 100000, 1700000, RW - 200000, 3500000,
              ['Y1','Y2','Y3','Y4','Y5','Y6','Y7','Y8','Y9','Y10'],
              (0.3, 0.8, 1.5, 2.5, 3.8, 5.0, 6.5, 8.0, 9.5, 10.5))

    # 关键指标
    kpi_items = [
        '亚组人群 IRR：15.1% | NPV(10%)：1.21亿',
        '广泛人群 IRR：17.8% | NPV(10%)：3.20亿',
        '生产成本：212元/支（200mg水剂西林瓶）',
        '管理费用占比：5%',
    ]
    for i, item in enumerate(kpi_items):
        tb(s, RX + 100000, 5350000 + i * 280000,
           RW - 200000, 250000,
           f'• {item}', sz=9, color=TEXT_BLUE)

    tb(s, 300000, 6500000, 11500000, 200000,
       '数据来源：GenSci048路演资料(Dec.2025)；公司内部财务评估',
       sz=7, color=GRAY)
    return s


def main():
    prs = new_prs()
    build_slide1(prs)
    build_slide2(prs)
    out = 'GenSci048_产品介绍_DataRoom.pptx'
    prs.save(out)
    print(f'PPT已生成: {out}')


if __name__ == '__main__':
    main()
