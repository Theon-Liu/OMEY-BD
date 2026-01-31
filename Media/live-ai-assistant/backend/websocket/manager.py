"""
WebSocket服务 - 与前端提词器通信
"""
import json
import asyncio
from typing import Set, Optional, Callable, Any
from fastapi import WebSocket, WebSocketDisconnect
from dataclasses import dataclass, asdict
from enum import Enum


class MessageType(Enum):
    # 服务端 -> 客户端
    TRANSCRIPT = "transcript"           # 实时转写文本
    QUESTION_DETECTED = "question"      # 检测到问题
    ANSWER_CHUNK = "answer_chunk"       # 回答片段（streaming）
    ANSWER_COMPLETE = "answer_complete" # 回答完成
    STATUS_UPDATE = "status"            # 状态更新
    QUEUE_UPDATE = "queue"              # 队列更新

    # 客户端 -> 服务端
    CONFIRM = "confirm"                 # 确认问题
    SKIP = "skip"                       # 跳过问题
    NEXT = "next"                       # 下一个问题
    PAUSE = "pause"                     # 暂停/恢复
    REGENERATE = "regenerate"           # 重新生成


@dataclass
class WSMessage:
    """WebSocket消息"""
    type: str
    data: Any = None

    def to_json(self) -> str:
        return json.dumps({"type": self.type, "data": self.data})


class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self._message_handlers: dict = {}

    async def connect(self, websocket: WebSocket):
        """接受新连接"""
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        """断开连接"""
        self.active_connections.discard(websocket)

    async def broadcast(self, message: WSMessage):
        """广播消息到所有连接"""
        if not self.active_connections:
            return

        json_msg = message.to_json()
        disconnected = set()

        for connection in self.active_connections:
            try:
                await connection.send_text(json_msg)
            except Exception:
                disconnected.add(connection)

        # 清理断开的连接
        self.active_connections -= disconnected

    async def send_transcript(self, text: str, is_final: bool = False):
        """发送转写文本"""
        await self.broadcast(WSMessage(
            type=MessageType.TRANSCRIPT.value,
            data={"text": text, "is_final": is_final}
        ))

    async def send_question(self, question_id: str, text: str):
        """发送检测到的问题"""
        await self.broadcast(WSMessage(
            type=MessageType.QUESTION_DETECTED.value,
            data={"id": question_id, "text": text}
        ))

    async def send_answer_chunk(self, chunk: str):
        """发送回答片段"""
        await self.broadcast(WSMessage(
            type=MessageType.ANSWER_CHUNK.value,
            data={"chunk": chunk}
        ))

    async def send_answer_complete(self, answer: str):
        """发送回答完成"""
        await self.broadcast(WSMessage(
            type=MessageType.ANSWER_COMPLETE.value,
            data={"answer": answer}
        ))

    async def send_status(self, status: str, **kwargs):
        """发送状态更新"""
        await self.broadcast(WSMessage(
            type=MessageType.STATUS_UPDATE.value,
            data={"status": status, **kwargs}
        ))

    async def send_queue_update(self, pending: int, answered: int, preview: list):
        """发送队列更新"""
        await self.broadcast(WSMessage(
            type=MessageType.QUEUE_UPDATE.value,
            data={
                "pending": pending,
                "answered": answered,
                "preview": preview
            }
        ))

    def on_message(self, msg_type: str):
        """消息处理装饰器"""
        def decorator(func: Callable):
            self._message_handlers[msg_type] = func
            return func
        return decorator

    async def handle_message(self, websocket: WebSocket, data: str):
        """处理收到的消息"""
        try:
            msg = json.loads(data)
            msg_type = msg.get("type")
            msg_data = msg.get("data")

            handler = self._message_handlers.get(msg_type)
            if handler:
                await handler(msg_data)
        except Exception as e:
            print(f"Handle message error: {e}")


# 全局连接管理器
manager = ConnectionManager()
