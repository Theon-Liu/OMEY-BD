"""扫描版PDF转Markdown - 使用OCR API (OpenAI兼容格式)"""
import sys, os, base64, time, argparse
import fitz  # PyMuPDF
import httpx
from openai import OpenAI


def pdf_page_to_base64(doc, page_num, dpi=200):
    """将PDF页面渲染为图片并返回base64"""
    page = doc[page_num]
    mat = fitz.Matrix(dpi / 72, dpi / 72)
    pix = page.get_pixmap(matrix=mat)
    img_bytes = pix.tobytes("jpeg")
    return base64.b64encode(img_bytes).decode("utf-8")


def ocr_page(client, model, img_b64, page_num):
    """调用OCR API识别单页"""
    resp = client.chat.completions.create(
        model=model,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": "请OCR识别这张图片中的所有文字，保持原文格式输出，不要添加任何解释。"},
                {"type": "image_url", "image_url": {
                    "url": f"data:image/jpeg;base64,{img_b64}"
                }}
            ]
        }],
        max_tokens=4096,
    )
    return resp.choices[0].message.content


def main():
    parser = argparse.ArgumentParser(description="扫描版PDF转Markdown (OCR API)")
    parser.add_argument("pdf_path", help="PDF文件路径")
    parser.add_argument("-o", "--output", help="输出Markdown路径")
    parser.add_argument("--api-key", default="sk-7fz1Tqb3qPhXc3jXOAS28FworjvCTdnm6HmweAMGHRg3fz0L")
    parser.add_argument("--base-url", default="https://api.newcoin.tech/v1")
    parser.add_argument("--model", default="deepseek-ocr-2")
    parser.add_argument("--dpi", type=int, default=150)
    parser.add_argument("--start", type=int, default=1, help="起始页码(从1开始)")
    parser.add_argument("--end", type=int, default=0, help="结束页码(0=最后)")
    args = parser.parse_args()

    pdf_path = args.pdf_path
    if not os.path.exists(pdf_path):
        print(f"文件不存在: {pdf_path}")
        sys.exit(1)

    output = args.output or os.path.splitext(pdf_path)[0] + ".md"
    http_client = httpx.Client(timeout=httpx.Timeout(300.0))
    client = OpenAI(api_key=args.api_key, base_url=args.base_url, http_client=http_client)
    doc = fitz.open(pdf_path)
    total = doc.page_count
    start = max(args.start - 1, 0)
    end = args.end if args.end > 0 else total
    end = min(end, total)

    print(f"PDF: {pdf_path}")
    print(f"总页数: {total}, 处理范围: {start+1}-{end}")
    print(f"输出: {output}")
    print(f"模型: {args.model}, DPI: {args.dpi}")
    print("-" * 50)

    results = []
    for i in range(start, end):
        print(f"[{i+1}/{end}] OCR识别中...", end=" ", flush=True)
        try:
            img_b64 = pdf_page_to_base64(doc, i, args.dpi)
            text = ocr_page(client, args.model, img_b64, i)
            results.append(f"<!-- 第 {i+1} 页 -->\n\n{text}")
            print("OK")
        except Exception as e:
            results.append(f"<!-- 第 {i+1} 页 - OCR失败: {e} -->")
            print(f"失败: {e}")
        time.sleep(0.3)  # 避免限流

    doc.close()

    with open(output, "w", encoding="utf-8") as f:
        f.write("\n\n---\n\n".join(results))

    print("-" * 50)
    print(f"完成! 输出: {output}")


if __name__ == "__main__":
    main()
