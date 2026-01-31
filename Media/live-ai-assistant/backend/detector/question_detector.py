"""
问题检测器 - 从语音转写文本中识别观众问题
"""
import json
import asyncio
from typing import Optional, List
from dataclasses import dataclass
from openai import AsyncOpenAI
import anthropic


@dataclass
class DetectionResult:
    """检测结果"""
    is_question: bool
    question: Optional[str] = None
    confidence: float = 0.0


class QuestionDetector:
    """问题检测器"""

    SYSTEM_PROMPT = """你是直播问题检测助手。分析语音转文字内容，判断是否包含观众提问。

规则：
1. 博主复述的观众问题 → 提取问题
2. 博主自己在回答或闲聊 → 不是问题
3. 触发词优先识别："有人问"、"这个问题"、"下一个问题"、"有朋友问"

返回JSON格式：
{"is_question": true/false, "question": "提取的问题文本", "confidence": 0.0-1.0}

只返回JSON，不要其他内容。"""

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        trigger_words: Optional[List[str]] = None,
        api_key: Optional[str] = None
    ):
        self.model = model
        self.trigger_words = trigger_words or [
            "有人问", "有个问题", "这个问题", "下一个问题",
            "有朋友问", "有网友问", "有观众问"
        ]

        # 初始化API客户端
        if "gpt" in model.lower():
            self.client = AsyncOpenAI(api_key=api_key)
            self.provider = "openai"
        else:
            self.client = anthropic.AsyncAnthropic(api_key=api_key)
            self.provider = "anthropic"

    def _has_trigger_word(self, text: str) -> bool:
        """检查是否包含触发词"""
        return any(word in text for word in self.trigger_words)

    def _quick_filter(self, text: str) -> bool:
        """快速过滤，减少API调用"""
        # 太短的文本不太可能是问题
        if len(text) < 5:
            return False

        # 包含触发词，需要检测
        if self._has_trigger_word(text):
            return True

        # 包含疑问词或问号
        question_indicators = ['吗', '呢', '？', '?', '怎么', '为什么', '什么', '哪']
        return any(ind in text for ind in question_indicators)

    async def detect(self, context: str, new_text: str) -> DetectionResult:
        """
        检测是否包含问题

        Args:
            context: 上下文（最近30秒的文本）
            new_text: 新增的文本（最近几秒）

        Returns:
            DetectionResult
        """
        # 快速过滤
        if not self._quick_filter(new_text):
            return DetectionResult(is_question=False)

        # 构建prompt
        user_prompt = f"""最近语音内容（上下文）：
\"\"\"
{context}
\"\"\"

最近新增内容：
\"\"\"
{new_text}
\"\"\""""

        try:
            if self.provider == "openai":
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.1,
                    max_tokens=200
                )
                content = response.choices[0].message.content
            else:
                response = await self.client.messages.create(
                    model=self.model,
                    max_tokens=200,
                    system=self.SYSTEM_PROMPT,
                    messages=[{"role": "user", "content": user_prompt}]
                )
                content = response.content[0].text

            # 解析JSON
            result = json.loads(content)
            return DetectionResult(
                is_question=result.get("is_question", False),
                question=result.get("question"),
                confidence=result.get("confidence", 0.0)
            )

        except Exception as e:
            print(f"Detection error: {e}")
            return DetectionResult(is_question=False)
