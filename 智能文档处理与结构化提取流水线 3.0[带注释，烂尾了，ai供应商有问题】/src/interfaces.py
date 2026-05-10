"""
接口定义层 (Interfaces / Ports)
遵循依赖倒置原则，定义核心抽象接口，确保高层业务逻辑不依赖具体实现
"""
from abc import ABC, abstractmethod
from typing import Any, Dict


class IDocumentReader(ABC):
    """
    文档读取器接口
    职责：定义文档读取的标准契约，支持多种文档格式和来源
    """
    
    @abstractmethod
    async def read(self, file_path: str) -> str:
        """
        读取文档内容并返回纯文本
        
        Args:
            file_path: 文档路径（本地路径或云端URL）
            
        Returns:
            str: 提取的纯文本内容
            
        Raises:
            DocumentReadError: 文档读取失败时抛出
        """
        pass


class ILLMExtractor(ABC):
    """
    大语言模型提取器接口
    职责：定义结构化数据提取的标准契约，支持多种LLM后端
    """
    
    @abstractmethod
    async def extract(self, text: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        使用LLM从文本中提取结构化数据
        
        Args:
            text: 待提取的原始文本
            schema: 期望的输出JSON Schema（Pydantic模型或字典）
            
        Returns:
            Dict[str, Any]: 符合schema的结构化数据
            
        Raises:
            ExtractionError: 提取失败时抛出
        """
        pass


class INotifier(ABC):
    """
    通知器接口
    职责：定义消息通知的标准契约，支持多种通知渠道
    """
    
    @abstractmethod
    async def send_alert(self, message: str, level: str = "info") -> bool:
        """
        发送通知消息
        
        Args:
            message: 通知内容
            level: 通知级别 (info/warning/error/success)
            
        Returns:
            bool: 发送是否成功
            
        Raises:
            NotificationError: 通知发送失败时抛出
        """
        pass
