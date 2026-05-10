"""
异步任务处理线程
职责：在后台线程中运行 asyncio 事件循环，避免阻塞 UI 主线程
"""
import asyncio
import os
from typing import List, Dict, Any
from PyQt6.QtCore import QThread, pyqtSignal, QObject
from pydantic import BaseModel

# ✅ 修复后的导入：使用相对导入从 src 包导入
from ..implementations import LocalDocumentReader, AnthropicHaikuExtractor
from ..pipeline import PipelineBuilder


class InvoiceSchema(BaseModel):
    """发票信息提取 Schema"""
    invoice_number: str = ""
    invoice_date: str = ""
    seller_name: str = ""
    buyer_name: str = ""
    total_amount: float = 0.0
    tax_amount: float = 0.0


class ExtractionWorker(QObject):
    """
    提取工作器（运行在独立线程中）
    职责：执行异步文档提取任务，通过信号通知主线程
    
    设计说明：
    - 继承 QObject 以支持信号机制
    - 在 QThread 中运行，避免阻塞 UI
    - 使用 asyncio 事件循环处理高并发任务
    """
    
    # 定义信号（Signals）- 用于与主线程通信
    progress_updated = pyqtSignal(int, int)  # (当前进度, 总数)
    file_status_updated = pyqtSignal(str, str, str)  # (文件路径, 状态, 消息)
    log_message = pyqtSignal(str, str)  # (日志内容, 级别: info/warning/error/success)
    task_completed = pyqtSignal(list)  # 任务完成，返回结果列表
    task_failed = pyqtSignal(str)  # 任务失败，返回错误信息
    
    def __init__(self, api_key: str, base_url: str = "", model_name: str = "claude-3-haiku-20240307"):
        """
        初始化提取工作器
        
        Args:
            api_key: Anthropic API 密钥
            base_url: API 代理地址（可选）
            model_name: 模型名称（用户可自定义）
        """
        super().__init__()
        self.api_key = api_key
        self.base_url = base_url if base_url else None
        self.model_name = model_name
        self.is_cancelled = False
    
    def cancel(self):
        """取消任务"""
        self.is_cancelled = True
        self.log_message.emit("⚠️ 用户取消任务", "warning")
    
    def run_extraction(self, file_paths: List[str], schema_type: str = "invoice"):
        """
        运行提取任务（在 QThread 中调用）
        
        Args:
            file_paths: 文档路径列表
            schema_type: Schema 类型
        """
        try:
            # 创建新的事件循环（避免与主线程冲突）
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                # 运行异步任务
                loop.run_until_complete(
                    self._async_extraction(file_paths, schema_type)
                )
            finally:
                loop.close()
                
        except Exception as e:
            self.log_message.emit(f"❌ 任务执行失败: {str(e)}", "error")
            self.task_failed.emit(str(e))
    
    async def _async_extraction(self, file_paths: List[str], schema_type: str):
        """
        异步提取逻辑（核心方法）
        
        Args:
            file_paths: 文档路径列表
            schema_type: Schema 类型
        """
        try:
            self.log_message.emit(f"🚀 开始处理 {len(file_paths)} 个文档", "info")
            
            # 1. 构建 Pipeline（依赖注入）
            pipeline = self._build_pipeline()
            
            # 2. 选择 Schema
            schema = self._get_schema(schema_type)
            
            # 3. 逐个处理文档（便于实时更新进度）
            results = []
            for index, file_path in enumerate(file_paths):
                # 检查是否取消
                if self.is_cancelled:
                    self.log_message.emit("⚠️ 任务已取消", "warning")
                    return
                
                # 更新进度
                self.progress_updated.emit(index, len(file_paths))
                self.file_status_updated.emit(file_path, "processing", "处理中...")
                self.log_message.emit(f"📄 正在处理: {os.path.basename(file_path)}", "info")
                
                # 执行提取
                try:
                    result = await pipeline.process_single(file_path, schema)
                    results.append(result)
                    
                    if result.success:
                        self.file_status_updated.emit(
                            file_path, 
                            "success", 
                            f"✅ 成功 ({result.duration:.2f}s)"
                        )
                        self.log_message.emit(
                            f"✅ {os.path.basename(file_path)} 提取成功", 
                            "success"
                        )
                    else:
                        self.file_status_updated.emit(
                            file_path, 
                            "failed", 
                            f"❌ 失败: {result.error}"
                        )
                        self.log_message.emit(
                            f"❌ {os.path.basename(file_path)} 提取失败: {result.error}", 
                            "error"
                        )
                        
                except Exception as e:
                    self.file_status_updated.emit(
                        file_path, 
                        "failed", 
                        f"❌ 异常: {str(e)}"
                    )
                    self.log_message.emit(
                        f"❌ {os.path.basename(file_path)} 发生异常: {str(e)}", 
                        "error"
                    )
            
            # 4. 更新最终进度
            self.progress_updated.emit(len(file_paths), len(file_paths))
            
            # 5. 统计结果
            success_count = sum(1 for r in results if r.success)
            failure_count = len(results) - success_count
            
            self.log_message.emit(
                f"🎉 任务完成！成功: {success_count}, 失败: {failure_count}", 
                "success"
            )
            
            # 6. 发送完成信号
            self.task_completed.emit(results)
            
        except Exception as e:
            self.log_message.emit(f"❌ 提取过程发生错误: {str(e)}", "error")
            self.task_failed.emit(str(e))
    
    def _build_pipeline(self):
        """
        构建提取流水线
        
        Returns:
            ExtractionPipeline 实例
        """
        # 创建文档读取器
        reader = LocalDocumentReader()
        
        # 创建 LLM 提取器（支持自定义 base_url 和 model_name）
        # 🔧 智能代理策略：
        # - 使用中转服务时：自动直连（不走本地代理）
        # - 访问官方 API 时：自动使用系统代理
        extractor = AnthropicHaikuExtractor(
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.model_name  # 使用用户配置的模型名称
        )
        
        # 使用 Builder 模式构建 Pipeline
        pipeline = (
            PipelineBuilder()
            .with_reader(reader)
            .with_extractor(extractor)
            .with_notifier(None)  # GUI 模式不需要通知器
            .with_concurrency(3)  # GUI 模式降低并发，避免过度占用资源
            .with_retry(max_retries=2)
            .build()
        )
        
        return pipeline
    
    def _get_schema(self, schema_type: str):
        """
        根据类型获取 Schema
        
        Args:
            schema_type: Schema 类型名称
            
        Returns:
            Pydantic Schema 类
        """
        schema_map = {
            "invoice": InvoiceSchema,
            # 可以在这里添加更多 Schema 类型
        }
        
        return schema_map.get(schema_type, InvoiceSchema)


class ExtractionThread(QThread):
    """
    提取线程（QThread 包装器）
    职责：管理 ExtractionWorker 的生命周期
    """
    
    def __init__(self, api_key: str, base_url: str, model_name: str, file_paths: List[str], schema_type: str = "invoice"):
        """
        初始化提取线程
        
        Args:
            api_key: API 密钥
            base_url: API 代理地址
            model_name: 模型名称
            file_paths: 文档路径列表
            schema_type: Schema 类型
        """
        super().__init__()
        self.api_key = api_key
        self.base_url = base_url
        self.model_name = model_name
        self.file_paths = file_paths
        self.schema_type = schema_type
        self.worker = None
    
    def run(self):
        """线程运行方法（由 QThread 自动调用）"""
        # 在线程中创建 Worker
        self.worker = ExtractionWorker(self.api_key, self.base_url, self.model_name)
        
        # 运行提取任务
        self.worker.run_extraction(self.file_paths, self.schema_type)
    
    def cancel(self):
        """取消任务"""
        if self.worker:
            self.worker.cancel()
