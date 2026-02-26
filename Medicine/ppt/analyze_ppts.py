#!/usr/bin/env python3
"""分析 ref/task0225/ 下的 PPT 文件内容结构"""
import sys
import io
import os
from pptx import Presentation

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref", "task0225")

FILES = [
    "赛增-MKT-GH-2022-004赛增6周治疗临床部分.pptx",
    "金磊-MKT-QPRL-2022-002.pptx",
    "金赛佳-极简即获益——金赛佳开启极简促排新时代.pptx",
    "金赛恒-金质，孕用自如--金赛恒预充注射笔核心幻灯.pptx",
    "金赛捷-注射用醋酸西曲瑞克科室会ppt.pptx",
    "金赛欣-黄体支持新时代-水溶性黄体酮在ART的应用.pptx",
]

CATEGORIES = {
    "作用原理/机制": ["机制", "原理", "通路", "靶点", "药理", "作用机制", "药效", "药代",
                       "受体", "信号", "分子", "结构", "半衰期", "代谢"],
    "临床数据/未满足需求": ["临床", "试验", "研究", "数据", "P值", "p值", "未满足", "需求",
                            "疗效", "有效率", "安全性", "不良反应", "随机", "对照",
                            "meta", "荟萃", "指南", "共识", "循证"],
    "竞争格局/对比": ["对比", "竞争", "优势", "vs", "VS", "比较", "格局", "差异化",
                       "头对头", "优于", "非劣效", "替代"],
    "销售/市场数据": ["销售", "市场", "份额", "增长", "收入", "营收", "规模", "占比",
                       "排名", "覆盖", "处方", "院内", "终端"],
}


def extract_slide_text(slide):
    """提取幻灯片所有文本"""
    texts = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                t = para.text.strip()
                if t:
                    texts.append(t)
        if shape.has_table:
            for row in shape.table.rows:
                for cell in row.cells:
                    t = cell.text.strip()
                    if t:
                        texts.append(t)
    return texts


def classify_slide(full_text):
    """根据关键词判断页面内容类型"""
    matched = []
    for cat, keywords in CATEGORIES.items():
        for kw in keywords:
            if kw in full_text:
                matched.append(cat)
                break
    return matched


def get_slide_title(slide):
    """获取幻灯片标题"""
    if slide.shapes.title and slide.shapes.title.text.strip():
        return slide.shapes.title.text.strip()
    # 尝试取第一个文本框的第一行作为标题
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                t = para.text.strip()
                if t and len(t) < 100:
                    return t
    return "(无标题)"


def analyze_ppt(filepath):
    """分析单个 PPT 文件"""
    fname = os.path.basename(filepath)
    print(f"\n{'='*80}")
    print(f"文件: {fname}")
    print(f"{'='*80}")

    try:
        prs = Presentation(filepath)
    except Exception as e:
        print(f"  [错误] 无法打开: {e}")
        return

    total = len(prs.slides)
    print(f"总页数: {total}")
    print()

    cat_pages = {cat: [] for cat in CATEGORIES}

    for i, slide in enumerate(prs.slides, 1):
        title = get_slide_title(slide)
        texts = extract_slide_text(slide)
        full_text = " ".join(texts)
        summary = full_text[:200] + ("..." if len(full_text) > 200 else "")

        cats = classify_slide(full_text)
        for c in cats:
            cat_pages[c].append(i)

        cat_str = f" [{', '.join(cats)}]" if cats else ""
        print(f"--- 第 {i} 页{cat_str} ---")
        print(f"  标题: {title}")
        print(f"  内容: {summary}")
        print()

    # 汇总分类
    print(f"--- 内容分类汇总 ---")
    for cat, pages in cat_pages.items():
        if pages:
            print(f"  {cat}: 第 {', '.join(map(str, pages))} 页 (共{len(pages)}页)")
        else:
            print(f"  {cat}: 无")
    print()


if __name__ == "__main__":
    for fname in FILES:
        fpath = os.path.join(BASE_DIR, fname)
        if os.path.exists(fpath):
            analyze_ppt(fpath)
        else:
            print(f"\n[跳过] 文件不存在: {fname}")
