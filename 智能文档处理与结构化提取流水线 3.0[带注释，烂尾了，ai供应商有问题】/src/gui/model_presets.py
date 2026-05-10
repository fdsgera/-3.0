"""
模型预设列表
职责：提供常用的 AI 模型列表配置
"""
from typing import List, Dict


# Claude 模型预设列表（按推荐优先级排序）
CLAUDE_MODELS: List[str] = [
    # Haiku 系列（快速、经济）
    "claude-3-haiku-20240307",
    "claude-3-5-haiku-20241022",
    
    # Sonnet 系列（平衡性能）
    "claude-3-5-sonnet-20241022",
    "claude-3-5-sonnet-20240620",
    "claude-3-sonnet-20240229",
    
    # Opus 系列（最强性能）
    "claude-3-opus-20240229",
    
    # 其他版本
    "claude-3-7-sonnet-20250219",
    "claude-sonnet-4-6",
    "claude-3-sonnet-20240229",
    "claude-2.1",
    "claude-2.0",
    "claude-instant-1.2",
]

# OpenAI 模型预设列表（可选，用于兼容中转平台）
OPENAI_MODELS: List[str] = [
    "gpt-4-turbo",
    "gpt-4-turbo-preview",
    "gpt-4-0125-preview",
    "gpt-4-1106-preview",
    "gpt-4",
    "gpt-3.5-turbo",
    "gpt-3.5-turbo-16k",
]

# 其他常见模型（中转平台可能支持）
OTHER_MODELS: List[str] = [
    "gemini-pro",
    "gemini-1.5-pro",
    "gemini-1.5-flash",
]

# 模型分类信息（用于显示分组或提示）
MODEL_CATEGORIES: Dict[str, List[str]] = {
    "Claude Haiku (快速经济)": [
        "claude-3-haiku-20240307",
        "claude-3-5-haiku-20241022",
    ],
    "Claude Sonnet (平衡推荐)": [
        "claude-3-5-sonnet-20241022",
        "claude-3-5-sonnet-20240620",
        "claude-3-sonnet-20240229",
        "claude-3-7-sonnet-20250219",
        "claude-sonnet-4-6",
    ],
    "Claude Opus (最强性能)": [
        "claude-3-opus-20240229",
    ],
    "Claude 旧版本": [
        "claude-2.1",
        "claude-2.0",
        "claude-instant-1.2",
    ],
    "OpenAI GPT": OPENAI_MODELS,
    "Google Gemini": OTHER_MODELS,
}


def get_all_models() -> List[str]:
    """
    获取所有预设模型列表
    
    Returns:
        所有模型的列表
    """
    return CLAUDE_MODELS + OPENAI_MODELS + OTHER_MODELS


def get_default_model() -> str:
    """
    获取默认推荐模型
    
    Returns:
        默认模型名称
    """
    return "claude-3-haiku-20240307"


def get_model_description(model_name: str) -> str:
    """
    获取模型描述信息
    
    Args:
        model_name: 模型名称
        
    Returns:
        模型描述文本
    """
    descriptions = {
        "claude-3-haiku-20240307": "快速且经济的模型，适合大批量处理",
        "claude-3-5-haiku-20241022": "Haiku 最新版本，性能提升",
        "claude-3-5-sonnet-20241022": "最新 Sonnet，性能与成本平衡最佳",
        "claude-3-5-sonnet-20240620": "Sonnet 稳定版本",
        "claude-3-opus-20240229": "最强性能，适合复杂任务",
        "claude-sonnet-4-6": "Sonnet 4.6 版本",
    }
    return descriptions.get(model_name, "")


def search_models(query: str, models: List[str] = None) -> List[str]:
    """
    搜索匹配的模型
    
    Args:
        query: 搜索关键词
        models: 要搜索的模型列表，默认为所有模型
        
    Returns:
        匹配的模型列表
    """
    if models is None:
        models = get_all_models()
    
    query_lower = query.lower()
    return [m for m in models if query_lower in m.lower()]
