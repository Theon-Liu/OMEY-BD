"""知识库向量搜索 — 基于 LanceDB + sentence-transformers

用法:
    python knowledge_db.py index          # 建立/增量更新索引
    python knowledge_db.py search <query> # 语义搜索
    python knowledge_db.py reindex        # 清空并重建索引
"""

import sys
import os
import re
import hashlib
from pathlib import Path

import lancedb
import pyarrow as pa

# ── 常量 ──────────────────────────────────────────────
KNOWLEDGE_DIR = Path.home() / ".claude" / "evolution" / "knowledge"
LANCEDB_DIR = KNOWLEDGE_DIR / ".lancedb"
TABLE_NAME = "knowledge_chunks"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBED_DIM = 384

_model = None


def get_model():
    """懒加载 embedding 模型"""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def get_embedding(texts: list[str]) -> list[list[float]]:
    """批量生成 embedding 向量"""
    model = get_model()
    vectors = model.encode(texts, show_progress_bar=False)
    return vectors.tolist()


def content_hash(text: str) -> str:
    """内容指纹，用于增量更新判断"""
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:12]


def _table_exists(db, name: str) -> bool:
    """检查表是否存在（兼容不同 lancedb 版本）"""
    tables = db.list_tables()
    if isinstance(tables, list):
        return name in tables
    # 新版返回 ListTablesResponse 对象
    return name in getattr(tables, "tables", [])


# ── Markdown 解析 ─────────────────────────────────────

def parse_markdown(file_path: Path) -> list[dict]:
    """将 md 文件按二级标题拆分为段落"""
    text = file_path.read_text(encoding="utf-8")
    rel_path = file_path.relative_to(KNOWLEDGE_DIR).as_posix()

    # 跳过 index.md
    if file_path.name == "index.md":
        return []

    chunks = []
    # 按 ## 标题拆分
    sections = re.split(r"(?m)^## ", text)

    for section in sections:
        section = section.strip()
        if not section or len(section) < 20:
            continue

        lines = section.split("\n", 1)
        title = lines[0].strip().lstrip("# ").strip()
        body = lines[1].strip() if len(lines) > 1 else ""

        if not body or len(body) < 10:
            continue

        # 截取摘要（前 200 字）
        summary = body[:200].replace("\n", " ").strip()
        if len(body) > 200:
            summary += "..."

        chunks.append({
            "source_file": rel_path,
            "title": title,
            "content": body,
            "summary": summary,
            "hash": content_hash(body),
        })

    return chunks


# ── 子命令：index ─────────────────────────────────────

def cmd_index():
    """扫描所有 .md 文件，增量更新向量索引"""
    md_files = [f for f in KNOWLEDGE_DIR.rglob("*.md") if f.name != "index.md"]
    if not md_files:
        print("未找到知识文件。")
        return

    # 解析所有段落
    all_chunks = []
    for f in md_files:
        chunks = parse_markdown(f)
        all_chunks.extend(chunks)
        print(f"  解析: {f.relative_to(KNOWLEDGE_DIR)} → {len(chunks)} 段")

    if not all_chunks:
        print("未解析到有效段落。")
        return

    print(f"\n共 {len(all_chunks)} 个段落，正在生成 embedding...")
    texts = [c["title"] + "\n" + c["content"] for c in all_chunks]
    vectors = get_embedding(texts)

    # 构建 pyarrow table
    records = []
    for chunk, vec in zip(all_chunks, vectors):
        records.append({
            "source_file": chunk["source_file"],
            "title": chunk["title"],
            "content": chunk["content"],
            "summary": chunk["summary"],
            "hash": chunk["hash"],
            "vector": vec,
        })

    db = lancedb.connect(str(LANCEDB_DIR))
    if _table_exists(db, TABLE_NAME):
        db.drop_table(TABLE_NAME)
    db.create_table(TABLE_NAME, records)

    print(f"索引完成: {len(md_files)} 个文件, {len(records)} 个段落")
    print(f"存储位置: {LANCEDB_DIR}")


# ── 子命令：search ────────────────────────────────────

def cmd_search(query: str, top_k: int = 5):
    """语义搜索知识库"""
    if not LANCEDB_DIR.exists():
        print("索引不存在，请先运行: python knowledge_db.py index")
        return

    db = lancedb.connect(str(LANCEDB_DIR))
    if not _table_exists(db, TABLE_NAME):
        print("索引表不存在，请先运行: python knowledge_db.py index")
        return

    table = db.open_table(TABLE_NAME)
    query_vec = get_embedding([query])[0]

    results = table.search(query_vec).metric("cosine").limit(top_k).to_list()

    if not results:
        print(f'搜索: "{query}"\n未找到相关知识。')
        return

    print(f'搜索: "{query}"')
    print(f"找到 {len(results)} 条相关知识:\n")

    for i, r in enumerate(results, 1):
        score = 1 - r.get("_distance", 0)
        print(f"[{i}] 相关度: {score:.2f}")
        print(f"    文件: {r['source_file']}")
        print(f"    标题: {r['title']}")
        print(f"    摘要: {r['summary']}")
        print()


# ── 子命令：reindex ───────────────────────────────────

def cmd_reindex():
    """清空并重建全部索引"""
    if LANCEDB_DIR.exists():
        import shutil
        shutil.rmtree(LANCEDB_DIR)
        print("已清空旧索引。")
    cmd_index()


# ── 入口 ──────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "index":
        cmd_index()
    elif cmd == "search":
        if len(sys.argv) < 3:
            print("用法: python knowledge_db.py search <query>")
            sys.exit(1)
        query = " ".join(sys.argv[2:])
        top_k = 5
        # 支持 --top 参数
        if "--top" in sys.argv:
            idx = sys.argv.index("--top")
            top_k = int(sys.argv[idx + 1])
            query = " ".join(
                a for a in sys.argv[2:] if a != "--top" and a != sys.argv[idx + 1]
            )
        cmd_search(query, top_k)
    elif cmd == "reindex":
        cmd_reindex()
    else:
        print(f"未知命令: {cmd}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
