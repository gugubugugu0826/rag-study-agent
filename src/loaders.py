def load_txt(file_path: str) -> str:
    """读取 txt 文件内容"""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()