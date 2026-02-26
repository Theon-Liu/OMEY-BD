"""金妍迪科BP PPT 第5-8页优化脚本"""
import os
from copy import deepcopy
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

from ppt_common import (
    _run, tb, multi_tb, title_bar, bottom_bar, section_box,
    fill_table, add_chart, timeline_bar,
    BLACK, DARK_BLUE, BRAND_BLUE, TEXT_BLUE, WHITE, RED,
    GRAY, LIGHT_BG, NAVY, FONT_CN, FONT_EN, SW, SH,
)

SRC = 'ref/task0225_4/金妍迪科BP初版20260225v1.pptx'
OUT = 'ref/task0225_4/金妍迪科BP_v2_optimized.pptx'
IMG_DIR = 'ref/task0225_4/images'


def clear_slide(slide):
    """清除幻灯片上所有元素"""
    sp_list = list(slide.shapes)
    for sp in sp_list:
        slide.shapes._spTree.remove(sp._element)


def img_path(name):
    return os.path.join(IMG_DIR, name)


def era_card(slide, l, t, w, h, title, period, lines):
    """时代卡片：蓝色标题头 + 白底内容"""
    from pptx.enum.text import MSO_ANCHOR
    # 标题头
    hdr_h = 340000
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                               Emu(l), Emu(t), Emu(w), Emu(hdr_h))
    s.fill.solid()
    s.fill.fore_color.rgb = BRAND_BLUE
    s.line.fill.background()
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _run(p, title, 11, True, WHITE)
    # 时间段
    tb(slide, l, t + hdr_h + 20000, w, 220000,
       period, sz=9, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    # 内容行
    multi_tb(slide, l + 60000, t + hdr_h + 240000, w - 120000,
             h - hdr_h - 260000, lines, sz=9, color=TEXT_BLUE)


def build_slide5(slide):
    """Slide 5: 自免领域（Humira药王）"""
    title_bar(slide, '自免领域：非激素类靶向治疗颠覆自免领域，成就Humira药王神话')
    bottom_bar(slide)
    # --- 3个时代卡片 ---
    card_y = 900000
    card_w = 3500000
    card_h = 1800000
    gap = 180000
    x0 = 300000
    era_card(slide, x0, card_y, card_w, card_h,
             '① 起点阶段', '1970s — 1990s',
             ['激素 + 传统DMARDs', '控制症状为主',
              '无法阻止关节结构破坏', '长期副作用成为常态'])
    era_card(slide, x0 + card_w + gap, card_y, card_w, card_h,
             '② TNF-α 靶向时代', '1998 — 2015',
             ['Humira / Enbrel / Remicade',
              '特异性阻断炎症因子',
              'Blockbuster级别药物诞生',
              '开创生物制剂治疗范式'])
    era_card(slide, x0 + (card_w + gap) * 2, card_y, card_w, card_h,
             '③ 靶向多样化 & JAK', '2012 — 2020',
             ['IL-17 / IL-23 / JAK抑制剂',
              '口服小分子化趋势',
              '适应症扩展至皮肤/肠道',
              '个性化治疗成为可能'])
    # --- 关键事件时间线 ---
    tl_y = 2800000
    timeline_bar(slide, 200000, tl_y, [
        ('1998 Remicade', '首个TNF-α\n单抗获批'),
        ('2002 Humira', '全人源单抗\n皮下注射'),
        ('2013 AbbVie分拆', '专注免疫学\n独立上市'),
        ('2016 峰值$184亿', 'Humira\n全球销售巅峰'),
        ('2023 生物类似药', '专利到期\n竞争加剧'),
    ])
    # --- Humira 销售柱状图 ---
    cats = ['03','05','07','09','11','13','15','17','19','21','23']
    vals = [1.4, 3.5, 5.0, 6.5, 9.3, 11.0, 14.0, 18.4, 19.2, 20.7, 14.4]
    add_chart(slide, 300000, 3550000, 6800000, 2900000,
              cats, vals, 'Humira全球销售额(十亿美元)')
    # --- 企业图片（催生企业） ---
    tb(slide, 7500000, 3550000, 2000000, 300000,
       '催生全球巨头企业', sz=12, bold=True, color=NAVY)
    slide.shapes.add_picture(
        img_path('slide5_图片 15.png'),
        Emu(7500000), Emu(3900000), Emu(1800000), Emu(750000))
    slide.shapes.add_picture(
        img_path('slide5_图片 18.png'),
        Emu(7500000), Emu(4750000), Emu(2200000), Emu(700000))
    # --- Humira销售图（原图） ---
    slide.shapes.add_picture(
        img_path('slide5_图片 13.png'),
        Emu(7500000), Emu(5550000), Emu(4000000), Emu(1000000))


def build_slide6(slide):
    """Slide 6: 肿瘤领域（O药K药）"""
    title_bar(slide, '肿瘤领域：肿瘤免疫治疗颠覆化药，成就O药K药及Merck、BMS')
    bottom_bar(slide)
    # --- 3个时代卡片 ---
    card_y = 900000
    card_w = 3500000
    card_h = 1800000
    gap = 180000
    x0 = 300000
    era_card(slide, x0, card_y, card_w, card_h,
             '① 化疗时代', '1970s — 2000',
             ['细胞毒性药物为主',
              '杀伤快速增殖细胞',
              '化疗占肿瘤治疗>80%',
              'Cisplatin/紫杉醇等'])
    era_card(slide, x0 + card_w + gap, card_y, card_w, card_h,
             '② 靶向治疗时代', '2001 — 2013',
             ['单克隆抗体 / TKI',
              '针对特定分子靶点',
              'Roche/Genentech崛起',
              'Herceptin/Avastin等'])
    era_card(slide, x0 + (card_w + gap) * 2, card_y, card_w, card_h,
             '③ 免疫治疗时代', '2014 — 至今',
             ['PD-1/PD-L1 免疫检查点',
              '重新激活T细胞抗肿瘤',
              'Merck/BMS双雄崛起',
              '改变肿瘤治疗格局'])
    # --- O药K药销售图（原图复用） ---
    tb(slide, 300000, 2800000, 3000000, 300000,
       'O药K药全球销售额趋势', sz=12, bold=True, color=NAVY)
    slide.shapes.add_picture(
        img_path('slide6_图片 24.png'),
        Emu(300000), Emu(3100000), Emu(6800000), Emu(2200000))
    # --- 催生企业 ---
    tb(slide, 7500000, 2800000, 2000000, 300000,
       '催生全球巨头企业', sz=12, bold=True, color=NAVY)
    slide.shapes.add_picture(
        img_path('slide6_图片 22.png'),
        Emu(7500000), Emu(3150000), Emu(1300000), Emu(530000))
    slide.shapes.add_picture(
        img_path('slide6_图片 21.png'),
        Emu(8900000), Emu(3150000), Emu(1400000), Emu(420000))
    slide.shapes.add_picture(
        img_path('slide6_图片 20.png'),
        Emu(7500000), Emu(3750000), Emu(1600000), Emu(330000))
    # --- 各时代代表药物销售图 ---
    slide.shapes.add_picture(
        img_path('slide6_图片 9.png'),
        Emu(300000), Emu(5400000), Emu(3500000), Emu(1100000))
    slide.shapes.add_picture(
        img_path('slide6_图片 12.png'),
        Emu(4000000), Emu(5400000), Emu(3600000), Emu(1100000))
    slide.shapes.add_picture(
        img_path('slide6_图片 17.png'),
        Emu(7800000), Emu(5400000), Emu(3500000), Emu(1100000))


def build_slide7(slide):
    """Slide 7: 两领域共性总结"""
    title_bar(slide, '肿瘤及自免领域共性：从上游通路找到靶标，从疾病样本发现异常表达')
    bottom_bar(slide)
    from pptx.enum.text import MSO_ANCHOR
    # --- 左栏：TNF/阿达木单抗 ---
    col_w = 5200000
    col_x1 = 300000
    col_x2 = 6200000
    col_y = 950000
    # 左栏标题
    section_box(slide, col_x1, col_y, col_w, 350000,
                '① TNF / 阿达木单抗发现历程', sz=13)
    # 左栏内容 - 4个阶段标签
    stages_l = [
        ('发现', '1975-1984 TNF因子发现',
         '发现肿瘤坏死因子，最初用于抗肿瘤研究'),
        ('洞察', '抗肿瘤→炎症调控',
         'TNF在RA患者关节液中高表达，转向自免'),
        ('药物', '1998 Remicade / 2002 Humira',
         '嵌合→全人源单抗，皮下注射革命'),
        ('颠覆', '阻断上游损伤通路',
         '从控制症状到阻断疾病根源'),
    ]
    for i, (tag, title, desc) in enumerate(stages_l):
        sy = col_y + 420000 + i * 520000
        section_box(slide, col_x1, sy, 650000, 280000, tag, sz=10)
        tb(slide, col_x1 + 720000, sy, col_w - 750000, 280000,
           title, sz=10, bold=True, color=NAVY)
        tb(slide, col_x1 + 720000, sy + 250000, col_w - 750000, 230000,
           desc, sz=9, color=TEXT_BLUE)
    # --- 中间竖线 ---
    sep = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        Emu(5850000), Emu(950000), Emu(18000), Emu(2500000))
    sep.fill.solid()
    sep.fill.fore_color.rgb = LIGHT_BG
    sep.line.fill.background()
    # --- 右栏：PD-1 ---
    section_box(slide, col_x2, col_y, col_w, 350000,
                '② PD-1 单抗发现历程', sz=13)
    stages_r = [
        ('发现', '1992 本庶佑发现PD-1',
         '日本科学家发现T细胞程序性死亡受体'),
        ('洞察', '肿瘤逃逸机制',
         '肿瘤利用PD-L1抑制T细胞，实现免疫逃逸'),
        ('药物', '2014 O药K药获批',
         'Nivolumab/Pembrolizumab开创免疫治疗'),
        ('颠覆', '长期生存平台',
         '从化疗数月生存到免疫治疗长期缓解'),
    ]
    for i, (tag, title, desc) in enumerate(stages_r):
        sy = col_y + 420000 + i * 520000
        section_box(slide, col_x2, sy, 650000, 280000, tag, sz=10)
        tb(slide, col_x2 + 720000, sy, col_w - 750000, 280000,
           title, sz=10, bold=True, color=NAVY)
        tb(slide, col_x2 + 720000, sy + 250000, col_w - 750000, 230000,
           desc, sz=9, color=TEXT_BLUE)
    # --- 底部共性总结框 ---
    box_y = 3600000
    box_h = 3000000
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
        Emu(300000), Emu(box_y), Emu(11400000), Emu(box_h))
    s.fill.solid()
    s.fill.fore_color.rgb = LIGHT_BG
    s.line.fill.background()
    tb(slide, 500000, box_y + 80000, 3000000, 300000,
       '共性发现总结', sz=14, bold=True, color=NAVY)
    summary_lines = [
        ('发现机制：', '找到疾病上游关键节点 + 从疾病样本中发现异常高表达'),
        ('治疗效果：', '解决未被满足的临床需求'),
        ('行业影响：', '重写治疗指南，开创全新治疗范式'),
        ('商业价值：', '催生百亿美元级Blockbuster药物和全球巨头企业'),
    ]
    for i, (label, content) in enumerate(summary_lines):
        ly = box_y + 400000 + i * 580000
        # 红色标签
        section_box(slide, 500000, ly, 1400000, 280000, label, sz=10)
        # 内容
        tb(slide, 2000000, ly, 9500000, 280000,
           content, sz=11, color=TEXT_BLUE)
        # 补充说明
        if i == 0:
            tb(slide, 2000000, ly + 280000, 9500000, 250000,
               'TNF → 关节液高表达；PD-1 → 肿瘤微环境高表达',
               sz=9, color=GRAY)


