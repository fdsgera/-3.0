"""
自定义异常类
职责：定义领域特定的异常，便于精确的错误处理和日志记录
"""


class DocumentReadError(Exception):
    """文档读取失败异常"""
    pass


class ExtractionError(Exception):
    """结构化提取失败异常"""
    pass


class NotificationError(Exception):
    """通知发送失败异常"""
    pass


class ValidationError(Exception):
    """数据校验失败异常"""
    pass
