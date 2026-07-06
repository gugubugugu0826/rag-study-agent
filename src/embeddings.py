import requests


def _embed_single(text: str) -> list:
    """调用 Ollama 生成单个文本的 embedding"""
    response = requests.post(
        "http://localhost:11434/api/embeddings",
        json={"model": "nomic-embed-text", "prompt": text}
    )
    response.raise_for_status()
    return response.json()["embedding"]


def embed_texts(texts: list) -> list:
    """批量生成文本 embedding"""
    print(f"正在生成 {len(texts)} 个文本的 embedding...")
    embeddings = []
    for i, text in enumerate(texts):
        emb = _embed_single(text)
        embeddings.append(emb)
        print(f"  ✓ {i+1}/{len(texts)}")
    return embeddings


def embed_query(text: str) -> list:
    """生成单个查询的 embedding"""
    return _embed_single(text)