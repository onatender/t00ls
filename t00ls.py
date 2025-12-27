import os
import sys
import json
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QScrollArea, QFrame, QLabel, QPushButton, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QPoint
from PyQt6.QtGui import QFont, QColor, QIcon


class ToolCard(QFrame):
    """Modern tool card widget with hover effects"""
    
    def __init__(self, tool_info: dict, tool_path: str, parent=None):
        super().__init__(parent)
        self.tool_info = tool_info
        self.tool_path = tool_path
        self.setup_ui()
        self.setup_animation()
        
    def setup_ui(self):
        self.setObjectName("toolCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(80)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)
        
        # Icon placeholder
        icon_label = QLabel("🛠️")
        icon_label.setFont(QFont("Segoe UI Emoji", 24))
        icon_label.setFixedSize(50, 50)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("""
            background: rgba(99, 102, 241, 0.2);
            border-radius: 12px;
        """)
        layout.addWidget(icon_label)
        
        # Tool info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        
        name_label = QLabel(self.tool_info.get("name", "Unknown Tool"))
        name_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #ffffff; background: transparent;")
        info_layout.addWidget(name_label)
        
        description = self.tool_info.get("description", "")
        if description:
            desc_label = QLabel(description)
            desc_label.setFont(QFont("Segoe UI", 10))
            desc_label.setStyleSheet("color: #a0a0a0; background: transparent;")
            info_layout.addWidget(desc_label)
        
        layout.addLayout(info_layout)
        layout.addStretch()
        
        # Launch button
        launch_btn = QPushButton("Başlat")
        launch_btn.setFixedSize(80, 36)
        launch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        launch_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #8b5cf6);
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #818cf8, stop:1 #a78bfa);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4f46e5, stop:1 #7c3aed);
            }
        """)
        launch_btn.clicked.connect(self.launch_tool)
        layout.addWidget(launch_btn)
        
        # Card shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)
        
    def setup_animation(self):
        self._animation = QPropertyAnimation(self, b"pos")
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation.setDuration(100)
        
    def enterEvent(self, event):
        self.setStyleSheet("""
            #toolCard {
                background: rgba(99, 102, 241, 0.15);
                border: 1px solid rgba(99, 102, 241, 0.4);
                border-radius: 16px;
            }
        """)
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        self.setStyleSheet("""
            #toolCard {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
            }
        """)
        super().leaveEvent(event)
        
    def launch_tool(self):
        start_file = self.tool_info.get("start", "")
        create_console = self.tool_info.get("create_console", True)
        
        if start_file:
            script_path = os.path.join(self.tool_path, start_file)
            if os.path.exists(script_path):
                # Check if it's an exe or python file
                is_exe = start_file.lower().endswith(".exe")
                
                if is_exe:
                    # Run exe file
                    if create_console:
                        cmd = f'start cmd /k "cd /d {self.tool_path} && {start_file}"'
                        subprocess.Popen(cmd, shell=True, cwd=self.tool_path)
                    else:
                        subprocess.Popen(
                            [script_path],
                            cwd=self.tool_path,
                            creationflags=subprocess.CREATE_NO_WINDOW
                        )
                else:
                    # Run python file
                    if create_console:
                        cmd = f'start cmd /k "cd /d {self.tool_path} && python {start_file}"'
                        subprocess.Popen(cmd, shell=True, cwd=self.tool_path)
                    else:
                        subprocess.Popen(
                            ["pythonw", script_path],
                            cwd=self.tool_path,
                            creationflags=subprocess.CREATE_NO_WINDOW
                        )


class T00lsApp(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.tools = []
        self.tool_cards = []
        self.setup_ui()
        self.load_tools()
        self.display_tools()
        
    def setup_ui(self):
        self.setWindowTitle("t00ls")
        self.setMinimumSize(600, 500)
        self.resize(700, 600)
        
        # Main widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(30, 20, 30, 30)
        main_layout.setSpacing(15)
        
        # Search bar
        search_container = QFrame()
        search_container.setFixedHeight(44)
        search_container.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 10px;
            }
            QFrame:focus-within {
                border: 1px solid rgba(99, 102, 241, 0.5);
            }
        """)
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(12, 0, 12, 0)
        search_layout.setSpacing(10)
        
        # Search icon as text
        search_icon = QLabel("🔍")
        search_icon.setFont(QFont("Segoe UI Emoji", 12))
        search_icon.setStyleSheet("color: #888888; background: transparent; border: none;")
        search_icon.setFixedWidth(24)
        search_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        search_layout.addWidget(search_icon)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Araç ara...")
        self.search_input.setFont(QFont("Segoe UI", 11))
        self.search_input.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: none;
                color: #ffffff;
                padding: 8px 0px;
            }
            QLineEdit::placeholder {
                color: #555555;
            }
        """)
        self.search_input.textChanged.connect(self.filter_tools)
        search_layout.addWidget(self.search_input)
        
        main_layout.addWidget(search_container)
        
        # Tool count label
        self.count_label = QLabel()
        self.count_label.setFont(QFont("Segoe UI", 10))
        self.count_label.setStyleSheet("color: #666666;")
        main_layout.addWidget(self.count_label)
        
        # Scroll area for tools
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollArea > QWidget > QWidget {
                background: transparent;
            }
            QScrollBar:vertical {
                background: rgba(255, 255, 255, 0.05);
                width: 8px;
                border-radius: 4px;
                margin: 0;
            }
            QScrollBar::handle:vertical {
                background: rgba(99, 102, 241, 0.5);
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(99, 102, 241, 0.7);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)
        
        self.tools_container = QWidget()
        self.tools_layout = QVBoxLayout(self.tools_container)
        self.tools_layout.setContentsMargins(0, 0, 0, 0)
        self.tools_layout.setSpacing(12)
        self.tools_layout.addStretch()
        
        scroll_area.setWidget(self.tools_container)
        main_layout.addWidget(scroll_area)
        
        # Window style
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0f0f1a, stop:0.5 #1a1a2e, stop:1 #16213e);
            }
        """)
        
    def load_tools(self):
        """Load all tools from the tools directory"""
        script_dir = os.path.dirname(os.path.abspath(__file__))
        tools_dir = os.path.join(script_dir, "tools")
        
        if not os.path.exists(tools_dir):
            os.makedirs(tools_dir)
            return
            
        for folder_name in os.listdir(tools_dir):
            folder_path = os.path.join(tools_dir, folder_name)
            
            if not os.path.isdir(folder_path):
                continue
                
            info_path = os.path.join(folder_path, "info.json")
            
            if os.path.exists(info_path):
                try:
                    with open(info_path, 'r', encoding='utf-8') as f:
                        info = json.load(f)
                        self.tools.append({
                            "info": info,
                            "path": folder_path
                        })
                except (json.JSONDecodeError, IOError) as e:
                    print(f"Error loading {info_path}: {e}")
                    
    def display_tools(self, filter_text: str = ""):
        """Display tool cards"""
        # Clear existing cards
        for card in self.tool_cards:
            card.setParent(None)
            card.deleteLater()
        self.tool_cards.clear()
        
        # Filter and display
        filtered_tools = []
        for tool in self.tools:
            name = tool["info"].get("name", "").lower()
            cmd_name = tool["info"].get("cmd_name", "").lower()
            
            if filter_text.lower() in name or filter_text.lower() in cmd_name:
                filtered_tools.append(tool)
        
        # Update count
        self.count_label.setText(f"{len(filtered_tools)} araç bulundu")
        
        # Create cards
        for tool in filtered_tools:
            card = ToolCard(tool["info"], tool["path"])
            card.setStyleSheet("""
                #toolCard {
                    background: rgba(255, 255, 255, 0.05);
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    border-radius: 16px;
                }
            """)
            self.tools_layout.insertWidget(self.tools_layout.count() - 1, card)
            self.tool_cards.append(card)
            
    def filter_tools(self, text: str):
        """Filter tools based on search text"""
        self.display_tools(text)


def main():
    app = QApplication(sys.argv)
    
    # Set application-wide font
    app.setFont(QFont("Segoe UI", 10))
    
    window = T00lsApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