def _build_s8_column(slide, x, y, w, h, title, title_color, milestones, footer):
    """Slide8 单列时间线：标题 + 里程碑列表 + 底部总结"""
    from pptx.enum.text import MSO_ANCHOR
    # 列标题
    hdr_h = 350000
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                               Emu(x), Emu(y), Emu(w), Emu(hdr_h))
    s.fill.solid()
    s.fill.fore_color.rgb = title_color
    s.line.fill.background()
    tf = s.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _run(p, title, 13, True, WHITE)
    # 里程碑
    for i, (year, desc) in enumerate(milestones):
        my = y + hdr_h + 80000 + i * 520000
        # 年份圆点
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL,
            Emu(x + 100000), Emu(my + 60000), Emu(120000), Emu(120000))
        dot.fill.solid()
        dot.fill.fore_color.rgb = title_color
        dot.line.fill.background()
        # 年份
        tb(slide, x + 280000, my, 800000, 250000,
           year, sz=10, bold=True, color=NAVY)
        # 描述
        tb(slide, x + 1050000, my, w - 1150000, 250000,
           desc, sz=9, color=TEXT_BLUE)
        # 竖线连接
        if i < len(milestones) - 1:
            ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                Emu(x + 150000), Emu(my + 200000),
                Emu(20000), Emu(380000))
            ln.fill.solid()
            ln.fill.fore_color.rgb = LIGHT_BG
            ln.line.fill.background()
    # 底部总结
    fy = y + h - 350000
    tb(slide, x + 60000, fy, w - 120000, 300000,
       footer, sz=9, bold=True, color=title_color, align=PP_ALIGN.CENTER)


