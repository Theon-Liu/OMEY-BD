"""
上下文自动提取工具

从对话内容中提取有价值的信息，分类写入对应的上下文文件。

使用方法：
    python extract_context.py --input conversation.txt
    python extract_context.py --clipboard  # 从剪贴板读取

也可以作为模块导入：
    from extract_context import ContextExtractor
    extractor = ContextExtractor(project_path)
    extractor.extract_and_save(conversation_text)
"""

import os
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


# 分类定义
CATEGORIES = {
    "project": {
        "file": "project.md",
        "description": "项目背景、用户需求、目标、约束条件",
        "keywords": ["需求", "用户", "客户", "目标", "背景", "场景", "约束", "限制"]
    },
    "decisions": {
        "file": "decisions.md",
        "description": "技术决策、选型理由、架构决定、权衡取舍",
        "keywords": ["决定", "选择", "为什么用", "不用", "权衡", "对比", "方案"]
    },
    "architecture": {
        "file": "architecture.md",
        "description": "系统架构、模块设计、数据流、接口定义",
        "keywords": ["架构", "模块", "组件", "接口", "数据流", "结构", "设计"]
    },
    "pitfalls": {
        "file": "pitfalls.md",
        "description": "问题、踩坑、难点、解决方案、待解决",
        "keywords": ["问题", "难点", "坑", "bug", "错误", "失败", "解决", "待处理"]
    },
    "progress": {
        "file": "progress.md",
        "description": "完成事项、进行中、待办、里程碑",
        "keywords": ["完成", "做完", "进行中", "待办", "TODO", "下一步", "计划"]
    },
    "domain": {
        "file": "domain.md",
        "description": "领域知识、技术概念、术语、行业背景",
        "keywords": ["是什么", "概念", "原理", "技术", "知识", "术语", "介绍"]
    }
}

# 应该忽略的内容类型
IGNORE_PATTERNS = [
    "claude.md", "上下文", "会话迁移", "跨设备",  # 关于工具本身的讨论
    "帮我", "请问", "谢谢", "好的",  # 对话性内容
    "```",  # 代码块（通常是实现细节，不是知识）
]


@dataclass
class ExtractedItem:
    """提取的条目"""
    category: str
    content: str
    confidence: float


class ContextExtractor:
    """上下文提取器"""

    def __init__(self, project_path: str, api_key: Optional[str] = None):
        self.project_path = Path(project_path)
        self.context_dir = self.project_path / ".context"
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")

    def extract_and_save(self, conversation: str) -> dict:
        """
        提取对话中的知识并保存

        Returns:
            各分类提取的条目数
        """
        # 提取
        items = self._extract(conversation)

        # 过滤低置信度
        items = [i for i in items if i.confidence > 0.6]

        # 按分类分组
        by_category = {}
        for item in items:
            if item.category not in by_category:
                by_category[item.category] = []
            by_category[item.category].append(item)

        # 保存
        result = {}
        for category, category_items in by_category.items():
            self._append_to_file(category, category_items)
            result[category] = len(category_items)

        return result

    def _extract(self, conversation: str) -> list[ExtractedItem]:
        """从对话中提取知识条目"""

        # 如果有API key，使用LLM提取
        if self.api_key:
            return self._extract_with_llm(conversation)

        # 否则使用规则提取
        return self._extract_with_rules(conversation)

    def _extract_with_rules(self, conversation: str) -> list[ExtractedItem]:
        """基于规则的简单提取"""
        items = []

        # 按段落分割
        paragraphs = conversation.split("\n\n")

        for para in paragraphs:
            para = para.strip()
            if not para or len(para) < 20:
                continue

            # 检查是否应该忽略
            if any(p.lower() in para.lower() for p in IGNORE_PATTERNS):
                continue

            # 匹配分类
            best_category = None
            best_score = 0

            for cat_name, cat_info in CATEGORIES.items():
                score = sum(1 for kw in cat_info["keywords"] if kw in para)
                if score > best_score:
                    best_score = score
                    best_category = cat_name

            if best_category and best_score >= 1:
                items.append(ExtractedItem(
                    category=best_category,
                    content=para[:500],  # 限制长度
                    confidence=min(0.5 + best_score * 0.1, 0.9)
                ))

        return items

    def _extract_with_llm(self, conversation: str) -> list[ExtractedItem]:
        """使用LLM提取（更准确）"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
        except ImportError:
            print("Warning: openai not installed, falling back to rules")
            return self._extract_with_rules(conversation)

        prompt = f"""分析以下对话，提取值得记录的项目知识。

分类说明：
{json.dumps({k: v["description"] for k, v in CATEGORIES.items()}, ensure_ascii=False, indent=2)}

忽略以下内容：
- 关于工具使用的讨论（如Claude.md、会话迁移）
- 纯对话性内容（问候、感谢）
- 代码实现细节（除非是关键设计）

对话内容：
\"\"\"
{conversation[:8000]}
\"\"\"

返回JSON数组，每个元素包含：
- category: 分类名
- content: 提取的内容（简洁，1-3句话）
- confidence: 置信度(0-1)

只返回JSON，不要其他内容。如果没有值得提取的内容，返回空数组[]。"""

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )

            result = json.loads(response.choices[0].message.content)
            return [ExtractedItem(**item) for item in result]

        except Exception as e:
            print(f"LLM extraction failed: {e}")
            return self._extract_with_rules(conversation)

    def _append_to_file(self, category: str, items: list[ExtractedItem]):
        """追加内容到对应文件"""
        if category not in CATEGORIES:
            return

        file_path = self.context_dir / CATEGORIES[category]["file"]

        if not file_path.exists():
            print(f"Warning: {file_path} not found")
            return

        # 构建追加内容
        date_str = datetime.now().strftime("%Y-%m-%d")
        new_content = f"\n\n## 自动提取 - {date_str}\n\n"

        for item in items:
            new_content += f"- {item.content}\n"

        # 追加到文件
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(new_content)

        print(f"Added {len(items)} items to {file_path.name}")


def main():
    parser = argparse.ArgumentParser(description="从对话中提取上下文")
    parser.add_argument("--input", "-i", help="输入文件路径")
    parser.add_argument("--clipboard", "-c", action="store_true", help="从剪贴板读取")
    parser.add_argument("--project", "-p", default=".", help="项目路径")
    parser.add_argument("--dry-run", "-n", action="store_true", help="只分析不写入")

    args = parser.parse_args()

    # 获取对话内容
    if args.clipboard:
        try:
            import pyperclip
            conversation = pyperclip.paste()
        except ImportError:
            print("Error: pyperclip not installed. Run: pip install pyperclip")
            return
    elif args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            conversation = f.read()
    else:
        print("请指定 --input 或 --clipboard")
        return

    # 提取
    extractor = ContextExtractor(args.project)

    if args.dry_run:
        items = extractor._extract(conversation)
        print(f"\n找到 {len(items)} 个条目：\n")
        for item in items:
            print(f"[{item.category}] ({item.confidence:.1f}) {item.content[:100]}...")
    else:
        result = extractor.extract_and_save(conversation)
        print(f"\n提取完成：{result}")


if __name__ == "__main__":
    main()
