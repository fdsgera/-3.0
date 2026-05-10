"""
可搜索下拉组件 (Searchable ComboBox)
职责：提供支持模糊搜索和过滤的下拉列表组件
"""
from typing import List, Optional
from PyQt6.QtWidgets import QComboBox, QCompleter
from PyQt6.QtCore import Qt, QSortFilterProxyModel
from PyQt6.QtGui import QStandardItemModel, QStandardItem


class SearchableComboBox(QComboBox):
    """
    可搜索的下拉框组件
    支持：
    1. 输入时实时过滤
    2. 模糊匹配
    3. 保留原始选项列表
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 设置为可编辑，允许用户输入
        self.setEditable(True)
        
        # 设置插入策略：不自动插入新项
        self.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        
        # 创建过滤模型
        self.proxy_model = QSortFilterProxyModel(self)
        self.proxy_model.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.proxy_model.setFilterKeyColumn(0)  # 过滤第一列
        
        # 创建数据模型
        self.source_model = QStandardItemModel(self)
        self.proxy_model.setSourceModel(self.source_model)
        
        # 设置模型
        self.setModel(self.proxy_model)
        
        # 创建自动完成器
        self.completer_obj = QCompleter(self.proxy_model, self)
        self.completer_obj.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.completer_obj.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.setCompleter(self.completer_obj)
        
        # 连接信号：当文本改变时触发过滤
        self.lineEdit().textEdited.connect(self.on_text_edited)
        
        # 保存原始项列表
        self.original_items: List[str] = []
    
    def add_items(self, items: List[str]):
        """
        添加多个选项
        
        Args:
            items: 选项列表
        """
        self.original_items = items.copy()
        self.source_model.clear()
        
        for item in items:
            standard_item = QStandardItem(item)
            self.source_model.appendRow(standard_item)
    
    def add_item(self, item: str):
        """
        添加单个选项
        
        Args:
            item: 选项文本
        """
        self.original_items.append(item)
        standard_item = QStandardItem(item)
        self.source_model.appendRow(standard_item)
    
    def on_text_edited(self, text: str):
        """
        文本编辑时的回调
        实现模糊搜索过滤
        
        Args:
            text: 用户输入的文本
        """
        # 设置过滤规则（包含匹配）
        self.proxy_model.setFilterFixedString(text)
        
        # 显示下拉列表
        if text:
            self.showPopup()
    
    def get_current_text(self) -> str:
        """
        获取当前文本
        
        Returns:
            当前输入框的文本
        """
        return self.currentText()
    
    def set_current_text(self, text: str):
        """
        设置当前文本
        
        Args:
            text: 要设置的文本
        """
        # 查找匹配的索引
        index = self.findText(text, Qt.MatchFlag.MatchExactly)
        if index >= 0:
            self.setCurrentIndex(index)
        else:
            # 如果没有找到，直接设置文本
            self.setEditText(text)
    
    def clear_items(self):
        """清空所有选项"""
        self.original_items.clear()
        self.source_model.clear()
    
    def get_all_items(self) -> List[str]:
        """
        获取所有原始选项
        
        Returns:
            所有选项的列表
        """
        return self.original_items.copy()
