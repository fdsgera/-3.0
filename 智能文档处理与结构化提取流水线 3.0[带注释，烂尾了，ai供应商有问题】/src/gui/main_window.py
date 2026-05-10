"""
PyQt6 主窗口类
职责：构建企业级 GUI 界面，管理用户交互
"""
import os
import json
from pathlib import Path
from typing import List, Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QProgressBar,
    QTextEdit, QFileDialog, QMessageBox, QGroupBox,
    QHeaderView, QSplitter
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon, QColor

from .config_manager import ConfigManager
from .extraction_thread import ExtractionThread, ExtractionWorker
from .path_utils import get_output_path
from .searchable_combobox import SearchableComboBox
from .model_presets import get_all_models, get_default_model


class MainWindow(QMainWindow):
    """
    主窗口类
    职责：管理整个应用的 UI 和业务逻辑
    """
    
    def __init__(self):
        super().__init__()
        
        # 初始化配置管理器
        self.config_manager = ConfigManager()
        
        # 初始化变量
        self.file_list: List[str] = []
        self.extraction_thread: Optional[ExtractionThread] = None
        self.is_processing = False
        
        # 初始化 UI
        self.init_ui()
        
        # 加载配置
        self.load_config_to_ui()
    
    def init_ui(self):
        """初始化用户界面"""
        # 设置窗口属性
        self.setWindowTitle("企业级智能文档提取工作站 v2.0")
        self.setMinimumSize(1200, 800)
        
        # 恢复窗口位置和大小
        geometry = self.config_manager.get("window_geometry", {})
        self.setGeometry(
            geometry.get("x", 100),
            geometry.get("y", 100),
            geometry.get("width", 1200),
            geometry.get("height", 800)
        )
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # 创建标签页
        self.tab_widget = QTabWidget()
        self.tab_widget.setFont(QFont("Microsoft YaHei", 10))
        
        # 添加各个标签页
        self.tab_widget.addTab(self.create_workspace_tab(), "📁 任务处理")
        self.tab_widget.addTab(self.create_settings_tab(), "⚙️ 系统配置")
        
        main_layout.addWidget(self.tab_widget)
        
        # 创建日志区域（底部）
        log_group = QGroupBox("📋 实时日志")
        log_group.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        self.log_text.setFont(QFont("Consolas", 9))
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                padding: 8px;
            }
        """)
        
        log_layout.addWidget(self.log_text)
        log_group.setLayout(log_layout)
        main_layout.addWidget(log_group)
        
        # 添加欢迎日志
        self.append_log("🎉 欢迎使用企业级智能文档提取工作站 v2.0", "info")
        self.append_log("💡 提示：请先在【系统配置】页面配置 API Key", "info")
    
    def create_settings_tab(self) -> QWidget:
        """创建系统配置标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # API 配置组
        api_group = QGroupBox("🔑 API 配置")
        api_group.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        api_layout = QVBoxLayout()
        api_layout.setSpacing(10)
        
        # API Key 输入
        api_key_label = QLabel("Anthropic API Key:")
        api_key_label.setFont(QFont("Microsoft YaHei", 9))
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_input.setPlaceholderText("请输入您的 Anthropic API Key")
        self.api_key_input.setMinimumHeight(35)
        
        # 显示/隐藏 API Key 按钮
        api_key_layout = QHBoxLayout()
        api_key_layout.addWidget(self.api_key_input)
        
        self.toggle_api_key_btn = QPushButton("👁️ 显示")
        self.toggle_api_key_btn.setMaximumWidth(80)
        self.toggle_api_key_btn.clicked.connect(self.toggle_api_key_visibility)
        api_key_layout.addWidget(self.toggle_api_key_btn)
        
        # Base URL 输入
        base_url_label = QLabel("API Base URL (可选，留空使用官方地址):")
        base_url_label.setFont(QFont("Microsoft YaHei", 9))
        self.base_url_input = QLineEdit()
        self.base_url_input.setPlaceholderText("例如: https://your-proxy.com/v1")
        self.base_url_input.setMinimumHeight(35)
        
        # 模型名称下拉选择（支持搜索）
        model_name_label = QLabel("模型名称 (Model):")
        model_name_label.setFont(QFont("Microsoft YaHei", 9))
        
        # 创建可搜索下拉组件
        self.model_name_input = SearchableComboBox()
        self.model_name_input.setMinimumHeight(35)
        self.model_name_input.setStyleSheet("""
            QComboBox {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                padding: 5px 10px;
                font-size: 10pt;
            }
            QComboBox:hover {
                border: 1px solid #0078d4;
            }
            QComboBox:focus {
                border: 1px solid #0078d4;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #ffffff;
                margin-right: 10px;
            }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 1px solid #3c3c3c;
                selection-background-color: #0078d4;
                selection-color: #ffffff;
                outline: none;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px;
                min-height: 25px;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: #3c3c3c;
            }
        """)
        
        # 加载预设模型列表
        self.model_name_input.add_items(get_all_models())
        
        # 添加提示标签
        model_hint_label = QLabel("💡 提示：可以输入关键词搜索模型，或直接输入任何模型 ID，由 API 服务端决定是否支持")
        model_hint_label.setFont(QFont("Microsoft YaHei", 8))
        model_hint_label.setStyleSheet("color: #888888;")
        
        # 添加刷新按钮（用于从 API 动态获取模型列表）
        model_controls_layout = QHBoxLayout()
        model_controls_layout.addWidget(self.model_name_input)
        
        refresh_models_btn = QPushButton("🔄 刷新")
        refresh_models_btn.setMaximumWidth(80)
        refresh_models_btn.setMinimumHeight(35)
        refresh_models_btn.setToolTip("从 API 服务端获取可用模型列表")
        refresh_models_btn.setStyleSheet("""
            QPushButton {
                background-color: #3c3c3c;
                color: #ffffff;
                border: 1px solid #555555;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #4c4c4c;
                border: 1px solid #0078d4;
            }
            QPushButton:pressed {
                background-color: #2c2c2c;
            }
        """)
        refresh_models_btn.clicked.connect(self.refresh_model_list)
        model_controls_layout.addWidget(refresh_models_btn)
        
        api_layout.addWidget(api_key_label)
        api_layout.addLayout(api_key_layout)
        api_layout.addWidget(base_url_label)
        api_layout.addWidget(self.base_url_input)
        api_layout.addWidget(model_name_label)
        api_layout.addLayout(model_controls_layout)
        api_layout.addWidget(model_hint_label)
        
        api_group.setLayout(api_layout)
        layout.addWidget(api_group)
        
        # 保存按钮
        save_btn = QPushButton("💾 保存并验证连接")
        save_btn.setMinimumHeight(45)
        save_btn.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
        """)
        save_btn.clicked.connect(self.save_config)
        layout.addWidget(save_btn)
        
        # 添加弹性空间
        layout.addStretch()
        
        return widget
    
    def create_workspace_tab(self) -> QWidget:
        """创建任务处理标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # 顶部操作区
        top_layout = QHBoxLayout()
        
        add_files_btn = QPushButton("📄 添加文件")
        add_files_btn.setMinimumHeight(40)
        add_files_btn.clicked.connect(self.add_files)
        
        add_folder_btn = QPushButton("📁 添加文件夹")
        add_folder_btn.setMinimumHeight(40)
        add_folder_btn.clicked.connect(self.add_folder)
        
        clear_btn = QPushButton("🗑️ 清空列表")
        clear_btn.setMinimumHeight(40)
        clear_btn.clicked.connect(self.clear_file_list)
        
        top_layout.addWidget(add_files_btn)
        top_layout.addWidget(add_folder_btn)
        top_layout.addWidget(clear_btn)
        top_layout.addStretch()
        
        layout.addLayout(top_layout)
        
        # 文件列表表格
        self.file_table = QTableWidget()
        self.file_table.setColumnCount(4)
        self.file_table.setHorizontalHeaderLabels(["文件名", "文件类型", "状态", "完整路径"])
        self.file_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.file_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.file_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.file_table.setColumnHidden(3, True)
        self.file_table.setAlternatingRowColors(True)
        self.file_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        
        layout.addWidget(self.file_table)
        
        # 底部控制区
        bottom_layout = QVBoxLayout()
        
        # 进度条
        progress_layout = QHBoxLayout()
        progress_label = QLabel("处理进度:")
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(30)
        self.progress_bar.setValue(0)
        progress_layout.addWidget(progress_label)
        progress_layout.addWidget(self.progress_bar)
        
        bottom_layout.addLayout(progress_layout)
        
        # 开始按钮
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("🚀 开始提取")
        self.start_btn.setMinimumHeight(50)
        self.start_btn.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #16c60c;
                color: white;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #13a10e;
            }
            QPushButton:pressed {
                background-color: #0e7a0b;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        self.start_btn.clicked.connect(self.start_extraction)
        
        self.cancel_btn = QPushButton("⏹️ 取消任务")
        self.cancel_btn.setMinimumHeight(50)
        self.cancel_btn.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #e81123;
                color: white;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #c50f1f;
            }
            QPushButton:pressed {
                background-color: #a80000;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        self.cancel_btn.clicked.connect(self.cancel_extraction)
        
        button_layout.addWidget(self.start_btn)
        button_layout.addWidget(self.cancel_btn)
        
        bottom_layout.addLayout(button_layout)
        layout.addLayout(bottom_layout)
        
        return widget
    
    def toggle_api_key_visibility(self):
        """切换 API Key 显示/隐藏"""
        if self.api_key_input.echoMode() == QLineEdit.EchoMode.Password:
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_api_key_btn.setText("🙈 隐藏")
        else:
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_api_key_btn.setText("👁️ 显示")
    
    def load_config_to_ui(self):
        """从配置加载到 UI"""
        self.api_key_input.setText(self.config_manager.get("api_key", ""))
        self.base_url_input.setText(self.config_manager.get("base_url", ""))
        # 使用 set_current_text 方法设置下拉框的值
        model_name = self.config_manager.get("model_name", get_default_model())
        self.model_name_input.set_current_text(model_name)
    
    def save_config(self):
        """保存配置"""
        api_key = self.api_key_input.text().strip()
        base_url = self.base_url_input.text().strip()
        # 使用 get_current_text 方法获取下拉框的值
        model_name = self.model_name_input.get_current_text().strip()
        
        if not api_key:
            QMessageBox.warning(self, "配置错误", "API Key 不能为空！")
            return
        
        if not model_name:
            QMessageBox.warning(self, "配置错误", "模型名称不能为空！\n\n请填入您要使用的模型 ID，例如：claude-3-haiku-20240307")
            return
        
        self.config_manager.set("api_key", api_key)
        self.config_manager.set("base_url", base_url)
        self.config_manager.set("model_name", model_name)
        
        if self.config_manager.save():
            QMessageBox.information(
                self, 
                "保存成功", 
                "配置已保存！\n\n提示：实际的 API 连接将在开始提取时验证。"
            )
            self.append_log("✅ 配置保存成功", "success")
        else:
            QMessageBox.critical(self, "保存失败", "配置保存失败，请检查文件权限。")
            self.append_log("❌ 配置保存失败", "error")
    
    def add_files(self):
        """添加文件"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择文档文件",
            self.config_manager.get("last_output_dir", ""),
            "文档文件 (*.pdf *.docx *.txt);;所有文件 (*.*)"
        )
        
        if files:
            for file_path in files:
                if file_path not in self.file_list:
                    self.file_list.append(file_path)
                    self.add_file_to_table(file_path)
            
            self.append_log(f"📄 添加了 {len(files)} 个文件", "info")
    
    def add_folder(self):
        """添加文件夹"""
        folder = QFileDialog.getExistingDirectory(
            self,
            "选择文件夹",
            self.config_manager.get("last_output_dir", "")
        )
        
        if folder:
            count = 0
            for root, dirs, files in os.walk(folder):
                for file in files:
                    if file.lower().endswith(('.pdf', '.docx', '.txt')):
                        file_path = os.path.join(root, file)
                        if file_path not in self.file_list:
                            self.file_list.append(file_path)
                            self.add_file_to_table(file_path)
                            count += 1
            
            self.append_log(f"📁 从文件夹添加了 {count} 个文件", "info")
    
    def add_file_to_table(self, file_path: str):
        """添加文件到表格"""
        row = self.file_table.rowCount()
        self.file_table.insertRow(row)
        
        filename = os.path.basename(file_path)
        self.file_table.setItem(row, 0, QTableWidgetItem(filename))
        
        ext = Path(file_path).suffix.upper()
        self.file_table.setItem(row, 1, QTableWidgetItem(ext))
        
        self.file_table.setItem(row, 2, QTableWidgetItem("等待中"))
        self.file_table.setItem(row, 3, QTableWidgetItem(file_path))
    
    def clear_file_list(self):
        """清空文件列表"""
        self.file_list.clear()
        self.file_table.setRowCount(0)
        self.progress_bar.setValue(0)
        self.append_log("🗑️ 已清空文件列表", "info")
    
    def start_extraction(self):
        """开始提取"""
        if not self.file_list:
            QMessageBox.warning(self, "无文件", "请先添加要处理的文件！")
            return
        
        is_valid, message = self.config_manager.validate_api_config()
        if not is_valid:
            QMessageBox.warning(self, "配置错误", f"{message}\n\n请先在【系统配置】页面配置 API Key。")
            self.tab_widget.setCurrentIndex(1)
            return
        
        self.is_processing = True
        self.start_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        
        for row in range(self.file_table.rowCount()):
            self.file_table.setItem(row, 2, QTableWidgetItem("等待中"))
        
        self.append_log(f"🚀 开始处理 {len(self.file_list)} 个文档", "info")
        
        self.extraction_thread = ExtractionThread(
            api_key=self.config_manager.get("api_key"),
            base_url=self.config_manager.get("base_url", ""),
            model_name=self.config_manager.get("model_name", "claude-3-haiku-20240307"),
            file_paths=self.file_list.copy(),
            schema_type="invoice"
        )
        
        self.extraction_thread.started.connect(self.connect_worker_signals)
        self.extraction_thread.start()
    
    def connect_worker_signals(self):
        """连接 Worker 信号"""
        if self.extraction_thread and self.extraction_thread.worker:
            worker = self.extraction_thread.worker
            worker.progress_updated.connect(self.update_progress)
            worker.file_status_updated.connect(self.update_file_status)
            worker.log_message.connect(self.append_log)
            worker.task_completed.connect(self.on_task_completed)
            worker.task_failed.connect(self.on_task_failed)
    
    def cancel_extraction(self):
        """取消提取"""
        if self.extraction_thread:
            self.extraction_thread.cancel()
            self.append_log("⚠️ 正在取消任务...", "warning")
    
    def update_progress(self, current: int, total: int):
        """更新进度条"""
        if total > 0:
            progress = int((current / total) * 100)
            self.progress_bar.setValue(progress)
    
    def update_file_status(self, file_path: str, status: str, message: str):
        """更新文件状态"""
        for row in range(self.file_table.rowCount()):
            if self.file_table.item(row, 3).text() == file_path:
                status_item = QTableWidgetItem(message)
                
                if status == "success":
                    status_item.setForeground(QColor(22, 198, 12))
                elif status == "failed":
                    status_item.setForeground(QColor(232, 17, 35))
                elif status == "processing":
                    status_item.setForeground(QColor(0, 120, 212))
                
                self.file_table.setItem(row, 2, status_item)
                break
    
    def append_log(self, message: str, level: str = "info"):
        """添加日志"""
        color_map = {
            "info": "#61afef",
            "success": "#98c379",
            "warning": "#e5c07b",
            "error": "#e06c75"
        }
        
        color = color_map.get(level, "#d4d4d4")
        self.log_text.append(f'<span style="color: {color};">{message}</span>')
        self.log_text.verticalScrollBar().setValue(
            self.log_text.verticalScrollBar().maximum()
        )
    
    def on_task_completed(self, results):
        """任务完成回调"""
        self.is_processing = False
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.progress_bar.setValue(100)
        
        success_count = sum(1 for r in results if r.success)
        failure_count = len(results) - success_count
        
        self.save_results(results)
        
        QMessageBox.information(
            self,
            "任务完成",
            f"文档提取完成！\n\n"
            f"成功: {success_count}\n"
            f"失败: {failure_count}\n\n"
            f"结果已保存到: extraction_results.json"
        )
    
    def on_task_failed(self, error_message: str):
        """任务失败回调"""
        self.is_processing = False
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        
        QMessageBox.critical(
            self,
            "任务失败",
            f"提取过程发生错误：\n\n{error_message}"
        )
    
    def save_results(self, results):
        """保存提取结果到文件"""
        try:
            output_file = get_output_path("extraction_results.json")
            
            output_data = []
            for result in results:
                output_data.append({
                    "file_path": result.file_path,
                    "success": result.success,
                    "data": result.data,
                    "error": result.error,
                    "duration": result.duration,
                    "timestamp": result.timestamp
                })
            
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            self.append_log(f"💾 结果已保存到 {output_file}", "success")
            
        except Exception as e:
            self.append_log(f"❌ 保存结果失败: {str(e)}", "error")
    
    def refresh_model_list(self):
        """
        从 API 服务端动态获取可用模型列表
        这是一个可选功能，用于从中转平台的 /v1/models 接口获取模型列表
        """
        api_key = self.api_key_input.text().strip()
        base_url = self.base_url_input.text().strip()
        
        if not api_key:
            QMessageBox.warning(
                self,
                "配置错误",
                "请先配置 API Key 后再刷新模型列表！"
            )
            return
        
        if not base_url:
            QMessageBox.information(
                self,
                "提示",
                "未配置 Base URL，将使用预设模型列表。\n\n"
                "如需从中转平台动态获取模型列表，请先配置 Base URL。"
            )
            return
        
        self.append_log("🔄 正在从 API 获取模型列表...", "info")
        
        try:
            import requests
            
            # 构建 API 请求
            models_url = base_url.rstrip('/') + '/models'
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            
            # 发送请求（设置超时）
            response = requests.get(models_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # 解析模型列表（兼容 OpenAI 格式）
                models = []
                if 'data' in data:
                    models = [model['id'] for model in data['data'] if 'id' in model]
                elif 'models' in data:
                    models = data['models']
                
                if models:
                    # 保存当前选中的模型
                    current_model = self.model_name_input.get_current_text()
                    
                    # 更新下拉列表
                    self.model_name_input.clear_items()
                    self.model_name_input.add_items(models)
                    
                    # 恢复之前选中的模型（如果存在）
                    if current_model in models:
                        self.model_name_input.set_current_text(current_model)
                    
                    self.append_log(f"✅ 成功获取 {len(models)} 个可用模型", "success")
                    QMessageBox.information(
                        self,
                        "刷新成功",
                        f"成功从 API 获取 {len(models)} 个可用模型！"
                    )
                else:
                    self.append_log("⚠️ API 返回的模型列表为空", "warning")
                    QMessageBox.warning(
                        self,
                        "模型列表为空",
                        "API 返回的模型列表为空，将继续使用预设列表。"
                    )
            else:
                error_msg = f"API 返回错误: {response.status_code}"
                self.append_log(f"❌ {error_msg}", "error")
                QMessageBox.warning(
                    self,
                    "获取失败",
                    f"{error_msg}\n\n将继续使用预设模型列表。"
                )
        
        except ImportError:
            QMessageBox.warning(
                self,
                "缺少依赖",
                "需要安装 requests 库才能使用此功能。\n\n"
                "请运行: pip install requests"
            )
            self.append_log("❌ 缺少 requests 库", "error")
        
        except requests.exceptions.Timeout:
            QMessageBox.warning(
                self,
                "请求超时",
                "连接 API 超时，请检查网络连接或 Base URL 配置。"
            )
            self.append_log("❌ API 请求超时", "error")
        
        except Exception as e:
            error_msg = f"获取模型列表失败: {str(e)}"
            self.append_log(f"❌ {error_msg}", "error")
            QMessageBox.warning(
                self,
                "获取失败",
                f"{error_msg}\n\n将继续使用预设模型列表。"
            )
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        geometry = self.geometry()
        self.config_manager.set("window_geometry", {
            "x": geometry.x(),
            "y": geometry.y(),
            "width": geometry.width(),
            "height": geometry.height()
        })
        self.config_manager.save()
        
        if self.is_processing:
            reply = QMessageBox.question(
                self,
                "确认退出",
                "当前有任务正在运行，确定要退出吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                if self.extraction_thread:
                    self.extraction_thread.cancel()
                    self.extraction_thread.wait(2000)
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()
