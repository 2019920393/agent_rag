"""
工具中间件模块

提供工具执行监控、日志输出和动态提示词切换功能。
"""

import time
from functools import wraps
from typing import Callable, Optional, Dict, Any

from utils.logger_handler import get_logger
from utils.prompt_loader import get_prompt_loader


# get_logger(): 获取 logger 实例，返回 logging.Logger 对象
logger = get_logger("middleware")


def monitor_tool(func: Callable) -> Callable:
    """
    工具执行监控装饰器。
    
    记录工具的执行时间、输入参数和执行结果。
    
    Args:
        func: 被装饰的工具函数
        
    Returns:
        Callable: 包装后的函数
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        func_name = func.__name__
        start_time = time.time()
        
        logger.info(f"🔧 工具开始执行: {func_name}")
        logger.debug(f"   输入参数: args={args}, kwargs={kwargs}")
        
        try:
            result = func(*args, **kwargs)
            elapsed_time = round(time.time() - start_time, 4)
            
            logger.info(f"✅ 工具执行成功: {func_name} (耗时: {elapsed_time}s)")
            return result
            
        except Exception as e:
            elapsed_time = round(time.time() - start_time, 4)
            logger.error(f"❌ 工具执行失败: {func_name} (耗时: {elapsed_time}s), 错误: {e}")
            raise
    
    return wrapper


def log_before_model(func: Callable) -> Callable:
    """
    模型执行前日志输出装饰器。
    
    Args:
        func: 被装饰的函数
        
    Returns:
        Callable: 包装后的函数
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        func_name = func.__name__
        input_content = args[0] if args else kwargs.get("input", "")
        
        logger.info(f"🤖 模型调用开始: {func_name}")
        logger.debug(f"   输入内容: {str(input_content)[:300]}...")
        
        return func(*args, **kwargs)
    
    return wrapper


class PromptSwitcher:
    """
    动态提示词切换器
    
    支持在运行时动态切换提示词模板。
    """
    
    def __init__(self, default_prompt_name: str = "rag_qa"):
        """
        初始化提示词切换器。
        
        Args:
            default_prompt_name: 默认提示词名称
        """
        self._current_prompt_name: str = default_prompt_name
        self._prompt_cache: Dict[str, str] = {}
        self._loader = get_prompt_loader()
        self._load_prompt(default_prompt_name)
    
    def _load_prompt(self, name: str) -> str:
        """加载指定提示词（带缓存）。"""
        if name not in self._prompt_cache:
            self._prompt_cache[name] = self._loader.load(name)
            logger.debug(f"加载提示词到缓存: {name}")
        return self._prompt_cache[name]
    
    def switch(self, prompt_name: str) -> str:
        """切换当前使用的提示词。"""
        old_name = self._current_prompt_name
        self._current_prompt_name = prompt_name
        prompt_text = self._load_prompt(prompt_name)
        logger.info(f"🔄 切换提示词: {old_name} -> {prompt_name}")
        return prompt_text
    
    def get_current(self) -> str:
        """获取当前提示词内容。"""
        return self._load_prompt(self._current_prompt_name)
    
    @property
    def current_name(self) -> str:
        """获取当前提示词名称。"""
        return self._current_prompt_name
    
    def reload(self, name: Optional[str] = None) -> str:
        """重新加载提示词（清除缓存）。"""
        target_name = name or self._current_prompt_name
        if target_name in self._prompt_cache:
            del self._prompt_cache[target_name]
        self._loader.clear_cache()
        prompt_text = self._load_prompt(target_name)
        logger.info(f"🔃 重新加载提示词: {target_name}")
        return prompt_text


# 全局提示词切换器实例
_prompt_switcher: Optional[PromptSwitcher] = None


def get_prompt_switcher(default_prompt: str = "rag_qa") -> PromptSwitcher:
    """获取全局提示词切换器实例。"""
    global _prompt_switcher
    if _prompt_switcher is None:
        _prompt_switcher = PromptSwitcher(default_prompt)
    return _prompt_switcher


def get_all_middlewares() -> list:
    """获取所有中间件（简化版，返回空列表）。"""
    return []
