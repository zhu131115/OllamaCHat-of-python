# gui.py
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import threading
import datetime

class ModernOllamaChatGUI:
    """现代化的 Ollama 对话平台 GUI 界面"""
    
    def __init__(self, platform):
        self.platform = platform
        if self.platform:
            self.platform.set_gui(self)
        
        # 确保 root 属性在初始化时就被创建
        self.root = None
        self.current_stream_message_id = None
        
        try:
            self._initialize_gui()
        except Exception as e:
            print(f"GUI初始化失败: {e}")
            raise
    
    def _initialize_gui(self):
        """初始化GUI组件"""
        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("Ollama Chat - AI对话平台")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)
        
        # 设置主题风格
        self.setup_style()
        
        # 设置用户界面
        self.setup_ui()
        
        # 更新显示
        self.update_conversation_list()
        self.update_model_display()
        
        # 自动创建第一个对话
        if not self.platform.current_conversation_id and self.platform.available_models:
            self.platform.create_conversation("欢迎对话")
    
    def setup_style(self):
        """设置现代化样式"""
        if not self.root:
            return
            
        style = ttk.Style(self.root)
        
        # 尝试使用clam主题，如果不可用则使用默认主题
        try:
            style.theme_use('clam')
        except:
            pass
        
        # 配置样式
        style.configure('Modern.TFrame', background='#f5f5f5')
        style.configure('Title.TLabel', font=('Arial', 12, 'bold'), background='#f5f5f5')
        style.configure('Subtitle.TLabel', font=('Arial', 10), background='#f5f5f5', foreground='#666666')
        
        # 按钮样式
        style.configure('Accent.TButton', font=('Arial', 9, 'bold'))
        style.map('Primary.TButton',
                 background=[('active', '#005a9e'), ('!active', '#007acc')])
        style.configure('Primary.TButton', background='#007acc', foreground='white')
    
    def setup_ui(self):
        """设置用户界面"""
        if not self.root:
            return
            
        # 主容器
        main_container = ttk.Frame(self.root, style='Modern.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 顶部状态栏
        self.create_top_bar(main_container)
        
        # 主内容区域
        content_frame = ttk.Frame(main_container, style='Modern.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # 左侧边栏
        self.create_sidebar(content_frame)
        
        # 右侧聊天区域
        self.create_chat_area(content_frame)
        
        # 底部状态栏
        self.create_status_bar(main_container)
        
        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 绑定快捷键
        self.root.bind('<Control-n>', lambda e: self.create_conversation())
        self.root.bind('<Control-s>', lambda e: self.platform.save_conversations() if self.platform else None)
        self.root.bind('<Control-r>', lambda e: self.refresh_models())
    
    def create_top_bar(self, parent):
        """创建顶部状态栏"""
        top_frame = ttk.Frame(parent, style='Modern.TFrame', height=40)
        top_frame.pack(fill=tk.X, pady=(0, 10))
        top_frame.pack_propagate(False)
        
        # 标题
        title_label = ttk.Label(top_frame, text="Ollama Chat", style='Title.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # 模型状态
        self.model_status_label = ttk.Label(top_frame, text="模型: 加载中...", style='Subtitle.TLabel')
        self.model_status_label.pack(side=tk.LEFT, padx=(20, 0))
        
        # 右侧按钮
        button_frame = ttk.Frame(top_frame, style='Modern.TFrame')
        button_frame.pack(side=tk.RIGHT)
        
        ttk.Button(button_frame, text="刷新模型", command=self.refresh_models).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Button(button_frame, text="设置", command=self.show_settings).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Button(button_frame, text="帮助", command=self.show_help).pack(side=tk.LEFT, padx=(5, 0))
    
    def create_sidebar(self, parent):
        """创建左侧边栏"""
        sidebar_frame = ttk.Frame(parent, width=280, style='Modern.TFrame')
        sidebar_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        sidebar_frame.pack_propagate(False)
        
        # 模型选择区域
        model_frame = ttk.LabelFrame(sidebar_frame, text="模型设置", padding=10)
        model_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.model_var = tk.StringVar()
        self.model_combo = ttk.Combobox(model_frame, textvariable=self.model_var, state="readonly", height=15)
        self.model_combo.pack(fill=tk.X)
        self.model_combo.bind('<<ComboboxSelected>>', self.on_model_selected)
        
        # 搜索设置
        search_frame = ttk.LabelFrame(sidebar_frame, text="联网搜索", padding=10)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.search_var = tk.BooleanVar()
        self.search_check = ttk.Checkbutton(search_frame, text="启用联网搜索", variable=self.search_var)
        self.search_check.pack(anchor=tk.W)
        
        engine_frame = ttk.Frame(search_frame)
        engine_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(engine_frame, text="搜索引擎:").pack(side=tk.LEFT)
        self.engine_var = tk.StringVar(value="Google")
        engine_combo = ttk.Combobox(engine_frame, textvariable=self.engine_var, state="readonly", width=12)
        if self.platform and self.platform.web_searcher:
            engine_combo['values'] = self.platform.web_searcher.get_available_engines()
        else:
            engine_combo['values'] = ["Google", "Bing", "DuckDuckGo", "百度"]
        engine_combo.pack(side=tk.RIGHT)
        
        # 对话列表
        conv_frame = ttk.LabelFrame(sidebar_frame, text="对话列表", padding=10)
        conv_frame.pack(fill=tk.BOTH, expand=True)
        
        # 对话列表工具栏
        conv_toolbar = ttk.Frame(conv_frame)
        conv_toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(conv_toolbar, text="新建对话", command=self.create_conversation, style='Accent.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(conv_toolbar, text="删除", command=self.delete_current_conversation).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # 对话列表容器
        conv_list_container = ttk.Frame(conv_frame)
        conv_list_container.pack(fill=tk.BOTH, expand=True)
        
        # 添加滚动条
        conv_scrollbar = ttk.Scrollbar(conv_list_container)
        conv_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.conv_listbox = tk.Listbox(
            conv_list_container, 
            yscrollcommand=conv_scrollbar.set,
            font=('Arial', 10),
            selectmode=tk.SINGLE,
            borderwidth=0,
            highlightthickness=0
        )
        self.conv_listbox.pack(fill=tk.BOTH, expand=True)
        self.conv_listbox.bind('<<ListboxSelect>>', self.on_conversation_selected)
        
        conv_scrollbar.config(command=self.conv_listbox.yview)
    
    def create_chat_area(self, parent):
        """创建聊天区域"""
        chat_frame = ttk.Frame(parent, style='Modern.TFrame')
        chat_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 当前对话标题
        title_frame = ttk.Frame(chat_frame, style='Modern.TFrame')
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.current_conv_label = ttk.Label(
            title_frame, 
            text="未选择对话", 
            font=('Arial', 14, 'bold'),
            style='Title.TLabel'
        )
        self.current_conv_label.pack(side=tk.LEFT)
        
        # 消息计数
        self.message_count_label = ttk.Label(
            title_frame, 
            text="", 
            style='Subtitle.TLabel'
        )
        self.message_count_label.pack(side=tk.RIGHT)
        
        # 聊天显示区域
        chat_display_frame = ttk.LabelFrame(chat_frame, text="对话内容", padding=5)
        chat_display_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 聊天显示区域
        self.chat_display = scrolledtext.ScrolledText(
            chat_display_frame, 
            wrap=tk.WORD, 
            state=tk.DISABLED,
            font=('Arial', 11),
            padx=10,
            pady=10,
            borderwidth=0,
            highlightthickness=0
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # 输入区域
        input_frame = ttk.Frame(chat_frame)
        input_frame.pack(fill=tk.X)
        
        # 输入框和按钮容器
        input_container = ttk.Frame(input_frame)
        input_container.pack(fill=tk.X)
        
        self.input_text = scrolledtext.ScrolledText(
            input_container, 
            height=4, 
            wrap=tk.WORD, 
            font=('Arial', 11),
            padx=10,
            pady=10
        )
        self.input_text.pack(fill=tk.X, side=tk.LEFT, expand=True)
        self.input_text.bind('<Return>', self.on_input_enter)
        self.input_text.bind('<Shift-Return>', self.on_input_shift_enter)
        
        # 发送按钮容器
        send_frame = ttk.Frame(input_container)
        send_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        
        ttk.Button(
            send_frame, 
            text="发送", 
            command=self.send_message,
            style='Primary.TButton',
            width=8
        ).pack(fill=tk.X)
        
        ttk.Button(
            send_frame, 
            text="清空", 
            command=self.clear_input,
            width=8
        ).pack(fill=tk.X, pady=(5, 0))
    
    def create_status_bar(self, parent):
        """创建底部状态栏"""
        status_frame = ttk.Frame(parent, height=24, style='Modern.TFrame')
        status_frame.pack(fill=tk.X, pady=(10, 0))
        status_frame.pack_propagate(False)
        
        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(status_frame, textvariable=self.status_var, style='Subtitle.TLabel')
        status_label.pack(side=tk.LEFT)
        
        # 右侧显示版本信息
        version_label = ttk.Label(status_frame, text="Ollama Chat v2.0", style='Subtitle.TLabel')
        version_label.pack(side=tk.RIGHT)
    
    def update_model_display(self):
        """更新模型显示"""
        if not self.platform:
            return
            
        self.model_combo['values'] = self.platform.available_models
        if self.platform.current_model:
            self.model_combo.set(self.platform.current_model)
            self.model_status_label.config(text=f"模型: {self.platform.current_model}")
        else:
            self.model_status_label.config(text="没有可用模型")
    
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
    
    def update_status(self, message: str):
        """更新状态栏"""
        if hasattr(self, 'status_var'):
            self.status_var.set(message)
            if self.root:
                self.root.update_idletasks()
    
    def on_model_selected(self, event):
        """模型选择事件"""
        if not self.platform:
            return
            
        model_name = self.model_var.get()
        self.platform.set_model(model_name)
    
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
    
    def delete_current_conversation(self):
        """删除当前对话"""
        if not self.platform or not self.platform.current_conversation_id:
            return
            
        if messagebox.askyesno("确认删除", "确定要删除当前对话吗？"):
            self.platform.delete_conversation(self.platform.current_conversation_id)
    
    def clear_chat_display(self):
        """清空聊天显示"""
        if hasattr(self, 'chat_display'):
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.delete(1.0, tk.END)
            self.chat_display.config(state=tk.DISABLED)
        
        if hasattr(self, 'current_conv_label'):
            self.current_conv_label.config(text="未选择对话")
        
        if hasattr(self, 'message_count_label'):
            self.message_count_label.config(text="")
    
    def display_conversation(self, conversation_id: str):
        """显示指定对话的内容"""
        if not self.platform:
            return
            
        self.clear_chat_display()
        
        if conversation_id not in self.platform.conversations:
            return
        
        conversation = self.platform.conversations[conversation_id]
        self.current_conv_label.config(text=conversation['title'])
        self.message_count_label.config(text=f"{len(conversation['messages'])} 条消息")
        
        self.chat_display.config(state=tk.NORMAL)
        
        for message in conversation["messages"]:
            role = "用户" if message["role"] == "user" else "助手"
            timestamp = datetime.datetime.fromisoformat(message["timestamp"]).strftime("%H:%M:%S")
            
            # 添加消息头
            tag = "user_header" if message["role"] == "user" else "assistant_header"
            self.chat_display.insert(tk.END, f"[{timestamp}] {role}:\n", tag)
            
            # 添加消息内容
            content = message['content']
            if message.get('web_search_used'):
                content = "🔍 " + content
            
            # 使用代码检测器格式化消息内容
            if self.platform.code_detector:
                enable_highlighting = True
                if self.platform.settings_manager:
                    enable_highlighting = self.platform.settings_manager.get("code_highlighting", True)
                
                self.platform.code_detector.format_text_with_code_blocks(
                    self.chat_display, content, enable_highlighting
                )
            else:
                # 如果没有代码检测器，直接插入文本
                self.chat_display.insert(tk.END, f"{content}\n\n")
            
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def append_message(self, role: str, content: str):
        """添加消息到聊天显示"""
        if not hasattr(self, 'chat_display'):
            return
            
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        role_display = "用户" if role == "user" else "助手"
        
        tag = "user_header" if role == "user" else "assistant_header"
        self.chat_display.insert(tk.END, f"[{timestamp}] {role_display}:\n", tag)
        
        # 使用代码检测器格式化文本
        if self.platform and self.platform.code_detector:
            enable_highlighting = True
            if self.platform.settings_manager:
                enable_highlighting = self.platform.settings_manager.get("code_highlighting", True)
            
            has_code_blocks = self.platform.code_detector.format_text_with_code_blocks(
                self.chat_display, content, enable_highlighting
            )
            
            # 如果没有代码块，添加普通换行
            if not has_code_blocks:
                self.chat_display.insert(tk.END, "\n\n")
        else:
            # 如果没有代码检测器，直接插入文本
            self.chat_display.insert(tk.END, f"{content}\n\n")
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
        
        # 更新消息计数
        if self.platform and self.platform.current_conversation_id:
            conv = self.platform.conversations[self.platform.current_conversation_id]
            self.message_count_label.config(text=f"{len(conv['messages'])} 条消息")
    
    def start_assistant_response(self):
        """开始助手响应（流式）"""
        if not hasattr(self, 'chat_display'):
            return
            
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] 助手:\n", "assistant_header")
        
        # 记录当前消息的起始位置
        self.current_stream_message_id = self.chat_display.index(tk.END)
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def append_assistant_response(self, content: str):
        """追加助手响应内容（流式）"""
        if self.current_stream_message_id and hasattr(self, 'chat_display'):
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.insert(tk.END, content, "assistant_content_stream")
            self.chat_display.config(state=tk.DISABLED)
            self.chat_display.see(tk.END)
    
    def finish_assistant_response(self):
        """完成助手响应（流式）"""
        if hasattr(self, 'chat_display'):
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.insert(tk.END, "\n\n", "assistant_content")
            self.chat_display.config(state=tk.DISABLED)
            self.current_stream_message_id = None
            
            # 更新消息计数
            if self.platform and self.platform.current_conversation_id:
                conv = self.platform.conversations[self.platform.current_conversation_id]
                self.message_count_label.config(text=f"{len(conv['messages'])} 条消息")
    
    def send_message(self):
        """发送消息"""
        if not hasattr(self, 'input_text') or not self.platform:
            return
            
        message = self.input_text.get(1.0, tk.END).strip()
        if not message:
            return
        
        if not self.platform.current_conversation_id:
            self.platform.create_conversation()
        
        # 清空输入框
        self.clear_input()
        
        # 添加用户消息到显示
        self.append_message("user", message)
        
        # 在后台线程中发送消息
        threading.Thread(
            target=self._send_message_thread,
            args=(message,),
            daemon=True
        ).start()
    
    def _send_message_thread(self, message: str):
        """在后台线程中发送消息"""
        if not self.platform:
            return
            
        try:
            use_web_search = self.search_var.get() if hasattr(self, 'search_var') else False
            search_engine = self.engine_var.get() if hasattr(self, 'engine_var') else "Google"
            
            self.platform.chat_with_ollama(
                message, 
                stream=True,
                use_web_search=use_web_search,
                search_engine=search_engine
            )
        except Exception as e:
            self.show_error(f"发送消息时出错: {e}")
    
    def clear_input(self):
        """清空输入框"""
        if hasattr(self, 'input_text'):
            self.input_text.delete(1.0, tk.END)
    
    def on_input_enter(self, event):
        """输入框回车事件"""
        if event.state & 0x1:  # 按下Control键
            if hasattr(self, 'input_text'):
                self.input_text.insert(tk.INSERT, '\n')
        else:
            self.send_message()
            return 'break'  # 阻止默认行为
    
    def on_input_shift_enter(self, event):
        """输入框Shift+回车事件"""
        if hasattr(self, 'input_text'):
            self.input_text.insert(tk.INSERT, '\n')
        return 'break'  # 阻止默认行为
    
    def refresh_models(self):
        """刷新模型列表"""
        if not self.platform:
            return
            
        self.update_status("正在刷新模型列表...")
        self.platform.load_available_models()
        self.update_status("模型列表已刷新")
    
    def show_settings(self):
        """显示设置对话框"""
        try:
            from settings import SettingsDialog
            if self.platform and self.platform.settings_manager:
                settings_dialog = SettingsDialog(self.root, self.platform.settings_manager, self.platform)
                settings_dialog.show()
            else:
                self.show_error("设置管理功能不可用")
        except ImportError as e:
            self.show_error(f"无法加载设置对话框: {e}")
    
    def show_help(self):
        """显示帮助信息"""
        help_text = """Ollama Chat 使用指南

基本操作:
- 发送消息: 在输入框输入内容后点击发送或按Enter
- 新建对话: 点击左侧边栏的"新建对话"按钮
- 切换对话: 在左侧对话列表中点击选择
- 切换模型: 在模型下拉菜单中选择

快捷键:
- Ctrl+N: 新建对话
- Ctrl+S: 保存对话
- Ctrl+R: 刷新模型列表
- Enter: 发送消息
- Shift+Enter: 换行

联网搜索:
勾选"启用联网搜索"后，发送的消息会自动进行网络搜索
并将搜索结果提供给AI模型作为上下文。"""
        
        messagebox.showinfo("帮助", help_text, parent=self.root)
    
    def on_closing(self):
        """窗口关闭事件处理"""
        if messagebox.askokcancel("退出", "确定要退出程序吗？"):
            # 自动保存对话
            if self.platform and self.platform.settings_manager and self.platform.settings_manager.get("save_on_exit", True):
                self.platform.save_conversations()
                self.show_info("对话已自动保存")
            
            # 关闭窗口
            if self.root:
                self.root.destroy()
    
    def show_info(self, message: str):
        """显示信息对话框"""
        if self.root:
            messagebox.showinfo("信息", message, parent=self.root)
    
    def show_warning(self, message: str, detail: str = None):
        """显示警告对话框"""
        if self.root:
            if detail:
                messagebox.showwarning("警告", f"{message}\n\n{detail}", parent=self.root)
            else:
                messagebox.showwarning("警告", message, parent=self.root)
    
    def show_error(self, message: str):
        """显示错误对话框"""
        if self.root:
            messagebox.showerror("错误", message, parent=self.root)
    
    def run(self):
        """运行GUI"""
        if not self.root:
            raise RuntimeError("GUI未正确初始化")
            
        # 配置标签样式
        self.chat_display.tag_configure("user_header", foreground="#1a73e8", font=('Arial', 11, 'bold'))
        self.chat_display.tag_configure("assistant_header", foreground="#34a853", font=('Arial', 11, 'bold'))
        self.chat_display.tag_configure("user_content", font=('Arial', 11))
        self.chat_display.tag_configure("assistant_content", font=('Arial', 11))
        self.chat_display.tag_configure("assistant_content_stream", font=('Arial', 11), background='#f8f9fa')
        
        # 启动时自动聚焦输入框
        self.input_text.focus_set()
        
        # 运行主循环
        self.root.mainloop()