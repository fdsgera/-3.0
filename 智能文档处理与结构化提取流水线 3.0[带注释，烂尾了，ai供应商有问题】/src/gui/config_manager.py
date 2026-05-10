"""
配置管理模块
职责：处理应用配置的读取、保存和验证
"""
import json
import os
from typing import Dict, Any, Optional
from pathlib import Path

from .path_utils import get_config_path


class ConfigManager:
    """
    配置管理器
    职责：管理应用配置的持久化存储
    """
    
    def __init__(self, config_file: str = "config.json"):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件名（不是路径）
        """
        # ✅ 使用绝对路径，确保打包后配置能持久化
        self.config_file = get_config_path(config_file)
        self.config: Dict[str, Any] = self._load_default_config()
        self.load()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """加载默认配置"""
        return {
            "api_key": "",
            "base_url": "",  # 空字符串表示使用官方地址
            "model_name": "claude-3-haiku-20240307",  # 默认模型，用户可自由修改
            "max_concurrency": 5,
            "max_retries": 3,
            "last_output_dir": str(Path.home() / "Documents" / "提取结果"),
            "window_geometry": {
                "width": 1200,
                "height": 800,
                "x": 100,
                "y": 100
            }
        }
    
    def load(self) -> bool:
        """
        从文件加载配置
        
        Returns:
            bool: 加载是否成功
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # 合并配置（保留默认值）
                    self.config.update(loaded_config)
                return True
            return False
        except Exception as e:
            print(f"加载配置失败: {str(e)}")
            return False
    
    def save(self) -> bool:
        """
        保存配置到文件
        
        Returns:
            bool: 保存是否成功
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置失败: {str(e)}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项
        
        Args:
            key: 配置键名
            default: 默认值
            
        Returns:
            配置值
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """
        设置配置项
        
        Args:
            key: 配置键名
            value: 配置值
        """
        self.config[key] = value
    
    def validate_api_config(self) -> tuple[bool, str]:
        """
        验证 API 配置是否完整
        
        Returns:
            tuple[bool, str]: (是否有效, 错误信息)
        """
        api_key = self.config.get("api_key", "").strip()
        
        if not api_key:
            return False, "API Key 不能为空"
        
        if len(api_key) < 10:
            return False, "API Key 格式不正确（长度过短）"
        
        return True, "配置有效"
