"""只生成第5页 - 自免领域（Humira药王）- 单页PPT"""
import os
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from ppt_common import (
    _run, tb, multi_tb, title_bar, bottom_bar, section_box,
    BRAND_BLUE, TEXT_BLUE, WHITE, RED,
    GRAY, LIGHT_BG, NAVY, DARK_BLUE, BLACK, SW, SH,
)

OUT = 'ref/task0225_4/slide5_only.pptx'
IMG_DIR = 'ref/task0225_4/images'
CHART_PNG = 'ref/task0225_4/images/humira_combo_chart.png'

# 图表常量
YEARS = ['03','04','05','06','07','08','09','10',
         '11','12','13','14','15','16','17','18',
         '19','20','21','22','23','24']
SALES = [3,6,8,13,18,25,31,46,
         66,93,104,129,140,161,184,199,
         197,198,207,212,144,110]
MCAP  = [750,780,800,850,900,500,650,800,
         850,900,900,1000,1100,1200,1500,1700,
         1800,1900,2100,2800,2600,3100]
# 关键事件：(年份索引, 标注文本, 标注框放置在上方的y偏移)
EVENTS = [
    (0,  '1998 Remicade获批\n首个TNF-α单抗',        -120, 0),
    (3,  '2002 Humira获批\n全人源单抗·皮下注射',     -120, 0),
    (10, '2013 AbbVie分拆\n专注免疫学·独立上市',     -100, 0),
    (13, '2016 峰值$184亿\nHumira全球销售巅峰',      -100, 0),
    (20, '2023 生物类似药\n专利到期·竞争加剧',       -100, 0),
]


def img_path(name):
    return os.path.join(IMG_DIR, name)


def _load_fonts():
    try:
        return (ImageFont.truetype('msyh.ttc', 13),
                ImageFont.truetype('msyh.ttc', 11),
                ImageFont.truetype('msyhbd.ttc', 16),
                ImageFont.truetype('msyhbd.ttc', 12))
    except Exception:
        f = ImageFont.load_default()
        return f, f, f, f


def _bar_center_x(idx, pad_l, step, bar_w):
    """第idx根柱子的中心x坐标"""
    return pad_l + idx * step + 2 + bar_w // 2


def _bar_top_y(val, pad_t, plot_h, max_val):
    """柱子顶部y坐标"""
    return pad_t + plot_h - int(plot_h * val / max_val)