def build_slide8(slide):
    """Slide 8: 女性健康"恐龙分子" """
    title_bar(slide, '女性健康领域：多数药物为"恐龙分子"，缺乏真正机制发现和新时代药物')
    bottom_bar(slide)
    from pptx.enum.text import MSO_ANCHOR
    # --- 3列时间线 ---
    col_w = 3500000
    gap = 180000
    x0 = 300000
    col_y = 900000
    col_h = 4200000
    # 列1：孕激素
    _build_s8_column(slide, x0, col_y, col_w, col_h,
        '孕激素', BRAND_BLUE, [
            ('1934', '首次注射用孕酮'),
            ('1960s', '口服避孕药问世'),
            ('1992', '中国批准黄体酮胶囊'),
            ('2007', '阴道凝胶剂型'),
            ('2024', '水溶性孕酮（改良剂型）'),
        ], '90年来仅改良剂型，无机制创新')
    # 列2：雌激素
    _build_s8_column(slide, x0 + col_w + gap, col_y, col_w, col_h,
        '雌激素', BRAND_BLUE, [
            ('1929', '首次纯化雌酮'),
            ('1942', 'FDA批准Premarin'),
            ('1975', '发现子宫内膜癌风险'),
            ('2002', 'WHI研究终止激素替代'),
            ('2018', 'Bijuva（雌孕复合）'),
        ], '近百年来仅调整剂量和配方')
    # 列3：NK3R（新时代，红色标题突出）
    _build_s8_column(slide, x0 + (col_w + gap) * 2, col_y, col_w, col_h,
        'NK3R（新时代）', RED, [
            ('1990s', 'NKB/NK3R通路发现'),
            ('2015', '首个2a期临床'),
            ('2019', 'III期临床启动'),
            ('2023', 'FDA批准Veozah'),
            ('2024', '双靶NK3R III期'),
        ], '真正的机制创新：从上游通路发现新靶标')
    # --- 底部核心洞察框（红色左边框） ---
    ins_y = 5200000
    # 红色左边框
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        Emu(300000), Emu(ins_y), Emu(60000), Emu(1200000))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RED
    bar.line.fill.background()
    # 洞察内容
    multi_tb(slide, 500000, ins_y + 50000, 11000000, 1100000, [
        ('核心洞察', 13, True, RED),
        '孕激素和雌激素90+年未出现机制创新，仅在剂型和剂量上改良',
        'NK3R代表从上游神经内分泌通路发现新靶标的范式转变',
        '这与TNF-α和PD-1的发现逻辑完全一致：找到上游关键节点',
    ], sz=10, color=TEXT_BLUE)


def main():
    prs = Presentation(SRC)
    slides = prs.slides
    # slides 5-8 are index 4-7
    for idx, builder in [(4, build_slide5), (5, build_slide6),
                         (6, build_slide7), (7, build_slide8)]:
        clear_slide(slides[idx])
        builder(slides[idx])
    prs.save(OUT)
    print(f'Saved: {OUT}')


if __name__ == '__main__':
    main()
