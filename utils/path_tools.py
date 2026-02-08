"""
路径工具模块

提供项目路径管理的工具函数，确保跨平台兼容性。
"""

from pathlib import Path
from typing import Optional


def get_project_root() -> Path:
    """
    获取项目根目录路径。
    
    Returns:
        Path: 项目根目录的 Path 对象
    """
    # 当前文件位于 utils/ 目录下，向上两级即为项目根目录
    return Path(__file__).resolve().parent.parent


def get_config_dir() -> Path:
    """
    获取配置文件目录路径。
    
    Returns:
        Path: 配置目录的 Path 对象
    """
    return get_project_root() / "config"


def get_config_file(filename: str = "config.yaml") -> Path:
    """
    获取指定配置文件的完整路径。
    
    Args:
        filename: 配置文件名，默认为 config.yaml
        
    Returns:
        Path: 配置文件的完整路径
    """
    return get_config_dir() / filename


def get_logs_dir() -> Path:
    """
    获取日志目录路径，如不存在则自动创建。
    
    Returns:
        Path: 日志目录的 Path 对象
    """
    logs_dir = get_project_root() / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    return logs_dir


def get_data_dir() -> Path:
    """
    获取数据目录路径，如不存在则自动创建。
    
    Returns:
        Path: 数据目录的 Path 对象
    """
    data_dir = get_project_root() / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def get_prompts_dir() -> Path:
    """
    获取提示词模板目录路径。
    
    Returns:
        Path: 提示词目录的 Path 对象
    """
    return get_project_root() / "prompts"


def ensure_dir(path: Path) -> Path:
    """
    确保目录存在，如不存在则创建。
    
    Args:
        path: 目录路径
        
    Returns:
        Path: 确保存在后的目录路径
    """
    path.mkdir(parents=True, exist_ok=True)
    return path
