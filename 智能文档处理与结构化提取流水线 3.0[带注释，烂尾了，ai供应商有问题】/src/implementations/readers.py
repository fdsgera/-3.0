"""
文档读取器实现
职责：实现 IDocumentReader 接口，支持多种文档格式的读取
设计原则：单一职责 - 每个 Reader 只负责特定格式的解析
"""
import os
from pathlib import Path
from typing import Optional
import asyncio

from ..interfaces import IDocumentReader
from ..exceptions import DocumentReadError


class LocalDocumentReader(IDocumentReader):
    """
    本地文档读取器
    支持格式：TXT, DOCX, PDF
    职责：从本地文件系统读取文档并提取纯文本
    """
    
    def __init__(self, encoding: str = "utf-8"):
        """
        初始化本地文档读取器
        
        Args:
            encoding: 文本文件编码，默认 utf-8
        """
        self.encoding = encoding
        self._supported_extensions = {'.txt', '.docx', '.pdf'}
    
    async def read(self, file_path: str) -> str:
        """
        读取本地文档内容
        
        Args:
            file_path: 本地文件路径
            
        Returns:
            str: 提取的纯文本内容
            
        Raises:
            DocumentReadError: 文件不存在、格式不支持或读取失败
        """
        try:
            # 验证文件存在性
            if not os.path.exists(file_path):
                raise DocumentReadError(f"文件不存在: {file_path}")
            
            # 获取文件扩展名
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext not in self._supported_extensions:
                raise DocumentReadError(
                    f"不支持的文件格式: {file_ext}. "
                    f"支持的格式: {', '.join(self._supported_extensions)}"
                )
            
            # 根据文件类型选择对应的读取方法
            if file_ext == '.txt':
                return await self._read_txt(file_path)
            elif file_ext == '.docx':
                return await self._read_docx(file_path)
            elif file_ext == '.pdf':
                return await self._read_pdf(file_path)
            
        except DocumentReadError:
            raise
        except Exception as e:
            raise DocumentReadError(f"读取文档失败: {str(e)}") from e
    
    async def _read_txt(self, file_path: str) -> str:
        """读取纯文本文件"""
        def _sync_read():
            with open(file_path, 'r', encoding=self.encoding) as f:
                return f.read()
        
        # 使用 asyncio 在线程池中执行同步 I/O
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _sync_read)
    
    async def _read_docx(self, file_path: str) -> str:
        """
        读取 Word 文档
        使用 python-docx 库提取文本
        """
        def _sync_read():
            try:
                from docx import Document
            except ImportError:
                raise DocumentReadError(
                    "缺少依赖: python-docx. 请运行: pip install python-docx"
                )
            
            doc = Document(file_path)
            # 提取所有段落文本
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            return '\n'.join(paragraphs)
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _sync_read)
    
    async def _read_pdf(self, file_path: str) -> str:
        """
        读取 PDF 文档
        使用 PyPDF2 库提取文本
        """
        def _sync_read():
            try:
                from PyPDF2 import PdfReader
            except ImportError:
                raise DocumentReadError(
                    "缺少依赖: PyPDF2. 请运行: pip install PyPDF2"
                )
            
            reader = PdfReader(file_path)
            text_parts = []
            
            # 遍历所有页面提取文本
            for page in reader.pages:
                text = page.extract_text()
                if text.strip():
                    text_parts.append(text)
            
            if not text_parts:
                raise DocumentReadError(f"PDF 文件为空或无法提取文本: {file_path}")
            
            return '\n'.join(text_parts)
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _sync_read)


class CloudDocumentReader(IDocumentReader):
    """
    云端文档读取器（扩展示例）
    职责：从云存储（如 OSS、S3）下载并读取文档
    
    设计说明：
    这是一个扩展示例，展示如何通过实现相同接口来支持云端文档。
    实际使用时需要配置云存储的访问凭证。
    """
    
    def __init__(self, 
                 local_reader: Optional[IDocumentReader] = None,
                 temp_dir: str = "/tmp"):
        """
        初始化云端文档读取器
        
        Args:
            local_reader: 本地读取器实例（依赖注入）
            temp_dir: 临时文件存储目录
        """
        self.local_reader = local_reader or LocalDocumentReader()
        self.temp_dir = temp_dir
    
    async def read(self, file_path: str) -> str:
        """
        从云端下载文档并读取
        
        Args:
            file_path: 云端文件路径或 URL
            
        Returns:
            str: 提取的纯文本内容
        """
        try:
            # 1. 从云端下载到本地临时目录
            local_path = await self._download_from_cloud(file_path)
            
            # 2. 使用本地读取器读取（复用逻辑，避免重复代码）
            text = await self.local_reader.read(local_path)
            
            # 3. 清理临时文件
            await self._cleanup_temp_file(local_path)
            
            return text
            
        except Exception as e:
            raise DocumentReadError(f"云端文档读取失败: {str(e)}") from e
    
    async def _download_from_cloud(self, cloud_path: str) -> str:
        """
        从云端下载文件到本地
        
        注意：这是一个占位实现，实际使用时需要集成具体的云存储 SDK
        例如：阿里云 OSS、AWS S3、腾讯云 COS 等
        """
        # TODO: 实现实际的云端下载逻辑
        # 示例伪代码：
        # oss_client = oss2.Bucket(auth, endpoint, bucket_name)
        # local_path = os.path.join(self.temp_dir, os.path.basename(cloud_path))
        # oss_client.get_object_to_file(cloud_path, local_path)
        # return local_path
        
        raise NotImplementedError("云端下载功能需要根据实际云存储服务实现")
    
    async def _cleanup_temp_file(self, file_path: str):
        """清理临时文件"""
        def _sync_cleanup():
            if os.path.exists(file_path):
                os.remove(file_path)
        
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, _sync_cleanup)
