"""只生成第6页 - 肿瘤领域（O药K药）- 单页PPT"""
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

OUT = 'ref/task0225_4/slide6_only.pptx'
IMG_DIR = 'ref/task0225_4/images'
CHART_PNG = 'ref/task0225_4/images/ok_combo_chart.png'

# O药K药销售额（亿美元）2014-2024
YEARS = ['14', '15', '16', '17', '18', '19',
         '20', '21', '22', '23', '24']
# Keytruda销售额
K_SALES = [1, 6, 14, 38, 72, 111,
           143, 172, 209, 250, 292]
# Opdivo销售额
O_SALES = [1, 10, 37, 50, 67, 72,
           70, 75, 82, 91, 95]

# 关键事件标注
ANNOTATIONS = [
    (0,  '2014 O药获批\n首个PD-1单抗',              0,   30),
    (1,  '2014 K药获批\nMerck后来居上',            -20,   80),
    (4,  '2018 诺贝尔奖\n本庶佑/Allison',            0,   30),
    (7,  '2021 K药登顶\n全球销售额第一',              0,   80),
    (10, '2024 K药$292亿\n史上最畅销药物',           -30,   30),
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
    return pad_l + idx * step + 2 + bar_w // 2


def _bar_top_y(val, pad_t, plot_h, max_val):
    return pad_t + plot_h - int(plot_h * val / max_val)


def draw_combo_chart():
    """Pillow绘制: K药柱状 + O药折线 + 关键事件标注"""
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
    max_k, max_o = 320, 120
    BAR_COLOR, LINE_COLOR = '#3644AC', '#C00000'

    # 标题
    draw.text((W // 2 - 250, 5),
              'Keytruda与Opdivo销售额演进(亿$)',
              fill='#0B1D7A', font=font_title)

    # 网格线
    for i in range(6):
        gy = PAD_T + int(plot_h * i / 5)
        draw.line([(PAD_L, gy), (W - PAD_R, gy)],
                  fill='#E8E8E8', width=1)

    # 柱状图（Keytruda）
    for i, (yr, s) in enumerate(zip(YEARS, K_SALES)):
        x = PAD_L + i * step + 2
        bh = int(plot_h * s / max_k)
        yt = PAD_T + plot_h - bh
        draw.rectangle([x, yt, x + bar_w, PAD_T + plot_h],
                       fill=BAR_COLOR)
        draw.text((x + bar_w // 2 - 10, yt - 15),
                  str(s), fill='#0B1D7A', font=font_sm)
        draw.text((x + bar_w // 2 - 8, PAD_T + plot_h + 4),
                  yr, fill='#333', font=font_sm)

    # 折线图（Opdivo）
    pts = []
    for i, o in enumerate(O_SALES):
        cx = _bar_center_x(i, PAD_L, step, bar_w)
        cy = PAD_T + plot_h - int(plot_h * o / max_o)
        pts.append((cx, cy))
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=LINE_COLOR, width=3)
    for px, py in pts:
        draw.ellipse([px-4, py-4, px+4, py+4], fill=LINE_COLOR)

    # 右侧Y轴标签（Opdivo）
    for i in range(6):
        val = int(max_o * (5 - i) / 5)
        gy = PAD_T + int(plot_h * i / 5)
        draw.text((W - PAD_R + 5, gy - 7),
                  str(val), fill=LINE_COLOR, font=font_sm)

    # 图例
    lx, ly = W - 340, 8
    draw.rectangle([lx, ly, lx+14, ly+14], fill=BAR_COLOR)
    draw.text((lx+18, ly-2), 'Keytruda(亿$)', fill='#333', font=font_sm)
    draw.line([(lx+160, ly+7), (lx+188, ly+7)],
              fill=LINE_COLOR, width=3)
    draw.text((lx+192, ly-2), 'Opdivo(亿$)', fill='#333', font=font_sm)

    # === 关键事件标注 ===
    EVT_COLOR = '#333333'
    BOX_BG = '#FAFAFA'
    BOX_BORDER = '#888888'
    ARROW_COLOR = '#555555'

    for yr_idx, text, x_off, box_y in ANNOTATIONS:
        cx = _bar_center_x(yr_idx, PAD_L, step, bar_w)
        bar_yt = _bar_top_y(K_SALES[yr_idx], PAD_T, plot_h, max_k)

        lines = text.split('\n')
        line_h = 18
        box_w = max(len(l) for l in lines) * 13 + 16
        box_h = len(lines) * line_h + 10
        bx = cx + x_off - box_w // 2
        bx = max(4, min(bx, W - box_w - 4))
        by = box_y

        draw.rectangle([bx, by, bx + box_w, by + box_h],
                       fill=BOX_BG, outline=BOX_BORDER, width=1)
        for li, line in enumerate(lines):
            f = font_evt if li == 0 else font_sm
            c = '#0B1D7A' if li == 0 else EVT_COLOR
            draw.text((bx + 8, by + 4 + li * line_h),
                      line, fill=c, font=f)

        arrow_x = bx + box_w // 2
        arrow_start_y = by + box_h
        arrow_end_y = bar_yt - 2
        dash_len = 6
        for dy in range(arrow_start_y, arrow_end_y - 8, dash_len * 2):
            draw.line([(arrow_x, dy),
                       (arrow_x, min(dy + dash_len, arrow_end_y - 8))],
                      fill=ARROW_COLOR, width=1)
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


def build_slide6(slide):
    """构建第6页：肿瘤领域（O药K药）"""
    title_bar(slide, '肿瘤领域：肿瘤免疫治疗颠覆化药，成就O药K药及Merck、BMS')
    bottom_bar(slide)

    # 3个时代卡片
    card_y = 900000
    card_w = 3600000
    gap = 200000
    x0 = 200000

    era_card(slide, x0, card_y, card_w,
             '① 化疗时代', '1970s-2000',
             ['细胞毒性药物为主',
              '杀伤快速增殖细胞，副作用大',
              'Cisplatin/紫杉醇等'])

    era_card(slide, x0 + card_w + gap, card_y, card_w,
             '② 靶向治疗时代', '2001-2013',
             ['单克隆抗体/TKI',
              '针对特定分子靶点',
              'Roche/Genentech崛起'])

    era_card(slide, x0 + 2*(card_w + gap), card_y, card_w,
             '③ 免疫治疗时代', '2014-至今',
             ['PD-1/PD-L1免疫检查点',
              '重新激活T细胞抗肿瘤',
              'Merck/BMS双雄崛起'])

    # 插入 Pillow 绘制的复合图表 PNG
    chart_file = draw_combo_chart()
    slide.shapes.add_picture(
        chart_file,
        Emu(200000), Emu(2100000),
        Emu(8800000), Emu(4400000))

    # 右侧企业图片
    imgs = [
        img_path('slide6_图片 22.png'),
        img_path('slide6_图片 21.png'),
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
    build_slide6(slide)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    print(f'已生成: {OUT}')


if __name__ == '__main__':
    main()
