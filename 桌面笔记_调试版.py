import sys
import json
import os
import math
import glob
import logging
from datetime import datetime

# 配置日志 - 每次启动生成单独的日志文件
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)  # 确保日志文件夹存在

# 自动清理旧日志（保留最近10个）
def clean_old_logs(max_files=10):
    log_files = sorted(glob.glob(os.path.join(LOG_DIR, "debug_*.log")))
    if len(log_files) > max_files:
        for f in log_files[:-max_files]:
            os.remove(f)

clean_old_logs()

# 生成带时间戳的日志文件名
log_filename = os.path.join(LOG_DIR, f"debug_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(funcName)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)
logger.info(f"【日志文件】{log_filename}")

from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QTextEdit,
    QVBoxLayout, QHBoxLayout, QScrollArea, QMenu, QAction,
    QCheckBox, QInputDialog, QMessageBox, QScrollBar, QFrame,
    QSizePolicy, QPushButton, QDialog, QGridLayout,
    QGroupBox, QSpinBox, QTreeWidget, QTreeWidgetItem, QFormLayout,
    QShortcut, QColorDialog
)
from PyQt5.QtGui import (
    QPainter, QColor, QFont, QBrush, QPen, QPolygonF, QPolygon,
    QMouseEvent, QCursor, QPalette, QKeySequence
)
from PyQt5.QtCore import (
    Qt, QPoint, QRectF, QSize, QTimer, pyqtSignal, QPointF, QEvent
)

# ==================== 调试工具类 ====================
class DebugLogger:
    """调试日志工具类"""
    @staticmethod
    def log_func_entry(func_name, **kwargs):
        """记录函数入口"""
        params = ", ".join(f"{k}={v}" for k, v in kwargs.items())
        logger.debug(f"【入口】{func_name}({params})")
    
    @staticmethod
    def log_func_exit(func_name, result=None):
        """记录函数出口"""
        logger.debug(f"【出口】{func_name} -> {result}")
    
    @staticmethod
    def log_data_change(operation, data_type, data_id=None, details=None):
        """记录数据变更"""
        logger.info(f"【数据变更】{operation} {data_type} {data_id or ''} - {details or ''}")
    
    @staticmethod
    def log_ui_action(action, widget_name, details=None):
        """记录UI操作"""
        logger.info(f"【UI操作】{action} {widget_name} - {details or ''}")
    
    @staticmethod
    def log_error(func_name, error):
        """记录错误"""
        logger.error(f"【错误】{func_name}: {error}")

