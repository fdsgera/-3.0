"""
通知器实现
职责：实现 INotifier 接口，支持多种通知渠道
设计原则：策略模式 - 不同的通知方式作为可互换的策略
"""
import json
from typing import Optional, Dict, Any
from datetime import datetime

from ..interfaces import INotifier
from ..exceptions import NotificationError


class WebhookNotifier(INotifier):
    """
    Webhook 通知器
    职责：通过 HTTP Webhook 发送通知消息
    适用场景：钉钉、企业微信、Slack、自定义监控系统等
    """
    
    def __init__(
        self,
        webhook_url: str,
        timeout: int = 10,
        custom_headers: Optional[Dict[str, str]] = None
    ):
        """
        初始化 Webhook 通知器
        
        Args:
            webhook_url: Webhook 接收地址
            timeout: 请求超时时间（秒）
            custom_headers: 自定义 HTTP 请求头
        """
        self.webhook_url = webhook_url
        self.timeout = timeout
        self.custom_headers = custom_headers or {}
        
        # 延迟导入
        try:
            import aiohttp
            self.aiohttp = aiohttp
        except ImportError:
            raise NotificationError(
                "缺少依赖: aiohttp. 请运行: pip install aiohttp"
            )
    
    async def send_alert(self, message: str, level: str = "info") -> bool:
        """
        发送 Webhook 通知
        
        Args:
            message: 通知内容
            level: 通知级别 (info/warning/error/success)
            
        Returns:
            bool: 发送是否成功
            
        Raises:
            NotificationError: 发送失败时抛出
        """
        try:
            # 构建通知负载
            payload = self._build_payload(message, level)
            
            # 发送 HTTP POST 请求
            async with self.aiohttp.ClientSession() as session:
                async with session.post(
                    self.webhook_url,
                    json=payload,
                    headers=self.custom_headers,
                    timeout=self.aiohttp.ClientTimeout(total=self.timeout)
                ) as response:
                    # 检查响应状态
                    if response.status >= 400:
                        error_text = await response.text()
                        raise NotificationError(
                            f"Webhook 请求失败 (HTTP {response.status}): {error_text}"
                        )
                    
                    return True
                    
        except self.aiohttp.ClientError as e:
            raise NotificationError(f"Webhook 网络请求失败: {str(e)}") from e
        except Exception as e:
            raise NotificationError(f"发送通知失败: {str(e)}") from e
    
    def _build_payload(self, message: str, level: str) -> Dict[str, Any]:
        """
        构建通知负载
        职责：将消息格式化为标准的 JSON 结构
        """
        # 根据级别选择颜色/图标（可根据实际 Webhook 格式调整）
        level_config = {
            "info": {"color": "#1890ff", "icon": "ℹ️"},
            "success": {"color": "#52c41a", "icon": "✅"},
            "warning": {"color": "#faad14", "icon": "⚠️"},
            "error": {"color": "#f5222d", "icon": "❌"}
        }
        
        config = level_config.get(level, level_config["info"])
        
        return {
            "msg_type": "text",
            "content": {
                "text": f"{config['icon']} [{level.upper()}] {message}"
            },
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "color": config["color"]
        }