def draw_combo_chart():
    """Pillow绘制: 柱状(销售额) + 折线(市值) + 关键事件标注框+箭头"""
    W, H = 1600, 900
    PAD_L, PAD_R, PAD_T, PAD_B = 60, 80, 180, 70
    img = Image.new('RGB', (W, H), '#FFFFFF')
    draw = ImageDraw.Draw(img)
    font, font_sm, font_title, font_evt = _load_fonts()

    n = len(YEARS)
    plot_w = W - PAD_L - PAD_R
    plot_h = H - PAD_T - PAD_B
    step = plot_w // n
    bar_w = step - 6
    max_sales, max_mcap = 230, 3500
    BAR_COLOR, LINE_COLOR = '#3644AC', '#C00000'

    # 标题
    draw.text((W // 2 - 220, 5),
              'Humira销售额 与 AbbVie市值 演进',
              fill='#0B1D7A', font=font_title)

    # 网格线
    for i in range(6):
        gy = PAD_T + int(plot_h * i / 5)
        draw.line([(PAD_L, gy), (W - PAD_R, gy)],
                  fill='#E8E8E8', width=1)

    # 柱状图
    for i, (yr, s) in enumerate(zip(YEARS, SALES)):
        x = PAD_L + i * step + 2
        bh = int(plot_h * s / max_sales)
        yt = PAD_T + plot_h - bh
        draw.rectangle([x, yt, x + bar_w, PAD_T + plot_h],
                       fill=BAR_COLOR)
        # 柱顶数值
        draw.text((x + bar_w // 2 - 10, yt - 15),
                  str(s), fill='#0B1D7A', font=font_sm)
        # X轴年份
        draw.text((x + bar_w // 2 - 8, PAD_T + plot_h + 4),
                  yr, fill='#333', font=font_sm)

    # 折线图（市值）
    pts = []
    for i, m in enumerate(MCAP):
        cx = _bar_center_x(i, PAD_L, step, bar_w)
        cy = PAD_T + plot_h - int(plot_h * m / max_mcap)
        pts.append((cx, cy))
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=LINE_COLOR, width=3)
    for px, py in pts:
        draw.ellipse([px-4, py-4, px+4, py+4], fill=LINE_COLOR)

    # 右侧Y轴标签（市值）
    for i in range(6):
        val = int(max_mcap * (5 - i) / 5)
        gy = PAD_T + int(plot_h * i / 5)
        draw.text((W - PAD_R + 5, gy - 7),
                  str(val), fill=LINE_COLOR, font=font_sm)

    # 图例
    lx, ly = W - 300, 8
    draw.rectangle([lx, ly, lx+14, ly+14], fill=BAR_COLOR)
    draw.text((lx+18, ly-2), '销售额(亿$)', fill='#333', font=font_sm)
    draw.line([(lx+140, ly+7), (lx+168, ly+7)],
              fill=LINE_COLOR, width=3)
    draw.text((lx+172, ly-2), '市值(亿$)', fill='#333', font=font_sm)

    # === 关键事件标注（参考降糖药图风格） ===
    # 标注框放在图表上方预留区域(PAD_T=180)，箭头指向柱子
    EVT_COLOR = '#333333'
    BOX_BG = '#FAFAFA'
    BOX_BORDER = '#888888'
    ARROW_COLOR = '#555555'

    # 每个事件的标注框位置（手动微调避免重叠）
    # (year_idx, text, box_x_offset, box_y)
    annotations = [
        (0,  '1998 Remicade获批\n首个TNF-α单抗',         0,   30),
        (3,  '2002 Humira获批\n全人源·皮下注射',        -20,  80),
        (10, '2013 AbbVie分拆\n专注免疫学·独立上市',      0,   30),
        (13, '2016 峰值$184亿\nHumira全球销售巅峰',       0,   80),
        (20, '2023 生物类似药\n专利到期·竞争加剧',        -30,  30),
    ]

    for yr_idx, text, x_off, box_y in annotations:
        cx = _bar_center_x(yr_idx, PAD_L, step, bar_w)
        bar_yt = _bar_top_y(SALES[yr_idx], PAD_T, plot_h, max_sales)

        # 文本尺寸
        lines = text.split('\n')
        line_h = 18
        box_w = max(len(l) for l in lines) * 13 + 16
        box_h = len(lines) * line_h + 10
        bx = cx + x_off - box_w // 2
        # 限制不超出画布
        bx = max(4, min(bx, W - box_w - 4))
        by = box_y

        # 画标注框（浅底+边框）
        draw.rectangle([bx, by, bx + box_w, by + box_h],
                       fill=BOX_BG, outline=BOX_BORDER, width=1)
        # 文字
        for li, line in enumerate(lines):
            f = font_evt if li == 0 else font_sm
            c = '#0B1D7A' if li == 0 else EVT_COLOR
            draw.text((bx + 8, by + 4 + li * line_h),
                      line, fill=c, font=f)

        # 箭头：从框底部中心 → 柱子顶部
        arrow_x = bx + box_w // 2
        arrow_start_y = by + box_h
        arrow_end_y = bar_yt - 2
        # 竖虚线
        dash_len = 6
        for dy in range(arrow_start_y, arrow_end_y - 8, dash_len * 2):
            draw.line([(arrow_x, dy), (arrow_x, min(dy + dash_len, arrow_end_y - 8))],
                      fill=ARROW_COLOR, width=1)
        # 箭头头部（小三角）
        ay = arrow_end_y - 2
        draw.polygon([(arrow_x, ay),
                      (arrow_x - 4, ay - 8),
                      (arrow_x + 4, ay - 8)],
                     fill=ARROW_COLOR)

    img.save(CHART_PNG, dpi=(200, 200))
    return CHART_PNG


def era_card(slide, l, t, w, title, period, lines):
    """时代卡片：蓝底标题 + 时期 + 要点"""
    section_box(slide, l, t, w, 280000, title, sz=12)
    tb(slide, l, t + 310000, w, 220000,
       period, sz=10, bold=True, color=NAVY)
    multi_tb(slide, l, t + 520000, w, 600000,
             lines, sz=9, color=TEXT_BLUE)


def build_slide5(slide):
    """构建第5页：自免领域（Humira药王）"""
    title_bar(slide, '自免领域：非激素类治疗颠覆自免领域，催生药王Humira')
    bottom_bar(slide)

    # 3个时代卡片
    card_y = 900000
    card_w = 3600000
    gap = 200000
    x0 = 200000

    era_card(slide, x0, card_y, card_w,
             '① 起点阶段', '1970s-1990s',
             ['激素+DMARDs为主', '控制症状，副作用大',
              '缺乏靶向治疗手段'])

    era_card(slide, x0 + card_w + gap, card_y, card_w,
             '② TNF-α时代', '1998-2015',
             ['1998 Remicade首个TNF单抗',
              '2002 Humira全人源·皮下注射',
              'Blockbuster药物涌现'])

    era_card(slide, x0 + 2*(card_w + gap), card_y, card_w,
             '③ 靶向多样化', '2012-至今',
             ['IL-17/IL-23/JAK新靶点',
              '口服小分子崛起',
              '生物类似药竞争加剧'])

    # 插入 Pillow 绘制的复合图表 PNG
    chart_file = draw_combo_chart()
    slide.shapes.add_picture(
        chart_file,
        Emu(200000), Emu(2100000),
        Emu(8800000), Emu(4400000))

    # 右侧企业图片
    imgs = [
        img_path('slide5_图片 15.png'),
        img_path('slide5_图片 18.png'),
    ]
    img_y = 2200000
    for p in imgs:
        if os.path.exists(p):
            slide.shapes.add_picture(
                p, Emu(9200000), Emu(img_y),
                Emu(2700000), Emu(2000000))
            img_y += 2100000


def main():
    """生成单页PPT"""
    prs = Presentation()
    prs.slide_width = SW
    prs.slide_height = SH
    layout = prs.slide_layouts[6]  # blank
    slide = prs.slides.add_slide(layout)
    build_slide5(slide)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    print(f'已生成: {OUT}')


if __name__ == '__main__':
    main()
