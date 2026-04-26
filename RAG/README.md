# RAG 项目：基础检索增强生成系统

本项目是一个基础的 RAG (Retrieval-Augmented Generation) 系统，展示了如何使用 LangChain 和向量数据库来构建一个基于本地知识库的问答应用。

## 主要功能

- **文档上传与向量化**：支持上传本地文档，并将其分割、嵌入（Embedding）后存入 Chroma 向量数据库。
- **对话历史记录**：能够记住上下文，支持多轮对话。
- **Streamlit 界面**：简洁的 Web 交互界面。

## 运行环境

- **Python 版本**: 3.9+
- **核心依赖**:
  - `langchain`
  - `langchain-community`
  - `streamlit`
  - `dashscope`
  - `chromadb`

## 如何运行

1. **安装依赖**:
   ```bash
   pip install langchain langchain-community streamlit dashscope chromadb
   ```

2. **配置 API Key**:
   确保环境变量中已设置 `DASHSCOPE_API_KEY`。

3. **启动应用**:
   - 运行问答界面：
     ```bash
     streamlit run app_qa.py
     ```
   - 运行文件上传与向量化：
     ```bash
     streamlit run app_file_uploader.py
     ```

## 项目结构

- `rag.py`: RAG 服务的核心逻辑，包括执行链（Chain）的构建。
- `vector_stores.py`: 向量数据库操作封装。
- `knowledge_base.py`: 知识库加载与处理逻辑。
- `file_history_store.py`: 基于文件的会话历史持久化。
- `config_data.py`: 项目配置参数。
- `data/`: 存放待处理的原始文档。