class DingTalkNotifier(INotifier):
    """
    钉钉通知器
    职责：通过钉钉机器人发送通知
    特点：支持钉钉特有的消息格式（Markdown、卡片等）
    """
    
    def __init__(
        self,
        webhook_url: str,
        secret: Optional[str] = None,
        at_mobiles: Optional[list] = None,
        at_all: bool = False
    ):
        """
        初始化钉钉通知器
        
        Args:
            webhook_url: 钉钉机器人 Webhook 地址
            secret: 钉钉机器人加签密钥（可选）
            at_mobiles: @指定手机号列表
            at_all: 是否 @所有人
        """
        self.webhook_url = webhook_url
        self.secret = secret
        self.at_mobiles = at_mobiles or []
        self.at_all = at_all
        
        try:
            import aiohttp
            self.aiohttp = aiohttp
        except ImportError:
            raise NotificationError("缺少依赖: aiohttp")
    
    async def send_alert(self, message: str, level: str = "info") -> bool:
        """
        发送钉钉通知
        
        Args:
            message: 通知内容
            level: 通知级别
            
        Returns:
            bool: 发送是否成功
        """
        try:
            # 构建钉钉消息格式
            payload = self._build_dingtalk_payload(message, level)
            
            # 如果配置了加签，计算签名
            url = self.webhook_url
            if self.secret:
                url = self._sign_url(url)
            
            # 发送请求
            async with self.aiohttp.ClientSession() as session:
                async with session.post(url, json=payload) as response:
                    result = await response.json()
                    
                    # 钉钉返回格式: {"errcode": 0, "errmsg": "ok"}
                    if result.get("errcode") != 0:
                        raise NotificationError(
                            f"钉钉通知发送失败: {result.get('errmsg')}"
                        )
                    
                    return True
                    
        except Exception as e:
            raise NotificationError(f"钉钉通知失败: {str(e)}") from e
    
    def _build_dingtalk_payload(self, message: str, level: str) -> Dict[str, Any]:
        """构建钉钉消息负载"""
        level_emoji = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }
        
        emoji = level_emoji.get(level, "📢")
        
        return {
            "msgtype": "text",
            "text": {
                "content": f"{emoji} [{level.upper()}]\n{message}"
            },
            "at": {
                "atMobiles": self.at_mobiles,
                "isAtAll": self.at_all
            }
        }
    
    def _sign_url(self, url: str) -> str:
        """
        钉钉加签算法
        职责：为 Webhook URL 添加时间戳和签名参数
        """
        import time
        import hmac
        import hashlib
        import base64
        from urllib.parse import quote_plus
        
        timestamp = str(round(time.time() * 1000))
        secret_enc = self.secret.encode('utf-8')
        string_to_sign = f'{timestamp}\n{self.secret}'
        string_to_sign_enc = string_to_sign.encode('utf-8')
        
        hmac_code = hmac.new(
            secret_enc,
            string_to_sign_enc,
            digestmod=hashlib.sha256
        ).digest()
        
        sign = quote_plus(base64.b64encode(hmac_code))
        
        return f"{url}&timestamp={timestamp}&sign={sign}"


class ConsoleNotifier(INotifier):
    """
    控制台通知器（用于开发和测试）
    职责：将通知消息输出到控制台
    特点：轻量级、无外部依赖、适合本地调试
    """
    
    def __init__(self, use_color: bool = True):
        """
        初始化控制台通知器
        
        Args:
            use_color: 是否使用 ANSI 颜色代码
        """
        self.use_color = use_color
        
        # ANSI 颜色代码
        self.colors = {
            "info": "\033[94m",      # 蓝色
            "success": "\033[92m",   # 绿色
            "warning": "\033[93m",   # 黄色
            "error": "\033[91m",     # 红色
            "reset": "\033[0m"       # 重置
        }
    
    async def send_alert(self, message: str, level: str = "info") -> bool:
        """
        输出通知到控制台
        
        Args:
            message: 通知内容
            level: 通知级别
            
        Returns:
            bool: 始终返回 True（控制台输出不会失败）
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if self.use_color:
            color = self.colors.get(level, self.colors["info"])
            reset = self.colors["reset"]
            print(f"{color}[{timestamp}] [{level.upper()}] {message}{reset}")
        else:
            print(f"[{timestamp}] [{level.upper()}] {message}")
        
        return True


class CompositeNotifier(INotifier):
    """
    组合通知器
    职责：同时向多个通知渠道发送消息
    设计模式：组合模式 - 将多个通知器组合为一个统一接口
    """
    
    def __init__(self, notifiers: list[INotifier]):
        """
        初始化组合通知器
        
        Args:
            notifiers: 通知器列表
        """
        self.notifiers = notifiers
    
    async def send_alert(self, message: str, level: str = "info") -> bool:
        """
        向所有通知器发送消息
        
        Args:
            message: 通知内容
            level: 通知级别
            
        Returns:
            bool: 所有通知器都成功返回 True，否则返回 False
        """
        import asyncio
        
        # 并发发送到所有通知器
        tasks = [
            notifier.send_alert(message, level)
            for notifier in self.notifiers
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 检查是否有失败的通知
        success_count = sum(1 for r in results if r is True)
        
        if success_count < len(self.notifiers):
            # 记录失败的通知器（但不抛出异常，避免影响主流程）
            failures = [
                str(r) for r in results 
                if isinstance(r, Exception)
            ]
            print(f"部分通知发送失败: {failures}")
            return False
        
        return True
