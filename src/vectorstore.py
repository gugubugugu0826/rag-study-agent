import chromadb
from src.embeddings import embed_texts


def create_vectorstore(chunks: list, persist_dir: str = "./vector_store"):
    """创建 Chroma 向量库并存储 chunks"""
    client = chromadb.PersistentClient(path=persist_dir)
    
    try:
        client.delete_collection(name="rag_docs")
    except Exception:
        pass
    
    collection = client.create_collection(name="rag_docs")
    embeddings = embed_texts(chunks)
    
    collection.add(
        embeddings=embeddings,
        documents=chunks,
        ids=[f"chunk_{i}" for i in range(len(chunks))]
    )
    
    return collection


def load_vectorstore(persist_dir: str = "./vector_store"):
    """加载已有的 Chroma 向量库"""
    client = chromadb.PersistentClient(path=persist_dir)
    return client.get_collection(name="rag_docs")