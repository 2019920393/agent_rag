"""
提示词加载模块

提供从 prompts 目录加载提示词模板的功能，支持 .txt 和 .md 格式。
"""

from pathlib import Path
from typing import Any, Dict, Optional

from utils.path_tools import get_prompts_dir
from utils.file_handler import read_text
from utils.logger_handler import get_logger


# get_logger(): 获取 logger 实例，返回 logging.Logger 对象
logger = get_logger("prompt_loader")


class PromptLoader:
    """
    提示词加载器类
    
    负责从 prompts 目录加载和管理提示词模板。
    """
    
    def __init__(self, prompts_dir: Optional[Path] = None):
        """
        初始化提示词加载器。
        
        Args:
            prompts_dir: 提示词目录，默认为项目的 prompts 目录
        """
        # 提示词文件所在目录
        self.prompts_dir: Path = prompts_dir or get_prompts_dir()
        
        # 缓存已加载的提示词，避免重复读取文件
        self._cache: Dict[str, str] = {}
    
    def load(self, name: str, use_cache: bool = True) -> str:
        """
        加载指定名称的提示词。
        
        支持的文件格式：.txt, .md
        会按顺序尝试加载：name.txt -> name.md
        
        Args:
            name: 提示词名称（不含后缀）
            use_cache: 是否使用缓存，默认 True
            
        Returns:
            str: 提示词内容
            
        Raises:
            FileNotFoundError: 提示词文件不存在时抛出
        """
        # 检查缓存
        if use_cache and name in self._cache:
            logger.debug(f"从缓存加载提示词: {name}")
            return self._cache[name]
        
        # 支持的文件后缀（仅 .txt 和 .md）
        extensions = [".txt", ".md"]
        
        # 尝试不同后缀
        for ext in extensions:
            file_path = self.prompts_dir / f"{name}{ext}"
            
            # file_path.exists(): 检查文件是否存在，返回布尔值
            if file_path.exists():
                # read_text(): 读取文本文件内容，返回字符串
                content = read_text(file_path)
                
                # 存入缓存
                self._cache[name] = content
                logger.info(f"成功加载提示词: {name} (来自 {file_path.name})")
                return content
        
        # 所有后缀都尝试失败
        logger.error(f"提示词文件不存在: {name}")
        raise FileNotFoundError(f"提示词文件不存在: {name} (尝试的后缀: {extensions})")
    
    def load_with_variables(
        self, 
        name: str, 
        variables: Dict[str, Any],
        use_cache: bool = True
    ) -> str:
        """
        加载提示词并替换变量占位符。
        
        使用 Python 的 format 方法替换变量，如 {variable_name}。
        
        Args:
            name: 提示词名称
            variables: 变量字典，key 为变量名，value 为替换值
            use_cache: 是否使用缓存
            
        Returns:
            str: 替换变量后的提示词内容
        """
        # 加载原始提示词模板
        template = self.load(name, use_cache=use_cache)
        
        try:
            # str.format(): 使用变量字典替换模板中的占位符
            result = template.format(**variables)
            logger.debug(f"成功替换提示词变量: {name}, 变量数: {len(variables)}")
            return result
            
        except KeyError as e:
            logger.error(f"提示词变量缺失: {name}, 缺失变量: {e}")
            raise
    
    def clear_cache(self) -> None:
        """清空提示词缓存。"""
        self._cache.clear()
        logger.debug("已清空提示词缓存")
    
    def list_prompts(self) -> list:
        """
        列出所有可用的提示词文件。
        
        Returns:
            list: 提示词文件名列表（不含后缀）
        """
        # 仅支持 .txt 和 .md 格式
        extensions = {".txt", ".md"}
        prompts = set()
        
        if not self.prompts_dir.exists():
            logger.warning(f"提示词目录不存在: {self.prompts_dir}")
            return []
        
        # 遍历目录中的文件
        for file_path in self.prompts_dir.iterdir():
            # file_path.suffix: 获取文件后缀，如 ".txt"
            if file_path.is_file() and file_path.suffix in extensions:
                # file_path.stem: 获取文件名（不含后缀）
                prompts.add(file_path.stem)
        
        return sorted(list(prompts))


# 全局提示词加载器实例（单例模式）
_loader_instance: Optional[PromptLoader] = None


def get_prompt_loader() -> PromptLoader:
    """
    获取全局提示词加载器实例。
    
    Returns:
        PromptLoader: 提示词加载器实例
    """
    global _loader_instance
    
    if _loader_instance is None:
        _loader_instance = PromptLoader()
    
    return _loader_instance


def load_prompt(name: str, **variables) -> str:
    """
    快捷函数：加载提示词并可选替换变量。
    
    Args:
        name: 提示词名称
        **variables: 可选的变量替换
        
    Returns:
        str: 提示词内容
    """
    # get_prompt_loader(): 获取全局提示词加载器实例
    loader = get_prompt_loader()
    
    if variables:
        return loader.load_with_variables(name, variables)
    else:
        return loader.load(name)