# ==================== 布局配置类 ====================
class LayoutConfig:
    """管理窗口布局配置的类"""
    def __init__(self):
        self.config_path = "layout_config.json"
        self.default_config = {
            "window": {
                "width": 800,
                "height": 550,
                "border_radius": 20,
                "border_color": "#daa520",
                "border_width": 3
            },
            "note_area": {
                "height": 380,
                "card_spacing": 25,
                "card_width": 100,
                "card_height": 115
            },
            "category_area": {
                "height": 40,
                "tag_radius": 12,
                "selected_color": "#daa520"
            },
            "debug_panel": {
                "visible": True,
                "text": "调试模式已开启 - 日志输出到 debug.log | 按 F12 打开控件检查器"
            }
        }
        self.config = self.load_config()
    
    def load_config(self):
        """加载布局配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载布局配置失败: {e}")
                return self.default_config
        return self.default_config
    
    def save_config(self):
        """保存布局配置"""
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
            logger.info("布局配置已保存")
        except Exception as e:
            logger.error(f"保存布局配置失败: {e}")
    
    def import_config(self, config_data):
        """从外部导入布局配置"""
        try:
            # 验证配置结构
            required_keys = ["window", "note_area", "category_area", "debug_panel"]
            for key in required_keys:
                if key not in config_data:
                    raise ValueError(f"缺少必要配置项: {key}")
            
            self.config = config_data
            self.save_config()
            logger.info("布局配置导入成功")
            return True
        except Exception as e:
            logger.error(f"导入布局配置失败: {e}")
            return False
    
    def get_window_size(self):
        """获取窗口尺寸"""
        return (self.config["window"]["width"], self.config["window"]["height"])
    
    def get_note_area_height(self):
        """获取笔记区域高度"""
        return self.config["note_area"]["height"]
    
    def get_card_spacing(self):
        """获取卡片间距"""
        return self.config["note_area"]["card_spacing"]
    
    # ===== 按钮配置 =====
    def _btn_cfg(self, key, default):
        return self.config.get("buttons", {}).get(key, default)
    
    def get_scroll_btn_bg(self):
        return self._btn_cfg("scroll_btn", {}).get("bg_color", "#444")
    
    def get_scroll_btn_text(self):
        return self._btn_cfg("scroll_btn", {}).get("text_color", "#DAA520")
    
    def get_scroll_btn_hover_bg(self):
        return self._btn_cfg("scroll_btn", {}).get("hover_bg", "#DAA520")
    
    def get_scroll_btn_hover_text(self):
        return self._btn_cfg("scroll_btn", {}).get("hover_text", "#000")
    
    def get_scroll_btn_size(self):
        return self._btn_cfg("scroll_btn", {}).get("size", 28)
    
    def get_scroll_btn_font_size(self):
        return self._btn_cfg("scroll_btn", {}).get("font_size", 14)
    
    def get_scroll_btn_border_radius(self):
        return self._btn_cfg("scroll_btn", {}).get("border_radius", 4)
    
    def get_scroll_btn_margin_left(self):
        return self._btn_cfg("scroll_btn", {}).get("margin_left", 0)
    
    def get_scroll_btn_margin_right(self):
        return self._btn_cfg("scroll_btn", {}).get("margin_right", 0)
    
    def get_corner_btn_bg(self):
        return self._btn_cfg("corner_btn", {}).get("bg_color", "#FFA500")
    
    def get_corner_btn_hover_bg(self):
        return self._btn_cfg("corner_btn", {}).get("hover_bg", "#FFB833")
    
    def get_corner_btn_text(self):
        return self._btn_cfg("corner_btn", {}).get("text_color", "#FFFFFF")
    
    def get_corner_btn_size(self):
        return self._btn_cfg("corner_btn", {}).get("size", 40)
    
    def get_corner_btn_font_size(self):
        return self._btn_cfg("corner_btn", {}).get("font_size", 16)
    
    def get_corner_btn_new_offset(self):
        cfg = self._btn_cfg("corner_btn", {})
        return cfg.get("new_offset_x", -2), cfg.get("new_offset_y", -2)
    
    def get_corner_btn_exit_offset(self):
        cfg = self._btn_cfg("corner_btn", {})
        return cfg.get("exit_offset_x", 48), cfg.get("exit_offset_y", -2)
    
    def get_show_new_btn(self):
        """获取是否显示新建按钮"""
        return self.config["note_area"].get("show_new_btn", True)
    
    def get_show_exit_btn(self):
        """获取是否显示退出按钮"""
        return self.config["note_area"].get("show_exit_btn", True)
    
    def get_note_area_margin(self):
        """获取笔记区域外边距"""
        return self.config["note_area"].get("margin", 15)
    
    def get_category_height(self):
        """获取分类区域高度"""
        return self.config["category_area"].get("height", 40)
    
    def get_category_tag_radius(self):
        """获取分类标签圆角"""
        return self.config["category_area"].get("tag_radius", 12)
    
    def get_category_selected_color(self):
        """获取分类选中颜色"""
        return self.config["category_area"].get("selected_color", "#daa520")
    
    def get_category_margin(self):
        """获取分类区域外边距"""
        return self.config["category_area"].get("margin", 12)
    
    def get_debug_font_size(self):
        """获取调试面板字体大小"""
        return self.config["debug_panel"].get("font_size", 10)
    
    def get_debug_visible(self):
        """获取调试面板可见性"""
        return self.config["debug_panel"].get("visible", True)
    
    def get_note_frame_border_radius(self):
        """获取笔记框架边框圆角"""
        return self.config["note_area"].get("frame_border_radius", 10)
    
    def get_category_frame_border_radius(self):
        """获取分类框架边框圆角"""
        return self.config["category_area"].get("frame_border_radius", 15)
    
    def get_category_scroll_fixed_height(self):
        """获取分类滚动区域固定高度"""
        return self.config["category_area"].get("scroll_fixed_height", 50)
    
    def get_category_scroll_fixed_width(self):
        """获取分类滚动区域固定宽度"""
        return self.config["category_area"].get("scroll_fixed_width", 260)
    
    def get_category_scroll_spacing(self):
        """获取分类滚动区域间距"""
        return self.config["category_area"].get("scroll_spacing", 15)
    
    def get_show_scroll_btns(self):
        """获取是否显示分类翻页按钮"""
        return self.config["category_area"].get("show_scroll_btns", True)
    
    # ===== 六边形配置 =====
    def get_hex_width(self):
        return self.config.get("hexagon", {}).get("width", 80)
    
    def get_hex_height(self):
        return self.config.get("hexagon", {}).get("height", 92)
    
    def get_hex_fill_color(self):
        return self.config.get("hexagon", {}).get("fill_color", "#292929")
    
    def get_hex_stroke_color(self):
        return self.config.get("hexagon", {}).get("stroke_color", "#b8860b")
    
    def get_hex_stroke_width(self):
        return self.config.get("hexagon", {}).get("stroke_width", 2)
    
    def get_hex_font_size(self):
        return self.config.get("hexagon", {}).get("font_size", 10)

# ==================== 数据存储类（带调试日志） ====================
class NoteData:
    def __init__(self):
        DebugLogger.log_func_entry("NoteData.__init__")
        self.file_path = "desktop_notes.json"
        self.notes = []
        self.categories = ["工作", "生活", "学习"]
        self.load_data()
        DebugLogger.log_func_exit("NoteData.__init__", f"notes={len(self.notes)}, categories={self.categories}")

    def load_data(self):
        DebugLogger.log_func_entry("NoteData.load_data", file_path=self.file_path)
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.notes = data.get("notes", [])
                    self.categories = data.get("categories", self.categories)
                DebugLogger.log_data_change("加载", "数据", details=f"notes={len(self.notes)}, categories={self.categories}")
            except json.JSONDecodeError as e:
                DebugLogger.log_error("NoteData.load_data", f"JSON解析错误: {e}")
                self.notes = []
                self.categories = ["工作", "生活", "学习"]
            except IOError as e:
                DebugLogger.log_error("NoteData.load_data", f"文件读取错误: {e}")
                self.notes = []
                self.categories = ["工作", "生活", "学习"]
        else:
            DebugLogger.log_data_change("创建", "数据文件", details="文件不存在，使用默认值")
        DebugLogger.log_func_exit("NoteData.load_data")

    def save_data(self):
        DebugLogger.log_func_entry("NoteData.save_data")
        try:
            data = {"notes": self.notes, "categories": self.categories}
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            DebugLogger.log_data_change("保存", "数据", details=f"notes={len(self.notes)}")
        except Exception as e:
            DebugLogger.log_error("NoteData.save_data", f"保存失败: {e}")
        DebugLogger.log_func_exit("NoteData.save_data")

    def add_note(self, title, categories, content):
        DebugLogger.log_func_entry("NoteData.add_note", title=title, categories=categories, content_len=len(content))
        if self.is_title_duplicate(title):
            DebugLogger.log_data_change("拒绝", "笔记", title, "标题已存在")
            DebugLogger.log_func_exit("NoteData.add_note", result=False)
            return False
        self.notes.append({"title": title, "categories": categories, "content": content})
        self.save_data()
        DebugLogger.log_data_change("添加", "笔记", title, f"分类={categories}")
        DebugLogger.log_func_exit("NoteData.add_note", result=True)
        return True

    def is_title_duplicate(self, title):
        DebugLogger.log_func_entry("NoteData.is_title_duplicate", title=title)
        result = any(note["title"] == title for note in self.notes)
        DebugLogger.log_func_exit("NoteData.is_title_duplicate", result=result)
        return result

    def update_note(self, old_title, new_title, new_categories, new_content):
        DebugLogger.log_func_entry("NoteData.update_note", old_title=old_title, new_title=new_title)
        for i, note in enumerate(self.notes):
            if note["title"] == old_title:
                if new_title != old_title and self.is_title_duplicate(new_title):
                    DebugLogger.log_data_change("拒绝", "更新笔记", new_title, "新标题已存在")
                    DebugLogger.log_func_exit("NoteData.update_note", result=False)
                    return False
                self.notes[i] = {"title": new_title, "categories": new_categories, "content": new_content}
                self.save_data()
                DebugLogger.log_data_change("更新", "笔记", f"{old_title}->{new_title}", f"分类={new_categories}")
                DebugLogger.log_func_exit("NoteData.update_note", result=True)
                return True
        DebugLogger.log_error("NoteData.update_note", f"未找到笔记: {old_title}")
        DebugLogger.log_func_exit("NoteData.update_note", result=False)
        return False

    def delete_note(self, title):
        DebugLogger.log_func_entry("NoteData.delete_note", title=title)
        for i, note in enumerate(self.notes):
            if note["title"] == title:
                del self.notes[i]
                self.save_data()
                DebugLogger.log_data_change("删除", "笔记", title)
                DebugLogger.log_func_exit("NoteData.delete_note", result=True)
                return True
        DebugLogger.log_error("NoteData.delete_note", f"未找到笔记: {title}")
        DebugLogger.log_func_exit("NoteData.delete_note", result=False)
        return False

    def add_category(self, category):
        DebugLogger.log_func_entry("NoteData.add_category", category=category)
        if category not in self.categories and category.strip():
            self.categories.append(category)
            self.save_data()
            DebugLogger.log_data_change("添加", "分类", category)
            DebugLogger.log_func_exit("NoteData.add_category", result=True)
            return True
        DebugLogger.log_data_change("拒绝", "分类", category, "已存在或为空")
        DebugLogger.log_func_exit("NoteData.add_category", result=False)
        return False

    def rename_category(self, old_name, new_name):
        DebugLogger.log_func_entry("NoteData.rename_category", old_name=old_name, new_name=new_name)
        if new_name in self.categories:
            DebugLogger.log_data_change("拒绝", "重命名分类", new_name, "分类已存在")
            DebugLogger.log_func_exit("NoteData.rename_category", result=False)
            return False
        
        # 重命名分类
        if old_name in self.categories:
            index = self.categories.index(old_name)
            self.categories[index] = new_name
        
        # 更新所有笔记中的分类名称
        for note in self.notes:
            if old_name in note["categories"]:
                note["categories"] = [new_name if c == old_name else c for c in note["categories"]]
        
        self.save_data()
        DebugLogger.log_data_change("重命名", "分类", f"{old_name}->{new_name}")
        DebugLogger.log_func_exit("NoteData.rename_category", result=True)
        return True

    def delete_category(self, category):
        DebugLogger.log_func_entry("NoteData.delete_category", category=category)
        if category not in self.categories:
            DebugLogger.log_error("NoteData.delete_category", f"分类不存在: {category}")
            DebugLogger.log_func_exit("NoteData.delete_category", result=False)
            return False
        
        # 从分类列表中删除
        self.categories.remove(category)
        
        # 更新笔记：将笔记中的该分类替换为"待分类"
        for note in self.notes:
            if category in note["categories"]:
                note["categories"] = ["待分类" if c == category else c for c in note["categories"]]
        
        # 确保"待分类"在分类列表中
        if "待分类" not in self.categories:
            self.categories.append("待分类")
        
        self.save_data()
        DebugLogger.log_data_change("删除", "分类", category)
        DebugLogger.log_func_exit("NoteData.delete_category", result=True)
        return True

    def get_notes_by_category(self, category):
        DebugLogger.log_func_entry("NoteData.get_notes_by_category", category=category)
        if category == "全部":
            result = self.notes
        else:
            result = [note for note in self.notes if category in note["categories"]]
        DebugLogger.log_func_exit("NoteData.get_notes_by_category", result=f"{len(result)}条笔记")
        return result

# ==================== 自定义按钮（阻止拖拽事件冒泡） ====================
class NonDraggableButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
    
    def mousePressEvent(self, event):
        super().mousePressEvent(event)  # 先调用父类方法处理点击
        event.accept()  # 阻止事件传播到父窗口
    
    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)  # 先调用父类方法
        event.accept()  # 阻止事件传播到父窗口

# ==================== 三角形背景按钮 ====================
class TriangleButton(QPushButton):
    def __init__(self, text, position='bottom-left', parent=None):
        super().__init__(text, parent)
        self.position = position
        self.setFixedSize(40, 40)
        self.setStyleSheet("""
            QPushButton {
                background-color: #FFA500;
                border: none;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 0;
            }
            QPushButton:hover {
                background-color: #FFB833;
            }
        """)

# ==================== 控件检查器对话框 ====================
class WidgetInspector(QDialog):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.setWindowTitle("控件检查器")
        self.setMinimumSize(600, 400)
        
        self.layout = QVBoxLayout(self)
        
        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索控件...")
        self.search_edit.textChanged.connect(self.filter_widgets)
        self.layout.addWidget(self.search_edit)
        
        # 控件列表
        self.widget_tree = QTreeWidget()
        self.widget_tree.setColumnCount(2)
        self.widget_tree.setHeaderLabels(["控件名称", "类型"])
        self.widget_tree.itemClicked.connect(self.show_widget_properties)
        self.layout.addWidget(self.widget_tree)
        
        # 属性编辑区域
        self.properties_group = QGroupBox("属性")
        self.properties_layout = QFormLayout(self.properties_group)
        self.layout.addWidget(self.properties_group)
        
        # 应用按钮
        self.apply_btn = QPushButton("应用更改")
        self.apply_btn.clicked.connect(self.apply_changes)
        self.layout.addWidget(self.apply_btn)
        
        self.current_widget = None
        self.property_widgets = {}
        
        self.load_widgets()
    
    def load_widgets(self):
        self.widget_tree.clear()
        self.widget_tree.addTopLevelItem(self.create_widget_item(self.main_window, "主窗口"))
    
    def create_widget_item(self, widget, name):
        item = QTreeWidgetItem([name, type(widget).__name__])
        item.setData(0, Qt.UserRole, widget)
        
        for child in widget.children():
            if hasattr(child, 'objectName') and child.objectName():
                child_item = self.create_widget_item(child, child.objectName())
                item.addChild(child_item)
            elif isinstance(child, QWidget) and not isinstance(child, QPushButton):
                child_item = self.create_widget_item(child, type(child).__name__)
                item.addChild(child_item)
        
        return item
    
    def filter_widgets(self, text):
        for i in range(self.widget_tree.topLevelItemCount()):
            self.filter_item(self.widget_tree.topLevelItem(i), text)
    
    def filter_item(self, item, text):
        match = text.lower() in item.text(0).lower() or text.lower() in item.text(1).lower()
        item.setHidden(not match)
        
        for i in range(item.childCount()):
            child = item.child(i)
            child_match = text.lower() in child.text(0).lower() or text.lower() in child.text(1).lower()
            child.setHidden(not child_match)
    
    def show_widget_properties(self, item, column):
        self.current_widget = item.data(0, Qt.UserRole)
        
        # 清空之前的属性
        for w in self.property_widgets.values():
            w.deleteLater()
        self.property_widgets.clear()
        
        if self.current_widget:
            # 获取常见属性
            props = [
                ("objectName", self.current_widget.objectName(), str),
                ("geometry", str(self.current_widget.geometry()), str),
                ("minimumSize", str(self.current_widget.minimumSize()), str),
                ("maximumSize", str(self.current_widget.maximumSize()), str),
                ("fixedSize", str(self.current_widget.size()), str),
            ]
            
            # 如果有样式表
            if hasattr(self.current_widget, 'styleSheet'):
                style = self.current_widget.styleSheet()
                props.append(("styleSheet", style[:100] + "..." if len(style) > 100 else style, str))
            
            # 如果有text属性
            if hasattr(self.current_widget, 'text'):
                try:
                    text = self.current_widget.text()
                    props.append(("text", text, str))
                except:
                    pass
            
            # 添加到界面
            for prop_name, prop_value, prop_type in props:
                edit = QLineEdit(str(prop_value))
                self.properties_layout.addRow(prop_name, edit)
                self.property_widgets[prop_name] = edit
    
    def apply_changes(self):
        if not self.current_widget:
            return
        
        for prop_name, edit in self.property_widgets.items():
            try:
                if prop_name == "styleSheet":
                    self.current_widget.setStyleSheet(edit.text())
                elif prop_name == "text":
                    if hasattr(self.current_widget, 'setText'):
                        self.current_widget.setText(edit.text())
                elif prop_name == "fixedSize":
                    size_str = edit.text().strip()
                    if size_str:
                        size = QSize(size_str)
                        self.current_widget.setFixedSize(size)
            except Exception as e:
                QMessageBox.warning(self, "错误", f"设置 {prop_name} 失败: {str(e)}")
        
        QMessageBox.information(self, "成功", "属性已应用")

# ==================== 自定义水平滚动区域（支持鼠标滚轮） ====================
class HorizontalScrollArea(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
    
    def wheelEvent(self, event):
        # 将垂直滚轮事件转换为水平滚动
        if event.angleDelta().y() != 0:
            horizontal_bar = self.horizontalScrollBar()
            horizontal_bar.setValue(horizontal_bar.value() - event.angleDelta().y())
            event.accept()
        else:
            super().wheelEvent(event)

# ==================== 自定义分类标签（支持右键菜单） ====================
class CategoryLabel(QLabel):
    def __init__(self, cate_name, parent_window, is_protected=False, selected_color="#DAA520", tag_radius=10):
        super().__init__(cate_name)
        self.cate_name = cate_name
        self.parent_window = parent_window
        self.is_protected = is_protected  # 是否为受保护的分类（全部、待分类）
        self.setStyleSheet(f"""
            QLabel {{ 
                color: #FFFFFF; 
                padding: 6px 14px; 
                border-radius: {tag_radius}px; 
                background-color: #444;
                font-size: 12px;
                font-weight: bold;
                min-width: 50px;
                max-height: 32px;
            }}
            QLabel:hover {{ background-color: #8B7355; }}
            QLabel[selected="true"] {{ 
                background-color: {selected_color}; 
                color: #000;
            }}
        """)
        self.setAlignment(Qt.AlignCenter)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.parent_window.switch_category(self.cate_name)
        elif event.button() == Qt.RightButton and not self.is_protected:
            self.show_context_menu()
        event.accept()
    
    def mouseMoveEvent(self, event):
        event.accept()  # 阻止拖拽事件冒泡到父窗口
    
    def show_context_menu(self):
        menu = QMenu(self.parent_window)
        menu.setStyleSheet("""
            QMenu { background-color: #2C2C2C; color: #FFF; border: 1px solid #DAA520; }
            QMenu::item { padding: 6px 20px; }
            QMenu::item:selected { background-color: #DAA520; color: #000; }
        """)
        
        edit_action = QAction("编辑分类名称", self.parent_window)
        edit_action.triggered.connect(self.edit_category)
        
        del_action = QAction("删除分类", self.parent_window)
        del_action.triggered.connect(self.delete_category)
        
        menu.addAction(edit_action)
        menu.addAction(del_action)
        menu.exec_(QCursor.pos())
    
    def edit_category(self):
        DebugLogger.log_func_entry("CategoryLabel.edit_category", cate_name=self.cate_name)
        new_name, ok = QInputDialog.getText(self.parent_window, "编辑分类", "输入新的分类名称：", text=self.cate_name)
        if ok and new_name.strip() and new_name != self.cate_name:
            if self.parent_window.note_data.rename_category(self.cate_name, new_name):
                DebugLogger.log_ui_action("编辑分类", "CategoryLabel", f"{self.cate_name}->{new_name}")
                self.parent_window.refresh_categories()
        DebugLogger.log_func_exit("CategoryLabel.edit_category")
    
    def delete_category(self):
        DebugLogger.log_func_entry("CategoryLabel.delete_category", cate_name=self.cate_name)
        if QMessageBox.question(self.parent_window, "确认", f"是否删除分类「{self.cate_name}」？\n删除后，该分类下的笔记将变为「待分类」。",
                               QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            if self.parent_window.note_data.delete_category(self.cate_name):
                DebugLogger.log_ui_action("删除分类", "CategoryLabel", self.cate_name)
                self.parent_window.refresh_categories()
        DebugLogger.log_func_exit("CategoryLabel.delete_category")

# ==================== 六边形笔记项（带调试日志） ====================
class HexagonNote(QLabel):
    clicked = pyqtSignal(str)
    right_clicked = pyqtSignal(str)

    def __init__(self, title, layout_config=None, parent=None):
        DebugLogger.log_func_entry("HexagonNote.__init__", title=title)
        super().__init__(parent)
        self.title = title
        self.layout_config = layout_config
        # 从配置读取尺寸
        if layout_config:
            self.hex_width = layout_config.get_hex_width()
            self.hex_height = layout_config.get_hex_height()
            self.hex_fill_color = QColor(layout_config.get_hex_fill_color())
            self.hex_stroke_color = QColor(layout_config.get_hex_stroke_color())
            self.hex_stroke_width = layout_config.get_hex_stroke_width()
            self.hex_font_size = layout_config.get_hex_font_size()
        else:
            self.hex_width = 80
            self.hex_height = 92
            self.hex_fill_color = QColor(41, 41, 41)
            self.hex_stroke_color = QColor(184, 134, 11)
            self.hex_stroke_width = 2
            self.hex_font_size = 8
        self.setFixedSize(self.hex_width + 20, self.hex_height + 18)
        self.setAlignment(Qt.AlignCenter)
        self.setFont(QFont("微软雅黑", self.hex_font_size, QFont.Bold))
        self.setStyleSheet("color: #FFFFFF;")
        self.is_selected = False
        self.is_hovered = False
        self.is_clicked = False
        self.click_radius = 0
        self.click_animation_step = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_click_animation)
        DebugLogger.log_func_exit("HexagonNote.__init__")

    def enterEvent(self, event):
        DebugLogger.log_func_entry("HexagonNote.enterEvent", title=self.title)
        self.is_hovered = True
        self.update()
        DebugLogger.log_func_exit("HexagonNote.enterEvent")
        super().enterEvent(event)

    def leaveEvent(self, event):
        DebugLogger.log_func_entry("HexagonNote.leaveEvent", title=self.title)
        self.is_hovered = False
        self.update()
        DebugLogger.log_func_exit("HexagonNote.leaveEvent")
        super().leaveEvent(event)

    def update_click_animation(self):
        if self.is_clicked:
            self.click_radius += self.click_animation_step
            if self.click_radius >= 80:
                self.click_radius = 0
                self.click_animation_step = 0
                self.is_clicked = False
                self.timer.stop()
            self.update()

    def paintEvent(self, event):
        DebugLogger.log_func_entry("HexagonNote.paintEvent", title=self.title, selected=self.is_selected, hovered=self.is_hovered)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        center_x = self.width() // 2
        center_y = self.height() // 2
        radius = min(self.hex_width, self.hex_height) // 2 - 5
        
        # 绘制六边形
        polygon = QPolygonF()
        for i in range(6):
            angle = math.radians(60 * i)
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            polygon.append(QPointF(x, y))

        if self.is_selected:
            painter.setBrush(QBrush(QColor(218, 165, 32)))
            painter.setPen(QPen(QColor(255, 215, 0), 2))
        elif self.is_hovered or self.is_clicked:
            painter.setBrush(QBrush(QColor(61, 61, 61)))
            painter.setPen(QPen(QColor(218, 165, 32), 2))
        else:
            painter.setBrush(QBrush(self.hex_fill_color))
            painter.setPen(QPen(self.hex_stroke_color, self.hex_stroke_width))
        painter.drawPolygon(polygon)

        # 悬浮时显示静态外轮廓（科技感硬边）
        if self.is_hovered and not self.is_clicked:
            expand_radius = radius + 5
            outer_polygon = QPolygonF()
            for i in range(6):
                angle = math.radians(60 * i)
                x = center_x + expand_radius * math.cos(angle)
                y = center_y + expand_radius * math.sin(angle)
                outer_polygon.append(QPointF(x, y))
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(QColor(218, 165, 32), 2))
            painter.drawPolygon(outer_polygon)
            # 双层外轮廓增加科技感
            expand_radius2 = radius + 8
            outer_polygon2 = QPolygonF()
            for i in range(6):
                angle = math.radians(60 * i)
                x = center_x + expand_radius2 * math.cos(angle)
                y = center_y + expand_radius2 * math.sin(angle)
                outer_polygon2.append(QPointF(x, y))
            painter.setPen(QPen(QColor(255, 215, 0, 80), 1))
            painter.drawPolygon(outer_polygon2)
        
        # 点击时显示动态扩散效果
        if self.is_clicked and self.click_radius > 0:
            expand_radius = radius + 3 + self.click_radius * 0.2
            outer_polygon = QPolygonF()
            for i in range(6):
                angle = math.radians(60 * i)
                x = center_x + expand_radius * math.cos(angle)
                y = center_y + expand_radius * math.sin(angle)
                outer_polygon.append(QPointF(x, y))
            alpha = int(180 * (1 - self.click_radius / 80))
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(QColor(255, 215, 0, alpha), 4))
            painter.drawPolygon(outer_polygon)

        painter.setPen(QColor(255, 255, 255))
        show_title = self.title[:6] + "..." if len(self.title) > 6 else self.title
        painter.drawText(self.rect(), Qt.AlignCenter, show_title)
        DebugLogger.log_func_exit("HexagonNote.paintEvent")

    def mousePressEvent(self, event):
        DebugLogger.log_func_entry("HexagonNote.mousePressEvent", title=self.title, button=event.button())
        if event.button() == Qt.LeftButton:
            DebugLogger.log_ui_action("左键点击", "HexagonNote", self.title)
            # 触发点击扩散动画
            self.is_clicked = True
            self.click_radius = 0
            self.click_animation_step = 4
            self.timer.start(16)
            self.clicked.emit(self.title)
        elif event.button() == Qt.RightButton:
            DebugLogger.log_ui_action("右键点击", "HexagonNote", self.title)
            self.right_clicked.emit(self.title)
        super().mousePressEvent(event)
        DebugLogger.log_func_exit("HexagonNote.mousePressEvent")

# ==================== 查看笔记弹窗（带调试日志） ====================
class NoteViewDialog(QDialog):
    def __init__(self, title, categories, content, parent=None):
        DebugLogger.log_func_entry("NoteViewDialog.__init__", title=title)
        super().__init__(parent)
        self.setWindowTitle(f"查看笔记 - {title}")
        self.setFixedSize(400, 400)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.Dialog)
        self.setStyleSheet("""
            QDialog { background-color: #2C2C2C; color: #FFFFFF; font-family: 微软雅黑; }
            QLabel { color: #FFFFFF; font-size: 12px; }
            QTextEdit { 
                background-color: #444; 
                border: 1px solid #DAA520; 
                padding: 6px; 
                border-radius: 4px;
                color: #FFF;
            }
            QPushButton {
                background-color: #666;
                color: #FFF;
                padding: 8px 20px;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #888;
            }
        """)

        title_label = QLabel("标题：")
        title_value = QLabel(title)
        title_value.setStyleSheet("color: #FFD700; font-size: 14px; font-weight: bold;")

        cate_label = QLabel("分类：")
        cate_value = QLabel(", ".join(categories) if categories else "无")
        cate_value.setStyleSheet("color: #DAA520;")

        content_label = QLabel("内容：")
        content_edit = QTextEdit()
        content_edit.setPlainText(content)
        content_edit.setReadOnly(True)

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.addWidget(title_label)
        main_layout.addWidget(title_value)
        main_layout.addWidget(cate_label)
        main_layout.addWidget(cate_value)
        main_layout.addWidget(content_label)
        main_layout.addWidget(content_edit)
        main_layout.addWidget(close_btn, alignment=Qt.AlignCenter)

        self.setLayout(main_layout)
        DebugLogger.log_func_exit("NoteViewDialog.__init__")

# ==================== 编辑弹窗（带调试日志） ====================
class NoteEditDialog(QDialog):
    def __init__(self, note_data, title="", categories=[], content="", parent=None):
        DebugLogger.log_func_entry("NoteEditDialog.__init__", title=title, mode="编辑" if title else "新建")
        super().__init__(parent)
        self.note_data = note_data
        self.old_title = title
        self.setWindowTitle("编辑笔记" if title else "新建笔记")
        self.setFixedSize(480, 520)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.Dialog)
        self.setStyleSheet("""
            QDialog { background-color: #2C2C2C; color: #FFFFFF; font-family: 微软雅黑; }
            QLineEdit { 
                background-color: #444; 
                border: 1px solid #DAA520; 
                padding: 6px; 
                border-radius: 4px;
                color: #FFF;
            }
            QTextEdit { 
                background-color: #444; 
                border: 1px solid #DAA520; 
                padding: 6px; 
                border-radius: 4px;
                color: #FFF;
            }
            QCheckBox { color: #FFFFFF; margin: 4px 0; }
            QLabel { color: #FFFFFF; font-size: 12px; }
            QPushButton {
                background-color: #DAA520;
                color: #000;
                padding: 8px 20px;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:disabled {
                background-color: #888;
                color: #AAA;
            }
            QPushButton#cancelBtn {
                background-color: #666;
                color: #FFF;
            }
        """)

        self.title_label = QLabel("标题：")
        self.title_edit = QLineEdit()
        self.title_edit.setText(title)

        self.category_label = QLabel("分类（可多选）：")
        
        # 添加搜索框
        self.cate_search = QLineEdit()
        self.cate_search.setPlaceholderText("搜索分类...")
        self.cate_search.setStyleSheet("""
            QLineEdit {
                background-color: #444;
                border: 1px solid #DAA520;
                padding: 4px 8px;
                border-radius: 4px;
                color: #FFF;
                font-size: 12px;
            }
        """)
        self.cate_search.textChanged.connect(self.filter_categories)
        
        # 创建分类复选框容器
        self.category_container = QWidget()
        self.category_layout = QGridLayout(self.category_container)
        self.category_layout.setSpacing(8)
        self.category_layout.setContentsMargins(5, 5, 5, 5)
        self.category_checks = {}
        
        # 每行显示4个分类
        columns = 4
        row = 0
        col = 0
        
        for cate in self.note_data.categories:
            cb = QCheckBox(cate)
            cb.setStyleSheet("""
                QCheckBox {
                    color: #FFFFFF;
                    font-size: 12px;
                    padding: 4px 6px;
                    spacing: 8px;
                }
                QCheckBox::indicator {
                    width: 14px;
                    height: 14px;
                    border: 2px solid #DAA520;
                    border-radius: 3px;
                    background-color: #444;
                }
                QCheckBox::indicator:checked {
                    background-color: #DAA520;
                    border-color: #DAA520;
                }
                QCheckBox::indicator:hover {
                    border-color: #FFD700;
                }
            """)
            if cate in categories:
                cb.setChecked(True)
            self.category_checks[cate] = cb
            self.category_layout.addWidget(cb, row, col)
            
            col += 1
            if col >= columns:
                col = 0
                row += 1
        
        # 创建滚动区域（显示两行分类）
        self.category_scroll = QScrollArea()
        self.category_scroll.setWidgetResizable(True)
        self.category_scroll.setFixedHeight(90)  # 固定高度确保刚好完整显示两行
        self.category_scroll.setStyleSheet("""
            QScrollArea { 
                border: 2px solid #DAA520;
                border-radius: 6px;
                background-color: #333;
                padding: 5px;
            }
            QScrollBar:vertical {
                width: 8px;
                background: #444;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #DAA520;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #FFD700;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)
        self.category_scroll.setWidget(self.category_container)

        self.add_cate_btn = QPushButton("+ 新增分类")
        self.add_cate_btn.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: #FFD700;
                padding: 4px 8px;
                font-size: 11px;
            }
        """)
        self.add_cate_btn.clicked.connect(self.add_new_category)

        self.content_label = QLabel("内容：")
        self.content_edit = QTextEdit()
        self.content_edit.setText(content)

        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.save_note)

        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setObjectName("cancelBtn")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.setAlignment(Qt.AlignCenter)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.title_edit)
        main_layout.addWidget(self.category_label)
        main_layout.addWidget(self.cate_search)
        main_layout.addWidget(self.category_scroll)
        main_layout.addWidget(self.add_cate_btn)
        main_layout.addWidget(self.content_label)
        main_layout.addWidget(self.content_edit)
        main_layout.addLayout(btn_layout)

        self.setLayout(main_layout)
        DebugLogger.log_func_exit("NoteEditDialog.__init__")

    def add_new_category(self):
        DebugLogger.log_func_entry("NoteEditDialog.add_new_category")
        cate, ok = QInputDialog.getText(self, "新增分类", "输入分类名称：")
        if ok and cate.strip():
            if self.note_data.add_category(cate):
                cb = QCheckBox(cate)
                cb.setStyleSheet("""
                    QCheckBox {
                        color: #FFFFFF;
                        font-size: 12px;
                        padding: 4px 6px;
                        spacing: 8px;
                    }
                    QCheckBox::indicator {
                        width: 14px;
                        height: 14px;
                        border: 2px solid #DAA520;
                        border-radius: 3px;
                        background-color: #444;
                    }
                    QCheckBox::indicator:checked {
                        background-color: #DAA520;
                        border-color: #DAA520;
                    }
                    QCheckBox::indicator:hover {
                        border-color: #FFD700;
                    }
                """)
                self.category_checks[cate] = cb
                # 计算新分类应该放在网格的哪个位置（每行4个）
                total = len(self.category_checks)
                row = (total - 1) // 4
                col = (total - 1) % 4
                self.category_layout.addWidget(cb, row, col)
                DebugLogger.log_ui_action("新增分类", "NoteEditDialog", cate)
                # 不在对话框打开时刷新主窗口，避免状态不一致
                # 主窗口会在对话框关闭后通过 refresh_notes 间接刷新
        DebugLogger.log_func_exit("NoteEditDialog.add_new_category")
    
    def filter_categories(self, keyword):
        DebugLogger.log_func_entry("NoteEditDialog.filter_categories", keyword=keyword)
        for cate, cb in self.category_checks.items():
            if not keyword or keyword.lower() in cate.lower():
                cb.show()
            else:
                cb.hide()
        DebugLogger.log_func_exit("NoteEditDialog.filter_categories")

    def save_note(self):
        DebugLogger.log_func_entry("NoteEditDialog.save_note", old_title=self.old_title)
        new_title = self.title_edit.text().strip()
        if not new_title:
            QMessageBox.warning(self, "提示", "标题不能为空！")
            DebugLogger.log_ui_action("保存失败", "NoteEditDialog", "标题为空")
            DebugLogger.log_func_exit("NoteEditDialog.save_note", result="取消")
            return

        new_categories = [cate for cate, cb in self.category_checks.items() if cb.isChecked()]
        new_content = self.content_edit.toPlainText()

        if not self.old_title:
            if not self.note_data.add_note(new_title, new_categories, new_content):
                QMessageBox.warning(self, "提示", "标题已存在，请修改！")
                DebugLogger.log_ui_action("保存失败", "NoteEditDialog", "标题已存在")
                DebugLogger.log_func_exit("NoteEditDialog.save_note", result="标题重复")
                return
        else:
            if not self.note_data.update_note(self.old_title, new_title, new_categories, new_content):
                QMessageBox.warning(self, "提示", "新标题已存在，请修改！")
                DebugLogger.log_ui_action("保存失败", "NoteEditDialog", "新标题重复")
                DebugLogger.log_func_exit("NoteEditDialog.save_note", result="新标题重复")
                return

        DebugLogger.log_ui_action("保存成功", "NoteEditDialog", f"{self.old_title or '新建'}->{new_title}")
        self.accept()
        DebugLogger.log_func_exit("NoteEditDialog.save_note", result="成功")

# ==================== 布局设置对话框 ====================
class LayoutSettingsDialog(QDialog):
    """实时调整布局参数 — 调色盘取色 + 修改即预览"""
    def __init__(self, layout_config, parent=None):
        super().__init__(parent)
        self.layout_config = layout_config
        self.parent_window = parent
        import copy
        self.original_config = copy.deepcopy(layout_config.config)
        self._preview_suppressed = False
        
        self.setWindowTitle("布局设置 — 实时预览")
        self.setMinimumWidth(480)
        self.resize(520, 650)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.Dialog)
        self.setStyleSheet("""
            QDialog { background-color: #2C2C2C; color: #FFF; font-family: 微软雅黑; }
            QLabel { color: #DDD; font-size: 13px; }
            QSpinBox, QDoubleSpinBox { 
                background-color: #444; border: 1px solid #888; 
                padding: 4px 8px; border-radius: 4px; color: #FFF; 
                font-size: 13px; min-height: 22px; min-width: 80px;
            }
            QGroupBox { 
                color: #FFD700; font-weight: bold; border: 2px solid #555; 
                border-radius: 8px; margin-top: 12px; padding-top: 16px;
                font-size: 14px;
            }
            QGroupBox::title { padding: 0 10px; subcontrol-origin: margin; }
            QPushButton {
                background-color: #DAA520; color: #000; padding: 8px 24px;
                border: none; border-radius: 4px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background-color: #FFD700; }
            QPushButton#cancelBtn { background-color: #666; color: #FFF; }
            QPushButton#cancelBtn:hover { background-color: #888; }
            QCheckBox { color: #DDD; font-size: 13px; spacing: 8px; }
            QCheckBox::indicator { width: 16px; height: 16px; }
            QScrollArea { border: none; background: transparent; }
        """)
        
        self.fields = {}
        self._groups = {}  # 分组名 → QGroupBox
        self._pick_mode = False
        
        root = QVBoxLayout(self)
        root.setSpacing(4)
        root.setContentsMargins(12, 8, 12, 8)
        
        # ---- 工具栏 ----
        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)
        
        self.pick_btn = QPushButton("🎯 点选控件")
        self.pick_btn.setStyleSheet("""
            QPushButton {
                background-color: #2C5F2C; color: #FFF; padding: 6px 14px;
                border: 1px solid #4A4; border-radius: 4px; font-size: 12px; font-weight: bold;
            }
            QPushButton:hover { background-color: #3A7F3A; }
            QPushButton:checked { background-color: #4A4; border: 2px solid #8F8; }
        """)
        self.pick_btn.setCheckable(True)
        self.pick_btn.setToolTip("点击后到主窗口选择控件，只显示对应参数")
        self.pick_btn.clicked.connect(self._toggle_pick_mode)
        toolbar.addWidget(self.pick_btn)
        
        self.show_all_btn = QPushButton("📋 全部参数")
        self.show_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #444; color: #DAA520; padding: 6px 14px;
                border: 1px solid #555; border-radius: 4px; font-size: 12px; font-weight: bold;
            }
            QPushButton:hover { background-color: #555; }
        """)
        self.show_all_btn.clicked.connect(self._show_all_groups)
        toolbar.addWidget(self.show_all_btn)
        toolbar.addStretch()
        
        self._pick_status = QLabel("")
        self._pick_status.setStyleSheet("color: #888; font-size: 11px;")
        toolbar.addWidget(self._pick_status)
        root.addLayout(toolbar)
        
        # ---- 滚动内容区 ----
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(10)
        
        cfg = layout_config.config
        
        # === 窗口 ===
        container_layout.addWidget(self._make_group("🪟 窗口", [
            ("宽度", self._spin("window.width", cfg["window"]["width"], 400, 1920)),
            ("高度", self._spin("window.height", cfg["window"]["height"], 300, 1200)),
            ("边框圆角", self._spin("window.border_radius", cfg["window"]["border_radius"], 0, 60)),
            ("边框宽度", self._spin("window.border_width", cfg["window"]["border_width"], 0, 10)),
            ("边框颜色", self._color_row("window.border_color", cfg["window"]["border_color"])),
        ], group_id="window"))
        
        # === 笔记区域 ===
        container_layout.addWidget(self._make_group("📝 笔记区域", [
            ("区域高度", self._spin("note_area.height", cfg["note_area"]["height"], 150, 800)),
            ("卡片间距", self._spin("note_area.card_spacing", cfg["note_area"]["card_spacing"], 5, 100)),
            ("卡片宽(内容)", self._spin("note_area.card_width", cfg["note_area"]["card_width"], 50, 200)),
            ("卡片高(内容)", self._spin("note_area.card_height", cfg["note_area"]["card_height"], 50, 200)),
            ("外边距", self._spin("note_area.margin", cfg["note_area"]["margin"], 0, 50)),
            ("边框圆角", self._spin("note_area.frame_border_radius",
                                    cfg["note_area"].get("frame_border_radius", 10), 0, 30)),
        ], group_id="note_area"))
        
        # === 六边形 ===
        hex_cfg = cfg.get("hexagon", {})
        container_layout.addWidget(self._make_group("⬡ 六边形样式", [
            ("宽度", self._spin("hexagon.width", hex_cfg.get("width", 80), 40, 200)),
            ("高度", self._spin("hexagon.height", hex_cfg.get("height", 92), 40, 200)),
            ("边框宽度", self._spin("hexagon.stroke_width", hex_cfg.get("stroke_width", 2), 1, 8)),
            ("字号", self._spin("hexagon.font_size", hex_cfg.get("font_size", 10), 6, 20)),
            ("填充色", self._color_row("hexagon.fill_color", hex_cfg.get("fill_color", "#292929"))),
            ("边框色", self._color_row("hexagon.stroke_color", hex_cfg.get("stroke_color", "#b8860b"))),
        ], group_id="hexagon"))
        
        # === 分类区域 ===
        container_layout.addWidget(self._make_group("🏷 分类区域", [
            ("高度", self._spin("category_area.height", cfg["category_area"]["height"], 30, 120)),
            ("标签圆角", self._spin("category_area.tag_radius", cfg["category_area"]["tag_radius"], 0, 20)),
            ("外边距", self._spin("category_area.margin", cfg["category_area"]["margin"], 0, 40)),
            ("框架圆角", self._spin("category_area.frame_border_radius",
                                    cfg["category_area"].get("frame_border_radius", 15), 0, 30)),
            ("滚动区高度", self._spin("category_area.scroll_fixed_height",
                                      cfg["category_area"].get("scroll_fixed_height", 50), 30, 100)),
            ("滚动区宽度", self._spin("category_area.scroll_fixed_width",
                                      cfg["category_area"].get("scroll_fixed_width", 260), 100, 600)),
            ("标签间距", self._spin("category_area.scroll_spacing",
                                    cfg["category_area"].get("scroll_spacing", 15), 2, 40)),
            ("选中颜色", self._color_row("category_area.selected_color", cfg["category_area"]["selected_color"])),
        ], group_id="category_area"))
        
        # === 按钮 (正式功能) ===
        btn_cfg = cfg.get("buttons", {})
        scr_cfg = btn_cfg.get("scroll_btn", {})
        cnr_cfg = btn_cfg.get("corner_btn", {})
        
        cb_new = QCheckBox("显示新建按钮 (+)")
        cb_new.setChecked(cfg["note_area"].get("show_new_btn", False))
        self.fields["note_area.show_new_btn"] = cb_new
        cb_new.toggled.connect(self._on_value_changed)
        
        cb_exit = QCheckBox("显示退出按钮 (×)")
        cb_exit.setChecked(cfg["note_area"].get("show_exit_btn", True))
        self.fields["note_area.show_exit_btn"] = cb_exit
        cb_exit.toggled.connect(self._on_value_changed)
        
        cb_scroll = QCheckBox("显示翻页按钮 (◀ ▶)")
        cb_scroll.setChecked(cfg["category_area"].get("show_scroll_btns", True))
        self.fields["category_area.show_scroll_btns"] = cb_scroll
        cb_scroll.toggled.connect(self._on_value_changed)
        
        container_layout.addWidget(self._make_group("🔘 按钮 — 可见性", [
            (None, cb_new),
            (None, cb_exit),
            (None, cb_scroll),
        ], group_id="btn_visibility"))
        
        # 翻页按钮样式
        container_layout.addWidget(self._make_group("◀▶ 翻页按钮样式", [
            ("大小", self._spin("buttons.scroll_btn.size", scr_cfg.get("size", 28), 16, 60)),
            ("字号", self._spin("buttons.scroll_btn.font_size", scr_cfg.get("font_size", 14), 8, 24)),
            ("圆角", self._spin("buttons.scroll_btn.border_radius", scr_cfg.get("border_radius", 4), 0, 16)),
            ("左边距", self._spin("buttons.scroll_btn.margin_left", scr_cfg.get("margin_left", 0), 0, 50)),
            ("右边距", self._spin("buttons.scroll_btn.margin_right", scr_cfg.get("margin_right", 0), 0, 50)),
            ("背景色", self._color_row("buttons.scroll_btn.bg_color", scr_cfg.get("bg_color", "#444"))),
            ("文字色", self._color_row("buttons.scroll_btn.text_color", scr_cfg.get("text_color", "#DAA520"))),
            ("悬停背景", self._color_row("buttons.scroll_btn.hover_bg", scr_cfg.get("hover_bg", "#DAA520"))),
            ("悬停文字", self._color_row("buttons.scroll_btn.hover_text", scr_cfg.get("hover_text", "#000"))),
        ], group_id="scroll_btn"))
        
        # 角按钮样式 (+, ×)
        container_layout.addWidget(self._make_group("✚ 角按钮样式 (新建/退出)", [
            ("大小", self._spin("buttons.corner_btn.size", cnr_cfg.get("size", 40), 20, 80)),
            ("字号", self._spin("buttons.corner_btn.font_size", cnr_cfg.get("font_size", 16), 8, 28)),
            ("背景色", self._color_row("buttons.corner_btn.bg_color", cnr_cfg.get("bg_color", "#FFA500"))),
            ("悬停背景", self._color_row("buttons.corner_btn.hover_bg", cnr_cfg.get("hover_bg", "#FFB833"))),
            ("文字色", self._color_row("buttons.corner_btn.text_color", cnr_cfg.get("text_color", "#FFFFFF"))),
            ("➕ X坐标", self._spin("buttons.corner_btn.new_offset_x", cnr_cfg.get("new_offset_x", -2), -100, 100)),
            ("➕ Y坐标", self._spin("buttons.corner_btn.new_offset_y", cnr_cfg.get("new_offset_y", -2), -100, 100)),
            ("✖ X坐标(右边距)", self._spin("buttons.corner_btn.exit_offset_x", cnr_cfg.get("exit_offset_x", 48), 0, 200)),
            ("✖ Y坐标", self._spin("buttons.corner_btn.exit_offset_y", cnr_cfg.get("exit_offset_y", -2), -100, 100)),
        ], group_id="corner_btn"))
        
        # === 调试 ===
        cb_debug = QCheckBox("显示调试面板")
        cb_debug.setChecked(cfg["debug_panel"].get("visible", True))
        self.fields["debug_panel.visible"] = cb_debug
        cb_debug.toggled.connect(self._on_value_changed)
        
        container_layout.addWidget(self._make_group("🔧 调试", [
            ("调试字号", self._spin("debug_panel.font_size",
                                     cfg["debug_panel"].get("font_size", 10), 6, 20)),
            (None, cb_debug),
        ], group_id="debug"))
        
        scroll.setWidget(container)
        root.addWidget(scroll)
        
        # 按钮栏
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)
        save_btn = QPushButton("💾 保存并应用")
        save_btn.clicked.connect(self.save_and_apply)
        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.clicked.connect(self.cancel_and_restore)
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addStretch()
        root.addLayout(btn_layout)
    
    # ---- helpers ----
    def _make_group(self, title, rows, group_id=None):
        """用 QFormLayout 创建一个 QGroupBox。label 为 None 时跨列"""
        grp = QGroupBox(title)
        form = QFormLayout(grp)
        form.setSpacing(10)
        form.setContentsMargins(16, 10, 16, 8)
        for label, widget in rows:
            if label is None:
                form.addRow(widget)  # checkbox 等自带文本，跨列
            else:
                form.addRow(label, widget)
        if group_id:
            self._groups[group_id] = grp
        return grp
    
    def _spin(self, key, value, vmin, vmax):
        sp = QSpinBox()
        sp.setRange(vmin, vmax)
        sp.setValue(value)
        self.fields[key] = sp
        sp.valueChanged.connect(self._on_value_changed)
        return sp
    
    def _color_row(self, key, initial):
        """颜色按钮 + hex 标签，放在一个 HBoxLayout 里"""
        row = QWidget()
        hbox = QHBoxLayout(row)
        hbox.setContentsMargins(0, 0, 0, 0)
        hbox.setSpacing(8)
        
        btn = QPushButton()
        btn.setFixedSize(30, 30)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setToolTip("点击打开调色盘")
        self._set_btn_color(btn, initial)
        btn.clicked.connect(lambda: self._pick_color(key, btn))
        self.fields[key] = btn
        self.fields[key + "_hex"] = initial
        
        hex_lbl = QLabel(initial)
        hex_lbl.setStyleSheet("color: #AAA; font-size: 12px;")
        self.fields[key + "_label"] = hex_lbl
        
        hbox.addWidget(btn)
        hbox.addWidget(hex_lbl)
        hbox.addStretch()
        return row
    
    def _set_btn_color(self, btn, color):
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                border: 2px solid #AAA;
                border-radius: 4px;
            }}
            QPushButton:hover {{ border: 2px solid #FFD700; }}
        """)
    
    def _pick_color(self, key, btn):
        current = self.fields.get(key + "_hex", "#292929")
        color = QColorDialog.getColor(QColor(current), self, "选择颜色")
        if color.isValid():
            h = color.name()
            self._set_btn_color(btn, h)
            self.fields[key + "_hex"] = h
            if key + "_label" in self.fields:
                self.fields[key + "_label"].setText(h)
            self._preview()
    
    def _on_value_changed(self, *args):
        self._preview()
    
    def _read_all_values(self):
        cfg = self.layout_config.config
        for key, widget in self.fields.items():
            if key.endswith("_hex") or key.endswith("_label"):
                continue
            keys = key.split(".")
            if isinstance(widget, QSpinBox):
                val = widget.value()
            elif isinstance(widget, QCheckBox):
                val = widget.isChecked()
            elif isinstance(widget, QPushButton):
                val = self.fields.get(key + "_hex", "#292929")
            else:
                continue
            target = cfg
            for part in keys[:-1]:
                if part not in target:
                    target[part] = {}
                target = target[part]
            target[keys[-1]] = val
    
    def _preview(self):
        if self._preview_suppressed:
            return
        self._read_all_values()
        if self.parent_window:
            self.parent_window.apply_layout_config()
    
    def save_and_apply(self):
        self._read_all_values()
        self.layout_config.save_config()
        self.accept()
    
    def cancel_and_restore(self):
        self._stop_pick_mode()
        self.layout_config.config = self.original_config
        self.layout_config.save_config()
        if self.parent_window:
            self.parent_window.apply_layout_config()
        self.reject()
    
    # ===== 点选控件模式 =====
    _WIDGET_GROUP_MAP = {
        "note_area": "note_area",
        "category_area": "category_area",
        "debug_panel": "debug",
    }
    
    def _toggle_pick_mode(self):
        if self._pick_mode:
            self._stop_pick_mode()
        else:
            self._start_pick_mode()
    
    def _start_pick_mode(self):
        self._pick_mode = True
        self.pick_btn.setChecked(True)
        self.pick_btn.setText("🎯 选择中… (ESC取消)")
        self._pick_status.setText("点击主窗口中的控件…")
        from PyQt5.QtWidgets import QApplication
        QApplication.instance().installEventFilter(self)
        if self.parent_window:
            self.parent_window.setCursor(Qt.CrossCursor)
        self.hide()
    
    def _stop_pick_mode(self):
        self._pick_mode = False
        self.pick_btn.setChecked(False)
        self.pick_btn.setText("🎯 点选控件")
        self._pick_status.setText("")
        from PyQt5.QtWidgets import QApplication
        QApplication.instance().removeEventFilter(self)
        if self.parent_window:
            self.parent_window.setCursor(Qt.ArrowCursor)
        self.show()
    
    def eventFilter(self, obj, event):
        if not self._pick_mode:
            return False
        # 点选模式下吞掉所有鼠标事件，防止触发按钮/控件原有功能
        if event.type() in (QEvent.MouseButtonPress, QEvent.MouseButtonRelease,
                            QEvent.MouseButtonDblClick, QEvent.MouseMove):
            if event.type() == QEvent.MouseButtonPress and event.button() == Qt.LeftButton:
                # 获取点击位置对应的主窗口控件
                if self.parent_window:
                    gp = self.parent_window.mapFromGlobal(event.globalPos()
                        if hasattr(event, 'globalPos') else QCursor.pos())
                    child = self.parent_window.childAt(gp)
                    group_id = self._identify_widget(child)
                    self._stop_pick_mode()
                    self._show_only_group(group_id)
            return True  # 吞掉事件
        if event.type() == QEvent.KeyPress and event.key() == Qt.Key_Escape:
            self._stop_pick_mode()
            self._show_all_groups()
            return True
        return super().eventFilter(obj, event)
    
    def _identify_widget(self, widget):
        """根据被点击的控件判断属于哪个参数分组"""
        if widget is None:
            return "window"
        w = widget
        while w:
            name = w.objectName() if w.objectName() else ""
            if name in self._WIDGET_GROUP_MAP:
                return self._WIDGET_GROUP_MAP[name]
            # 类型匹配（同模块的类直接用）
            if isinstance(w, HexagonNote):
                return "hexagon"
            if isinstance(w, CategoryLabel):
                return "category_area"
            if isinstance(w, TriangleButton):
                return "corner_btn"
            w = w.parent()
        # 检查特定按钮引用
        pw = self.parent_window
        if pw:
            if widget is pw.scroll_left_btn or widget is pw.scroll_right_btn:
                return "scroll_btn"
            if hasattr(pw, 'scroll_left_wrapper') and widget is pw.scroll_left_wrapper:
                return "scroll_btn"
            if hasattr(pw, 'scroll_right_wrapper') and widget is pw.scroll_right_wrapper:
                return "scroll_btn"
            if hasattr(pw, 'new_note_btn') and widget is pw.new_note_btn:
                return "corner_btn"
            if hasattr(pw, 'exit_btn') and widget is pw.exit_btn:
                return "corner_btn"
        return "window"
    
    def _show_only_group(self, group_id):
        """只显示指定分组，隐藏其他"""
        for gid, grp in self._groups.items():
            grp.setVisible(gid == group_id)
        # 可见性组和按钮组联动
        if group_id in ("scroll_btn", "corner_btn", "btn_visibility"):
            for gid in ("scroll_btn", "corner_btn", "btn_visibility"):
                if gid in self._groups:
                    self._groups[gid].setVisible(True)
        self._pick_status.setText(f"当前: {group_id}")
        self.show()
    
    def _show_all_groups(self):
        self._stop_pick_mode()
        for grp in self._groups.values():
            grp.setVisible(True)
        self._pick_status.setText("")

# ==================== 主窗口（带调试日志） ====================
class DesktopNotePet(QWidget):
    def __init__(self):
        DebugLogger.log_func_entry("DesktopNotePet.__init__")
        super().__init__()
        self.note_data = NoteData()
        self.layout_config = LayoutConfig()
        self.current_category = "全部"
        if not self.note_data.notes:
            DebugLogger.log_data_change("初始化", "测试数据", details="创建测试笔记")
            self.note_data.add_note("测试笔记", ["工作"], "这是一条测试笔记，用于显示六边形样式")
        self.init_ui()
        DebugLogger.log_func_exit("DesktopNotePet.__init__")

    def init_ui(self):
        DebugLogger.log_func_entry("DesktopNotePet.init_ui")
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # 使用布局配置设置窗口大小
        window_width, window_height = self.layout_config.get_window_size()
        self.setGeometry(100, 100, window_width, window_height)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(30, 30, 30, 30)
        self.main_layout.setSpacing(20)

        # 创建笔记区域容器（包含笔记滚动区域和角落按钮）
        self.note_area_frame = QFrame()
        self.note_area_frame.setStyleSheet("background: transparent;")
        self.note_area_layout = QGridLayout(self.note_area_frame)
        self.note_area_layout.setContentsMargins(0, 0, 0, 0)
        self.note_area_layout.setSpacing(0)
        
        self.note_scroll = QScrollArea()
        self.note_scroll.setObjectName("note_area")
        border_color = self.layout_config.config["window"]["border_color"]
        note_border_radius = self.layout_config.get_note_frame_border_radius()
        self.note_scroll.setStyleSheet(f"""
            QScrollArea {{ background: transparent; border: 2px solid {border_color}; border-radius: {note_border_radius}px; }}
            QScrollBar:vertical {{ width: 8px; background: transparent; }}
            QScrollBar::handle:vertical {{ background: #8B7355; border-radius: 4px; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
        """)
        self.note_scroll.setWidgetResizable(True)
        self.note_container = QWidget()
        self.note_container.setStyleSheet("background: transparent;")
        self.note_layout = QHBoxLayout(self.note_container)
        # 使用布局配置设置卡片间距
        self.note_layout.setSpacing(self.layout_config.get_card_spacing())
        self.note_layout.setContentsMargins(20, 20, 20, 20)
        self.note_scroll.setWidget(self.note_container)
        self.note_area_layout.addWidget(self.note_scroll, 0, 0)
        
        # 新建笔记按钮 - 左下角三角形背景 + 号
        self.new_note_btn = TriangleButton("+", position='bottom-left')
        self.new_note_btn.clicked.connect(self.create_new_note)
        self.new_note_btn.setToolTip("新建笔记")
        self.new_note_btn.setParent(self.note_scroll)
        nx, ny = self.layout_config.get_corner_btn_new_offset()
        self.new_note_btn.move(nx, ny)
        self._apply_corner_btn_style(self.new_note_btn)
        # 根据配置显示/隐藏新建按钮
        if not self.layout_config.get_show_new_btn():
            self.new_note_btn.hide()
        
        # 退出按钮 - 右上角三角形背景 X 号
        self.exit_btn = TriangleButton("×", position='top-right')
        self.exit_btn.clicked.connect(self.close_app)
        self.exit_btn.setToolTip("退出程序")
        self.exit_btn.setParent(self.note_scroll)
        self._apply_corner_btn_style(self.exit_btn)
        # 根据配置显示/隐藏退出按钮
        if not self.layout_config.get_show_exit_btn():
            self.exit_btn.hide()
        # 延迟设置位置，等滚动区域大小确定后再调整
        QTimer.singleShot(100, self.update_button_positions)
        
        # 设置笔记区域高度
        self.note_area_frame.setFixedHeight(self.layout_config.get_note_area_height())
        self.main_layout.addWidget(self.note_area_frame, stretch=8)

        self.category_frame = QFrame()
        self.category_frame.setObjectName("category_area")
        # 获取分类区域配置
        category_height = self.layout_config.get_category_height()
        category_selected_color = self.layout_config.get_category_selected_color()
        category_tag_radius = self.layout_config.get_category_tag_radius()
        category_frame_radius = self.layout_config.get_category_frame_border_radius()
        
        self.category_frame.setStyleSheet(f"""
            QFrame {{ 
                background-color: rgba(41,41,41,0.9); 
                border-radius: {category_frame_radius}px; 
                padding: 5px;
            }}
        """)
        self.category_frame.setFixedHeight(category_height)
        self.category_layout = QHBoxLayout(self.category_frame)
        self.category_layout.setSpacing(10)
        self.category_layout.setContentsMargins(5, 5, 5, 5)

        self.category_labels = {}
        
        # 固定"全部"在左侧
        self.all_label = CategoryLabel("全部", self, is_protected=True, 
                                      selected_color=category_selected_color, 
                                      tag_radius=category_tag_radius)
        self.all_label.setProperty("selected", "true")
        self.all_label.style().unpolish(self.all_label)
        self.all_label.style().polish(self.all_label)
        self.category_labels["全部"] = self.all_label
        self.category_layout.addWidget(self.all_label)
        
        # 左翻页按钮（wrapper 控制左右间距）
        self.scroll_left_btn = QPushButton("◀")
        self.scroll_left_btn.setCursor(Qt.PointingHandCursor)
        self.scroll_left_btn.setToolTip("向左翻页")
        self.scroll_left_btn.clicked.connect(self.scroll_categories_left)
        self.scroll_left_wrapper = QWidget()
        wrp_l = QHBoxLayout(self.scroll_left_wrapper)
        wrp_l.setContentsMargins(0, 0, 0, 0)
        wrp_l.addWidget(self.scroll_left_btn)
        self.category_layout.addWidget(self.scroll_left_wrapper, alignment=Qt.AlignCenter)
        self._apply_scroll_btn_style(self.scroll_left_btn)
        if not self.layout_config.get_show_scroll_btns():
            self.scroll_left_wrapper.hide()
        
        # 创建中间可滚动区域（支持鼠标滚轮）
        self.category_scroll = HorizontalScrollArea()
        self.category_scroll.setWidgetResizable(True)
        scroll_fixed_h = self.layout_config.get_category_scroll_fixed_height()
        scroll_fixed_w = self.layout_config.get_category_scroll_fixed_width()
        self.category_scroll.setFixedHeight(scroll_fixed_h)
        self.category_scroll.setFixedWidth(scroll_fixed_w)
        self.category_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.category_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.category_scroll.setStyleSheet("""
            QScrollArea { 
                border: none; 
            }
            QScrollBar:horizontal {
                height: 6px;
                background: #333;
                margin-top: 40px;
            }
            QScrollBar::handle:horizontal {
                background: #888;
                border-radius: 3px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #DAA520;
            }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                width: 0;
            }
        """)
        
        self.scroll_container = QWidget()
        self.scroll_layout = QHBoxLayout(self.scroll_container)
        scroll_spacing = self.layout_config.get_category_scroll_spacing()
        self.scroll_layout.setSpacing(scroll_spacing)
        self.scroll_layout.setContentsMargins(5, 0, 5, 0)
        
        # 添加中间分类（排除待分类）
        if "待分类" not in self.note_data.categories:
            self.note_data.categories.append("待分类")
        for cate in self.note_data.categories:
            if cate != "待分类" and cate != "全部":
                label = CategoryLabel(cate, self, is_protected=False,
                                    selected_color=category_selected_color,
                                    tag_radius=category_tag_radius)
                label.setProperty("selected", "false")
                label.style().unpolish(label)
                label.style().polish(label)
                self.category_labels[cate] = label
                self.scroll_layout.addWidget(label)
        
        self.category_scroll.setWidget(self.scroll_container)
        self.category_layout.addWidget(self.category_scroll)
        
        # 右翻页按钮（wrapper 控制左右间距）
        self.scroll_right_btn = QPushButton("▶")
        self.scroll_right_btn.setCursor(Qt.PointingHandCursor)
        self.scroll_right_btn.setToolTip("向右翻页")
        self.scroll_right_btn.clicked.connect(self.scroll_categories_right)
        self.scroll_right_wrapper = QWidget()
        wrp_r = QHBoxLayout(self.scroll_right_wrapper)
        wrp_r.setContentsMargins(0, 0, 0, 0)
        wrp_r.addWidget(self.scroll_right_btn)
        self.category_layout.addWidget(self.scroll_right_wrapper, alignment=Qt.AlignCenter)
        self._apply_scroll_btn_style(self.scroll_right_btn)
        if not self.layout_config.get_show_scroll_btns():
            self.scroll_right_wrapper.hide()
        
        # 固定"待分类"在右侧
        self.unclassified_label = CategoryLabel("待分类", self, is_protected=True,
                                               selected_color=category_selected_color,
                                               tag_radius=category_tag_radius)
        self.unclassified_label.setProperty("selected", "false")
        self.unclassified_label.style().unpolish(self.unclassified_label)
        self.unclassified_label.style().polish(self.unclassified_label)
        self.category_labels["待分类"] = self.unclassified_label
        self.category_layout.addWidget(self.unclassified_label)
        
        self.main_layout.addWidget(self.category_frame, stretch=1)

        # 调试信息面板
        debug_text = self.layout_config.config["debug_panel"]["text"]
        debug_font_size = self.layout_config.get_debug_font_size()
        debug_visible = self.layout_config.get_debug_visible()
        
        self.debug_panel = QLabel(debug_text)
        self.debug_panel.setObjectName("debug_panel")
        self.debug_panel.setStyleSheet(f"color: #DAA520; font-size: {debug_font_size}px;")
        self.debug_panel.setAlignment(Qt.AlignCenter)
        self.debug_panel.setVisible(debug_visible)
        
        # 调试面板布局（包含导入布局按钮和布局设置按钮）
        self.debug_layout = QHBoxLayout()
        self.debug_layout.addWidget(self.debug_panel)
        
        # 布局设置按钮
        self.layout_settings_btn = QPushButton("布局设置")
        self.layout_settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #DAA520;
                color: #000;
                padding: 4px 12px;
                border: none;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #FFD700;
            }
        """)
        self.layout_settings_btn.clicked.connect(self.open_layout_settings)
        self.debug_layout.addWidget(self.layout_settings_btn)
        
        # 导入布局配置按钮
        self.import_layout_btn = QPushButton("导入布局")
        self.import_layout_btn.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: #FFD700;
                padding: 4px 10px;
                border: 1px solid #DAA520;
                border-radius: 4px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #555;
            }
        """)
        self.import_layout_btn.clicked.connect(self.import_layout_config)
        self.debug_layout.addWidget(self.import_layout_btn)
        
        self.main_layout.addLayout(self.debug_layout)
        
        # 添加控件检查器快捷键
        self.inspector_shortcut = QShortcut(QKeySequence("F12"), self)
        self.inspector_shortcut.activated.connect(self.open_inspector)

        self.refresh_notes()
        DebugLogger.log_func_exit("DesktopNotePet.init_ui")
    
    def update_button_positions(self):
        """更新退出和新建按钮位置（可配置坐标）"""
        cfg = self.layout_config
        nx, ny = cfg.get_corner_btn_new_offset()
        ex, ey = cfg.get_corner_btn_exit_offset()
        scroll_width = self.note_scroll.width()
        self.new_note_btn.move(nx, ny)
        self.exit_btn.move(scroll_width - ex, ey)
    
    def scroll_categories_left(self):
        """分类滚动条向左翻一页"""
        bar = self.category_scroll.horizontalScrollBar()
        step = max(60, bar.singleStep() * 3)
        bar.setValue(max(0, bar.value() - step))
    
    def scroll_categories_right(self):
        """分类滚动条向右翻一页"""
        bar = self.category_scroll.horizontalScrollBar()
        step = max(60, bar.singleStep() * 3)
        bar.setValue(min(bar.maximum(), bar.value() + step))
    
    def _apply_scroll_btn_style(self, btn):
        """对翻页按钮应用当前配置样式"""
        cfg = self.layout_config
        sz = cfg.get_scroll_btn_size()
        btn.setFixedSize(sz, sz)
        bg = cfg.get_scroll_btn_bg()
        tc = cfg.get_scroll_btn_text()
        hbg = cfg.get_scroll_btn_hover_bg()
        htc = cfg.get_scroll_btn_hover_text()
        br = cfg.get_scroll_btn_border_radius()
        fs = cfg.get_scroll_btn_font_size()
        ml = cfg.get_scroll_btn_margin_left()
        mr = cfg.get_scroll_btn_margin_right()
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg}; color: {tc}; border: 1px solid #555;
                border-radius: {br}px; font-size: {fs}px; font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {hbg}; color: {htc}; }}
        """)
        # 更新 wrapper 的左右间距
        if btn is getattr(self, 'scroll_left_btn', None) and hasattr(self, 'scroll_left_wrapper'):
            w = self.scroll_left_wrapper.layout()
            if w:
                w.setContentsMargins(ml, 0, 0, 0)
        if btn is getattr(self, 'scroll_right_btn', None) and hasattr(self, 'scroll_right_wrapper'):
            w = self.scroll_right_wrapper.layout()
            if w:
                w.setContentsMargins(0, 0, mr, 0)
    
    def _apply_corner_btn_style(self, btn):
        """对角按钮应用当前配置样式"""
        cfg = self.layout_config
        sz = cfg.get_corner_btn_size()
        btn.setFixedSize(sz, sz)
        bg = cfg.get_corner_btn_bg()
        tc = cfg.get_corner_btn_text()
        hbg = cfg.get_corner_btn_hover_bg()
        fs = cfg.get_corner_btn_font_size()
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                border: none;
                color: {tc};
                font-size: {fs}px;
                font-weight: bold;
                padding: 0;
            }}
            QPushButton:hover {{ background-color: {hbg}; }}
        """)
    
    def add_category_label(self, cate_name, is_protected=False):
        DebugLogger.log_func_entry("DesktopNotePet.add_category_label", cate_name=cate_name, is_protected=is_protected)
        label = CategoryLabel(cate_name, self, is_protected)
        label.setProperty("selected", "true" if cate_name == self.current_category else "false")
        label.style().unpolish(label)
        label.style().polish(label)
        self.category_labels[cate_name] = label
        self.category_layout.addWidget(label)
        DebugLogger.log_func_exit("DesktopNotePet.add_category_label")

    def refresh_categories(self):
        DebugLogger.log_func_entry("DesktopNotePet.refresh_categories")
        
        # 获取分类区域配置
        category_selected_color = self.layout_config.get_category_selected_color()
        category_tag_radius = self.layout_config.get_category_tag_radius()
        
        # 清除中间滚动区域的标签
        for i in reversed(range(self.scroll_layout.count())):
            widget = self.scroll_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        # 清除字典中除了固定标签外的内容
        keys_to_remove = [k for k in self.category_labels.keys() if k not in ["全部", "待分类"]]
        for key in keys_to_remove:
            del self.category_labels[key]
        
        # 添加中间分类（排除待分类）
        if "待分类" not in self.note_data.categories:
            self.note_data.categories.append("待分类")
        for cate in self.note_data.categories:
            if cate != "待分类" and cate != "全部":
                label = CategoryLabel(cate, self, is_protected=False,
                                    selected_color=category_selected_color,
                                    tag_radius=category_tag_radius)
                label.setProperty("selected", "false" if self.current_category != cate else "true")
                label.style().unpolish(label)
                label.style().polish(label)
                self.category_labels[cate] = label
                self.scroll_layout.addWidget(label)
        
        DebugLogger.log_func_exit("DesktopNotePet.refresh_categories")

    def switch_category(self, cate):
        DebugLogger.log_func_entry("DesktopNotePet.switch_category", cate=cate)
        for name, label in self.category_labels.items():
            label.setProperty("selected", "true" if name == cate else "false")
            label.style().unpolish(label)
            label.style().polish(label)
        self.current_category = cate
        DebugLogger.log_ui_action("切换分类", "DesktopNotePet", cate)
        self.refresh_notes()
        DebugLogger.log_func_exit("DesktopNotePet.switch_category")

    def refresh_notes(self):
        DebugLogger.log_func_entry("DesktopNotePet.refresh_notes", category=self.current_category)
        for i in reversed(range(self.note_layout.count())):
            item = self.note_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()

        notes = self.note_data.get_notes_by_category(self.current_category)
        DebugLogger.log_data_change("刷新", "笔记列表", details=f"分类={self.current_category}, 数量={len(notes)}")
        
        for note in notes:
            hex_note = HexagonNote(note["title"], layout_config=self.layout_config, parent=self)
            hex_note.clicked.connect(self.view_note)
            hex_note.right_clicked.connect(self.show_note_menu)
            self.note_layout.addWidget(hex_note)
        DebugLogger.log_func_exit("DesktopNotePet.refresh_notes", result=f"加载{len(notes)}条笔记")

    def view_note(self, title):
        DebugLogger.log_func_entry("DesktopNotePet.view_note", title=title)
        note = next((n for n in self.note_data.notes if n["title"] == title), None)
        if note:
            dialog = NoteViewDialog(note["title"], note["categories"], note["content"], self)
            dialog.exec_()
        DebugLogger.log_ui_action("查看笔记", "DesktopNotePet", title)
        DebugLogger.log_func_exit("DesktopNotePet.view_note")

    def edit_note(self, title):
        DebugLogger.log_func_entry("DesktopNotePet.edit_note", title=title)
        note = next((n for n in self.note_data.notes if n["title"] == title), None)
        if note:
            dialog = NoteEditDialog(self.note_data, note["title"], note["categories"], note["content"], self)
        else:
            dialog = NoteEditDialog(self.note_data, parent=self)

        if dialog.exec_() == QDialog.Accepted:
            self.refresh_notes()
            self.refresh_categories()
        DebugLogger.log_func_exit("DesktopNotePet.edit_note")

    def show_note_menu(self, title):
        DebugLogger.log_func_entry("DesktopNotePet.show_note_menu", title=title)
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #2C2C2C; color: #FFF; border: 1px solid #DAA520; }
            QMenu::item { padding: 6px 20px; }
            QMenu::item:selected { background-color: #DAA520; color: #000; }
        """)
        edit_action = QAction("编辑", self)
        edit_action.triggered.connect(lambda: self.edit_note(title))
        del_action = QAction("删除", self)
        del_action.triggered.connect(lambda: self.delete_note(title))
        link_action = QAction("关联其他笔记", self)
        link_action.triggered.connect(lambda: QMessageBox.information(self, "提示", "关联功能可扩展"))

        menu.addAction(edit_action)
        menu.addAction(del_action)
        menu.addAction(link_action)
        menu.exec_(QCursor.pos())
        DebugLogger.log_ui_action("显示右键菜单", "DesktopNotePet", title)
        DebugLogger.log_func_exit("DesktopNotePet.show_note_menu")

    def delete_note(self, title):
        DebugLogger.log_func_entry("DesktopNotePet.delete_note", title=title)
        if QMessageBox.question(self, "确认", f"是否删除笔记「{title}」？",
                               QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.note_data.delete_note(title)
            self.refresh_notes()
            DebugLogger.log_ui_action("删除笔记", "DesktopNotePet", title)
        DebugLogger.log_func_exit("DesktopNotePet.delete_note")

    def create_new_note(self):
        DebugLogger.log_func_entry("DesktopNotePet.create_new_note")
        DebugLogger.log_ui_action("新建笔记", "DesktopNotePet", "打开新建弹窗")
        dialog = NoteEditDialog(self.note_data, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_notes()
            self.refresh_categories()
        DebugLogger.log_func_exit("DesktopNotePet.create_new_note")

    def close_app(self):
        DebugLogger.log_func_entry("DesktopNotePet.close_app")
        DebugLogger.log_ui_action("退出程序", "DesktopNotePet", "用户点击退出按钮")
        logger.info("【程序正常退出】")
        QApplication.quit()
        DebugLogger.log_func_exit("DesktopNotePet.close_app")
    
    def import_layout_config(self):
        """导入布局配置"""
        DebugLogger.log_func_entry("DesktopNotePet.import_layout_config")
        config_str, ok = QInputDialog.getMultiLineText(
            self, 
            "导入布局配置", 
            "请粘贴从Web编辑器导出的布局配置JSON:",
            ""
        )
        if ok and config_str.strip():
            try:
                config_data = json.loads(config_str)
                if self.layout_config.import_config(config_data):
                    QMessageBox.information(self, "成功", "布局配置导入成功！\n请重启程序以应用新配置。")
                    DebugLogger.log_ui_action("导入布局配置", "DesktopNotePet", "成功")
                else:
                    QMessageBox.warning(self, "失败", "导入布局配置失败，请检查配置格式。")
            except json.JSONDecodeError as e:
                QMessageBox.warning(self, "错误", f"JSON解析错误: {e}")
                DebugLogger.log_error("DesktopNotePet.import_layout_config", f"JSON解析错误: {e}")
        DebugLogger.log_func_exit("DesktopNotePet.import_layout_config")
    
    def open_layout_settings(self):
        """打开布局设置对话框（实时预览，无需手动应用）"""
        dialog = LayoutSettingsDialog(self.layout_config, self)
        dialog.exec_()
    
    def apply_layout_config(self):
        """实时应用布局配置，无需重启"""
        DebugLogger.log_func_entry("DesktopNotePet.apply_layout_config")
        cfg = self.layout_config
        
        # === 1. 窗口尺寸 ===
        w, h = cfg.get_window_size()
        self.resize(w, h)
        self.setMinimumSize(w, h)
        
        # === 2. 笔记区域 ===
        self.note_area_frame.setFixedHeight(cfg.get_note_area_height())
        # 更新 note_scroll 样式（边框圆角等）
        bc = cfg.config["window"]["border_color"]
        nbr = cfg.get_note_frame_border_radius()
        self.note_scroll.setStyleSheet(f"""
            QScrollArea {{ background: transparent; border: 2px solid {bc}; border-radius: {nbr}px; }}
            QScrollBar:vertical {{ width: 8px; background: transparent; }}
            QScrollBar::handle:vertical {{ background: #8B7355; border-radius: 4px; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
        """)
        # 卡片间距
        self.note_layout.setSpacing(cfg.get_card_spacing())
        
        # === 3. 按钮可见性 & 样式 ===
        self.new_note_btn.setVisible(cfg.get_show_new_btn())
        self.exit_btn.setVisible(cfg.get_show_exit_btn())
        self.scroll_left_wrapper.setVisible(cfg.get_show_scroll_btns())
        self.scroll_right_wrapper.setVisible(cfg.get_show_scroll_btns())
        self._apply_scroll_btn_style(self.scroll_left_btn)
        self._apply_scroll_btn_style(self.scroll_right_btn)
        self._apply_corner_btn_style(self.new_note_btn)
        self._apply_corner_btn_style(self.exit_btn)
        self.update_button_positions()
        
        # === 4. 分类区域 ===
        self.category_frame.setFixedHeight(cfg.get_category_height())
        cfr = cfg.get_category_frame_border_radius()
        self.category_frame.setStyleSheet(f"""
            QFrame {{ 
                background-color: rgba(41,41,41,0.9); 
                border-radius: {cfr}px; 
                padding: 5px;
            }}
        """)
        sel_color = cfg.get_category_selected_color()
        tag_r = cfg.get_category_tag_radius()
        # 更新分类滚动区域
        self.category_scroll.setFixedHeight(cfg.get_category_scroll_fixed_height())
        self.category_scroll.setFixedWidth(cfg.get_category_scroll_fixed_width())
        self.scroll_layout.setSpacing(cfg.get_category_scroll_spacing())
        
        # === 5. 分类标签样式更新 ===
        for name, label in self.category_labels.items():
            is_sel = (name == self.current_category)
            label.setStyleSheet(f"""
                QLabel {{ 
                    color: #FFFFFF; 
                    padding: 6px 14px; 
                    border-radius: {tag_r}px; 
                    background-color: #444;
                    font-size: 12px;
                    font-weight: bold;
                    min-width: 50px;
                    max-height: 32px;
                }}
                QLabel:hover {{ background-color: #8B7355; }}
                QLabel[selected="true"] {{ 
                    background-color: {sel_color}; 
                    color: #000;
                }}
            """)
            label.setProperty("selected", "true" if is_sel else "false")
            label.style().unpolish(label)
            label.style().polish(label)
        
        # === 6. 调试面板 ===
        dfs = cfg.get_debug_font_size()
        self.debug_panel.setStyleSheet(f"color: #DAA520; font-size: {dfs}px;")
        self.debug_panel.setVisible(cfg.get_debug_visible())
        
        # === 7. 重建六边形（尺寸可能变了） ===
        self.refresh_notes()
        
        logger.info("【布局配置已实时应用】")
        DebugLogger.log_func_exit("DesktopNotePet.apply_layout_config")
    
    def open_inspector(self):
        """打开控件检查器"""
        self.inspector = WidgetInspector(self)
        self.inspector.show()

    def mousePressEvent(self, event):
        DebugLogger.log_func_entry("DesktopNotePet.mousePressEvent", button=event.button())
        if event.button() == Qt.LeftButton:
            child = self.childAt(event.pos())
            if not isinstance(child, QPushButton):
                self.drag_pos = event.globalPos() - self.frameGeometry().topLeft()
                event.accept()
        DebugLogger.log_func_exit("DesktopNotePet.mousePressEvent")

    def mouseMoveEvent(self, event):
        DebugLogger.log_func_entry("DesktopNotePet.mouseMoveEvent")
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_pos)
            event.accept()
        DebugLogger.log_func_exit("DesktopNotePet.mouseMoveEvent")

# ==================== 主程序入口 ====================
if __name__ == "__main__":
    DebugLogger.log_func_entry("__main__")
    logger.info("=" * 50)
    logger.info(f"【启动调试版本】{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 50)
    
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(41, 41, 41))
    palette.setColor(QPalette.WindowText, Qt.white)
    app.setPalette(palette)
    app.setAttribute(Qt.AA_DisableHighDpiScaling)
    
    pet = DesktopNotePet()
    pet.show()
    
    logger.info("【程序启动成功】")
    DebugLogger.log_func_exit("__main__")
    sys.exit(app.exec_())
