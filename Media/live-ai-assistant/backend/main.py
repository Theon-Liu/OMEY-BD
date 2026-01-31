"""
直播AI问答助手 - 主入口
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config import config
from asr.buffer import SentenceBuffer
from asr.aliyun_client import AliyunASRClient
from detector.question_detector import QuestionDetector
from detector.question_queue import QuestionQueue
from generator.answer_generator import AnswerGenerator
from websocket.manager import manager, MessageType


# 全局组件
sentence_buffer: SentenceBuffer = None
asr_client: AliyunASRClient = None
question_detector: QuestionDetector = None
question_queue: QuestionQueue = None
answer_generator: AnswerGenerator = None

# 状态
is_paused = False
is_generating = False


async def on_asr_result(text: str, is_final: bool):
    """ASR结果回调"""
    # 更新缓冲区
    sentence_buffer.feed(text, is_final)

    # 发送到前端
    await manager.send_transcript(text, is_final)

    # 如果暂停或正在生成，不检测问题
    if is_paused or is_generating:
        return

    # 检测问题
    if is_final:
        asyncio.create_task(detect_question())


async def detect_question():
    """检测问题"""
    context = sentence_buffer.get_context()
    recent = sentence_buffer.get_recent_text(5)

    result = await question_detector.detect(context, recent)

    if result.is_question and result.question:
        question = await question_queue.add(result.question)
        if question:
            await manager.send_question(question.id, question.text)
            await update_queue_status()


async def update_queue_status():
    """更新队列状态"""
    pending = await question_queue.get_pending_count()
    answered = await question_queue.get_answered_count()
    preview = await question_queue.get_queue_preview(3)
    preview_texts = [q.text for q in preview]
    await manager.send_queue_update(pending, answered, preview_texts)


async def generate_answer(question_text: str, question_id: str):
    """生成回答"""
    global is_generating
    is_generating = True

    try:
        await manager.send_status("generating")
        full_answer = ""

        async for chunk in answer_generator.generate_stream(question_text):
            full_answer += chunk
            await manager.send_answer_chunk(chunk)

        await manager.send_answer_complete(full_answer)
        await question_queue.mark_answered(question_id, full_answer)
        await update_queue_status()

    finally:
        is_generating = False
        await manager.send_status("idle")


# 注册消息处理器
@manager.on_message(MessageType.CONFIRM.value)
async def handle_confirm(data):
    """处理确认"""
    question = await question_queue.confirm_current()
    if question:
        asyncio.create_task(generate_answer(question.text, question.id))


@manager.on_message(MessageType.SKIP.value)
async def handle_skip(data):
    """处理跳过"""
    await question_queue.skip_current()
    await update_queue_status()

    # 显示下一个问题
    next_q = await question_queue.get_current()
    if next_q:
        await manager.send_question(next_q.id, next_q.text)


@manager.on_message(MessageType.NEXT.value)
async def handle_next(data):
    """处理下一个"""
    next_q = await question_queue.get_current()
    if next_q:
        await manager.send_question(next_q.id, next_q.text)


@manager.on_message(MessageType.PAUSE.value)
async def handle_pause(data):
    """处理暂停"""
    global is_paused
    is_paused = not is_paused
    await manager.send_status("paused" if is_paused else "listening")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期"""
    global sentence_buffer, asr_client, question_detector
    global question_queue, answer_generator

    # 初始化组件
    sentence_buffer = SentenceBuffer(
        context_window_seconds=config.detector.context_window_seconds
    )

    question_detector = QuestionDetector(
        model=config.detector.model,
        trigger_words=config.detector.trigger_words
    )

    question_queue = QuestionQueue()

    answer_generator = AnswerGenerator(
        model=config.generator.model,
        max_tokens=config.generator.max_tokens,
        temperature=config.generator.temperature
    )

    # ASR客户端（如果配置了）
    if config.asr.access_key_id:
        asr_client = AliyunASRClient(
            access_key_id=config.asr.access_key_id,
            access_key_secret=config.asr.access_key_secret,
            app_key=config.asr.app_key,
            on_result=lambda t, f: asyncio.create_task(on_asr_result(t, f))
        )

    yield

    # 清理
    if asr_client:
        asr_client.stop()


# 创建应用
app = FastAPI(title="直播AI问答助手", lifespan=lifespan)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket端点"""
    await manager.connect(websocket)
    await manager.send_status("listening")

    try:
        while True:
            data = await websocket.receive_text()
            await manager.handle_message(websocket, data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.post("/api/start")
async def start_asr():
    """启动ASR"""
    if asr_client:
        asr_client.start()
        return {"status": "started"}
    return {"status": "no_asr_configured"}


@app.post("/api/stop")
async def stop_asr():
    """停止ASR"""
    if asr_client:
        asr_client.stop()
        return {"status": "stopped"}
    return {"status": "no_asr_configured"}


@app.get("/")
async def index():
    """首页"""
    return FileResponse("../frontend/index.html")


# 静态文件
app.mount("/static", StaticFiles(directory="../frontend"), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=config.server.host,
        port=config.server.port,
        reload=True
    )
