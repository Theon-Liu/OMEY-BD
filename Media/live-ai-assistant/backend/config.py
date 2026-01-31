import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class ASRConfig:
    """阿里云ASR配置"""
    access_key_id: str = os.getenv("ALIYUN_ACCESS_KEY_ID", "")
    access_key_secret: str = os.getenv("ALIYUN_ACCESS_KEY_SECRET", "")
    app_key: str = os.getenv("ALIYUN_NLS_APP_KEY", "")
    # 采样率：16000Hz
    sample_rate: int = 16000
    # 启用中间结果
    enable_intermediate_result: bool = True
    # 启用标点
    enable_punctuation: bool = True
    # 启用逆文本
    enable_inverse_text_normalization: bool = True


@dataclass
class DetectorConfig:
    """问题检测配置"""
    # 使用的模型
    model: str = os.getenv("DETECTOR_MODEL", "gpt-4o-mini")
    # 触发词列表
    trigger_words: list = None
    # 上下文窗口大小（秒）
    context_window_seconds: int = 30
    # 检测间隔（秒）
    detection_interval: float = 2.0

    def __post_init__(self):
        if self.trigger_words is None:
            self.trigger_words = [
                "有人问", "有个问题", "这个问题", "下一个问题",
                "有朋友问", "有网友问", "有观众问"
            ]


@dataclass
class GeneratorConfig:
    """回答生成配置"""
    model: str = os.getenv("GENERATOR_MODEL", "claude-sonnet-4-20250514")
    max_tokens: int = 1000
    temperature: float = 0.7


@dataclass
class ServerConfig:
    """服务器配置"""
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = int(os.getenv("PORT", "8000"))


@dataclass
class Config:
    """总配置"""
    asr: ASRConfig = None
    detector: DetectorConfig = None
    generator: GeneratorConfig = None
    server: ServerConfig = None

    def __post_init__(self):
        self.asr = ASRConfig()
        self.detector = DetectorConfig()
        self.generator = GeneratorConfig()
        self.server = ServerConfig()


# 全局配置实例
config = Config()
