"""
核心业务编排层 (Pipeline / Orchestrator)
职责：协调文档读取、LLM提取、异常处理、并发控制等核心业务流程
设计原则：依赖注入 - 通过构造函数注入依赖，而非直接实例化
"""
import asyncio
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

from .interfaces import IDocumentReader, ILLMExtractor, INotifier
from .exceptions import ExtractionError, DocumentReadError


@dataclass
class ExtractionResult:
    """
    提取结果数据类
    职责：封装单个文档的提取结果和元数据
    """
    file_path: str
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    duration: float = 0.0
    timestamp: str = ""
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


class ExtractionPipeline:
    """
    文档提取流水线
    职责：编排完整的文档处理流程，包括读取、提取、重试、通知
    
    设计亮点：
    1. 依赖注入：所有核心组件通过构造函数注入，便于测试和替换
    2. 并发控制：使用 Semaphore 限制并发数，避免资源耗尽
    3. 异常重试：使用 tenacity 实现指数退避重试
    4. 职责分离：Pipeline 只负责编排，不关心具体实现细节
    """
    
    def __init__(
        self,
        reader: IDocumentReader,
        extractor: ILLMExtractor,
        notifier: Optional[INotifier] = None,
        max_concurrency: int = 5,
        max_retries: int = 3,
        retry_min_wait: int = 1,
        retry_max_wait: int = 10
    ):
        """
        初始化提取流水线
        
        Args:
            reader: 文档读取器（依赖注入）
            extractor: LLM 提取器（依赖注入）
            notifier: 通知器（可选，依赖注入）
            max_concurrency: 最大并发数
            max_retries: 最大重试次数
            retry_min_wait: 重试最小等待时间（秒）
            retry_max_wait: 重试最大等待时间（秒）
        """
        # 核心依赖（通过依赖注入）
        self.reader = reader
        self.extractor = extractor
        self.notifier = notifier
        
        # 并发控制
        self.semaphore = asyncio.Semaphore(max_concurrency)
        
        # 重试配置
        self.max_retries = max_retries
        self.retry_min_wait = retry_min_wait
        self.retry_max_wait = retry_max_wait
    
    async def process_single(
        self,
        file_path: str,
        schema: Dict[str, Any]
    ) -> ExtractionResult:
        """
        处理单个文档
        
        Args:
            file_path: 文档路径
            schema: 提取的目标 schema
            
        Returns:
            ExtractionResult: 提取结果
        """
        start_time = asyncio.get_event_loop().time()
        
        try:
            # 使用信号量控制并发
            async with self.semaphore:
                # 1. 读取文档
                text = await self.reader.read(file_path)
                
                # 2. 使用 LLM 提取（带重试机制）
                data = await self._extract_with_retry(text, schema)
                
                # 3. 计算耗时
                duration = asyncio.get_event_loop().time() - start_time
                
                # 4. 构建成功结果
                result = ExtractionResult(
                    file_path=file_path,
                    success=True,
                    data=data,
                    duration=duration
                )
                
                # 5. 发送成功通知（如果配置了通知器）
                if self.notifier:
                    await self._send_notification(
                        f"文档提取成功: {file_path} (耗时: {duration:.2f}s)",
                        level="success"
                    )
                
                return result
                
        except Exception as e:
            # 计算耗时
            duration = asyncio.get_event_loop().time() - start_time
            
            # 构建失败结果
            result = ExtractionResult(
                file_path=file_path,
                success=False,
                error=str(e),
                duration=duration
            )
            
            # 发送失败通知
            if self.notifier:
                await self._send_notification(
                    f"文档提取失败: {file_path}\n错误: {str(e)}",
                    level="error"
                )
            
            return result
    
    async def process_batch(
        self,
        file_paths: List[str],
        schema: Dict[str, Any]
    ) -> List[ExtractionResult]:
        """
        批量处理多个文档
        
        Args:
            file_paths: 文档路径列表
            schema: 提取的目标 schema
            
        Returns:
            List[ExtractionResult]: 所有文档的提取结果
        """
        # 发送开始通知
        if self.notifier:
            await self._send_notification(
                f"开始批量处理 {len(file_paths)} 个文档",
                level="info"
            )
        
        # 并发处理所有文档
        tasks = [
            self.process_single(file_path, schema)
            for file_path in file_paths
        ]
        
        results = await asyncio.gather(*tasks)
        
        # 统计结果
        success_count = sum(1 for r in results if r.success)
        failure_count = len(results) - success_count
        total_duration = sum(r.duration for r in results)
        
        # 发送完成通知
        if self.notifier:
            await self._send_notification(
                f"批量处理完成\n"
                f"成功: {success_count}, 失败: {failure_count}\n"
                f"总耗时: {total_duration:.2f}s",
                level="success" if failure_count == 0 else "warning"
            )
        
        return results
    
    async def _extract_with_retry(
        self,
        text: str,
        schema: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        带重试机制的 LLM 提取
        职责：使用 tenacity 实现指数退避重试
        
        重试策略：
        - 只对 ExtractionError 进行重试（网络错误、API 限流等）
        - 使用指数退避算法：等待时间逐次增加
        - 最多重试 max_retries 次
        """
        @retry(
            stop=stop_after_attempt(self.max_retries),
            wait=wait_exponential(
                min=self.retry_min_wait,
                max=self.retry_max_wait
            ),
            retry=retry_if_exception_type(ExtractionError),
            reraise=True
        )
        async def _do_extract():
            return await self.extractor.extract(text, schema)
        
        return await _do_extract()
    
    async def _send_notification(self, message: str, level: str = "info"):
        """
        发送通知（内部方法）
        职责：安全地发送通知，即使失败也不影响主流程
        """
        if not self.notifier:
            return
        
        try:
            await self.notifier.send_alert(message, level)
        except Exception as e:
            # 通知失败不应该影响主流程，只记录日志
            print(f"[WARNING] 通知发送失败: {str(e)}")


class StreamingPipeline(ExtractionPipeline):
    """
    流式处理流水线（扩展示例）
    职责：支持实时流式处理，适合处理大量文档或实时数据流
    
    设计说明：
    通过继承 ExtractionPipeline 并重写部分方法，实现流式处理能力。
    这展示了开闭原则：对扩展开放，对修改封闭。
    """
    
    async def process_stream(
        self,
        file_paths_generator,
        schema: Dict[str, Any],
        callback=None
    ):
        """
        流式处理文档
        
        Args:
            file_paths_generator: 文档路径生成器（异步迭代器）
            schema: 提取的目标 schema
            callback: 每个文档处理完成后的回调函数
            
        Yields:
            ExtractionResult: 每个文档的提取结果
        """
        async for file_path in file_paths_generator:
            result = await self.process_single(file_path, schema)
            
            # 调用回调函数（如果提供）
            if callback:
                await callback(result)
            
            yield result


class PipelineBuilder:
    """
    流水线构建器
    职责：提供流畅的 API 来构建和配置 Pipeline
    设计模式：建造者模式 - 分步骤构建复杂对象
    """
    
    def __init__(self):
        self._reader = None
        self._extractor = None
        self._notifier = None
        self._max_concurrency = 5
        self._max_retries = 3
        self._retry_min_wait = 1
        self._retry_max_wait = 10
    
    def with_reader(self, reader: IDocumentReader) -> 'PipelineBuilder':
        """设置文档读取器"""
        self._reader = reader
        return self
    
    def with_extractor(self, extractor: ILLMExtractor) -> 'PipelineBuilder':
        """设置 LLM 提取器"""
        self._extractor = extractor
        return self
    
    def with_notifier(self, notifier: INotifier) -> 'PipelineBuilder':
        """设置通知器"""
        self._notifier = notifier
        return self
    
    def with_concurrency(self, max_concurrency: int) -> 'PipelineBuilder':
        """设置最大并发数"""
        self._max_concurrency = max_concurrency
        return self
    
    def with_retry(
        self,
        max_retries: int,
        min_wait: int = 1,
        max_wait: int = 10
    ) -> 'PipelineBuilder':
        """设置重试策略"""
        self._max_retries = max_retries
        self._retry_min_wait = min_wait
        self._retry_max_wait = max_wait
        return self
    
    def build(self) -> ExtractionPipeline:
        """构建 Pipeline 实例"""
        if not self._reader:
            raise ValueError("必须设置 reader")
        if not self._extractor:
            raise ValueError("必须设置 extractor")
        
        return ExtractionPipeline(
            reader=self._reader,
            extractor=self._extractor,
            notifier=self._notifier,
            max_concurrency=self._max_concurrency,
            max_retries=self._max_retries,
            retry_min_wait=self._retry_min_wait,
            retry_max_wait=self._retry_max_wait
        )
