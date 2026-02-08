"""
文件处理模块

提供统一的文件读写和加载功能，支持多种文件格式。
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import yaml

from utils.logger_handler import get_logger


# get_logger(): 获取 logger 实例，返回 logging.Logger 对象
logger = get_logger("file_handler")


def read_text(file_path: Union[str, Path], encoding: str = "utf-8") -> str:
    """
    读取文本文件内容。
    
    Args:
        file_path: 文件路径
        encoding: 文件编码，默认 utf-8
        
    Returns:
        str: 文件内容字符串
        
    Raises:
        FileNotFoundError: 文件不存在时抛出
    """
    # Path(): 将字符串转换为 Path 对象，便于跨平台路径操作
    path = Path(file_path)
    
    if not path.exists():
        logger.error(f"文件不存在: {path}")
        raise FileNotFoundError(f"文件不存在: {path}")
    
    # path.read_text(): 读取文件全部内容，返回字符串
    content = path.read_text(encoding=encoding)
    logger.debug(f"成功读取文件: {path}")
    
    return content


def write_text(
    file_path: Union[str, Path], 
    content: str, 
    encoding: str = "utf-8",
    create_parents: bool = True
) -> None:
    """
    写入文本内容到文件。
    
    Args:
        file_path: 文件路径
        content: 要写入的内容
        encoding: 文件编码，默认 utf-8
        create_parents: 是否自动创建父目录，默认 True
    """
    path = Path(file_path)
    
    if create_parents:
        # path.parent.mkdir(): 创建父目录，parents=True 表示递归创建
        path.parent.mkdir(parents=True, exist_ok=True)
    
    # path.write_text(): 将字符串写入文件，覆盖原内容
    path.write_text(content, encoding=encoding)
    logger.debug(f"成功写入文件: {path}")


def load_json(file_path: Union[str, Path], encoding: str = "utf-8") -> Dict[str, Any]:
    """
    加载 JSON 文件。
    
    Args:
        file_path: JSON 文件路径
        encoding: 文件编码，默认 utf-8
        
    Returns:
        Dict: 解析后的 JSON 对象（字典）
        
    Raises:
        FileNotFoundError: 文件不存在时抛出
        json.JSONDecodeError: JSON 格式错误时抛出
    """
    path = Path(file_path)
    
    if not path.exists():
        logger.error(f"JSON 文件不存在: {path}")
        raise FileNotFoundError(f"JSON 文件不存在: {path}")
    
    try:
        with open(path, "r", encoding=encoding) as f:
            # json.load(): 从文件对象解析 JSON，返回 Python 对象
            data = json.load(f)
            
        logger.debug(f"成功加载 JSON 文件: {path}")
        return data
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON 格式错误: {path}, 错误: {e}")
        raise


def save_json(
    file_path: Union[str, Path], 
    data: Any, 
    encoding: str = "utf-8",
    indent: int = 2,
    ensure_ascii: bool = False
) -> None:
    """
    保存数据到 JSON 文件。
    
    Args:
        file_path: 目标文件路径
        data: 要保存的数据
        encoding: 文件编码，默认 utf-8
        indent: 缩进空格数，默认 2
        ensure_ascii: 是否转义非 ASCII 字符，默认 False（保留中文）
    """
    path = Path(file_path)
    
    # 确保父目录存在
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, "w", encoding=encoding) as f:
        # json.dump(): 将 Python 对象序列化为 JSON 并写入文件
        json.dump(data, f, indent=indent, ensure_ascii=ensure_ascii)
    
    logger.debug(f"成功保存 JSON 文件: {path}")


def load_yaml(file_path: Union[str, Path], encoding: str = "utf-8") -> Dict[str, Any]:
    """
    加载 YAML 文件。
    
    Args:
        file_path: YAML 文件路径
        encoding: 文件编码，默认 utf-8
        
    Returns:
        Dict: 解析后的 YAML 对象（字典）
        
    Raises:
        FileNotFoundError: 文件不存在时抛出
        yaml.YAMLError: YAML 格式错误时抛出
    """
    path = Path(file_path)
    
    if not path.exists():
        logger.error(f"YAML 文件不存在: {path}")
        raise FileNotFoundError(f"YAML 文件不存在: {path}")
    
    try:
        with open(path, "r", encoding=encoding) as f:
            # yaml.safe_load(): 安全解析 YAML，返回 Python 原生对象
            data = yaml.safe_load(f) or {}
            
        logger.debug(f"成功加载 YAML 文件: {path}")
        return data
        
    except yaml.YAMLError as e:
        logger.error(f"YAML 格式错误: {path}, 错误: {e}")
        raise


def save_yaml(
    file_path: Union[str, Path], 
    data: Any, 
    encoding: str = "utf-8",
    allow_unicode: bool = True
) -> None:
    """
    保存数据到 YAML 文件。
    
    Args:
        file_path: 目标文件路径
        data: 要保存的数据
        encoding: 文件编码，默认 utf-8
        allow_unicode: 是否允许 Unicode 字符，默认 True（保留中文）
    """
    path = Path(file_path)
    
    # 确保父目录存在
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, "w", encoding=encoding) as f:
        # yaml.dump(): 将 Python 对象序列化为 YAML 并写入文件
        yaml.dump(data, f, allow_unicode=allow_unicode, default_flow_style=False)
    
    logger.debug(f"成功保存 YAML 文件: {path}")


def list_files(
    directory: Union[str, Path], 
    pattern: str = "*", 
    recursive: bool = False
) -> List[Path]:
    """
    列出目录中的文件。
    
    Args:
        directory: 目录路径
        pattern: 文件匹配模式，如 "*.txt"、"*.py"
        recursive: 是否递归搜索子目录，默认 False
        
    Returns:
        List[Path]: 匹配的文件路径列表
    """
    path = Path(directory)
    
    if not path.exists():
        logger.warning(f"目录不存在: {path}")
        return []
    
    if recursive:
        # path.rglob(): 递归匹配文件，返回生成器
        files = list(path.rglob(pattern))
    else:
        # path.glob(): 非递归匹配文件，返回生成器
        files = list(path.glob(pattern))
    
    # 过滤掉目录，只保留文件
    # path.is_file(): 判断是否为文件，返回布尔值
    files = [f for f in files if f.is_file()]
    
    logger.debug(f"在 {path} 中找到 {len(files)} 个匹配 '{pattern}' 的文件")
    return files


def ensure_file_exists(file_path: Union[str, Path], default_content: str = "") -> Path:
    """
    确保文件存在，如不存在则创建。
    
    Args:
        file_path: 文件路径
        default_content: 默认内容，文件不存在时写入
        
    Returns:
        Path: 文件路径对象
    """
    path = Path(file_path)
    
    if not path.exists():
        # 创建父目录
        path.parent.mkdir(parents=True, exist_ok=True)
        # 写入默认内容
        path.write_text(default_content, encoding="utf-8")
        logger.info(f"已创建文件: {path}")
    
    return path


def load_pdf(file_path: Union[str, Path]) -> str:
    """
    使用 LangChain 加载 PDF 文件并提取文本内容。
    
    Args:
        file_path: PDF 文件路径
        
    Returns:
        str: 提取的文本内容
        
    Raises:
        FileNotFoundError: 文件不存在时抛出
        ImportError: langchain_community 未安装时抛出
    """
    path = Path(file_path)
    
    if not path.exists():
        logger.error(f"PDF 文件不存在: {path}")
        raise FileNotFoundError(f"PDF 文件不存在: {path}")
    
    try:
        # 导入 LangChain 的 PDF 加载器
        from langchain_community.document_loaders import PyPDFLoader
    except ImportError:
        logger.error("langchain_community 未安装，请运行: pip install langchain-community pypdf")
        raise ImportError("langchain_community 未安装，请运行: pip install langchain-community pypdf")
    
    try:
        # PyPDFLoader(): 创建 LangChain PDF 加载器对象
        loader = PyPDFLoader(str(path))
        
        # loader.load(): 加载 PDF 并返回 Document 对象列表，每页一个 Document
        documents = loader.load()
        
        # 提取所有页面的文本内容
        # doc.page_content: Document 对象的文本内容属性
        text_content = [doc.page_content for doc in documents]
        
        # 用换行符连接所有页面的文本
        result = "\n".join(text_content)
        
        logger.debug(f"成功加载 PDF 文件: {path}, 共 {len(documents)} 页")
        return result
        
    except Exception as e:
        logger.error(f"PDF 解析错误: {path}, 错误: {e}")
        raise


def load_txt(file_path: Union[str, Path], encoding: str = "utf-8") -> str:
    """
    使用 LangChain 加载文本文件。
    
    Args:
        file_path: 文本文件路径
        encoding: 文件编码，默认 utf-8
        
    Returns:
        str: 文件文本内容
        
    Raises:
        FileNotFoundError: 文件不存在时抛出
        ImportError: langchain_community 未安装时抛出
    """
    path = Path(file_path)
    
    if not path.exists():
        logger.error(f"文本文件不存在: {path}")
        raise FileNotFoundError(f"文本文件不存在: {path}")
    
    try:
        # 导入 LangChain 的文本加载器
        from langchain_community.document_loaders import TextLoader
    except ImportError:
        logger.error("langchain_community 未安装，请运行: pip install langchain-community")
        raise ImportError("langchain_community 未安装，请运行: pip install langchain-community")
    
    try:
        # TextLoader(): 创建 LangChain 文本加载器对象
        loader = TextLoader(str(path), encoding=encoding)
        
        # loader.load(): 加载文本文件并返回 Document 对象列表
        documents = loader.load()
        
        # 提取所有 Document 的文本内容
        # doc.page_content: Document 对象的文本内容属性
        text_content = [doc.page_content for doc in documents]
        
        # 用换行符连接所有文本
        result = "\n".join(text_content)
        
        logger.debug(f"成功加载文本文件: {path}")
        return result
        
    except Exception as e:
        logger.error(f"文本文件解析错误: {path}, 错误: {e}")
        raise
