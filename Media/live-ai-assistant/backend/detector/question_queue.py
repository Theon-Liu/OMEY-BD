"""
问题队列管理器
"""
import asyncio
from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class QuestionStatus(Enum):
    PENDING = "pending"          # 等待确认
    CONFIRMED = "confirmed"      # 已确认，等待生成回答
    GENERATING = "generating"    # 正在生成回答
    ANSWERED = "answered"        # 已回答
    SKIPPED = "skipped"          # 已跳过


@dataclass
class Question:
    """问题实体"""
    id: str
    text: str
    status: QuestionStatus = QuestionStatus.PENDING
    answer: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    answered_at: Optional[datetime] = None


class QuestionQueue:
    """问题队列"""

    def __init__(self, max_size: int = 50):
        self.max_size = max_size
        self._questions: List[Question] = []
        self._current_index: int = -1
        self._id_counter: int = 0
        self._lock = asyncio.Lock()

    async def add(self, text: str) -> Question:
        """添加问题到队列"""
        async with self._lock:
            # 检查重复
            if self._is_duplicate(text):
                return None

            # 队列满时移除最旧的已处理问题
            if len(self._questions) >= self.max_size:
                self._cleanup()

            self._id_counter += 1
            question = Question(
                id=str(self._id_counter),
                text=text
            )
            self._questions.append(question)
            return question

    def _is_duplicate(self, text: str, threshold: float = 0.8) -> bool:
        """检查是否重复问题（简单实现）"""
        for q in self._questions[-10:]:  # 只检查最近10个
            if q.status in [QuestionStatus.PENDING, QuestionStatus.CONFIRMED]:
                # 简单的相似度检查
                if text in q.text or q.text in text:
                    return True
                # 可以加入更复杂的相似度算法
        return False

    def _cleanup(self):
        """清理已处理的问题"""
        self._questions = [
            q for q in self._questions
            if q.status in [QuestionStatus.PENDING, QuestionStatus.CONFIRMED,
                           QuestionStatus.GENERATING]
        ][-self.max_size:]

    async def get_current(self) -> Optional[Question]:
        """获取当前问题"""
        async with self._lock:
            pending = [q for q in self._questions
                      if q.status == QuestionStatus.PENDING]
            return pending[0] if pending else None

    async def confirm_current(self) -> Optional[Question]:
        """确认当前问题"""
        async with self._lock:
            for q in self._questions:
                if q.status == QuestionStatus.PENDING:
                    q.status = QuestionStatus.CONFIRMED
                    return q
            return None

    async def skip_current(self) -> Optional[Question]:
        """跳过当前问题"""
        async with self._lock:
            for q in self._questions:
                if q.status == QuestionStatus.PENDING:
                    q.status = QuestionStatus.SKIPPED
                    return q
            return None

    async def mark_answered(self, question_id: str, answer: str):
        """标记问题已回答"""
        async with self._lock:
            for q in self._questions:
                if q.id == question_id:
                    q.status = QuestionStatus.ANSWERED
                    q.answer = answer
                    q.answered_at = datetime.now()
                    break

    async def get_pending_count(self) -> int:
        """获取待处理问题数量"""
        return len([q for q in self._questions
                   if q.status == QuestionStatus.PENDING])

    async def get_answered_count(self) -> int:
        """获取已回答问题数量"""
        return len([q for q in self._questions
                   if q.status == QuestionStatus.ANSWERED])

    async def get_queue_preview(self, limit: int = 5) -> List[Question]:
        """获取队列预览"""
        pending = [q for q in self._questions
                  if q.status == QuestionStatus.PENDING]
        return pending[:limit]

    async def clear(self):
        """清空队列"""
        async with self._lock:
            self._questions = []
