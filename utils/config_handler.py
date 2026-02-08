"""
配置加载模块

提供统一的配置加载和管理功能，支持：
- 加载多个 YAML 配置文件
- 环境变量覆盖配置
- 配置验证和默认值
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv

from utils.path_tools import get_config_dir
from utils.logger_handler import get_logger


logger = get_logger("config")


class ConfigHandler:
    """
    配置处理器类
    
    负责加载、合并和管理所有配置文件。
    """
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        初始化配置处理器。
        
        Args:
            config_dir: 配置文件目录，默认为项目的 config 目录
        """
        self.config_dir = config_dir or get_config_dir()
        self._config: Dict[str, Any] = {}
        self._loaded = False
        
        # 加载 .env 文件
        self._load_env()
    
    def _load_env(self) -> None:
        """加载 .env 环境变量文件。"""
        env_file = self.config_dir.parent / ".env"
        if env_file.exists():
            load_dotenv(env_file)
            logger.debug(f"Loaded environment variables from {env_file}")
    
    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """
        加载单个 YAML 配置文件。
        
        Args:
            filename: 配置文件名
            
        Returns:
            Dict: 配置字典，如果文件不存在则返回空字典
        """
        file_path = self.config_dir / filename
        
        if not file_path.exists():
            logger.warning(f"Config file not found: {file_path}")
            return {}
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f) or {}
                logger.debug(f"Loaded config from {filename}")
                return config
        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML file {filename}: {e}")
            return {}
    
    def load(self) -> "ConfigHandler":
        """
        加载所有配置文件。
        
        Returns:
            ConfigHandler: 返回自身以支持链式调用
        """
        # 加载主配置
        main_config = self._load_yaml("config.yaml")
        self._config = main_config.copy()
        
        # 加载引用的配置文件
        includes = main_config.get("includes", [])
        for include_file in includes:
            # 提取配置文件名作为 key（去掉 .yaml 后缀）
            key = Path(include_file).stem
            sub_config = self._load_yaml(include_file)
            
            # 合并到主配置
            if key in self._config:
                # 如果主配置中已有同名配置，进行合并
                self._config[key] = {**sub_config, **self._config[key]}
            else:
                self._config[key] = sub_config
        
        # 应用环境变量覆盖
        self._apply_env_overrides()
        
        self._loaded = True
        logger.info("All configurations loaded successfully")
        
        return self
    
    def _apply_env_overrides(self) -> None:
        """应用环境变量覆盖配置。"""
        env_mapping = self._config.get("env_mapping", {})
        
        for env_key, config_path in env_mapping.items():
            env_value = os.getenv(env_key)
            if env_value:
                self._set_nested(config_path, env_value)
                logger.debug(f"Config {config_path} overridden by env {env_key}")
    
    def _set_nested(self, path: str, value: Any) -> None:
        """
        设置嵌套配置值。
        
        Args:
            path: 配置路径，如 "llm.api_key"
            value: 配置值
        """
        keys = path.split(".")
        current = self._config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
    
    def get(self, path: str, default: Any = None) -> Any:
        """
        获取配置值。
        
        Args:
            path: 配置路径，支持点号分隔，如 "llm.model"
            default: 默认值
            
        Returns:
            Any: 配置值或默认值
        """
        if not self._loaded:
            self.load()
        
        keys = path.split(".")
        current = self._config
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return default
        
        return current
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """
        获取配置区块。
        
        Args:
            section: 区块名称，如 "llm", "rag"
            
        Returns:
            Dict: 配置区块字典
        """
        return self.get(section, {})
    
    @property
    def llm(self) -> Dict[str, Any]:
        """LLM 配置区块。"""
        return self.get_section("llm")
    
    @property
    def embedding(self) -> Dict[str, Any]:
        """Embedding 配置区块。"""
        return self.get_section("embedding")
    
    @property
    def rag(self) -> Dict[str, Any]:
        """RAG 配置区块。"""
        return self.get_section("rag")
    
    @property
    def logging(self) -> Dict[str, Any]:
        """日志配置区块。"""
        return self.get_section("logging")


# 全局配置实例（单例模式）
_config_instance: Optional[ConfigHandler] = None


def get_config() -> ConfigHandler:
    """
    获取全局配置实例。
    
    Returns:
        ConfigHandler: 配置处理器实例
    """
    global _config_instance
    
    if _config_instance is None:
        _config_instance = ConfigHandler().load()
    
    return _config_instance


def reload_config() -> ConfigHandler:
    """
    重新加载配置。
    
    Returns:
        ConfigHandler: 新的配置处理器实例
    """
    global _config_instance
    _config_instance = ConfigHandler().load()
    return _config_instance
