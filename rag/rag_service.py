"""
RAG 服务模块

提供基于检索增强生成（RAG）的问答和总结服务。
"""

from typing import List, Optional, Any

from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from rag.vector_store import VectorStore
from utils.prompt_loader import load_prompt
from utils.logger_handler import get_logger


# get_logger(): 获取 logger 实例，返回 logging.Logger 对象
logger = get_logger("rag_service")


class RagSummarizeService:
    """
    RAG 总结服务类
    
    基于向量检索和大语言模型，提供文档问答和总结功能。
    """
    
    def __init__(
        self, 
        vector_store: Optional[VectorStore] = None,
        model = None,
        prompt_name: str = "rag_qa"
    ):
        """
        初始化 RAG 服务。
        
        Args:
            vector_store: 向量存储实例
            model: LLM 模型实例
            prompt_name: 提示词模板名称，默认使用 rag_qa
        """
        # 向量存储实例
        self.vector_store: Optional[VectorStore] = vector_store
        
        # LLM 模型实例
        self.model = model
        
        # 提示词模板名称
        self._prompt_name: str = prompt_name
        
        # 提示词文本内容
        self.prompt_text: str = ""
        
        # LangChain PromptTemplate 对象
        self.prompt_template: Optional[PromptTemplate] = None
        
        # 检索器实例
        self.retriever = None
        
        # RAG 链
        self.chain = None
        
        # 加载提示词
        self._load_prompt_text()
        
        # 初始化链（如果模型和向量存储都已设置）
        if self.model is not None and self.vector_store is not None:
            self._init_chain()
    
    def _load_prompt_text(self) -> None:
        """加载提示词模板文本。"""
        try:
            # load_prompt(): 从 prompts 目录加载提示词，返回字符串
            self.prompt_text = load_prompt(self._prompt_name)
            
            # PromptTemplate.from_template(): 从模板字符串创建 PromptTemplate 对象
            self.prompt_template = PromptTemplate.from_template(self.prompt_text)
            
            logger.info(f"成功加载提示词模板: {self._prompt_name}")
            
        except FileNotFoundError as e:
            logger.error(f"提示词模板不存在: {self._prompt_name}，请在 prompts 目录下创建对应文件")
            raise
    
    def _init_chain(self) -> None:
        """初始化 RAG 链。"""
        if self.model is None:
            logger.error("LLM 模型未设置，无法初始化 RAG 链")
            return
        
        if self.vector_store is None or self.vector_store.chroma is None:
            logger.error("向量存储未初始化，无法初始化 RAG 链")
            return
        
        # vector_store.as_retriever(): 将向量存储转换为检索器
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 4}
        )
        
        # 创建格式化上下文的函数
        def format_docs(docs: List[Document]) -> str:
            """将文档列表格式化为字符串。"""
            # doc.page_content: Document 的文本内容
            return "\n\n".join(doc.page_content for doc in docs)
        
        # 构建 RAG 链
        # RunnablePassthrough(): 透传输入，用于构建链
        # StrOutputParser(): 将模型输出解析为字符串
        self.chain = (
            {
                "context": self.retriever | format_docs,
                "question": RunnablePassthrough()
            }
            | self.prompt_template
            | self.model
            | StrOutputParser()
        )
        
        logger.info("RAG 链初始化成功")
    
    def set_model(self, model) -> None:
        """
        设置 LLM 模型。
        
        Args:
            model: LLM 模型实例
        """
        self.model = model
        # 重新初始化链
        if self.vector_store is not None:
            self._init_chain()
    
    def set_vector_store(self, vector_store: VectorStore) -> None:
        """
        设置向量存储。
        
        Args:
            vector_store: 向量存储实例
        """
        self.vector_store = vector_store
        # 重新初始化链
        if self.model is not None:
            self._init_chain()
    
    def retrieve_docs(self, query: str, k: int = 4) -> List[Document]:
        """
        根据查询检索相关文档。
        
        Args:
            query: 查询文本
            k: 返回的文档数量
            
        Returns:
            List[Document]: 相关文档列表
        """
        if self.vector_store is None:
            logger.error("向量存储未设置")
            return []
        
        # vector_store.similarity_search(): 执行相似度搜索，返回 Document 列表
        docs = self.vector_store.similarity_search(query, k=k)
        
        logger.debug(f"检索到 {len(docs)} 个相关文档")
        return docs
    
    def rag_summarize(self, question: str) -> str:
        """
        执行 RAG 问答/总结。
        
        Args:
            question: 用户问题
            
        Returns:
            str: 模型生成的回答
        """
        if self.chain is None:
            logger.error("RAG 链未初始化，请先设置模型和向量存储")
            return "错误：RAG 服务未正确初始化"
        
        try:
            # chain.invoke(): 执行链，传入问题，返回回答字符串
            result = self.chain.invoke(question)
            
            logger.info(f"RAG 问答完成，问题: {question[:50]}...")
            return result
            
        except Exception as e:
            logger.error(f"RAG 问答失败: {e}")
            return f"错误：{str(e)}"
    
    def get_retriever(self):
        """
        获取检索器实例。
        
        Returns:
            Retriever: LangChain 检索器对象
        """
        return self.retriever
