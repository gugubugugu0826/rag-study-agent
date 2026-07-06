from src.embeddings import embed_query


def retrieve(query: str, collection, k: int = 3):
    """检索 top-k 相关 chunks"""
    query_embedding = embed_query(query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )
    return results["documents"][0]