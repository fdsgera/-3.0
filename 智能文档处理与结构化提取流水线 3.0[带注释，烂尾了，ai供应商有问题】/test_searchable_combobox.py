"""
可搜索下拉组件测试脚本
用于独立测试 SearchableComboBox 组件的功能
"""
import sys
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt

# 添加 src 目录到路径
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
if os.path.exists(src_dir):
    sys.path.insert(0, src_dir)

from src.gui.searchable_combobox import SearchableComboBox
from src.gui.model_presets import get_all_models, get_default_model


class TestWindow(QWidget):
    """测试窗口"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """初始化 UI"""
        self.setWindowTitle("可搜索下拉组件测试")
        self.setGeometry(100, 100, 600, 400)
        
        layout = QVBoxLayout()
        
        # 标题
        title = QLabel("可搜索下拉组件功能测试")
        title.setStyleSheet("font-size: 16pt; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # 说明
        instruction = QLabel(
            "1. 点击下拉框查看所有预设模型\n"
            "2. 输入关键词（如 'sonnet'）进行模糊搜索\n"
            "3. 选择或输入模型名称\n"
            "4. 点击按钮查看当前选中的值"
        )
        instruction.setStyleSheet("margin: 10px; color: #666;")
        layout.addWidget(instruction)
        
        # 创建可搜索下拉组件
        label = QLabel("选择模型:")
        label.setStyleSheet("font-weight: bold; margin-top: 20px;")
        layout.addWidget(label)
        
        self.combo = SearchableComboBox()
        self.combo.setMinimumHeight(40)
        self.combo.setStyleSheet("""
            QComboBox {
                background-color: #f0f0f0;
                color: #000000;
                border: 2px solid #cccccc;
                border-radius: 4px;
                padding: 5px 10px;
                font-size: 11pt;
            }
            QComboBox:hover {
                border: 2px solid #0078d4;
            }
            QComboBox:focus {
                border: 2px solid #0078d4;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #000000;
                margin-right: 10px;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                color: #000000;
                border: 2px solid #0078d4;
                selection-background-color: #0078d4;
                selection-color: #ffffff;
                outline: none;
            }
            QComboBox QAbstractItemView::item {
                padding: 10px;
                min-height: 30px;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: #e6f2ff;
            }
        """)
        
        # 加载模型列表
        models = get_all_models()
        self.combo.add_items(models)
        
        # 设置默认值
        default_model = get_default_model()
        self.combo.set_current_text(default_model)
        
        layout.addWidget(self.combo)
        
        # 结果显示
        self.result_label = QLabel(f"当前选中: {default_model}")
        self.result_label.setStyleSheet(
            "margin: 20px; padding: 10px; "
            "background-color: #e6f2ff; "
            "border: 1px solid #0078d4; "
            "border-radius: 4px; "
            "font-size: 10pt;"
        )
        layout.addWidget(self.result_label)
        
        # 测试按钮
        btn_layout = QVBoxLayout()
        
        get_value_btn = QPushButton("获取当前值")
        get_value_btn.clicked.connect(self.show_current_value)
        get_value_btn.setMinimumHeight(40)
        btn_layout.addWidget(get_value_btn)
        
        set_value_btn = QPushButton("设置为 claude-3-5-sonnet-20241022")
        set_value_btn.clicked.connect(self.set_test_value)
        set_value_btn.setMinimumHeight(40)
        btn_layout.addWidget(set_value_btn)
        
        clear_btn = QPushButton("清空列表")
        clear_btn.clicked.connect(self.clear_list)
        clear_btn.setMinimumHeight(40)
        btn_layout.addWidget(clear_btn)
        
        reload_btn = QPushButton("重新加载列表")
        reload_btn.clicked.connect(self.reload_list)
        reload_btn.setMinimumHeight(40)
        btn_layout.addWidget(reload_btn)
        
        layout.addLayout(btn_layout)
        
        # 统计信息
        self.stats_label = QLabel(f"模型总数: {len(models)}")
        self.stats_label.setStyleSheet("margin: 10px; color: #666; font-size: 9pt;")
        layout.addWidget(self.stats_label)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def show_current_value(self):
        """显示当前选中的值"""
        current = self.combo.get_current_text()
        self.result_label.setText(f"当前选中: {current}")
        print(f"[测试] 当前值: {current}")
    
    def set_test_value(self):
        """设置测试值"""
        test_value = "claude-3-5-sonnet-20241022"
        self.combo.set_current_text(test_value)
        self.result_label.setText(f"已设置为: {test_value}")
        print(f"[测试] 设置值: {test_value}")
    
    def clear_list(self):
        """清空列表"""
        self.combo.clear_items()
        self.result_label.setText("列表已清空")
        self.stats_label.setText("模型总数: 0")
        print("[测试] 列表已清空")
    
    def reload_list(self):
        """重新加载列表"""
        models = get_all_models()
        self.combo.clear_items()
        self.combo.add_items(models)
        default_model = get_default_model()
        self.combo.set_current_text(default_model)
        self.result_label.setText(f"列表已重新加载，当前选中: {default_model}")
        self.stats_label.setText(f"模型总数: {len(models)}")
        print(f"[测试] 列表已重新加载，共 {len(models)} 个模型")


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    window = TestWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
