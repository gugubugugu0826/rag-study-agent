# Windows RAG / Agent 环境检查

本项目提供 `check_env.py`，用于检查 Windows 上的 RAG / Agent 学习开发环境是否基本完整。

它会检查：

- 命令行工具是否可用：Python、pip、conda、git、node、npm、docker、ollama、redis-cli、mysql、psql、mongod、mongosh
- Python 包是否可以 import
- 本地服务端口是否开放：Ollama、Redis、MySQL、PostgreSQL、MongoDB
- 当前 Python 版本是否接近目标版本 Python 3.11

检查结束后会生成：

```text
D:\AI_Study\01_RAG_Agent_Project\rag-study-agent\environment_check_report.txt
```

## 1. 打开 Anaconda Prompt

在 Windows 开始菜单中搜索并打开：

```text
Anaconda Prompt
```

进入项目目录：

```bat
cd /d D:\AI_Study\01_RAG_Agent_Project\rag-study-agent
```

激活 Conda 环境：

```bat
conda activate D:\AI_Study\conda_envs\rag-agent
```

确认当前 Python：

```bat
python --version
where python
```

理想情况下，Python 版本应为 `3.11.x`，并且 `where python` 的路径应指向：

```text
D:\AI_Study\conda_envs\rag-agent
```

## 2. 运行检查脚本

在项目根目录运行：

```bat
python check_env.py
```

脚本会在命令行输出每一项检查结果，并在最后写入报告文件：

```text
environment_check_report.txt
```

## 3. 如何看结果

结果分为三类：

```text
OK       检查通过
WARNING 可能不是错误，但需要确认
FAIL     检查失败，通常需要安装、配置或启动服务
```

常见理解方式：

- `Tool FAIL`：命令不存在，通常是没有安装，或者没有加入 Windows PATH。
- `Package FAIL`：当前 Python 环境里无法 import 这个包，通常需要安装 Python 包。
- `Port WARNING`：本地端口没有开放，通常表示对应服务没有启动。
- `Python Version WARNING`：当前 Python 不是目标版本 `3.11.x`。
- `Active CONDA_PREFIX WARNING`：当前激活的 Conda 环境不是预期路径。

## 4. 常见解决方向

### Python / pip / conda 失败

确认已经安装 Anaconda 或 Miniconda，并在 Anaconda Prompt 中运行：

```bat
conda --version
python --version
pip --version
```

如果环境不存在，可以创建 Python 3.11 环境：

```bat
conda create -p D:\AI_Study\conda_envs\rag-agent python=3.11
conda activate D:\AI_Study\conda_envs\rag-agent
```

### Python 包失败

优先在已激活的 Conda 环境中安装依赖：

```bat
pip install -r requirements.txt
```

如果某个包仍然失败，可以单独安装，例如：

```bat
pip install langchain langgraph chromadb streamlit fastapi uvicorn
```

部分 import 名和安装包名不同：

```bat
pip install pymupdf python-docx scikit-learn python-dotenv sentence-transformers
```

对应 import：

```text
fitz -> pymupdf
docx -> python-docx
sklearn -> scikit-learn
dotenv -> python-dotenv
sentence_transformers -> sentence-transformers
```

### git / node / npm 失败

安装后重新打开 Anaconda Prompt，让 PATH 生效。

常见安装来源：

- Git for Windows
- Node.js LTS

检查命令：

```bat
git --version
node --version
npm --version
```

### Docker 失败

确认已经安装并启动 Docker Desktop。

检查命令：

```bat
docker --version
docker ps
```

如果 `docker --version` 通过但 `docker ps` 失败，通常是 Docker Desktop 没有启动，或当前用户没有权限访问 Docker。

### Ollama 失败或 11434 端口未开放

确认已经安装并启动 Ollama：

```bat
ollama --version
ollama serve
```

另开一个 Anaconda Prompt 测试：

```bat
ollama list
```

如果 `ollama` 命令存在但 `11434` 端口未开放，通常表示 Ollama 服务没有启动。

### Redis 失败或 6379 端口未开放

如果使用 Docker 启动 Redis：

```bat
docker run --name rag-redis -p 6379:6379 -d redis
```

测试：

```bat
redis-cli ping
```

返回 `PONG` 表示 Redis 可用。

### MySQL 失败或 3306 端口未开放

确认 MySQL Server 已安装并启动。

测试：

```bat
mysql --version
mysql -u root -p
```

如果命令找不到，通常需要把 MySQL 的 `bin` 目录加入 PATH。

### PostgreSQL 失败或 5432 端口未开放

确认 PostgreSQL Server 已安装并启动。

测试：

```bat
psql --version
psql -U postgres
```

如果命令找不到，通常需要把 PostgreSQL 的 `bin` 目录加入 PATH。

### MongoDB 失败或 27017 端口未开放

确认 MongoDB Server 已安装并启动。

测试服务端：

```bat
mongod --version
```

测试 Shell：

```bat
mongosh --version
mongosh
```

如果 `mongod` 或 `mongosh` 命令找不到，通常需要安装 MongoDB Community Server 和 MongoDB Shell，并把对应 `bin` 目录加入 PATH。

## 5. 再次检查

修复安装、PATH 或服务启动问题后，再运行：

```bat
python check_env.py
```

然后查看新的：

```text
environment_check_report.txt
```
