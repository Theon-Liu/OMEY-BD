"""
句子缓冲器 - 累积ASR输出，管理上下文窗口
"""
import time
from dataclasses import dataclass, field
from typing import List, Callable, Optional
from collections import deque


@dataclass
class Sentence:
    """一个完整的句子"""
    text: str
    timestamp: float
    is_final: bool = True


class SentenceBuffer:
    """
    句子缓冲器
    - 累积ASR的中间结果直到句子完整
    - 维护滑动窗口保存最近N秒的上下文
    """

    def __init__(
        self,
        context_window_seconds: int = 30,
        on_sentence_complete: Optional[Callable[[str], None]] = None
    ):
        self.context_window_seconds = context_window_seconds
        self.on_sentence_complete = on_sentence_complete

        # 当前正在累积的句子
        self._current_text = ""
        # 历史句子队列
        self._sentences: deque[Sentence] = deque()
        # 句子结束标点
        self._end_punctuations = {'。', '！', '？', '!', '?', '.', '；', ';'}

    def feed(self, text: str, is_final: bool = False):
        """
        接收ASR输出

        Args:
            text: ASR识别的文本
            is_final: 是否是最终结果（句子结束）
        """
        if is_final:
            # 最终结果，保存句子
            self._save_sentence(text)
            self._current_text = ""
        else:
            # 中间结果，更新当前文本
            self._current_text = text

            # 检查是否有句子结束标点
            if text and text[-1] in self._end_punctuations:
                self._save_sentence(text)
                self._current_text = ""

    def _save_sentence(self, text: str):
        """保存一个完整句子"""
        if not text.strip():
            return

        sentence = Sentence(
            text=text.strip(),
            timestamp=time.time(),
            is_final=True
        )
        self._sentences.append(sentence)

        # 清理过期句子
        self._cleanup_old_sentences()

        # 触发回调
        if self.on_sentence_complete:
            self.on_sentence_complete(text.strip())

    def _cleanup_old_sentences(self):
        """清理超出时间窗口的句子"""
        cutoff_time = time.time() - self.context_window_seconds
        while self._sentences and self._sentences[0].timestamp < cutoff_time:
            self._sentences.popleft()

    def get_context(self) -> str:
        """获取上下文窗口内的所有文本"""
        self._cleanup_old_sentences()
        texts = [s.text for s in self._sentences]
        if self._current_text:
            texts.append(self._current_text)
        return " ".join(texts)

    def get_recent_text(self, seconds: int = 5) -> str:
        """获取最近N秒的文本"""
        cutoff_time = time.time() - seconds
        texts = [s.text for s in self._sentences if s.timestamp >= cutoff_time]
        if self._current_text:
            texts.append(self._current_text)
        return " ".join(texts)

    def clear(self):
        """清空缓冲区"""
        self._current_text = ""
        self._sentences.clear()
