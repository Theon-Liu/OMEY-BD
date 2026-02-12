"""视觉+对话模块：双模型架构"""
import base64
import io
import requests
from PIL import ImageGrab


class ModelClient:
    """通用模型客户端，支持 Claude / OpenAI 兼容接口"""

    def __init__(self, provider: str, api_key: str, model: str,
                 base_url: str = None, proxy: str = None):
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.proxy = proxy

        if provider == 'claude':
            self.base_url = base_url or 'https://api.anthropic.com'
        else:
            self.base_url = base_url or 'https://api.openai.com/v1'

    def call_with_image(self, image_bytes: bytes, prompt: str) -> str:
        """发送图片+文字，返回回复"""
        if self.provider == 'claude':
            return self._claude_vision(image_bytes, prompt)
        else:
            return self._openai_vision(image_bytes, prompt)

    def call_text(self, messages: list) -> str:
        """纯文本对话"""
        if self.provider == 'claude':
            return self._claude_chat(messages)
        else:
            return self._openai_chat(messages)

    def _get_proxies(self):
        return {'https': self.proxy} if self.proxy else None

    def _claude_vision(self, image_bytes: bytes, prompt: str) -> str:
        image_b64 = base64.b64encode(image_bytes).decode('utf-8')
        resp = requests.post(
            f'{self.base_url}/v1/messages',
            headers={
                'x-api-key': self.api_key,
                'anthropic-version': '2023-06-01',
                'content-type': 'application/json'
            },
            json={
                'model': self.model,
                'max_tokens': 256,
                'messages': [{'role': 'user', 'content': [
                    {'type': 'image', 'source': {
                        'type': 'base64', 'media_type': 'image/png',
                        'data': image_b64}},
                    {'type': 'text', 'text': prompt}
                ]}]
            },
            proxies=self._get_proxies(),
            timeout=60
        )
        resp.raise_for_status()
        return resp.json()['content'][0]['text']

    def _openai_vision(self, image_bytes: bytes, prompt: str) -> str:
        image_b64 = base64.b64encode(image_bytes).decode('utf-8')
        resp = requests.post(
            f'{self.base_url}/chat/completions',
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            },
            json={
                'model': self.model,
                'max_tokens': 256,
                'messages': [{'role': 'user', 'content': [
                    {'type': 'image_url', 'image_url': {
                        'url': f'data:image/png;base64,{image_b64}'}},
                    {'type': 'text', 'text': prompt}
                ]}]
            },
            proxies=self._get_proxies(),
            timeout=60
        )
        resp.raise_for_status()
        return resp.json()['choices'][0]['message']['content']

    def _claude_chat(self, messages: list) -> str:
        resp = requests.post(
            f'{self.base_url}/v1/messages',
            headers={
                'x-api-key': self.api_key,
                'anthropic-version': '2023-06-01',
                'content-type': 'application/json'
            },
            json={
                'model': self.model,
                'max_tokens': 1024,
                'messages': messages
            },
            proxies=self._get_proxies(),
            timeout=60
        )
        resp.raise_for_status()
        return resp.json()['content'][0]['text']

    def _openai_chat(self, messages: list) -> str:
        resp = requests.post(
            f'{self.base_url}/chat/completions',
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            },
            json={
                'model': self.model,
                'max_tokens': 1024,
                'messages': messages
            },
            proxies=self._get_proxies(),
            timeout=60
        )
        resp.raise_for_status()
        return resp.json()['choices'][0]['message']['content']


class AIManager:
    """
    AI 管理器：双模型架构
    - vision_client: 便宜模型，用于识别按钮坐标
    - chat_client: 高级模型，用于客服对话
    """

    def __init__(self, config: dict):
        api_cfg = config.get('api', {})
        proxy = api_cfg.get('proxy')

        vision_cfg = api_cfg.get('vision', {})
        self.vision_client = ModelClient(
            provider=vision_cfg.get('provider', 'openai'),
            api_key=vision_cfg.get('api_key', ''),
            model=vision_cfg.get('model', 'gpt-4o-mini'),
            base_url=vision_cfg.get('base_url'),
            proxy=proxy
        )

        chat_cfg = api_cfg.get('chat', {})
        self.chat_client = ModelClient(
            provider=chat_cfg.get('provider', 'claude'),
            api_key=chat_cfg.get('api_key', ''),
            model=chat_cfg.get('model', 'claude-sonnet-4-20250514'),
            base_url=chat_cfg.get('base_url'),
            proxy=proxy
        )

    def capture_screen(self, bbox: tuple = None) -> bytes:
        """截取屏幕区域"""
        screenshot = ImageGrab.grab(bbox=bbox)
        buffer = io.BytesIO()
        screenshot.save(buffer, format='PNG')
        return buffer.getvalue()

    def analyze_screen(self, image_bytes: bytes, prompt: str) -> str:
        """用视觉模型分析截图（便宜）"""
        return self.vision_client.call_with_image(image_bytes, prompt)

    def generate_reply(self, messages: list) -> str:
        """用对话模型生成回复（高级）"""
        return self.chat_client.call_text(messages)
