# 扫描版 PDF OCR 转 Markdown 经验

## OCR API 调用踩坑与解决方案

- **来源**：自己
- **日期**：2026-02-10
- **领域**：技术/OCR
- **置信度**：高（实战验证）

### 内容

#### 问题1：扫描版 PDF 无法直接提取文字

pypdf 对扫描版 PDF 只能拿到空白文本，因为内容是图片而非文字层。

**解决**：用 PyMuPDF (fitz) 将每页渲染为图片，再调用 OCR API 识别。

#### 问题2：PaddleOCR 不支持高版本 Python

PaddlePaddle 截至 2026-02 不支持 Python 3.13+（pip 找不到匹配版本）。

**解决**：改用在线 OCR API（如 deepseek-ocr 系列），避免本地依赖问题。

#### 问题3：OCR 模型名称可用性不一致

模型列表中 `deepseek-ocr` 和 `deepseek-ocr-2` 都存在，但实际调用时：
- `deepseek-ocr` 发送图片返回 400（模型名称错误）
- `deepseek-ocr-2` 正常工作

**经验**：模型列表显示可用不代表真正可用，先用小测试验证。

#### 问题4：API 请求超时

默认 httpx 超时（约60秒）不够 OCR 处理大图片。

**解决**：
```python
import httpx
http_client = httpx.Client(timeout=httpx.Timeout(300.0))
client = OpenAI(api_key=key, base_url=url, http_client=http_client)
```

#### 问题5：图片格式与体积优化

PNG 格式图片体积大（884KB），导致传输慢、容易超时。

**解决**：改用 JPEG 格式 + 降低 DPI（150 足够 OCR），体积降到约 200-400KB。

```python
pix.tobytes("jpeg")  # 而非 "png"
fitz.Matrix(150/72, 150/72)  # 150 DPI 而非 200
```

### 最终方案

```
PyMuPDF 渲染页面(JPEG, 150DPI) → base64 编码 → OpenAI兼容API(deepseek-ocr-2) → Markdown
```

关键参数：
- DPI: 150（平衡清晰度和体积）
- 格式: JPEG（比 PNG 小 2-3 倍）
- 超时: 300 秒
- 限流: 每页间隔 0.3 秒

### 可复用脚本

`~/.claude/scripts/pdf/scan_pdf_to_md.py`

```bash
python ~/.claude/scripts/pdf/scan_pdf_to_md.py "扫描版.pdf" -o "输出.md"
# 支持 --start/--end 指定页码范围
# 支持 --dpi/--model/--api-key/--base-url 自定义参数
```

### 应用场景

- 扫描版合同、协议的文字化
- 图片型 PDF 文档的内容提取
- 批量 PDF OCR 转文字

### 相关

- API: api.newcoin.tech (NewCoin, OpenAI兼容格式)
- 项目: 逸达-金赛合作协议 OCR
