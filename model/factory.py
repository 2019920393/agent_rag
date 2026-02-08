"""
模型工厂模块

提供 LLM 和 Embedding 模型的创建工厂函数。
"""

import os
from typing import Optional, Any, Dict
from pathlib import Path

from dotenv import load_dotenv

from utils.file_handler import load_yaml
from utils.path_tools import get_config_file, get_project_root
from utils.logger_handler import get_logger


# 加载 .env 文件
# load_dotenv(): 从 .env 文件加载环境变量
env_path = get_project_root() / ".env"
load_dotenv(env_path)


# get_logger(): 获取 logger 实例，返回 logging.Logger 对象
logger = get_logger("model_factory")


def _get_api_key(config: Dict[str, Any], env_var: str) -> Optional[str]:
    """
    获取 API Key，优先使用环境变量。
    
    Args:
        config: 配置字典
        env_var: 环境变量名称
        
    Returns:
        Optional[str]: API Key，如果未设置则返回 None
    """
    # os.getenv(): 获取环境变量的值，返回字符串或 None
    api_key = os.getenv(env_var) or config.get("api_key", "")
    
    if not api_key:
        logger.warning(f"API Key 未设置，请通过环境变量 {env_var} 或配置文件设置")
        return None
    
    return api_key


def get_chat_model(config_path: Optional[str] = None):
    """
    创建并返回聊天模型实例。
    
    Args:
        config_path: 配置文件路径，默认使用 config/llm.yaml
        
    Returns:
        ChatModel: LangChain 聊天模型实例
    """
    # 加载 LLM 配置
    if config_path:
        # load_yaml(): 加载 YAML 文件，返回字典
        config = load_yaml(config_path)
    else:
        # get_config_file(): 获取配置文件路径，返回 Path 对象
        llm_config_path = get_config_file("llm.yaml")
        if llm_config_path.exists():
            config = load_yaml(llm_config_path)
        else:
            logger.warning(f"LLM 配置文件不存在: {llm_config_path}，使用默认配置")
            config = {}
    
    # 获取配置参数
    provider = config.get("provider", "openai")
    api_key = _get_api_key(config, "LLM_API_KEY")
    api_base = os.getenv("LLM_API_BASE") or config.get("api_base", "")
    model_name = os.getenv("LLM_MODEL") or config.get("model", "gpt-3.5-turbo")
    temperature = config.get("temperature", 0.7)
    max_tokens = config.get("max_tokens", 2048)
    
    if not api_key:
        logger.error("LLM API Key 未设置，无法创建聊天模型")
        return None
    
    try:
        if provider == "openai":
            # 导入 OpenAI 聊天模型
            from langchain_openai import ChatOpenAI
            
            # ChatOpenAI(): 创建 OpenAI 聊天模型实例
            model = ChatOpenAI(
                api_key=api_key,
                base_url=api_base if api_base else None,
                model=model_name,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
        else:
            # 其他提供商暂时也使用 OpenAI 兼容接口
            from langchain_openai import ChatOpenAI
            
            model = ChatOpenAI(
                api_key=api_key,
                base_url=api_base if api_base else None,
                model=model_name,
                temperature=temperature,
                max_tokens=max_tokens
            )
        
        logger.info(f"聊天模型创建成功: {model_name} (提供商: {provider})")
        return model
        
    except Exception as e:
        logger.error(f"创建聊天模型失败: {e}")
        return None


def get_embedding_model(config_path: Optional[str] = None):
    """
    创建并返回嵌入模型实例。
    
    Args:
        config_path: 配置文件路径，默认使用 config/embedding.yaml
        
    Returns:
        Embeddings: LangChain 嵌入模型实例
    """
    # 加载 Embedding 配置
    if config_path:
        config = load_yaml(config_path)
    else:
        # get_config_file(): 获取配置文件路径，返回 Path 对象
        embedding_config_path = get_config_file("embedding.yaml")
        if embedding_config_path.exists():
            config = load_yaml(embedding_config_path)
        else:
            logger.warning(f"Embedding 配置文件不存在: {embedding_config_path}，使用默认配置")
            config = {}
    
    # 获取配置参数
    provider = config.get("provider", "huggingface")
    model_name = config.get("model", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    
    try:
        if provider == "huggingface":
            # 使用 HuggingFace 本地嵌入模型（免费）
            from langchain_community.embeddings import HuggingFaceEmbeddings
            
            # 模型参数
            model_kwargs = {"device": config.get("device", "cpu")}
            encode_kwargs = {"normalize_embeddings": config.get("normalize_embeddings", True)}
            
            # HuggingFaceEmbeddings(): 创建 HuggingFace 嵌入模型实例
            model = HuggingFaceEmbeddings(
                model_name=model_name,
                model_kwargs=model_kwargs,
                encode_kwargs=encode_kwargs
            )
            
        elif provider == "openai":
            # 使用 OpenAI 嵌入模型
            from langchain_openai import OpenAIEmbeddings
            
            api_key = _get_api_key(config, "EMBEDDING_API_KEY")
            api_base = os.getenv("EMBEDDING_API_BASE") or config.get("api_base", "")
            
            if not api_key:
                logger.error("Embedding API Key 未设置")
                return None
            
            model = OpenAIEmbeddings(
                api_key=api_key,
                base_url=api_base if api_base else None,
                model=model_name
            )
            
        else:
            # 默认使用 HuggingFace
            from langchain_community.embeddings import HuggingFaceEmbeddings
            
            model = HuggingFaceEmbeddings(model_name=model_name)
        
        logger.info(f"嵌入模型创建成功: {model_name} (提供商: {provider})")
        return model
        
    except Exception as e:
        logger.error(f"创建嵌入模型失败: {e}")
        return None


# 全局模型实例缓存
_chat_model_instance = None
_embedding_model_instance = None


def get_default_chat_model():
    """
    获取默认聊天模型实例（单例模式）。
    
    Returns:
        ChatModel: 聊天模型实例
    """
    global _chat_model_instance
    
    if _chat_model_instance is None:
        # get_chat_model(): 创建聊天模型，返回 ChatModel 实例
        _chat_model_instance = get_chat_model()
    
    return _chat_model_instance


def get_default_embedding_model():
    """
    获取默认嵌入模型实例（单例模式）。
    
    Returns:
        Embeddings: 嵌入模型实例
    """
    global _embedding_model_instance
    
    if _embedding_model_instance is None:
        # get_embedding_model(): 创建嵌入模型，返回 Embeddings 实例
        _embedding_model_instance = get_embedding_model()
    
    return _embedding_model_instance
