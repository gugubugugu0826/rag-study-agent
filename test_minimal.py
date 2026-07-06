import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.loaders import load_txt
from src.splitter import split_text
from src.vectorstore import create_vectorstore
from src.retriever import retrieve


def main():
    print("=" * 50)
    print("最小 RAG 闭环测试")
    print("=" * 50)
    
    # Step 1: 加载
    file_path = "data/raw/sample.txt"
    print(f"\n[Step 1] 加载文件: {file_path}")
    text = load_txt(file_path)
    print(f"✓ 加载成功，文本长度: {len(text)} 字符")
    
    # Step 2: 切分
    print(f"\n[Step 2] 切分文本...")
    chunks = split_text(text, chunk_size=300, chunk_overlap=50)
    print(f"✓ 切分成 {len(chunks)} 个 chunks")
    for i, chunk in enumerate(chunks):
        preview = chunk.replace('\n', ' ')[:60]
        print(f"  Chunk {i+1}: {preview}... ({len(chunk)} 字符)")
    
    # Step 3: 创建向量库
    print(f"\n[Step 3] 创建向量库...")
    collection = create_vectorstore(chunks)
    print(f"✓ 向量库创建完成，存储了 {len(chunks)} 个 chunks")
    
    # Step 4: 检索
    query = "什么是 RAG？"
    print(f"\n[Step 4] 检索测试")
    print(f"查询: {query}")
    results = retrieve(query, collection, k=2)
    print(f"✓ 检索到 {len(results)} 个相关片段:")
    for i, doc in enumerate(results):
        print(f"\n--- 结果 {i+1} ---")
        print(doc[:200])
    
    # 第二个查询
    query2 = "RAG 对企业有什么价值？"
    print(f"\n[Step 5] 第二个查询")
    print(f"查询: {query2}")
    results2 = retrieve(query2, collection, k=2)
    print(f"✓ 检索到 {len(results2)} 个相关片段")
    for i, doc in enumerate(results2):
        print(f"\n--- 结果 {i+1} ---")
        print(doc[:200])
    
    print("\n" + "=" * 50)
    print("最小 RAG 闭环跑通！")
    print("=" * 50)


if __name__ == "__main__":
    main()