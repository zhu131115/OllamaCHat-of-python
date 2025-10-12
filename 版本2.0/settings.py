# settings.py
import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
import sys

class SettingsManager:
    """下一代设置管理器"""
    
    def __init__(self, settings_file="app_settings.json"):
        self.settings_file = settings_file
        self.default_settings = {
            # 基础设置
            "ollama_url": "http://localhost:11434",
            "history_file": "chat_history.json",
            "auto_save": True,
            "save_on_exit": True,
            
            # 对话设置
            "stream_response": True,
            "max_history_items": 100,
            "enable_conversation_backup": True,
            "backup_interval": 24,  # 小时
            
            # 外观设置
            "theme": "dark",
            "font_size": 11,
            "font_family": "Arial",
            "ui_scale": 1.0,
            "window_width": 1400,
            "window_height": 900,
            "window_maximized": False,
            
            # 代码显示设置
            "code_display_style": "glass",
            "enable_code_highlighting": True,
            "enable_copy_button": True,
            "code_font_size": 11,
            "code_font_family": "Cascadia Code",
            "auto_expand_code_blocks": False,
            "show_line_numbers": False,
            
            # 搜索设置
            "default_search_engine": "Google",
            "enable_web_search": False,
            "auto_enhance_queries": True,
            "search_timeout": 30,
            
            # AI功能设置
            "enable_smart_suggestions": True,
            "enable_sentiment_analysis": False,
            "enable_topic_detection": False,
            "enable_code_analysis": True,
            
            # 高级设置
            "request_timeout": 120,
            "max_retry_attempts": 3,
            "enable_debug_logging": False,
            "log_level": "INFO",
            
            # 文件关联设置
            "enable_file_associations": True,
            "auto_analyze_files": True,
            "supported_file_types": [
                ".txt", ".py", ".js", ".java", ".cpp", ".c", 
                ".html", ".css", ".md", ".json", ".xml", ".sql"
            ],
            
            # 隐私设置
            "collect_usage_data": False,
            "enable_telemetry": False,
            "auto_clear_temp_files": True,
            
            # 更新设置
            "check_for_updates": True,
            "auto_download_updates": False,
            "update_channel": "stable"
        }
        self.settings = self.load_settings()
    
    def load_settings(self):
        """加载设置"""
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    # 合并默认设置和已保存的设置
                    settings = self.default_settings.copy()
                    settings.update(loaded_settings)
                    return settings
            except Exception as e:
                print(f"加载设置失败: {e}")
                return self.default_settings.copy()
        else:
            return self.default_settings.copy()
    
    def save_settings(self):
        """保存设置"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.settings_file), exist_ok=True)
            
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存设置失败: {e}")
            return False
    
    def get(self, key, default=None):
        """获取设置值"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """设置值"""
        self.settings[key] = value
        return self.save_settings()
    
    def set_multiple(self, settings_dict):
        """批量设置值"""
        self.settings.update(settings_dict)
        return self.save_settings()
    
    def reset_to_defaults(self):
        """重置为默认设置"""
        self.settings = self.default_settings.copy()
        return self.save_settings()
    
    def get_theme_colors(self):
        """获取当前主题的颜色配置"""
        theme = self.get("theme", "dark")
        
        if theme == "dark":
            return {
                'bg_primary': '#1a1a1a',
                'bg_secondary': '#2d2d2d',
                'bg_tertiary': '#3d3d3d',
                'text_primary': '#ffffff',
                'text_secondary': '#b0b0b0',
                'accent_primary': '#007acc',
                'accent_secondary': '#009933',
                'border_light': '#404040',
                'border_dark': '#252525',
                'success': '#4CAF50',
                'warning': '#FF9800',
                'error': '#F44336'
            }
        else:  # light theme
            return {
                'bg_primary': '#ffffff',
                'bg_secondary': '#f5f5f5',
                'bg_tertiary': '#eeeeee',
                'text_primary': '#333333',
                'text_secondary': '#666666',
                'accent_primary': '#007acc',
                'accent_secondary': '#009933',
                'border_light': '#dddddd',
                'border_dark': '#cccccc',
                'success': '#4CAF50',
                'warning': '#FF9800',
                'error': '#F44336'
            }
    
    def get_code_display_styles(self):
        """获取代码显示样式选项"""
        return {
            "glass": "玻璃拟态",
            "neon": "霓虹风格", 
            "minimal": "简约风格",
            "material": "Material Design"
        }
    
    def get_search_engines(self):
        """获取搜索引擎选项"""
        return ["Google", "Bing", "DuckDuckGo", "百度"]
    
    def get_font_families(self):
        """获取可用字体家族"""
        return [
            "Arial", "Segoe UI", "Consolas", "Cascadia Code", 
            "Microsoft YaHei", "SimSun", "Times New Roman",
            "Courier New", "Monaco", "Menlo"
        ]
    
    def get_ui_scales(self):
        """获取UI缩放选项"""
        return [0.8, 0.9, 1.0, 1.1, 1.2, 1.3]
    
    def validate_settings(self):
        """验证设置值的有效性"""
        try:
            # 验证数值范围
            if not (0.5 <= self.settings.get("ui_scale", 1.0) <= 2.0):
                self.settings["ui_scale"] = 1.0
            
            if not (8 <= self.settings.get("font_size", 11) <= 24):
                self.settings["font_size"] = 11
            
            if not (8 <= self.settings.get("code_font_size", 11) <= 20):
                self.settings["code_font_size"] = 11
            
            if not (10 <= self.settings.get("request_timeout", 120) <= 300):
                self.settings["request_timeout"] = 120
            
            # 验证URL格式
            ollama_url = self.settings.get("ollama_url", "")
            if ollama_url and not ollama_url.startswith(('http://', 'https://')):
                self.settings["ollama_url"] = "http://localhost:11434"
            
            return True
        except Exception as e:
            print(f"设置验证失败: {e}")
            return False


class NextGenSettingsDialog:
    """下一代设置对话框"""
    
    def __init__(self, parent, settings_manager, platform):
        self.parent = parent
        self.settings_manager = settings_manager
        self.platform = platform
        self.dialog = None
        self.colors = settings_manager.get_theme_colors()
        
    def show(self):
        """显示设置对话框"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("设置 - Ollama Chat Pro")
        self.dialog.geometry("800x700")
        self.dialog.resizable(True, True)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # 应用主题
        self.apply_dialog_theme()
        
        # 创建笔记本式标签页
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建各标签页
        self.create_general_tab(notebook)
        self.create_appearance_tab(notebook)
        self.create_code_display_tab(notebook)
        self.create_ai_features_tab(notebook)
        self.create_connection_tab(notebook)
        self.create_advanced_tab(notebook)
        
        # 按钮框架
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="保存", command=self.save_settings).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="取消", command=self.dialog.destroy).pack(side=tk.RIGHT)
        ttk.Button(button_frame, text="恢复默认", command=self.reset_defaults).pack(side=tk.LEFT)
        ttk.Button(button_frame, text="测试连接", command=self.test_connection).pack(side=tk.LEFT, padx=(0, 10))
        
        # 居中对话框
        self.center_dialog()
    
    def apply_dialog_theme(self):
        """应用对话框主题"""
        # 这里可以根据设置应用主题
        pass
    
    def center_dialog(self):
        """居中对话框"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() - self.dialog.winfo_width()) // 2
        y = self.parent.winfo_y() + (self.parent.winfo_height() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_general_tab(self, notebook):
        """创建通用设置标签页"""
        general_frame = ttk.Frame(notebook, padding=15)
        notebook.add(general_frame, text="通用")
        
        # 自动保存设置
        save_frame = ttk.LabelFrame(general_frame, text="自动保存", padding=10)
        save_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.auto_save_var = tk.BooleanVar(value=self.settings_manager.get("auto_save", True))
        ttk.Checkbutton(save_frame, text="自动保存对话", variable=self.auto_save_var).pack(anchor=tk.W, pady=2)
        
        self.save_on_exit_var = tk.BooleanVar(value=self.settings_manager.get("save_on_exit", True))
        ttk.Checkbutton(save_frame, text="退出时保存对话", variable=self.save_on_exit_var).pack(anchor=tk.W, pady=2)
        
        self.enable_backup_var = tk.BooleanVar(value=self.settings_manager.get("enable_conversation_backup", True))
        ttk.Checkbutton(save_frame, text="启用对话备份", variable=self.enable_backup_var).pack(anchor=tk.W, pady=2)
        
        # 备份间隔
        backup_frame = ttk.Frame(save_frame)
        backup_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(backup_frame, text="备份间隔:").pack(side=tk.LEFT)
        self.backup_interval_var = tk.StringVar(value=str(self.settings_manager.get("backup_interval", 24)))
        backup_spinbox = ttk.Spinbox(backup_frame, from_=1, to=168, textvariable=self.backup_interval_var, width=5)
        backup_spinbox.pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(backup_frame, text="小时").pack(side=tk.LEFT, padx=(5, 0))
        
        # 历史记录设置
        history_frame = ttk.LabelFrame(general_frame, text="历史记录", padding=10)
        history_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(history_frame, text="最大历史记录数:").pack(anchor=tk.W)
        self.max_history_var = tk.StringVar(value=str(self.settings_manager.get("max_history_items", 100)))
        history_spinbox = ttk.Spinbox(history_frame, from_=10, to=1000, textvariable=self.max_history_var, width=10)
        history_spinbox.pack(anchor=tk.W, pady=(5, 0))
        
        # 响应设置
        response_frame = ttk.LabelFrame(general_frame, text="响应设置", padding=10)
        response_frame.pack(fill=tk.X)
        
        self.stream_response_var = tk.BooleanVar(value=self.settings_manager.get("stream_response", True))
        ttk.Checkbutton(response_frame, text="流式响应", variable=self.stream_response_var).pack(anchor=tk.W, pady=2)
        
        ttk.Label(response_frame, text="请求超时:").pack(anchor=tk.W, pady=(10, 0))
        self.request_timeout_var = tk.StringVar(value=str(self.settings_manager.get("request_timeout", 120)))
        timeout_spinbox = ttk.Spinbox(response_frame, from_=30, to=300, textvariable=self.request_timeout_var, width=10)
        timeout_spinbox.pack(anchor=tk.W, pady=(5, 0))
        ttk.Label(response_frame, text="秒").pack(anchor=tk.W)
    
    def create_appearance_tab(self, notebook):
        """创建外观设置标签页"""
        appearance_frame = ttk.Frame(notebook, padding=15)
        notebook.add(appearance_frame, text="外观")
        
        # 主题选择
        theme_frame = ttk.LabelFrame(appearance_frame, text="主题", padding=10)
        theme_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.theme_var = tk.StringVar(value=self.settings_manager.get("theme", "dark"))
        theme_combo = ttk.Combobox(theme_frame, textvariable=self.theme_var, state="readonly", width=15)
        theme_combo['values'] = ["dark", "light"]
        theme_combo.pack(anchor=tk.W, pady=(5, 0))
        
        # 字体设置
        font_frame = ttk.LabelFrame(appearance_frame, text="字体", padding=10)
        font_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 字体家族
        font_family_frame = ttk.Frame(font_frame)
        font_family_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(font_family_frame, text="字体:").pack(side=tk.LEFT)
        self.font_family_var = tk.StringVar(value=self.settings_manager.get("font_family", "Arial"))
        font_family_combo = ttk.Combobox(font_family_frame, textvariable=self.font_family_var, state="readonly", width=15)
        font_family_combo['values'] = self.settings_manager.get_font_families()
        font_family_combo.pack(side=tk.LEFT, padx=(5, 0))
        
        # 字体大小
        font_size_frame = ttk.Frame(font_frame)
        font_size_frame.pack(fill=tk.X)
        
        ttk.Label(font_size_frame, text="字体大小:").pack(side=tk.LEFT)
        self.font_size_var = tk.StringVar(value=str(self.settings_manager.get("font_size", 11)))
        font_size_spinbox = ttk.Spinbox(font_size_frame, from_=8, to=24, textvariable=self.font_size_var, width=5)
        font_size_spinbox.pack(side=tk.LEFT, padx=(5, 0))
        
        # UI缩放
        scale_frame = ttk.LabelFrame(appearance_frame, text="界面缩放", padding=10)
        scale_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.ui_scale_var = tk.StringVar(value=str(self.settings_manager.get("ui_scale", 1.0)))
        scale_combo = ttk.Combobox(scale_frame, textvariable=self.ui_scale_var, state="readonly", width=10)
        scale_combo['values'] = [str(scale) for scale in self.settings_manager.get_ui_scales()]
        scale_combo.pack(anchor=tk.W, pady=(5, 0))
        ttk.Label(scale_frame, text="需要重启应用生效").pack(anchor=tk.W)
        
        # 窗口设置
        window_frame = ttk.LabelFrame(appearance_frame, text="窗口", padding=10)
        window_frame.pack(fill=tk.X)
        
        self.window_maximized_var = tk.BooleanVar(value=self.settings_manager.get("window_maximized", False))
        ttk.Checkbutton(window_frame, text="启动时最大化窗口", variable=self.window_maximized_var).pack(anchor=tk.W)
        
        ttk.Label(window_frame, text="默认窗口尺寸:").pack(anchor=tk.W, pady=(10, 0))
        
        size_frame = ttk.Frame(window_frame)
        size_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(size_frame, text="宽度:").pack(side=tk.LEFT)
        self.window_width_var = tk.StringVar(value=str(self.settings_manager.get("window_width", 1400)))
        width_spinbox = ttk.Spinbox(size_frame, from_=800, to=2500, textvariable=self.window_width_var, width=5)
        width_spinbox.pack(side=tk.LEFT, padx=(2, 10))
        
        ttk.Label(size_frame, text="高度:").pack(side=tk.LEFT)
        self.window_height_var = tk.StringVar(value=str(self.settings_manager.get("window_height", 900)))
        height_spinbox = ttk.Spinbox(size_frame, from_=600, to=1500, textvariable=self.window_height_var, width=5)
        height_spinbox.pack(side=tk.LEFT, padx=(2, 0))
    
    def create_code_display_tab(self, notebook):
        """创建代码显示设置标签页"""
        code_frame = ttk.Frame(notebook, padding=15)
        notebook.add(code_frame, text="代码显示")
        
        # 代码样式
        style_frame = ttk.LabelFrame(code_frame, text="代码样式", padding=10)
        style_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.code_style_var = tk.StringVar(value=self.settings_manager.get("code_display_style", "glass"))
        style_combo = ttk.Combobox(style_frame, textvariable=self.code_style_var, state="readonly", width=15)
        style_combo['values'] = list(self.settings_manager.get_code_display_styles().keys())
        style_combo.pack(anchor=tk.W, pady=(5, 0))
        
        # 代码高亮
        highlight_frame = ttk.LabelFrame(code_frame, text="代码高亮", padding=10)
        highlight_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.enable_highlighting_var = tk.BooleanVar(value=self.settings_manager.get("enable_code_highlighting", True))
        ttk.Checkbutton(highlight_frame, text="启用代码高亮", variable=self.enable_highlighting_var).pack(anchor=tk.W, pady=2)
        
        self.enable_copy_var = tk.BooleanVar(value=self.settings_manager.get("enable_copy_button", True))
        ttk.Checkbutton(highlight_frame, text="显示复制按钮", variable=self.enable_copy_var).pack(anchor=tk.W, pady=2)
        
        self.auto_expand_var = tk.BooleanVar(value=self.settings_manager.get("auto_expand_code_blocks", False))
        ttk.Checkbutton(highlight_frame, text="自动展开代码块", variable=self.auto_expand_var).pack(anchor=tk.W, pady=2)
        
        self.line_numbers_var = tk.BooleanVar(value=self.settings_manager.get("show_line_numbers", False))
        ttk.Checkbutton(highlight_frame, text="显示行号", variable=self.line_numbers_var).pack(anchor=tk.W, pady=2)
        
        # 代码字体
        code_font_frame = ttk.LabelFrame(code_frame, text="代码字体", padding=10)
        code_font_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 代码字体家族
        code_font_family_frame = ttk.Frame(code_font_frame)
        code_font_family_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(code_font_family_frame, text="字体:").pack(side=tk.LEFT)
        self.code_font_family_var = tk.StringVar(value=self.settings_manager.get("code_font_family", "Cascadia Code"))
        code_font_family_combo = ttk.Combobox(code_font_family_frame, textvariable=self.code_font_family_var, state="readonly", width=15)
        code_font_family_combo['values'] = ["Cascadia Code", "Consolas", "Courier New", "Monaco", "Menlo"]
        code_font_family_combo.pack(side=tk.LEFT, padx=(5, 0))
        
        # 代码字体大小
        code_font_size_frame = ttk.Frame(code_font_frame)
        code_font_size_frame.pack(fill=tk.X)
        
        ttk.Label(code_font_size_frame, text="字体大小:").pack(side=tk.LEFT)
        self.code_font_size_var = tk.StringVar(value=str(self.settings_manager.get("code_font_size", 11)))
        code_font_size_spinbox = ttk.Spinbox(code_font_size_frame, from_=8, to=20, textvariable=self.code_font_size_var, width=5)
        code_font_size_spinbox.pack(side=tk.LEFT, padx=(5, 0))
    
    def create_ai_features_tab(self, notebook):
        """创建AI功能设置标签页"""
        ai_frame = ttk.Frame(notebook, padding=15)
        notebook.add(ai_frame, text="AI功能")
        
        # 智能建议
        suggestions_frame = ttk.LabelFrame(ai_frame, text="智能建议", padding=10)
        suggestions_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.enable_suggestions_var = tk.BooleanVar(value=self.settings_manager.get("enable_smart_suggestions", True))
        ttk.Checkbutton(suggestions_frame, text="启用智能建议", variable=self.enable_suggestions_var).pack(anchor=tk.W, pady=2)
        
        # 情感分析
        sentiment_frame = ttk.LabelFrame(ai_frame, text="情感分析", padding=10)
        sentiment_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.enable_sentiment_var = tk.BooleanVar(value=self.settings_manager.get("enable_sentiment_analysis", False))
        ttk.Checkbutton(sentiment_frame, text="启用情感分析", variable=self.enable_sentiment_var).pack(anchor=tk.W, pady=2)
        
        # 主题检测
        topic_frame = ttk.LabelFrame(ai_frame, text="主题检测", padding=10)
        topic_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.enable_topic_var = tk.BooleanVar(value=self.settings_manager.get("enable_topic_detection", False))
        ttk.Checkbutton(topic_frame, text="启用主题检测", variable=self.enable_topic_var).pack(anchor=tk.W, pady=2)
        
        # 代码分析
        code_analysis_frame = ttk.LabelFrame(ai_frame, text="代码分析", padding=10)
        code_analysis_frame.pack(fill=tk.X)
        
        self.enable_code_analysis_var = tk.BooleanVar(value=self.settings_manager.get("enable_code_analysis", True))
        ttk.Checkbutton(code_analysis_frame, text="启用代码分析", variable=self.enable_code_analysis_var).pack(anchor=tk.W, pady=2)
    
    def create_connection_tab(self, notebook):
        """创建连接设置标签页"""
        connection_frame = ttk.Frame(notebook, padding=15)
        notebook.add(connection_frame, text="连接")
        
        # Ollama连接设置
        ollama_frame = ttk.LabelFrame(connection_frame, text="Ollama 连接", padding=10)
        ollama_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(ollama_frame, text="服务器地址:").pack(anchor=tk.W)
        self.ollama_url_var = tk.StringVar(value=self.settings_manager.get("ollama_url", "http://localhost:11434"))
        url_entry = ttk.Entry(ollama_frame, textvariable=self.ollama_url_var, width=50)
        url_entry.pack(fill=tk.X, pady=(5, 0))
        
        # 重试设置
        retry_frame = ttk.Frame(ollama_frame)
        retry_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(retry_frame, text="最大重试次数:").pack(side=tk.LEFT)
        self.max_retry_var = tk.StringVar(value=str(self.settings_manager.get("max_retry_attempts", 3)))
        retry_spinbox = ttk.Spinbox(retry_frame, from_=1, to=10, textvariable=self.max_retry_var, width=5)
        retry_spinbox.pack(side=tk.LEFT, padx=(5, 0))
        
        # 联网搜索设置
        search_frame = ttk.LabelFrame(connection_frame, text="联网搜索", padding=10)
        search_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.enable_search_var = tk.BooleanVar(value=self.settings_manager.get("enable_web_search", False))
        ttk.Checkbutton(search_frame, text="默认启用联网搜索", variable=self.enable_search_var).pack(anchor=tk.W, pady=2)
        
        self.auto_enhance_var = tk.BooleanVar(value=self.settings_manager.get("auto_enhance_queries", True))
        ttk.Checkbutton(search_frame, text="自动优化搜索查询", variable=self.auto_enhance_var).pack(anchor=tk.W, pady=2)
        
        engine_frame = ttk.Frame(search_frame)
        engine_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(engine_frame, text="默认搜索引擎:").pack(side=tk.LEFT)
        self.search_engine_var = tk.StringVar(value=self.settings_manager.get("default_search_engine", "Google"))
        engine_combo = ttk.Combobox(engine_frame, textvariable=self.search_engine_var, state="readonly", width=15)
        engine_combo['values'] = self.settings_manager.get_search_engines()
        engine_combo.pack(side=tk.LEFT, padx=(5, 0))
        
        # 搜索超时
        timeout_frame = ttk.Frame(search_frame)
        timeout_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(timeout_frame, text="搜索超时:").pack(side=tk.LEFT)
        self.search_timeout_var = tk.StringVar(value=str(self.settings_manager.get("search_timeout", 30)))
        search_timeout_spinbox = ttk.Spinbox(timeout_frame, from_=10, to=120, textvariable=self.search_timeout_var, width=5)
        search_timeout_spinbox.pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(timeout_frame, text="秒").pack(side=tk.LEFT, padx=(5, 0))
    
    def create_advanced_tab(self, notebook):
        """创建高级设置标签页"""
        advanced_frame = ttk.Frame(notebook, padding=15)
        notebook.add(advanced_frame, text="高级")
        
        # 文件关联
        file_frame = ttk.LabelFrame(advanced_frame, text="文件关联", padding=10)
        file_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.enable_file_assoc_var = tk.BooleanVar(value=self.settings_manager.get("enable_file_associations", True))
        ttk.Checkbutton(file_frame, text="启用文件关联", variable=self.enable_file_assoc_var).pack(anchor=tk.W, pady=2)
        
        self.auto_analyze_var = tk.BooleanVar(value=self.settings_manager.get("auto_analyze_files", True))
        ttk.Checkbutton(file_frame, text="自动分析文件", variable=self.auto_analyze_var).pack(anchor=tk.W, pady=2)
        
        # 日志设置
        log_frame = ttk.LabelFrame(advanced_frame, text="日志", padding=10)
        log_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.enable_debug_var = tk.BooleanVar(value=self.settings_manager.get("enable_debug_logging", False))
        ttk.Checkbutton(log_frame, text="启用调试日志", variable=self.enable_debug_var).pack(anchor=tk.W, pady=2)
        
        ttk.Label(log_frame, text="日志级别:").pack(anchor=tk.W, pady=(10, 0))
        self.log_level_var = tk.StringVar(value=self.settings_manager.get("log_level", "INFO"))
        log_combo = ttk.Combobox(log_frame, textvariable=self.log_level_var, state="readonly", width=10)
        log_combo['values'] = ["DEBUG", "INFO", "WARNING", "ERROR"]
        log_combo.pack(anchor=tk.W, pady=(5, 0))
        
        # 隐私设置
        privacy_frame = ttk.LabelFrame(advanced_frame, text="隐私", padding=10)
        privacy_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.collect_data_var = tk.BooleanVar(value=self.settings_manager.get("collect_usage_data", False))
        ttk.Checkbutton(privacy_frame, text="收集使用数据", variable=self.collect_data_var).pack(anchor=tk.W, pady=2)
        
        self.enable_telemetry_var = tk.BooleanVar(value=self.settings_manager.get("enable_telemetry", False))
        ttk.Checkbutton(privacy_frame, text="启用遥测", variable=self.enable_telemetry_var).pack(anchor=tk.W, pady=2)
        
        self.auto_clear_var = tk.BooleanVar(value=self.settings_manager.get("auto_clear_temp_files", True))
        ttk.Checkbutton(privacy_frame, text="自动清理临时文件", variable=self.auto_clear_var).pack(anchor=tk.W, pady=2)
        
        # 更新设置
        update_frame = ttk.LabelFrame(advanced_frame, text="更新", padding=10)
        update_frame.pack(fill=tk.X)
        
        self.check_updates_var = tk.BooleanVar(value=self.settings_manager.get("check_for_updates", True))
        ttk.Checkbutton(update_frame, text="检查更新", variable=self.check_updates_var).pack(anchor=tk.W, pady=2)
        
        self.auto_download_var = tk.BooleanVar(value=self.settings_manager.get("auto_download_updates", False))
        ttk.Checkbutton(update_frame, text="自动下载更新", variable=self.auto_download_var).pack(anchor=tk.W, pady=2)
        
        ttk.Label(update_frame, text="更新通道:").pack(anchor=tk.W, pady=(10, 0))
        self.update_channel_var = tk.StringVar(value=self.settings_manager.get("update_channel", "stable"))
        channel_combo = ttk.Combobox(update_frame, textvariable=self.update_channel_var, state="readonly", width=10)
        channel_combo['values'] = ["stable", "beta", "dev"]
        channel_combo.pack(anchor=tk.W, pady=(5, 0))
    
    def test_connection(self):
        """测试连接"""
        url = self.ollama_url_var.get().strip()
        if not url:
            messagebox.showerror("错误", "请输入Ollama服务器地址", parent=self.dialog)
            return
        
        try:
            import requests
            response = requests.get(f"{url}/api/tags", timeout=5)
            if response.status_code == 200:
                messagebox.showinfo("成功", "连接测试成功！", parent=self.dialog)
            else:
                messagebox.showerror("错误", f"连接失败: {response.status_code}", parent=self.dialog)
        except Exception as e:
            messagebox.showerror("错误", f"连接测试失败: {e}", parent=self.dialog)
    
    def save_settings(self):
        """保存设置"""
        try:
            settings_to_save = {
                # 基础设置
                "ollama_url": self.ollama_url_var.get().strip(),
                "auto_save": self.auto_save_var.get(),
                "save_on_exit": self.save_on_exit_var.get(),
                "enable_conversation_backup": self.enable_backup_var.get(),
                "backup_interval": int(self.backup_interval_var.get()),
                
                # 对话设置
                "stream_response": self.stream_response_var.get(),
                "max_history_items": int(self.max_history_var.get()),
                "request_timeout": int(self.request_timeout_var.get()),
                
                # 外观设置
                "theme": self.theme_var.get(),
                "font_size": int(self.font_size_var.get()),
                "font_family": self.font_family_var.get(),
                "ui_scale": float(self.ui_scale_var.get()),
                "window_width": int(self.window_width_var.get()),
                "window_height": int(self.window_height_var.get()),
                "window_maximized": self.window_maximized_var.get(),
                
                # 代码显示设置
                "code_display_style": self.code_style_var.get(),
                "enable_code_highlighting": self.enable_highlighting_var.get(),
                "enable_copy_button": self.enable_copy_var.get(),
                "code_font_size": int(self.code_font_size_var.get()),
                "code_font_family": self.code_font_family_var.get(),
                "auto_expand_code_blocks": self.auto_expand_var.get(),
                "show_line_numbers": self.line_numbers_var.get(),
                
                # 搜索设置
                "default_search_engine": self.search_engine_var.get(),
                "enable_web_search": self.enable_search_var.get(),
                "auto_enhance_queries": self.auto_enhance_var.get(),
                "search_timeout": int(self.search_timeout_var.get()),
                
                # AI功能设置
                "enable_smart_suggestions": self.enable_suggestions_var.get(),
                "enable_sentiment_analysis": self.enable_sentiment_var.get(),
                "enable_topic_detection": self.enable_topic_var.get(),
                "enable_code_analysis": self.enable_code_analysis_var.get(),
                
                # 高级设置
                "max_retry_attempts": int(self.max_retry_var.get()),
                "enable_debug_logging": self.enable_debug_var.get(),
                "log_level": self.log_level_var.get(),
                "enable_file_associations": self.enable_file_assoc_var.get(),
                "auto_analyze_files": self.auto_analyze_var.get(),
                "collect_usage_data": self.collect_data_var.get(),
                "enable_telemetry": self.enable_telemetry_var.get(),
                "auto_clear_temp_files": self.auto_clear_var.get(),
                "check_for_updates": self.check_updates_var.get(),
                "auto_download_updates": self.auto_download_var.get(),
                "update_channel": self.update_channel_var.get()
            }
            
            # 验证设置
            if not self.validate_settings(settings_to_save):
                return
            
            # 更新设置管理器
            self.settings_manager.set_multiple(settings_to_save)
            
            messagebox.showinfo("成功", "设置已保存！部分设置需要重启程序才能生效。", parent=self.dialog)
            self.dialog.destroy()
            
        except ValueError as e:
            messagebox.showerror("错误", f"设置值无效: {e}", parent=self.dialog)
        except Exception as e:
            messagebox.showerror("错误", f"保存设置失败: {e}", parent=self.dialog)
    
    def validate_settings(self, settings):
        """验证设置值"""
        try:
            # 验证URL
            if not settings["ollama_url"].startswith(('http://', 'https://')):
                messagebox.showerror("错误", "Ollama服务器地址必须以 http:// 或 https:// 开头", parent=self.dialog)
                return False
            
            # 验证数值范围
            if not (1 <= settings["backup_interval"] <= 168):
                messagebox.showerror("错误", "备份间隔必须在1-168小时之间", parent=self.dialog)
                return False
            
            if not (10 <= settings["max_history_items"] <= 1000):
                messagebox.showerror("错误", "最大历史记录数必须在10-1000之间", parent=self.dialog)
                return False
            
            if not (30 <= settings["request_timeout"] <= 300):
                messagebox.showerror("错误", "请求超时必须在30-300秒之间", parent=self.dialog)
                return False
            
            if not (10 <= settings["search_timeout"] <= 120):
                messagebox.showerror("错误", "搜索超时必须在10-120秒之间", parent=self.dialog)
                return False
            
            if not (1 <= settings["max_retry_attempts"] <= 10):
                messagebox.showerror("错误", "最大重试次数必须在1-10之间", parent=self.dialog)
                return False
            
            return True
            
        except Exception as e:
            messagebox.showerror("错误", f"设置验证失败: {e}", parent=self.dialog)
            return False
    
    def reset_defaults(self):
        """重置默认设置"""
        if messagebox.askyesno("确认", "确定要恢复默认设置吗？所有自定义设置将丢失。", parent=self.dialog):
            self.settings_manager.reset_to_defaults()
            messagebox.showinfo("成功", "已恢复默认设置！", parent=self.dialog)
            self.dialog.destroy()


# 兼容性包装器
class SettingsManagerWrapper:
    """设置管理器包装器，提供向后兼容性"""
    
    def __init__(self, settings_file="app_settings.json"):
        self.manager = SettingsManager(settings_file)
    
    def __getattr__(self, name):
        """委托所有方法到底层管理器"""
        return getattr(self.manager, name)