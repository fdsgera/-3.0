"""
智能文档处理与结构化提取流水线 2.0
企业级文档智能提取系统
"""

__version__ = "2.0.0"
__author__ = "Your Company"
__description__ = "企业级智能文档提取工作站 - 基于 LLM 的结构化数据提取系统"

# 导出核心组件
from .interfaces import IDocumentReader, ILLMExtractor, INotifier
from .exceptions import (
    DocumentReadError,
    ExtractionError,
    NotificationError,
    ValidationError
)
from .pipeline import ExtractionPipeline, PipelineBuilder, ExtractionResult

__all__ = [
    # 接口
    "IDocumentReader",
    "ILLMExtractor",
    "INotifier",
    # 异常
    "DocumentReadError",
    "ExtractionError",
    "NotificationError",
    "ValidationError",
    # 核心类
    "ExtractionPipeline",
    "PipelineBuilder",
    "ExtractionResult",
]
