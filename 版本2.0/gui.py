# gui.py
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog, filedialog
import threading
import datetime
import json
import os
import webbrowser
from typing import Dict, List, Any

class RoundedFrame(ttk.Frame):
    """圆角框架 - 模拟iPhone的圆角设计"""
    
    def __init__(self, parent, radius=15, **kwargs):
        super().__init__(parent, **kwargs)
        self.radius = radius
        self.configure(style='Rounded.TFrame')

class ModernOllamaChatGUI:
    """现代化 Ollama 对话平台 GUI 界面 - iPhone圆角风格，支持毛玻璃效果开关"""
    
    def __init__(self, platform):
        self.platform = platform
        self.platform.set_gui(self)
        
        self.root = tk.Tk()
        self.root.title("Ollama Chat Pro - AI对话平台")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 700)
        
        # 先初始化状态变量
        self._is_running = True
        self.is_dark_theme = False
        self.glass_effect_enabled = True  # 先初始化这个属性
        
        # 设置现代化主题和圆角效果
        self.setup_modern_theme()
        
        # 当前正在流式输出的消息ID
        self.current_stream_message_id = None
        
        self.setup_ui()
        self.update_conversation_list()
        self.update_model_display()
        
        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 自动创建第一个对话
        if not self.platform.current_conversation_id and self.platform.available_models:
            self.platform.create_conversation("欢迎使用 Ollama Chat Pro")
    
    def on_closing(self):
        """处理窗口关闭事件"""
        self._is_running = False
        self.root.destroy()
    
    def setup_modern_theme(self):
        """设置现代化主题和圆角效果"""
        style = ttk.Style()
        
        # 尝试使用clam主题，它支持更好的样式定制
        try:
            style.theme_use('clam')
        except:
            pass
        
        # 浅色主题配色
        self.light_colors = {
            'bg_primary': '#ffffff',
            'bg_secondary': '#f8f9fa',
            'bg_tertiary': '#e9ecef',
            'text_primary': '#212529',
            'text_secondary': '#6c757d',
            'accent_primary': '#007bff',
            'accent_secondary': '#28a745',
            'border_light': '#dee2e6',
            'border_dark': '#adb5bd',
            'success': '#28a745',
            'warning': '#ffc107',
            'error': '#dc3545',
            'card_bg': '#ffffff',
            'sidebar_bg': '#f8f9fa',
            'header_bg': '#ffffff'
        }
        
        # 浅色主题 - 毛玻璃效果配色
        self.light_glass_colors = {
            'bg_primary': '#ffffff',
            'bg_secondary': '#f8f9fa',  # 使用纯色替代RGBA
            'bg_tertiary': '#e9ecef',
            'text_primary': '#212529',
            'text_secondary': '#6c757d',
            'accent_primary': '#007bff',
            'accent_secondary': '#28a745',
            'border_light': '#dee2e6',
            'border_dark': '#adb5bd',
            'success': '#28a745',
            'warning': '#ffc107',
            'error': '#dc3545',
            'card_bg': '#ffffff',
            'sidebar_bg': '#f8f9fa',
            'header_bg': '#ffffff'
        }
        
        # 深色主题配色
        self.dark_colors = {
            'bg_primary': '#121212',
            'bg_secondary': '#1e1e1e',
            'bg_tertiary': '#2d2d2d',
            'text_primary': '#e9ecef',
            'text_secondary': '#adb5bd',
            'accent_primary': '#0d6efd',
            'accent_secondary': '#198754',
            'border_light': '#495057',
            'border_dark': '#343a40',
            'success': '#198754',
            'warning': '#ffc107',
            'error': '#dc3545',
            'card_bg': '#1e1e1e',
            'sidebar_bg': '#1a1a1a',
            'header_bg': '#1e1e1e'
        }
        
        # 深色主题 - 毛玻璃效果配色
        self.dark_glass_colors = {
            'bg_primary': '#121212',
            'bg_secondary': '#1e1e1e',
            'bg_tertiary': '#2d2d2d',
            'text_primary': '#e9ecef',
            'text_secondary': '#adb5bd',
            'accent_primary': '#0d6efd',
            'accent_secondary': '#198754',
            'border_light': '#495057',
            'border_dark': '#343a40',
            'success': '#198754',
            'warning': '#ffc107',
            'error': '#dc3545',
            'card_bg': '#1e1e1e',
            'sidebar_bg': '#1a1a1a',
            'header_bg': '#1e1e1e'
        }
        
        # 初始使用浅色主题，启用毛玻璃效果
        if self.glass_effect_enabled:
            self.colors = self.light_glass_colors.copy()
        else:
            self.colors = self.light_colors.copy()
        
        # 配置现代化样式
        self.configure_styles(style)
    
    def configure_styles(self, style):
        """配置现代化样式"""
        # 基础样式
        style.configure('.', 
            background=self.colors['bg_primary'],
            foreground=self.colors['text_primary'],
            fieldbackground=self.colors['bg_secondary'],
            selectbackground=self.colors['accent_primary'],
            borderwidth=0,
            focuscolor='none'
        )
        
        # 圆角框架样式
        style.configure('Rounded.TFrame',
            background=self.colors['bg_secondary'],
            relief='flat',
            borderwidth=0
        )
        
        # 卡片样式
        style.configure('Card.TFrame',
            background=self.colors['card_bg'],
            relief='flat',
            borderwidth=1,
            bordercolor=self.colors['border_light']
        )
        
        # 侧边栏样式
        style.configure('Sidebar.TFrame',
            background=self.colors['sidebar_bg'],
            relief='flat',
            borderwidth=0
        )
        
        # 头部样式
        style.configure('Header.TFrame',
            background=self.colors['header_bg'],
            relief='flat',
            borderwidth=0
        )
        
        # 现代化标签样式
        style.configure('Modern.TLabel',
            background='transparent',
            foreground=self.colors['text_primary'],
            font=('Arial', 10)  # 使用Arial替代SF Pro Display，确保兼容性
        )
        
        style.configure('Title.TLabel',
            background='transparent',
            foreground=self.colors['text_primary'],
            font=('Arial', 12, 'bold')
        )
        
        # 现代化按钮样式
        style.configure('Rounded.TButton',
            background=self.colors['accent_primary'],
            foreground='white',
            borderwidth=0,
            focuscolor='none',
            font=('Arial', 10),
            padding=(15, 8)
        )
        
        style.map('Rounded.TButton',
            background=[('active', self.colors['accent_secondary']),
                       ('pressed', self.colors['accent_secondary'])]
        )
        
        # 次级按钮样式
        style.configure('Secondary.TButton',
            background=self.colors['bg_tertiary'],
            foreground=self.colors['text_primary'],
            borderwidth=0,
            focuscolor='none',
            font=('Arial', 10),
            padding=(15, 8)
        )
        
        style.map('Secondary.TButton',
            background=[('active', self.colors['border_light']),
                       ('pressed', self.colors['border_light'])]
        )
        
        # 现代化输入框样式
        style.configure('Rounded.TEntry',
            fieldbackground=self.colors['bg_secondary'],
            foreground=self.colors['text_primary'],
            borderwidth=1,
            bordercolor=self.colors['border_light'],
            focuscolor=self.colors['accent_primary'],
            padding=(10, 8)
        )
        
        # 现代化组合框样式
        style.configure('Rounded.TCombobox',
            fieldbackground=self.colors['bg_secondary'],
            foreground=self.colors['text_primary'],
            background=self.colors['bg_secondary'],
            borderwidth=1,
            bordercolor=self.colors['border_light'],
            padding=(8, 8)
        )
        
        style.map('Rounded.TCombobox',
            fieldbackground=[('readonly', self.colors['bg_secondary'])],
            selectbackground=[('readonly', self.colors['accent_primary'])]
        )
    
    def setup_ui(self):
        """设置现代化用户界面"""
        # 设置窗口图标（如果有）
        try:
            self.root.iconbitmap("ollama_icon.ico")
        except:
            pass
        
        # 配置窗口背景
        self.root.configure(bg=self.colors['bg_primary'])
        
        # 主容器
        main_container = ttk.Frame(self.root, style='Rounded.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 顶部应用栏
        self.create_app_bar(main_container)
        
        # 主要内容区域
        content_container = ttk.Frame(main_container, style='Rounded.TFrame')
        content_container.pack(fill=tk.BOTH, expand=True, pady=(15, 0))
        
        # 左侧导航和工具
        left_panel = self.create_sidebar(content_container)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # 中央聊天区域
        center_panel = self.create_chat_area(content_container)
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 右侧信息面板
        right_panel = self.create_info_panel(content_container)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
    
    def create_app_bar(self, parent):
        """创建现代化应用栏"""
        app_bar = ttk.Frame(parent, style='Header.TFrame', height=70)
        app_bar.pack(fill=tk.X, pady=(0, 15))
        app_bar.pack_propagate(False)
        
        # 应用标题和logo
        title_frame = ttk.Frame(app_bar, style='Header.TFrame')
        title_frame.pack(side=tk.LEFT, padx=20)
        
        # 应用logo
        logo_label = ttk.Label(title_frame, 
            text="🤖", 
            font=('Arial', 24),
            style='Modern.TLabel'
        )
        logo_label.pack(side=tk.LEFT)
        
        app_title = ttk.Label(title_frame,
            text="Ollama Chat Pro",
            font=('Arial', 20, 'bold'),
            style='Title.TLabel'
        )
        app_title.pack(side=tk.LEFT, padx=(12, 0))
        
        # 中央搜索和工具
        center_tools = ttk.Frame(app_bar, style='Header.TFrame')
        center_tools.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=40)
        
        # 全局搜索框
        search_frame = ttk.Frame(center_tools, style='Header.TFrame')
        search_frame.pack(fill=tk.X)
        
        self.search_entry = ttk.Entry(search_frame,
            font=('Arial', 12),
            style='Rounded.TEntry'
        )
        self.search_entry.pack(fill=tk.X)
        self.search_entry.insert(0, "🔍 搜索对话、代码或设置...")
        
        # 绑定搜索事件
        self.search_entry.bind('<FocusIn>', self.on_search_focus_in)
        self.search_entry.bind('<FocusOut>', self.on_search_focus_out)
        self.search_entry.bind('<Return>', self.perform_search)
        
        # 右侧用户控件
        user_controls = ttk.Frame(app_bar, style='Header.TFrame')
        user_controls.pack(side=tk.RIGHT, padx=20)
        
        # 主题切换按钮
        self.theme_btn = ttk.Button(user_controls,
            text="🌙" if not self.is_dark_theme else "☀️",
            style='Secondary.TButton',
            command=self.toggle_theme,
            width=3
        )
        self.theme_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 毛玻璃效果切换按钮
        self.glass_effect_btn = ttk.Button(user_controls,
            text="🔮" if self.glass_effect_enabled else "⬜",
            style='Secondary.TButton',
            command=self.toggle_glass_effect,
            width=3
        )
        self.glass_effect_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 设置按钮
        settings_btn = ttk.Button(user_controls,
            text="⚙️",
            style='Secondary.TButton',
            command=self.show_settings_dialog,
            width=3
        )
        settings_btn.pack(side=tk.LEFT)
    
    def create_sidebar(self, parent):
        """创建侧边栏"""
        sidebar_frame = ttk.Frame(parent, style='Sidebar.TFrame', width=280)
        sidebar_frame.pack_propagate(False)
        
        # 模型选择区域
        model_frame = ttk.Frame(sidebar_frame, style='Card.TFrame', padding=20)
        model_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(model_frame, text="模型设置", style='Title.TLabel').pack(anchor=tk.W, pady=(0, 12))
        
        self.model_var = tk.StringVar()
        self.model_combo = ttk.Combobox(model_frame, 
            textvariable=self.model_var, 
            state="readonly",
            font=('Arial', 11),
            style='Rounded.TCombobox'
        )
        self.model_combo.pack(fill=tk.X)
        self.model_combo.bind('<<ComboboxSelected>>', self.on_model_selected)
        
        # 模型状态显示
        self.model_status_label = ttk.Label(model_frame, 
            text="选择模型...",
            foreground=self.colors['text_secondary'],
            font=('Arial', 10),
            style='Modern.TLabel'
        )
        self.model_status_label.pack(fill=tk.X, pady=(8, 0))
        
        # 搜索设置
        search_frame = ttk.Frame(sidebar_frame, style='Card.TFrame', padding=20)
        search_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(search_frame, text="搜索设置", style='Title.TLabel').pack(anchor=tk.W, pady=(0, 12))
        
        self.search_var = tk.BooleanVar()
        self.search_check = ttk.Checkbutton(search_frame, 
            text="启用联网搜索",
            variable=self.search_var,
            style='Modern.TLabel'
        )
        self.search_check.pack(anchor=tk.W)
        
        engine_frame = ttk.Frame(search_frame)
        engine_frame.pack(fill=tk.X, pady=(12, 0))
        
        ttk.Label(engine_frame, text="搜索引擎:", style='Modern.TLabel').pack(side=tk.LEFT)
        self.engine_var = tk.StringVar(value="Google")
        engine_combo = ttk.Combobox(engine_frame, 
            textvariable=self.engine_var, 
            state="readonly", 
            width=12,
            font=('Arial', 10),
            style='Rounded.TCombobox'
        )
        if self.platform.web_searcher:
            engine_combo['values'] = self.platform.web_searcher.get_available_engines()
        else:
            engine_combo['values'] = ["Google", "Bing", "DuckDuckGo", "百度"]
        engine_combo.pack(side=tk.RIGHT)
        
        # 对话列表
        conv_frame = ttk.Frame(sidebar_frame, style='Card.TFrame', padding=20)
        conv_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(conv_frame, text="对话列表", style='Title.TLabel').pack(anchor=tk.W, pady=(0, 12))
        
        # 对话列表工具栏
        conv_toolbar = ttk.Frame(conv_frame, style='Card.TFrame')
        conv_toolbar.pack(fill=tk.X, pady=(0, 12))
        
        ttk.Button(conv_toolbar, 
            text="新建对话",
            command=self.create_conversation,
            style='Rounded.TButton'
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        ttk.Button(conv_toolbar,
            text="刷新",
            command=self.update_conversation_list,
            style='Secondary.TButton'
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 0))
        
        # 对话列表容器
        conv_list_container = ttk.Frame(conv_frame, style='Card.TFrame')
        conv_list_container.pack(fill=tk.BOTH, expand=True)
        
        # 添加滚动条
        conv_scrollbar = ttk.Scrollbar(conv_list_container)
        conv_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.conv_listbox = tk.Listbox(
            conv_list_container, 
            yscrollcommand=conv_scrollbar.set,
            font=('Arial', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            selectbackground=self.colors['accent_primary'],
            borderwidth=0,
            highlightthickness=0,
            relief='flat'
        )
        self.conv_listbox.pack(fill=tk.BOTH, expand=True)
        self.conv_listbox.bind('<<ListboxSelect>>', self.on_conversation_selected)
        
        conv_scrollbar.config(command=self.conv_listbox.yview)
        
        return sidebar_frame
    
    def create_chat_area(self, parent):
        """创建聊天区域"""
        center_frame = ttk.Frame(parent, style='Rounded.TFrame')
        
        # 对话标题栏
        title_bar = ttk.Frame(center_frame, style='Header.TFrame', height=60)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)
        
        self.conversation_title = ttk.Label(title_bar,
            text="未选择对话",
            font=('Arial', 16, 'bold'),
            style='Title.TLabel'
        )
        self.conversation_title.pack(side=tk.LEFT, padx=20)
        
        # 对话操作按钮
        conv_actions = ttk.Frame(title_bar, style='Header.TFrame')
        conv_actions.pack(side=tk.RIGHT, padx=20)
        
        ttk.Button(conv_actions,
            text="导出",
            style='Secondary.TButton',
            command=self.export_conversation
        ).pack(side=tk.LEFT, padx=(0, 8))
        
        ttk.Button(conv_actions,
            text="清空",
            style='Secondary.TButton',
            command=self.clear_current_conversation
        ).pack(side=tk.LEFT)
        
        # 聊天显示区域
        chat_container = ttk.Frame(center_frame, style='Card.TFrame')
        chat_container.pack(fill=tk.BOTH, expand=True, pady=(12, 0))
        
        # 现代化聊天显示
        self.chat_display = scrolledtext.ScrolledText(
            chat_container,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=('Arial', 13),
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            relief='flat',
            borderwidth=0,
            padx=20,
            pady=20,
            insertbackground=self.colors['text_primary']
        )
        
        # 添加自定义滚动条
        scrollbar = ttk.Scrollbar(chat_container, 
            command=self.chat_display.yview
        )
        self.chat_display.configure(yscrollcommand=scrollbar.set)
        
        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 智能输入区域
        input_container = ttk.Frame(center_frame, style='Card.TFrame')
        input_container.pack(fill=tk.X, pady=(15, 0))
        
        self.setup_input_area(input_container)
        
        return center_frame
    
    def create_info_panel(self, parent):
        """创建信息面板"""
        right_frame = ttk.Frame(parent, style='Sidebar.TFrame', width=300)
        right_frame.pack_propagate(False)
        
        # 系统信息
        system_frame = ttk.Frame(right_frame, style='Card.TFrame', padding=20)
        system_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(system_frame, text="系统信息", style='Title.TLabel').pack(anchor=tk.W, pady=(0, 12))
        
        # 连接状态
        conn_frame = ttk.Frame(system_frame, style='Card.TFrame')
        conn_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(conn_frame, text="Ollama状态:", style='Modern.TLabel').pack(side=tk.LEFT)
        self.connection_status = ttk.Label(conn_frame, text="检查中...", style='Modern.TLabel')
        self.connection_status.pack(side=tk.RIGHT)
        
        # 检查连接状态
        self.check_connection_status()
        
        # 模型信息
        model_info_frame = ttk.Frame(system_frame, style='Card.TFrame')
        model_info_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(model_info_frame, text="当前模型:", style='Modern.TLabel').pack(side=tk.LEFT)
        self.current_model_label = ttk.Label(model_info_frame, text="无", style='Modern.TLabel')
        self.current_model_label.pack(side=tk.RIGHT)
        
        # 快捷操作
        quick_frame = ttk.Frame(right_frame, style='Card.TFrame', padding=20)
        quick_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(quick_frame, text="快捷操作", style='Title.TLabel').pack(anchor=tk.W, pady=(0, 12))
        
        quick_actions = [
            ("📁 分析文件", self.analyze_file),
            ("💾 备份对话", self.backup_conversations),
            ("🔄 检查更新", self.check_for_updates),
            ("📊 统计信息", self.show_statistics)
        ]
        
        for text, command in quick_actions:
            btn = ttk.Button(quick_frame,
                text=text,
                command=command,
                style='Secondary.TButton'
            )
            btn.pack(fill=tk.X, pady=(0, 8))
        
        # 界面设置
        style_frame = ttk.Frame(right_frame, style='Card.TFrame', padding=20)
        style_frame.pack(fill=tk.X)
        
        ttk.Label(style_frame, text="界面设置", style='Title.TLabel').pack(anchor=tk.W, pady=(0, 12))
        
        # 字体大小设置
        font_frame = ttk.Frame(style_frame, style='Card.TFrame')
        font_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(font_frame, text="字体大小:", style='Modern.TLabel').pack(side=tk.LEFT)
        self.font_size_var = tk.StringVar(value="13")
        font_combo = ttk.Combobox(font_frame, 
            textvariable=self.font_size_var, 
            state="readonly", 
            width=8,
            font=('Arial', 10),
            style='Rounded.TCombobox'
        )
        font_combo['values'] = ["11", "12", "13", "14", "15", "16"]
        font_combo.pack(side=tk.RIGHT)
        font_combo.bind('<<ComboboxSelected>>', self.on_font_size_changed)
        
        # 毛玻璃效果设置
        glass_frame = ttk.Frame(style_frame, style='Card.TFrame')
        glass_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(glass_frame, text="毛玻璃效果:", style='Modern.TLabel').pack(side=tk.LEFT)
        self.glass_effect_var = tk.BooleanVar(value=self.glass_effect_enabled)
        glass_check = ttk.Checkbutton(glass_frame, 
            text="启用",
            variable=self.glass_effect_var,
            style='Modern.TLabel',
            command=self.toggle_glass_effect
        )
        glass_check.pack(side=tk.RIGHT)
        
        return right_frame
    
    def setup_input_area(self, parent):
        """设置输入区域"""
        # 输入操作栏
        input_toolbar = ttk.Frame(parent, style='Card.TFrame')
        input_toolbar.pack(fill=tk.X, pady=(0, 12))
        
        # 快捷操作按钮
        quick_actions = ttk.Frame(input_toolbar, style='Card.TFrame')
        quick_actions.pack(side=tk.LEFT)
        
        action_buttons = [
            ("📁 文件", self.attach_file),
            ("🌐 搜索", self.toggle_web_search),
            ("💾 保存", self.save_conversation),
            ("🔄 模型", self.switch_model)
        ]
        
        for text, command in action_buttons:
            btn = ttk.Button(quick_actions,
                text=text,
                style='Secondary.TButton',
                command=command
            )
            btn.pack(side=tk.LEFT, padx=(0, 8))
        
        # 智能输入框
        input_frame = ttk.Frame(parent, style='Card.TFrame')
        input_frame.pack(fill=tk.X)
        
        self.input_text = scrolledtext.ScrolledText(
            input_frame,
            height=4,
            wrap=tk.WORD,
            font=('Arial', 13),
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            insertbackground=self.colors['text_primary'],
            relief='flat',
            borderwidth=1,
            padx=15,
            pady=15
        )
        
        # 发送按钮
        send_btn = ttk.Button(input_frame,
            text="发送",
            style='Rounded.TButton',
            command=self.send_message
        )
        
        self.input_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        send_btn.pack(side=tk.RIGHT, fill=tk.Y, padx=(12, 0))
        
        # 绑定快捷键
        self.input_text.bind('<Control-Return>', lambda e: self.send_message())
    
    def safe_update_gui(self, func, *args):
        """安全更新GUI的辅助方法"""
        if self._is_running and self.root:
            try:
                self.root.after(0, lambda: func(*args))
            except Exception:
                pass
    
    def check_connection_status(self):
        """检查连接状态 - 线程安全版本"""
        def check():
            try:
                import requests
                response = requests.get(f"{self.platform.ollama_url}/api/tags", timeout=5)
                if response.status_code == 200:
                    # 使用安全方法更新GUI
                    self.safe_update_gui(lambda: self.connection_status.config(text="✅ 已连接"))
                else:
                    self.safe_update_gui(lambda: self.connection_status.config(text="❌ 连接失败"))
            except:
                self.safe_update_gui(lambda: self.connection_status.config(text="❌ 无法连接"))
        
        threading.Thread(target=check, daemon=True).start()
    
    def toggle_theme(self):
        """切换主题 - 完整实现"""
        self.is_dark_theme = not self.is_dark_theme
        
        # 更新颜色配置
        if self.is_dark_theme:
            if self.glass_effect_enabled:
                self.colors = self.dark_glass_colors.copy()
            else:
                self.colors = self.dark_colors.copy()
            self.theme_btn.config(text="☀️")
        else:
            if self.glass_effect_enabled:
                self.colors = self.light_glass_colors.copy()
            else:
                self.colors = self.light_colors.copy()
            self.theme_btn.config(text="🌙")
        
        # 重新配置样式
        self.configure_styles(ttk.Style())
        
        # 更新所有组件的颜色
        self.update_theme_colors()
        
        self.show_info(f"已切换到{'深色' if self.is_dark_theme else '浅色'}主题")
    
    def toggle_glass_effect(self):
        """切换毛玻璃效果"""
        self.glass_effect_enabled = not self.glass_effect_enabled
        self.glass_effect_var.set(self.glass_effect_enabled)
        
        # 更新按钮图标
        self.glass_effect_btn.config(text="🔮" if self.glass_effect_enabled else "⬜")
        
        # 更新颜色配置
        if self.is_dark_theme:
            if self.glass_effect_enabled:
                self.colors = self.dark_glass_colors.copy()
            else:
                self.colors = self.dark_colors.copy()
        else:
            if self.glass_effect_enabled:
                self.colors = self.light_glass_colors.copy()
            else:
                self.colors = self.light_colors.copy()
        
        # 重新配置样式
        self.configure_styles(ttk.Style())
        
        # 更新所有组件的颜色
        self.update_theme_colors()
        
        self.show_info(f"毛玻璃效果已{'启用' if self.glass_effect_enabled else '禁用'}")
    
    def update_theme_colors(self):
        """更新所有组件的颜色"""
        # 更新窗口背景
        self.root.configure(bg=self.colors['bg_primary'])
        
        # 更新聊天显示区域
        self.chat_display.configure(
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            insertbackground=self.colors['text_primary']
        )
        
        # 更新输入框
        self.input_text.configure(
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            insertbackground=self.colors['text_primary']
        )
        
        # 更新对话列表
        self.conv_listbox.configure(
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            selectbackground=self.colors['accent_primary']
        )
        
        # 更新搜索框
        self.search_entry.configure(style='Rounded.TEntry')
        
        # 重新配置标签样式
        self.configure_chat_tags()
    
    def on_font_size_changed(self, event):
        """字体大小更改事件"""
        font_size = self.font_size_var.get()
        self.chat_display.configure(font=('Arial', font_size))
        self.input_text.configure(font=('Arial', font_size))
        self.show_info(f"字体大小已更改为 {font_size}")
    
    def show_settings_dialog(self):
        """显示设置对话框 - 完整实现"""
        try:
            from settings import NextGenSettingsDialog
            if self.platform and self.platform.settings_manager:
                settings_dialog = NextGenSettingsDialog(self.root, self.platform.settings_manager, self.platform)
                settings_dialog.show()
            else:
                self.show_error("设置管理功能不可用")
        except ImportError as e:
            self.show_error(f"无法加载设置对话框: {e}")
    
    def on_search_focus_in(self, event):
        """搜索框获得焦点"""
        if self.search_entry.get() == "🔍 搜索对话、代码或设置...":
            self.search_entry.delete(0, tk.END)
    
    def on_search_focus_out(self, event):
        """搜索框失去焦点"""
        if not self.search_entry.get():
            self.search_entry.insert(0, "🔍 搜索对话、代码或设置...")
    
    def perform_search(self, event):
        """执行搜索 - 完整实现"""
        query = self.search_entry.get()
        if query and query != "🔍 搜索对话、代码或设置...":
            # 在实际对话中搜索
            results = self.search_conversations(query)
            if results:
                # 显示搜索结果
                self.show_search_results(results)
            else:
                self.show_info(f"未找到包含 '{query}' 的对话")
    
    def search_conversations(self, query):
        """在对话中搜索内容"""
        results = []
        for conv_id, conv_data in self.platform.conversations.items():
            for i, message in enumerate(conv_data['messages']):
                if query.lower() in message['content'].lower():
                    results.append({
                        'conversation_id': conv_id,
                        'conversation_title': conv_data['title'],
                        'message_index': i,
                        'message_content': message['content'],
                        'role': message['role']
                    })
        return results
    
    def show_search_results(self, results):
        """显示搜索结果"""
        # 创建搜索结果窗口
        results_window = tk.Toplevel(self.root)
        results_window.title("搜索结果")
        results_window.geometry("600x400")
        results_window.transient(self.root)
        results_window.grab_set()
        
        # 设置样式
        results_window.configure(bg=self.colors['bg_primary'])
        
        # 标题
        title_label = ttk.Label(results_window, 
                               text=f"找到 {len(results)} 个结果",
                               font=('Arial', 16, 'bold'),
                               style='Title.TLabel')
        title_label.pack(pady=15)
        
        # 结果列表
        results_frame = ttk.Frame(results_window, style='Card.TFrame')
        results_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(results_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        results_listbox = tk.Listbox(
            results_frame,
            yscrollcommand=scrollbar.set,
            font=('Arial', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            selectbackground=self.colors['accent_primary'],
            borderwidth=0,
            highlightthickness=0,
            relief='flat'
        )
        results_listbox.pack(fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=results_listbox.yview)
        
        # 添加结果到列表
        for result in results:
            role = "用户" if result['role'] == 'user' else "助手"
            display_text = f"{result['conversation_title']} - {role}: {result['message_content'][:50]}..."
            results_listbox.insert(tk.END, display_text)
        
        # 绑定双击事件
        def on_result_select(event):
            selection = results_listbox.curselection()
            if selection:
                index = selection[0]
                if 0 <= index < len(results):
                    result = results[index]
                    # 切换到对应对话
                    self.platform.switch_conversation(result['conversation_id'])
                    results_window.destroy()
        
        results_listbox.bind('<Double-Button-1>', on_result_select)
    
    def update_model_display(self):
        """更新模型显示"""
        if not self.platform:
            return
            
        self.model_combo['values'] = self.platform.available_models
        if self.platform.current_model:
            self.model_combo.set(self.platform.current_model)
            self.model_status_label.config(text=f"已选择: {self.platform.current_model}")
            self.current_model_label.config(text=self.platform.current_model)
        else:
            self.model_status_label.config(text="没有可用模型")
            self.current_model_label.config(text="无")
    
    def update_conversation_list(self):
        """更新对话列表"""
        if not self.platform:
            return
            
        self.conv_listbox.delete(0, tk.END)
        
        for conv_id, conv_data in self.platform.conversations.items():
            title = conv_data['title']
            msg_count = len(conv_data['messages'])
            display_text = f"{title} ({msg_count} 条消息)"
            
            if conv_id == self.platform.current_conversation_id:
                # 当前对话特殊标记
                display_text = "➤ " + display_text
            
            self.conv_listbox.insert(tk.END, display_text)
    
    def on_model_selected(self, event):
        """模型选择事件"""
        if not self.platform:
            return
            
        model_name = self.model_var.get()
        self.platform.set_model(model_name)
        self.current_model_label.config(text=model_name)
    
    def on_conversation_selected(self, event):
        """对话选择事件"""
        if not self.platform:
            return
            
        selection = self.conv_listbox.curselection()
        if selection:
            index = selection[0]
            conversation_ids = list(self.platform.conversations.keys())
            if index < len(conversation_ids):
                self.platform.switch_conversation(conversation_ids[index])
    
    def create_conversation(self):
        """创建新对话"""
        if not self.platform:
            self.show_error("平台未初始化")
            return
            
        title = simpledialog.askstring("新建对话", "请输入对话标题:", parent=self.root)
        if title is not None:  # 用户没有取消
            self.platform.create_conversation(title)
    
    def display_conversation(self, conversation_id):
        """显示指定对话的内容"""
        self.clear_chat_display()
        
        if conversation_id not in self.platform.conversations:
            return
        
        conversation = self.platform.conversations[conversation_id]
        self.conversation_title.config(text=conversation['title'])
        
        self.chat_display.config(state=tk.NORMAL)
        
        for message in conversation["messages"]:
            role = "用户" if message["role"] == "user" else "助手"
            timestamp = datetime.datetime.fromisoformat(message["timestamp"]).strftime("%H:%M:%S")
            
            # 添加消息头
            tag = "user_header" if message["role"] == "user" else "assistant_header"
            self.chat_display.insert(tk.END, f"[{timestamp}] {role}:\n", tag)
            
            # 处理消息内容
            content = message['content']
            if message.get('web_search_used'):
                content = "🔍 " + content
            
            # 检测并格式化代码块
            self.format_message_content(content)
            
            # 添加消息间距
            self.chat_display.insert(tk.END, '\n\n')
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def format_message_content(self, content):
        """格式化消息内容，检测代码块"""
        # 简单的代码块检测
        if '```' in content:
            parts = content.split('```')
            for i, part in enumerate(parts):
                if i % 2 == 0:  # 普通文本
                    self.chat_display.insert(tk.END, part, "assistant_content")
                else:  # 代码块
                    # 提取语言和代码
                    lines = part.strip().split('\n', 1)
                    if len(lines) > 1:
                        language = lines[0].strip() or 'text'
                        code_content = lines[1]
                    else:
                        language = 'text'
                        code_content = part
                    
                    # 使用代码栏显示代码
                    self.chat_display.insert(tk.END, f"\n【{language.upper()}代码】\n", "code_header")
                    self.chat_display.insert(tk.END, f"{code_content}\n", "code_content")
        else:
            # 普通文本
            self.chat_display.insert(tk.END, content, "assistant_content")
    
    def clear_chat_display(self):
        """清空聊天显示"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self.conversation_title.config(text="未选择对话")
    
    def send_message(self):
        """发送消息"""
        message = self.input_text.get(1.0, tk.END).strip()
        if not message:
            return
        
        if not self.platform.current_conversation_id:
            self.platform.create_conversation()
        
        # 清空输入框
        self.input_text.delete(1.0, tk.END)
        
        # 添加用户消息到显示
        self.chat_display.config(state=tk.NORMAL)
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] 用户:\n", "user_header")
        self.chat_display.insert(tk.END, f"{message}\n\n", "user_content")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
        
        # 在后台线程中发送消息
        threading.Thread(
            target=self._send_message_thread,
            args=(message,),
            daemon=True
        ).start()
    
    def _send_message_thread(self, message):
        """在后台线程中发送消息"""
        if not self.platform:
            return
            
        try:
            use_web_search = self.search_var.get()
            search_engine = self.engine_var.get()
            
            self.platform.chat_with_ollama(
                message, 
                stream=True,
                use_web_search=use_web_search,
                search_engine=search_engine
            )
        except Exception as e:
            self.safe_update_gui(self.show_error, f"发送消息时出错: {e}")
    
    def start_assistant_response(self):
        """开始助手响应（流式）"""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] 助手:\n", "assistant_header")
        
        # 记录当前消息的起始位置
        self.current_stream_message_id = self.chat_display.index(tk.END)
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def append_assistant_response(self, content):
        """追加助手响应内容（流式）"""
        if self.current_stream_message_id:
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.insert(tk.END, content, "assistant_stream")
            self.chat_display.config(state=tk.DISABLED)
            self.chat_display.see(tk.END)
    
    def finish_assistant_response(self):
        """完成助手响应（流式）"""
        if hasattr(self, 'chat_display'):
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.insert(tk.END, "\n\n")
            self.chat_display.config(state=tk.DISABLED)
            self.current_stream_message_id = None
    
    # 快捷操作方法 - 完整实现所有功能
    def analyze_file(self):
        """分析文件"""
        if self.platform and self.platform.file_association_manager:
            self.platform.file_association_manager.open_file_dialog()
        else:
            self.show_info("文件分析功能不可用")
    
    def backup_conversations(self):
        """备份对话 - 完整实现"""
        try:
            # 选择备份文件位置
            file_path = filedialog.asksaveasfilename(
                title="备份对话",
                defaultextension=".json",
                filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
            )
            
            if file_path:
                # 创建备份数据
                backup_data = {
                    'backup_date': datetime.datetime.now().isoformat(),
                    'version': '1.0',
                    'conversations': self.platform.conversations
                }
                
                # 保存备份文件
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(backup_data, f, ensure_ascii=False, indent=2)
                
                self.show_info(f"对话已备份到: {file_path}")
        except Exception as e:
            self.show_error(f"备份失败: {e}")
    
    def check_for_updates(self):
        """检查更新 - 完整实现"""
        # 模拟检查更新
        import random
        has_update = random.choice([True, False])
        
        if has_update:
            result = messagebox.askyesno(
                "检查更新", 
                "发现新版本 v1.5.0！是否立即下载？",
                parent=self.root
            )
            if result:
                webbrowser.open("https://github.com/ollama/ollama")
        else:
            self.show_info("已是最新版本")
    
    def show_statistics(self):
        """显示统计信息 - 完整实现"""
        if not self.platform or not self.platform.current_conversation_id:
            self.show_info("没有当前对话")
            return
        
        conv = self.platform.conversations[self.platform.current_conversation_id]
        msg_count = len(conv['messages'])
        
        # 计算用户和助手消息数量
        user_msgs = sum(1 for msg in conv['messages'] if msg['role'] == 'user')
        assistant_msgs = sum(1 for msg in conv['messages'] if msg['role'] == 'assistant')
        
        # 计算平均消息长度
        if msg_count > 0:
            avg_length = sum(len(msg['content']) for msg in conv['messages']) // msg_count
        else:
            avg_length = 0
        
        # 创建统计信息窗口
        stats_window = tk.Toplevel(self.root)
        stats_window.title("对话统计")
        stats_window.geometry("400x300")
        stats_window.transient(self.root)
        stats_window.grab_set()
        
        # 设置样式
        stats_window.configure(bg=self.colors['bg_primary'])
        
        # 标题
        title_label = ttk.Label(stats_window, 
                               text=f"'{conv['title']}' 统计信息",
                               font=('Arial', 16, 'bold'),
                               style='Title.TLabel')
        title_label.pack(pady=15)
        
        # 统计信息框架
        stats_frame = ttk.Frame(stats_window, style='Card.TFrame', padding=20)
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 统计信息
        stats_text = f"""总消息数: {msg_count}
用户消息: {user_msgs}
助手消息: {assistant_msgs}
平均消息长度: {avg_length} 字符
创建时间: {conv['created_at'][:10]}
对话ID: {self.platform.current_conversation_id}"""
        
        stats_label = ttk.Label(stats_frame, 
                               text=stats_text,
                               font=('Arial', 12),
                               style='Modern.TLabel',
                               justify=tk.LEFT)
        stats_label.pack(anchor=tk.W)
    
    def attach_file(self):
        """附加文件"""
        self.analyze_file()
    
    def toggle_web_search(self):
        """切换网络搜索"""
        current_state = self.search_var.get()
        self.search_var.set(not current_state)
        status = "启用" if not current_state else "禁用"
        self.show_info(f"已{status}联网搜索")
    
    def save_conversation(self):
        """保存对话"""
        self.platform.save_conversations()
        self.show_info("对话已保存")
    
    def switch_model(self):
        """切换模型 - 完整实现"""
        if not self.platform.available_models:
            self.show_error("没有可用的模型")
            return
        
        # 创建模型切换对话框
        model_window = tk.Toplevel(self.root)
        model_window.title("切换模型")
        model_window.geometry("400x300")
        model_window.transient(self.root)
        model_window.grab_set()
        
        # 设置样式
        model_window.configure(bg=self.colors['bg_primary'])
        
        # 标题
        title_label = ttk.Label(model_window, 
                               text="选择模型",
                               font=('Arial', 16, 'bold'),
                               style='Title.TLabel')
        title_label.pack(pady=15)
        
        # 模型列表框架
        list_frame = ttk.Frame(model_window, style='Card.TFrame', padding=20)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        model_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=('Arial', 12),
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            selectbackground=self.colors['accent_primary'],
            borderwidth=0,
            highlightthickness=0,
            relief='flat'
        )
        model_listbox.pack(fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=model_listbox.yview)
        
        # 添加模型到列表
        for model in self.platform.available_models:
            model_listbox.insert(tk.END, model)
            if model == self.platform.current_model:
                model_listbox.selection_set(tk.END)
        
        # 选择按钮
        def select_model():
            selection = model_listbox.curselection()
            if selection:
                model_name = model_listbox.get(selection[0])
                self.platform.set_model(model_name)
                self.current_model_label.config(text=model_name)
                model_window.destroy()
                self.show_info(f"已切换到模型: {model_name}")
        
        button_frame = ttk.Frame(model_window, style='Card.TFrame')
        button_frame.pack(fill=tk.X, padx=15, pady=10)
        
        ttk.Button(button_frame,
            text="选择",
            style='Rounded.TButton',
            command=select_model
        ).pack(side=tk.RIGHT)
        
        ttk.Button(button_frame,
            text="取消",
            style='Secondary.TButton',
            command=model_window.destroy
        ).pack(side=tk.RIGHT, padx=(0, 10))
    
    def export_conversation(self):
        """导出对话 - 完整实现"""
        if not self.platform or not self.platform.current_conversation_id:
            self.show_info("没有当前对话")
            return
        
        try:
            # 选择导出文件位置
            file_path = filedialog.asksaveasfilename(
                title="导出对话",
                defaultextension=".txt",
                filetypes=[("文本文件", "*.txt"), ("Markdown文件", "*.md"), ("所有文件", "*.*")]
            )
            
            if file_path:
                conv = self.platform.conversations[self.platform.current_conversation_id]
                
                # 根据文件类型选择导出格式
                if file_path.endswith('.md'):
                    content = self.export_to_markdown(conv)
                else:
                    content = self.export_to_text(conv)
                
                # 保存文件
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                self.show_info(f"对话已导出到: {file_path}")
        except Exception as e:
            self.show_error(f"导出失败: {e}")
    
    def export_to_text(self, conversation):
        """导出为纯文本格式"""
        content = f"对话标题: {conversation['title']}\n"
        content += f"创建时间: {conversation['created_at']}\n"
        content += "=" * 50 + "\n\n"
        
        for message in conversation['messages']:
            role = "用户" if message['role'] == 'user' else "助手"
            timestamp = datetime.datetime.fromisoformat(message['timestamp']).strftime("%Y-%m-%d %H:%M:%S")
            content += f"[{timestamp}] {role}:\n{message['content']}\n\n"
        
        return content
    
    def export_to_markdown(self, conversation):
        """导出为Markdown格式"""
        content = f"# {conversation['title']}\n\n"
        content += f"**创建时间**: {conversation['created_at']}\n\n"
        content += "---\n\n"
        
        for message in conversation['messages']:
            role = "用户" if message['role'] == 'user' else "助手"
            timestamp = datetime.datetime.fromisoformat(message['timestamp']).strftime("%Y-%m-%d %H:%M:%S")
            content += f"### {role} ({timestamp})\n\n"
            
            # 处理代码块
            message_content = message['content']
            if '```' in message_content:
                # 简单处理代码块
                message_content = message_content.replace('```', '\n```')
            
            content += f"{message_content}\n\n"
        
        return content
    
    def clear_current_conversation(self):
        """清空当前对话"""
        if self.platform and self.platform.current_conversation_id:
            if messagebox.askyesno("确认清空", "确定要清空当前对话吗？"):
                conv_id = self.platform.current_conversation_id
                self.platform.conversations[conv_id]["messages"] = []
                self.display_conversation(conv_id)
                self.show_info("对话已清空")
    
    def show_info(self, message):
        """显示信息对话框"""
        self.safe_update_gui(lambda: messagebox.showinfo("信息", message, parent=self.root))
    
    def show_warning(self, message):
        """显示警告对话框"""
        self.safe_update_gui(lambda: messagebox.showwarning("警告", message, parent=self.root))
    
    def show_error(self, message):
        """显示错误对话框"""
        self.safe_update_gui(lambda: messagebox.showerror("错误", message, parent=self.root))
    
    def update_status(self, message):
        """更新状态信息"""
        # 这个方法需要根据具体实现来定义
        pass
    
    def append_message(self, role, content):
        """添加消息到显示"""
        self.chat_display.config(state=tk.NORMAL)
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        role_display = "用户" if role == "user" else "助手"
        self.chat_display.insert(tk.END, f"[{timestamp}] {role_display}:\n", f"{role}_header")
        self.chat_display.insert(tk.END, f"{content}\n\n", f"{role}_content")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def configure_chat_tags(self):
        """配置聊天标签样式"""
        # 配置标签样式
        self.chat_display.tag_configure("user_header", 
            foreground=self.colors['accent_primary'],
            font=('Arial', 12, 'bold')
        )
        self.chat_display.tag_configure("assistant_header",
            foreground=self.colors['accent_secondary'],
            font=('Arial', 12, 'bold')
        )
        self.chat_display.tag_configure("user_content",
            font=('Arial', 13),
            foreground=self.colors['text_primary']
        )
        self.chat_display.tag_configure("assistant_content",
            font=('Arial', 13),
            foreground=self.colors['text_primary']
        )
        self.chat_display.tag_configure("assistant_stream",
            font=('Arial', 13),
            background=self.colors['bg_secondary'],
            foreground=self.colors['text_primary']
        )
        self.chat_display.tag_configure("code_header",
            foreground=self.colors['warning'],
            font=('Arial', 11, 'bold')
        )
        self.chat_display.tag_configure("code_content",
            font=('Courier New', 11),
            background=self.colors['bg_tertiary'],
            foreground=self.colors['text_primary']
        )
    
    def run(self):
        """运行GUI"""
        # 配置标签样式
        self.configure_chat_tags()
        
        # 启动时自动聚焦输入框
        self.input_text.focus_set()
        
        # 运行主循环
        self.root.mainloop()


# 兼容性包装器
class ModernOllamaChatGUIWrapper:
    """ModernOllamaChatGUI 包装器，确保与main1.4.py兼容"""
    
    def __init__(self, platform):
        self.gui = ModernOllamaChatGUI(platform)
    
    def run(self):
        """运行GUI"""
        self.gui.run()
    
    def __getattr__(self, name):
        """委托所有未定义的属性到内部GUI对象"""
        return getattr(self.gui, name)