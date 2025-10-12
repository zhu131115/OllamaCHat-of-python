# settings.py
import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

class SettingsManager:
    """设置管理器"""
    
    def __init__(self, settings_file="app_settings.json"):
        self.settings_file = settings_file
        self.default_settings = {
            "ollama_url": "http://localhost:11434",
            "history_file": "chat_history.json",
            "auto_save": True,
            "save_on_exit": True,
            "stream_response": True,
            "theme": "light",
            "font_size": 11,
            "max_history_items": 100,
            "default_search_engine": "Google",
            "enable_web_search": False,
            "code_highlighting": True,
            "window_width": 1200,
            "window_height": 800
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
    
    def reset_to_defaults(self):
        """重置为默认设置"""
        self.settings = self.default_settings.copy()
        return self.save_settings()


class SettingsDialog:
    """设置对话框"""
    
    def __init__(self, parent, settings_manager, platform):
        self.parent = parent
        self.settings_manager = settings_manager
        self.platform = platform
        self.dialog = None
        
    def show(self):
        """显示设置对话框"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("设置")
        self.dialog.geometry("600x700")
        self.dialog.resizable(True, True)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # 创建笔记本式标签页
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 基本设置标签页
        basic_frame = ttk.Frame(notebook, padding=10)
        notebook.add(basic_frame, text="基本设置")
        
        # 连接设置标签页
        connection_frame = ttk.Frame(notebook, padding=10)
        notebook.add(connection_frame, text="连接设置")
        
        # 外观设置标签页
        appearance_frame = ttk.Frame(notebook, padding=10)
        notebook.add(appearance_frame, text="外观设置")
        
        # 填充各标签页
        self.create_basic_tab(basic_frame)
        self.create_connection_tab(connection_frame)
        self.create_appearance_tab(appearance_frame)
        
        # 按钮框架
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="保存", command=self.save_settings).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="取消", command=self.dialog.destroy).pack(side=tk.RIGHT)
        ttk.Button(button_frame, text="恢复默认", command=self.reset_defaults).pack(side=tk.LEFT)
        
        # 居中对话框
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() - self.dialog.winfo_width()) // 2
        y = self.parent.winfo_y() + (self.parent.winfo_height() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_basic_tab(self, parent):
        """创建基本设置标签页"""
        # 自动保存
        self.auto_save_var = tk.BooleanVar(value=self.settings_manager.get("auto_save", True))
        ttk.Checkbutton(parent, text="自动保存对话", variable=self.auto_save_var).pack(anchor=tk.W, pady=5)
        
        self.save_on_exit_var = tk.BooleanVar(value=self.settings_manager.get("save_on_exit", True))
        ttk.Checkbutton(parent, text="退出时保存对话", variable=self.save_on_exit_var).pack(anchor=tk.W, pady=5)
        
        self.stream_response_var = tk.BooleanVar(value=self.settings_manager.get("stream_response", True))
        ttk.Checkbutton(parent, text="流式响应", variable=self.stream_response_var).pack(anchor=tk.W, pady=5)
        
        # 代码高亮
        self.code_highlight_var = tk.BooleanVar(value=self.settings_manager.get("code_highlighting", True))
        ttk.Checkbutton(parent, text="启用代码高亮", variable=self.code_highlight_var).pack(anchor=tk.W, pady=5)
        
        # 历史记录限制
        history_frame = ttk.Frame(parent)
        history_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(history_frame, text="最大历史记录数:").pack(side=tk.LEFT)
        self.max_history_var = tk.StringVar(value=str(self.settings_manager.get("max_history_items", 100)))
        history_spinbox = ttk.Spinbox(history_frame, from_=10, to=1000, textvariable=self.max_history_var, width=10)
        history_spinbox.pack(side=tk.LEFT, padx=(5, 0))
    
    def create_connection_tab(self, parent):
        """创建连接设置标签页"""
        # Ollama URL
        url_frame = ttk.Frame(parent)
        url_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(url_frame, text="Ollama 服务器地址:").pack(anchor=tk.W)
        self.ollama_url_var = tk.StringVar(value=self.settings_manager.get("ollama_url", "http://localhost:11434"))
        url_entry = ttk.Entry(url_frame, textvariable=self.ollama_url_var, width=50)
        url_entry.pack(fill=tk.X, pady=(5, 0))
        
        # 测试连接按钮
        ttk.Button(parent, text="测试连接", command=self.test_connection).pack(anchor=tk.W, pady=10)
        
        # 联网搜索设置
        search_frame = ttk.LabelFrame(parent, text="联网搜索设置", padding=5)
        search_frame.pack(fill=tk.X, pady=10)
        
        self.enable_search_var = tk.BooleanVar(value=self.settings_manager.get("enable_web_search", False))
        ttk.Checkbutton(search_frame, text="默认启用联网搜索", variable=self.enable_search_var).pack(anchor=tk.W, pady=2)
        
        engine_frame = ttk.Frame(search_frame)
        engine_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(engine_frame, text="默认搜索引擎:").pack(side=tk.LEFT)
        self.search_engine_var = tk.StringVar(value=self.settings_manager.get("default_search_engine", "Google"))
        engine_combo = ttk.Combobox(engine_frame, textvariable=self.search_engine_var, state="readonly", width=15)
        if self.platform.web_searcher:
            engine_combo['values'] = self.platform.web_searcher.get_available_engines()
        else:
            engine_combo['values'] = ["Google", "Bing", "DuckDuckGo", "百度"]
        engine_combo.pack(side=tk.LEFT, padx=(5, 0))
    
    def create_appearance_tab(self, parent):
        """创建外观设置标签页"""
        # 主题选择
        theme_frame = ttk.Frame(parent)
        theme_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(theme_frame, text="主题:").pack(anchor=tk.W)
        self.theme_var = tk.StringVar(value=self.settings_manager.get("theme", "light"))
        theme_combo = ttk.Combobox(theme_frame, textvariable=self.theme_var, state="readonly", width=15)
        theme_combo['values'] = ["light", "dark", "system"]
        theme_combo.pack(anchor=tk.W, pady=(5, 0))
        
        # 字体大小
        font_frame = ttk.Frame(parent)
        font_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(font_frame, text="字体大小:").pack(side=tk.LEFT)
        self.font_size_var = tk.StringVar(value=str(self.settings_manager.get("font_size", 11)))
        font_spinbox = ttk.Spinbox(font_frame, from_=8, to=20, textvariable=self.font_size_var, width=5)
        font_spinbox.pack(side=tk.LEFT, padx=(5, 0))
        
        # 窗口尺寸
        window_frame = ttk.Frame(parent)
        window_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(window_frame, text="窗口尺寸:").pack(anchor=tk.W)
        
        size_frame = ttk.Frame(window_frame)
        size_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(size_frame, text="宽度:").pack(side=tk.LEFT)
        self.window_width_var = tk.StringVar(value=str(self.settings_manager.get("window_width", 1200)))
        width_spinbox = ttk.Spinbox(size_frame, from_=800, to=2000, textvariable=self.window_width_var, width=5)
        width_spinbox.pack(side=tk.LEFT, padx=(2, 10))
        
        ttk.Label(size_frame, text="高度:").pack(side=tk.LEFT)
        self.window_height_var = tk.StringVar(value=str(self.settings_manager.get("window_height", 800)))
        height_spinbox = ttk.Spinbox(size_frame, from_=600, to=1500, textvariable=self.window_height_var, width=5)
        height_spinbox.pack(side=tk.LEFT, padx=(2, 0))
    
    def test_connection(self):
        """测试连接"""
        url = self.ollama_url_var.get().strip()
        if not url:
            messagebox.showerror("错误", "请输入Ollama服务器地址", parent=self.dialog)
            return
        
        try:
            # 简单测试连接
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
            # 验证并保存设置
            settings_to_save = {
                "ollama_url": self.ollama_url_var.get().strip(),
                "auto_save": self.auto_save_var.get(),
                "save_on_exit": self.save_on_exit_var.get(),
                "stream_response": self.stream_response_var.get(),
                "theme": self.theme_var.get(),
                "font_size": int(self.font_size_var.get()),
                "max_history_items": int(self.max_history_var.get()),
                "default_search_engine": self.search_engine_var.get(),
                "enable_web_search": self.enable_search_var.get(),
                "code_highlighting": self.code_highlight_var.get(),
                "window_width": int(self.window_width_var.get()),
                "window_height": int(self.window_height_var.get())
            }
            
            # 更新设置管理器
            for key, value in settings_to_save.items():
                self.settings_manager.set(key, value)
            
            messagebox.showinfo("成功", "设置已保存！部分设置需要重启程序才能生效。", parent=self.dialog)
            self.dialog.destroy()
            
        except ValueError as e:
            messagebox.showerror("错误", f"设置值无效: {e}", parent=self.dialog)
        except Exception as e:
            messagebox.showerror("错误", f"保存设置失败: {e}", parent=self.dialog)
    
    def reset_defaults(self):
        """重置默认设置"""
        if messagebox.askyesno("确认", "确定要恢复默认设置吗？", parent=self.dialog):
            self.settings_manager.reset_to_defaults()
            messagebox.showinfo("成功", "已恢复默认设置！", parent=self.dialog)
            self.dialog.destroy()