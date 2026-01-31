"""
阿里云实时语音识别客户端

使用WebSocket连接阿里云NLS服务，实现实时语音转文字
"""
import json
import threading
import pyaudio
from typing import Callable, Optional

# 阿里云NLS SDK
try:
    import nls
    HAS_NLS = True
except ImportError:
    HAS_NLS = False
    print("Warning: alibabacloud-nls not installed, using mock ASR")


class AliyunASRClient:
    """阿里云实时语音识别客户端"""

    def __init__(
        self,
        access_key_id: str,
        access_key_secret: str,
        app_key: str,
        on_result: Optional[Callable[[str, bool], None]] = None,
        on_error: Optional[Callable[[str], None]] = None,
        sample_rate: int = 16000
    ):
        self.access_key_id = access_key_id
        self.access_key_secret = access_key_secret
        self.app_key = app_key
        self.on_result = on_result
        self.on_error = on_error
        self.sample_rate = sample_rate

        self._running = False
        self._audio_thread = None
        self._transcriber = None

        # PyAudio配置
        self._chunk_size = 3200  # 100ms of audio at 16kHz
        self._format = pyaudio.paInt16
        self._channels = 1

    def _on_sentence_begin(self, message, *args):
        """句子开始回调"""
        pass

    def _on_sentence_end(self, message, *args):
        """句子结束回调"""
        try:
            result = json.loads(message)
            text = result.get("payload", {}).get("result", "")
            if text and self.on_result:
                self.on_result(text, True)
        except Exception as e:
            print(f"Parse sentence end error: {e}")

    def _on_result_changed(self, message, *args):
        """中间结果回调"""
        try:
            result = json.loads(message)
            text = result.get("payload", {}).get("result", "")
            if text and self.on_result:
                self.on_result(text, False)
        except Exception as e:
            print(f"Parse result error: {e}")

    def _on_error(self, message, *args):
        """错误回调"""
        if self.on_error:
            self.on_error(str(message))

    def _on_close(self, *args):
        """连接关闭回调"""
        pass

    def _audio_capture_loop(self):
        """音频采集循环"""
        if not HAS_NLS:
            return

        audio = pyaudio.PyAudio()
        stream = audio.open(
            format=self._format,
            channels=self._channels,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self._chunk_size
        )

        try:
            while self._running:
                data = stream.read(self._chunk_size, exception_on_overflow=False)
                if self._transcriber:
                    self._transcriber.send_audio(data)
        finally:
            stream.stop_stream()
            stream.close()
            audio.terminate()

    def start(self):
        """开始语音识别"""
        if self._running:
            return

        self._running = True

        if HAS_NLS:
            # 创建实时语音识别实例
            self._transcriber = nls.NlsSpeechTranscriber(
                url="wss://nls-gateway.cn-shanghai.aliyuncs.com/ws/v1",
                akid=self.access_key_id,
                aksecret=self.access_key_secret,
                appkey=self.app_key,
                on_sentence_begin=self._on_sentence_begin,
                on_sentence_end=self._on_sentence_end,
                on_result_changed=self._on_result_changed,
                on_error=self._on_error,
                on_close=self._on_close
            )
            self._transcriber.start(
                enable_intermediate_result=True,
                enable_punctuation_prediction=True,
                enable_inverse_text_normalization=True
            )

        # 启动音频采集线程
        self._audio_thread = threading.Thread(target=self._audio_capture_loop)
        self._audio_thread.start()

    def stop(self):
        """停止语音识别"""
        self._running = False

        if self._transcriber:
            self._transcriber.stop()
            self._transcriber = None

        if self._audio_thread:
            self._audio_thread.join(timeout=2)
            self._audio_thread = None
