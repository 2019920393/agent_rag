"""
向量存储模块

提供基于 Chroma 的向量存储功能，支持 MD5 去重和文档向量化。
"""

import hashlib
from pathlib import Path
from typing import List, Optional, Dict, Any

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from utils.path_tools import get_project_root, get_data_dir
from utils.file_handler import read_text, load_json, save_json, load_pdf, load_txt
from utils.logger_handler import get_logger
from utils.config_handler import get_config


# get_logger(): 获取 logger 实例，返回 logging.Logger 对象
logger = get_logger("vector_store")


class VectorStore:
    """
    向量存储类
    
    封装 Chroma 向量数据库，提供文档向量化和检索功能。
    支持 MD5 去重，避免重复向量化相同文件。
    """
    
    def __init__(self, embedding_model=None):
        """
        初始化向量存储。
        
        Args:
            embedding_model: 嵌入模型实例，用于将文本转换为向量
        """
        # 加载 Chroma 配置
        # get_config(): 获取全局配置实例
        config = get_config()
        
        # load_yaml(): 从文件加载 YAML 配置，返回字典
        from utils.file_handler import load_yaml
        from utils.path_tools import get_config_file
        
        # get_config_file(): 获取配置文件路径
        chroma_config_path = get_config_file("chroma.yaml")
        
        # 加载 Chroma 专用配置
        if chroma_config_path.exists():
            self._chroma_config: Dict[str, Any] = load_yaml(chroma_config_path)
        else:
            logger.warning(f"Chroma 配置文件不存在: {chroma_config_path}，使用默认配置")
            self._chroma_config = {}
        
        # 向量数据库持久化目录
        persist_dir = self._chroma_config.get("persist_directory", "data/chroma_db")
        self._persist_directory: Path = get_project_root() / persist_dir
        
        # 确保目录存在
        # Path.mkdir(): 创建目录，parents=True 递归创建
        self._persist_directory.mkdir(parents=True, exist_ok=True)
        
        # 集合名称
        self._collection_name: str = self._chroma_config.get("collection_name", "default")
        
        # MD5 哈希文件路径（用于去重）
        md5_file = self._chroma_config.get("md5_file", "data/file_hashes.json")
        self._md5_file_path: Path = get_project_root() / md5_file
        
        # 文档分块参数
        self._chunk_size: int = self._chroma_config.get("chunk_size", 500)
        self._chunk_overlap: int = self._chroma_config.get("chunk_overlap", 50)
        
        # 嵌入模型实例（暂时为空，需要外部传入）
        self._embedding_model = embedding_model
        
        # Chroma 向量数据库实例
        self._chroma: Optional[Chroma] = None
        
        # 初始化 Chroma
        if self._embedding_model is not None:
            self._init_chroma()
    
    def _init_chroma(self) -> None:
        """初始化 Chroma 向量数据库实例。"""
        if self._embedding_model is None:
            logger.error("嵌入模型未设置，无法初始化 Chroma")
            return
        
        # Chroma(): 创建 Chroma 向量数据库实例
        # persist_directory: 持久化目录
        # collection_name: 集合名称
        # embedding_function: 嵌入模型
        self._chroma = Chroma(
            persist_directory=str(self._persist_directory),
            collection_name=self._collection_name,
            embedding_function=self._embedding_model
        )
        
        logger.info(f"Chroma 向量数据库初始化成功，集合: {self._collection_name}")
    
    def set_embedding_model(self, embedding_model) -> None:
        """
        设置嵌入模型并初始化 Chroma。
        
        Args:
            embedding_model: 嵌入模型实例
        """
        self._embedding_model = embedding_model
        self._init_chroma()
    
    @property
    def chroma(self) -> Optional[Chroma]:
        """获取 Chroma 实例。"""
        return self._chroma
    
    @property
    def vector_store(self) -> Optional[Chroma]:
        """获取向量存储实例（chroma 的别名）。"""
        return self._chroma
    
    def _calculate_md5(self, file_path: Path) -> str:
        """
        计算文件的 MD5 哈希值。
        
        Args:
            file_path: 文件路径
            
        Returns:
            str: 文件的 MD5 哈希值
        """
        # hashlib.md5(): 创建 MD5 哈希对象
        hash_md5 = hashlib.md5()
        
        # 读取文件内容并计算哈希
        with open(file_path, "rb") as f:
            # 分块读取避免大文件占用过多内存
            for chunk in iter(lambda: f.read(4096), b""):
                # hash_md5.update(): 更新哈希值
                hash_md5.update(chunk)
        
        # hash_md5.hexdigest(): 返回十六进制格式的哈希值
        return hash_md5.hexdigest()
    
    def _load_md5_cache(self) -> Dict[str, str]:
        """
        加载 MD5 缓存文件。
        
        Returns:
            Dict: 文件路径到 MD5 值的映射
        """
        if not self._md5_file_path.exists():
            return {}
        
        try:
            # load_json(): 加载 JSON 文件，返回字典
            return load_json(self._md5_file_path)
        except Exception as e:
            logger.warning(f"加载 MD5 缓存失败: {e}")
            return {}
    
    def _save_md5_cache(self, cache: Dict[str, str]) -> None:
        """
        保存 MD5 缓存到文件。
        
        Args:
            cache: 文件路径到 MD5 值的映射
        """
        try:
            # save_json(): 将数据保存为 JSON 文件
            save_json(self._md5_file_path, cache)
            logger.debug(f"MD5 缓存已保存: {self._md5_file_path}")
        except Exception as e:
            logger.error(f"保存 MD5 缓存失败: {e}")
    
    def check_file_changed(self, file_path: Path) -> bool:
        """
        检查文件是否有变化（通过 MD5 值判断）。
        
        如果文件是新文件或内容有变化，返回 True 并更新 MD5 缓存。
        如果文件内容未变化，返回 False。
        
        Args:
            file_path: 要检查的文件路径
            
        Returns:
            bool: True 表示文件有变化需要向量化，False 表示无变化
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            logger.warning(f"文件不存在: {file_path}")
            return False
        
        # 计算当前文件的 MD5
        current_md5 = self._calculate_md5(file_path)
        
        # 加载已保存的 MD5 缓存
        cache = self._load_md5_cache()
        
        # 使用文件绝对路径作为 key
        file_key = str(file_path.resolve())
        
        # 检查是否有变化
        if file_key in cache and cache[file_key] == current_md5:
            logger.debug(f"文件无变化，跳过向量化: {file_path.name}")
            return False
        
        # 文件有变化或是新文件，更新缓存
        cache[file_key] = current_md5
        self._save_md5_cache(cache)
        
        logger.info(f"文件已更新或为新文件: {file_path.name}")
        return True
    
    def _load_documents(self, file_path: Path) -> List[Document]:
        """
        根据文件类型加载文件并返回 Document 列表。
        
        Args:
            file_path: 文件路径
            
        Returns:
            List[Document]: LangChain Document 对象列表
        """
        suffix = file_path.suffix.lower()
        
        try:
            if suffix == ".pdf":
                # 导入 LangChain 的 PDF 加载器
                from langchain_community.document_loaders import PyPDFLoader
                # PyPDFLoader(): 创建 PDF 加载器，返回每页一个 Document
                loader = PyPDFLoader(str(file_path))
                
            elif suffix in [".txt", ".md"]:
                # 导入 LangChain 的文本加载器
                from langchain_community.document_loaders import TextLoader
                # TextLoader(): 创建文本加载器
                loader = TextLoader(str(file_path), encoding="utf-8")
                
            else:
                # 其他文件类型，使用通用文本加载器
                from langchain_community.document_loaders import TextLoader
                loader = TextLoader(str(file_path), encoding="utf-8")
            
            # loader.load(): 加载文件并返回 Document 列表
            documents = loader.load()
            
            logger.debug(f"成功加载文件: {file_path.name}, 文档数: {len(documents)}")
            return documents
            
        except Exception as e:
            logger.error(f"加载文件失败: {file_path.name}, 错误: {e}")
            return []
    
    def vectorize_file(self, file_path: Path, force: bool = False) -> bool:
        """
        对文件进行向量化并存入向量数据库。
        
        Args:
            file_path: 要向量化的文件路径
            force: 是否强制向量化（忽略 MD5 检查）
            
        Returns:
            bool: True 表示成功向量化，False 表示跳过或失败
        """
        file_path = Path(file_path)
        
        if self._chroma is None:
            logger.error("Chroma 未初始化，请先设置嵌入模型")
            return False
        
        # MD5 去重检查（除非强制向量化）
        if not force and not self.check_file_changed(file_path):
            return False
        
        try:
            # 直接加载为 Document 列表（无需再次创建 Document）
            # _load_documents(): 根据文件类型加载文件，返回 Document 列表
            documents = self._load_documents(file_path)
            
            if not documents:
                logger.warning(f"文件内容为空或加载失败: {file_path.name}")
                return False
            
            # 创建文本分割器
            # RecursiveCharacterTextSplitter(): 递归字符分割器
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=self._chunk_size,
                chunk_overlap=self._chunk_overlap,
                length_function=len
            )
            
            # text_splitter.split_documents(): 将文档分割为多个块
            chunks = text_splitter.split_documents(documents)
            
            # 添加到向量数据库
            # chroma.add_documents(): 将文档添加到 Chroma
            self._chroma.add_documents(chunks)
            
            logger.info(f"文件向量化成功: {file_path.name}, 分块数: {len(chunks)}")
            return True
            
        except Exception as e:
            logger.error(f"文件向量化失败: {file_path.name}, 错误: {e}")
            return False
    
    def vectorize_files(self, file_paths: List[Path], force: bool = False) -> int:
        """
        批量向量化多个文件。
        
        Args:
            file_paths: 文件路径列表
            force: 是否强制向量化
            
        Returns:
            int: 成功向量化的文件数量
        """
        success_count = 0
        
        for file_path in file_paths:
            if self.vectorize_file(file_path, force=force):
                success_count += 1
        
        logger.info(f"批量向量化完成: {success_count}/{len(file_paths)} 个文件")
        return success_count
    
    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        """
        相似度搜索。
        
        Args:
            query: 查询文本
            k: 返回的文档数量
            
        Returns:
            List[Document]: 相似度最高的文档列表
        """
        if self._chroma is None:
            logger.error("Chroma 未初始化")
            return []
        
        # chroma.similarity_search(): 执行相似度搜索，返回 Document 列表
        results = self._chroma.similarity_search(query, k=k)
        
        logger.debug(f"相似度搜索完成，找到 {len(results)} 个结果")
        return results
    
    def as_retriever(self, **kwargs):
        """
        将向量存储转换为检索器。
        
        Args:
            **kwargs: 传递给 as_retriever 的参数
            
        Returns:
            Retriever: LangChain 检索器对象
        """
        if self._chroma is None:
            logger.error("Chroma 未初始化")
            return None
        
        # chroma.as_retriever(): 将 Chroma 转换为检索器
        return self._chroma.as_retriever(**kwargs)
