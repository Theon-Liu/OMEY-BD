"""
AI回答生成器 - 调用LLM生成问题回答
"""
from typing import AsyncGenerator, Optional
from openai import AsyncOpenAI
import anthropic


class AnswerGenerator:
    """AI回答生成器"""

    SYSTEM_PROMPT = """你是一个直播助手，帮助博主回答观众问题。

要求：
1. 回答简洁明了，适合口语表达
2. 分点回答，便于博主念读
3. 每点控制在1-2句话
4. 语气友好自然
5. 如果问题不清楚，给出最可能的解读

格式示例：
1. [要点一]
2. [要点二]
3. [要点三]"""

    def __init__(
        self,
        model: str = "claude-sonnet-4-20250514",
        api_key: Optional[str] = None,
        max_tokens: int = 1000,
        temperature: float = 0.7
    ):
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature

        # 初始化API客户端
        if "gpt" in model.lower():
            self.client = AsyncOpenAI(api_key=api_key)
            self.provider = "openai"
        else:
            self.client = anthropic.AsyncAnthropic(api_key=api_key)
            self.provider = "anthropic"

    async def generate(self, question: str, context: Optional[str] = None) -> str:
        """
        生成回答（非流式）

        Args:
            question: 用户问题
            context: 可选的上下文信息

        Returns:
            生成的回答文本
        """
        user_prompt = f"问题：{question}"
        if context:
            user_prompt = f"背景信息：{context}\n\n{user_prompt}"

        if self.provider == "openai":
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            return response.choices[0].message.content
        else:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=self.SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_prompt}]
            )
            return response.content[0].text

    async def generate_stream(
        self,
        question: str,
        context: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """
        流式生成回答

        Args:
            question: 用户问题
            context: 可选的上下文信息

        Yields:
            生成的文本片段
        """
        user_prompt = f"问题：{question}"
        if context:
            user_prompt = f"背景信息：{context}\n\n{user_prompt}"

        if self.provider == "openai":
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True
            )
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        else:
            async with self.client.messages.stream(
                model=self.model,
                max_tokens=self.max_tokens,
                system=self.SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_prompt}]
            ) as stream:
                async for text in stream.text_stream:
                    yield text
