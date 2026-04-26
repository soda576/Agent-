# Agent项目：智扫通智能客服机器人

这是一个基于 LangChain 和 Streamlit 开发的智能客服机器人项目，专门为“智扫通”扫地机器人提供客户服务支持。它集成了 RAG（检索增强生成）技术，能够根据产品文档回答用户问题，并具备调用外部工具（如天气查询、生成报告等）的能力。

## 主要功能

- **智能问答**：基于 RAG 技术，能够根据知识库内容精准回答扫地机器人的使用、维护等问题。
- **工具调用 (Agent)**：具备 ReAct 逻辑，能够根据用户需求自动调用工具：
  - 天气查询：根据用户所在地推荐保养建议。
  - 外部数据获取：模拟获取外部传感器或系统数据。
  - 自动生成报告：根据上下文生成用户使用报告。
- **多会话管理**：支持创建、切换和删除多个历史对话。
- **流式响应**：提供流畅的打字机输出效果。

## 运行环境

- **Python 版本**: 3.9+
- **核心依赖**:
  - `langchain` & `langchain-community`
  - `streamlit`
  - `dashscope` (阿里云灵积模型服务)
  - `chromadb` (向量数据库)
  - `PyYAML`

## 如何运行

1. **安装依赖**:
   ```bash
   pip install langchain langchain-community streamlit dashscope chromadb PyYAML
   ```

2. **配置 API Key**:
   在系统环境变量中配置阿里云 DashScope 的 API Key：
   ```bash
   export DASHSCOPE_API_KEY="你的_API_KEY"
   ```

3. **启动应用**:
   ```bash
   streamlit run app5.py
   ```

## 项目结构

- `Agent/`: 包含 Agent 的核心逻辑和工具定义。
- `model/`: 模型工厂类，负责实例化 LLM 和 Embedding 模型。
- `rag/`: RAG 检索服务的核心实现。
- `utils/`: 各种工具类，如配置加载、提示词加载等。
- `config/`: 项目配置文件（YAML 格式）。
- `data/`: 存放原始知识库文档。
- `app1.py` - `app5.py`: 教程进阶过程中的不同版本，`app5.py` 为最终完整版。
