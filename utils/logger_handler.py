"""
日志处理模块

提供统一的日志配置和管理功能，支持控制台和文件输出。
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from utils.path_tools import get_logs_dir


# 默认日志格式
DEFAULT_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DEFAULT_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logger(
    name: str = "agent",
    level: int = logging.INFO,
    log_to_file: bool = True,
    log_to_console: bool = True,
    log_format: Optional[str] = None,
) -> logging.Logger:
    """
    配置并返回一个 logger 实例。
    
    Args:
        name: logger 名称，用于区分不同模块的日志
        level: 日志级别，默认为 INFO
        log_to_file: 是否输出到文件，默认为 True
        log_to_console: 是否输出到控制台，默认为 True
        log_format: 自定义日志格式，默认使用 DEFAULT_FORMAT
        
    Returns:
        logging.Logger: 配置好的 logger 实例
    """
    logger = logging.getLogger(name)
    
    # 避免重复添加 handler
    if logger.handlers:
        return logger
    
    logger.setLevel(level)
    
    # 使用自定义格式或默认格式
    formatter = logging.Formatter(
        fmt=log_format or DEFAULT_FORMAT,
        datefmt=DEFAULT_DATE_FORMAT
    )
    
    # 控制台输出
    if log_to_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # 文件输出（按日期命名）
    if log_to_file:
        log_filename = f"{name}_{datetime.now().strftime('%Y-%m-%d')}.log"
        log_file_path = get_logs_dir() / log_filename
        
        file_handler = logging.FileHandler(
            log_file_path,
            encoding="utf-8"
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str = "agent") -> logging.Logger:
    """
    获取已配置的 logger 实例。
    
    如果 logger 尚未配置，会使用默认配置进行初始化。
    
    Args:
        name: logger 名称
        
    Returns:
        logging.Logger: logger 实例
    """
    logger = logging.getLogger(name)
    
    # 如果没有配置过，使用默认配置
    if not logger.handlers:
        return setup_logger(name)
    
    return logger
