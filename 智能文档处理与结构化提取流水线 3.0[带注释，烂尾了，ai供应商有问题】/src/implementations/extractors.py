"""
LLM 提取器实现
职责：实现 ILLMExtractor 接口，封装大语言模型调用逻辑
设计原则：开闭原则 - 对扩展开放（可添加新的 LLM 后端），对修改封闭
"""
import json
import os
import httpx
from typing import Any, Dict, Optional
from pydantic import BaseModel, ValidationError

from ..interfaces import ILLMExtractor
from ..exceptions import ExtractionError


class AnthropicHaikuExtractor(ILLMExtractor):
    """
    Anthropic Claude 3 Haiku 提取器
    职责：使用 Claude 3 Haiku 模型进行结构化数据提取
    特点：快速、成本低、适合大批量文档处理
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "claude-3-haiku-20240307",
        max_tokens: int = 4096,
        temperature: float = 0.0,
        proxy: Optional[str] = None,
        use_system_proxy: bool = True
    ):
        """
        初始化 Anthropic Haiku 提取器
        
        Args:
            api_key: Anthropic API 密钥（如未提供则从环境变量读取）
            base_url: API 代理地址（可选，用于自定义代理或中转服务）
            model: 模型名称，默认使用 Claude 3 Haiku
            max_tokens: 最大输出 token 数
            temperature: 温度参数（0.0 = 确定性输出，适合结构化提取）
            proxy: HTTP/HTTPS 代理地址（如 "http://127.0.0.1:7890"）
            use_system_proxy: 是否使用系统代理设置（默认 True）
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ExtractionError(
                "未找到 Anthropic API 密钥。"
                "请设置环境变量 ANTHROPIC_API_KEY 或在初始化时传入 api_key 参数"
            )
        
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        
        # 延迟导入，避免在不使用时强制依赖
        try:
            from anthropic import AsyncAnthropic
            
            # 🔧 最终解决方案：不传入 http_client，让 anthropic 库自己创建
            # anthropic 库会自动使用环境变量中的代理设置
            # 这是唯一可靠的方法，因为传入 http_client 会被库忽略
            
            proxy_url = proxy or os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")
            print(f"[代理配置] base_url={base_url}, proxy_url={proxy_url}")
            print(f"[代理配置] 使用环境变量代理（anthropic 库自动处理）")
            
            # 不传入 http_client，让 anthropic 库自己创建并使用环境变量
            self.client = AsyncAnthropic(
                api_key=self.api_key,
                base_url=base_url if base_url else None
            )
        except ImportError:
            raise ExtractionError(
                "缺少依赖: anthropic. 请运行: pip install anthropic"
            )
    
    async def extract(self, text: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        使用 Claude 3 Haiku 从文本中提取结构化数据
        
        Args:
            text: 待提取的原始文本
            schema: 期望的输出 JSON Schema（字典格式或 Pydantic 模型）
            
        Returns:
            Dict[str, Any]: 符合 schema 的结构化数据
            
        Raises:
            ExtractionError: 提取失败或输出不符合 schema
        """
        try:
            # 构建提示词
            system_prompt = self._build_system_prompt()
            user_prompt = self._build_user_prompt(text, schema)
            
            # 调用 Claude API
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            # 提取响应内容
            content = response.content[0].text
            
            # 解析 JSON
            extracted_data = self._parse_json_response(content)
            
            # 验证输出是否符合 schema
            validated_data = self._validate_schema(extracted_data, schema)
            
            return validated_data
            
        except ExtractionError:
            raise
        except Exception as e:
            raise ExtractionError(f"LLM 提取失败: {str(e)}") from e
    
    def _build_system_prompt(self) -> str:
        """
        构建系统提示词
        职责：定义 AI 助手的角色和行为规范
        """
        return """你是一个专业的文档信息提取助手。你的任务是：
1. 仔细阅读用户提供的文本内容
2. 根据指定的 JSON Schema 提取相关信息
3. 以严格的 JSON 格式输出结果
4. 如果某个字段在文本中找不到对应信息，使用 null 或合理的默认值
5. 不要添加任何解释性文字，只输出 JSON

输出要求：
- 必须是有效的 JSON 格式
- 字段名必须与 schema 完全一致
- 不要包含 markdown 代码块标记（如 ```json）
- 确保所有字符串正确转义"""
    
    def _build_user_prompt(self, text: str, schema: Dict[str, Any]) -> str:
        """
        构建用户提示词
        职责：组合待提取文本和 schema 说明
        """
        # 如果 schema 是 Pydantic 模型，转换为 JSON Schema
        if isinstance(schema, type) and issubclass(schema, BaseModel):
            schema_dict = schema.model_json_schema()
        else:
            schema_dict = schema
        
        schema_str = json.dumps(schema_dict, ensure_ascii=False, indent=2)
        
        return f"""请从以下文本中提取信息，并按照指定的 JSON Schema 格式输出：

【待提取文本】
{text}

【目标 JSON Schema】
{schema_str}

【输出要求】
请直接输出符合上述 schema 的 JSON 数据，不要包含任何其他内容。"""
    
    def _parse_json_response(self, content: str) -> Dict[str, Any]:
        """
        解析 LLM 返回的 JSON 响应
        职责：处理可能的格式问题（如 markdown 代码块包裹）
        """
        # 清理可能的 markdown 代码块标记
        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise ExtractionError(
                f"LLM 返回的内容不是有效的 JSON 格式: {str(e)}\n"
                f"原始内容: {content[:500]}..."
            )
    
    def _validate_schema(
        self, 
        data: Dict[str, Any], 
        schema: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        验证提取的数据是否符合 schema
        职责：使用 Pydantic 进行数据校验和类型转换
        """
        # 如果 schema 是 Pydantic 模型类，使用它进行验证
        if isinstance(schema, type) and issubclass(schema, BaseModel):
            try:
                validated = schema(**data)
                return validated.model_dump()
            except ValidationError as e:
                raise ExtractionError(
                    f"提取的数据不符合 schema 规范: {str(e)}"
                )
        
        # 如果是普通字典 schema，进行基础验证
        # 这里可以根据需要添加更复杂的验证逻辑
        return data


class OpenAIExtractor(ILLMExtractor):
    """
    OpenAI GPT 提取器（扩展示例）
    职责：使用 OpenAI GPT 模型进行结构化数据提取
    
    设计说明：
    这是一个扩展示例，展示如何通过实现相同接口来支持不同的 LLM 后端。
    由于接口统一，业务层无需修改即可切换 LLM 提供商。
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4o-mini",
        max_tokens: int = 4096,
        temperature: float = 0.0
    ):
        """初始化 OpenAI 提取器"""
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ExtractionError("未找到 OpenAI API 密钥")
        
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=self.api_key)
        except ImportError:
            raise ExtractionError(
                "缺少依赖: openai. 请运行: pip install openai"
            )
    
    async def extract(self, text: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        使用 OpenAI GPT 从文本中提取结构化数据
        
        实现逻辑与 AnthropicHaikuExtractor 类似，
        但使用 OpenAI 的 API 格式和参数
        """
        try:
            # 构建提示词（可复用 Anthropic 的提示词构建逻辑）
            system_prompt = self._build_system_prompt()
            user_prompt = self._build_user_prompt(text, schema)
            
            # 调用 OpenAI API
            response = await self.client.chat.completions.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"}  # 强制 JSON 输出
            )
            
            # 提取响应内容
            content = response.choices[0].message.content
            
            # 解析和验证（复用相同的方法）
            extracted_data = self._parse_json_response(content)
            validated_data = self._validate_schema(extracted_data, schema)
            
            return validated_data
            
        except Exception as e:
            raise ExtractionError(f"OpenAI 提取失败: {str(e)}") from e
    
    # 以下方法可以直接复用 AnthropicHaikuExtractor 的实现
    # 为了代码简洁，这里省略，实际使用时可以提取到基类或工具函数
    def _build_system_prompt(self) -> str:
        return AnthropicHaikuExtractor._build_system_prompt(self)
    
    def _build_user_prompt(self, text: str, schema: Dict[str, Any]) -> str:
        return AnthropicHaikuExtractor._build_user_prompt(self, text, schema)
    
    def _parse_json_response(self, content: str) -> Dict[str, Any]:
        return AnthropicHaikuExtractor._parse_json_response(self, content)
    
    def _validate_schema(self, data: Dict[str, Any], schema: Dict[str, Any]) -> Dict[str, Any]:
        return AnthropicHaikuExtractor._validate_schema(self, data, schema)
