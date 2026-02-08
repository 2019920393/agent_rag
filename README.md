# 智净售后客服 Agent

基于 LangChain + RAG 的智能扫地机器人售后客服系统。

## 功能特性

- 🤖 **智能对话**：基于 ReAct Agent 的多轮对话
- 📚 **知识库问答**：RAG 技术实现精准售后问答
- 🔧 **故障诊断**：错误代码解读和解决方案
- 📖 **使用指导**：配网、清洁模式、耗材更换

## 技术栈

- **LLM**: 小米 mimo 模型
- **Embedding**: HuggingFace sentence-transformers
- **向量数据库**: ChromaDB
- **框架**: LangChain + Streamlit
- **Agent**: ReAct 模式

## 快速开始

### 1. 安装依赖

```bash
conda create -n agent python=3.10
conda activate agent
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入 API Key：

```bash
LLM_API_KEY=your_api_key
LLM_API_BASE=https://api.xiaomimimo.com/v1
LLM_MODEL=mimo-v2-flash
```

### 3. 启动应用

```bash
streamlit run app.py
```

访问 http://localhost:8501

## 项目结构

```
agent/
├── agent/              # Agent 模块
│   ├── react_agent.py  # ReAct Agent 实现
│   └── tools/          # 工具定义
├── config/             # 配置文件
├── data/               # 知识库文档
├── model/              # 模型工厂
├── prompts/            # 提示词模板
├── rag/                # RAG 服务
├── utils/              # 工具函数
├── app.py              # Streamlit 主入口
└── requirements.txt    # 依赖列表
```

## 产品型号

- **入门款**: Mini-Clean 100
- **旗舰款**: Max-Pro Ultra 5000

## License

MIT
