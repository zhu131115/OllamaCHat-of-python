import json
import os
import datetime
import sys
import subprocess
from typing import List, Dict, Any
import requests
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import webbrowser
from urllib.parse import quote

def check_and_install_packages():
    """检查并安装必要的包"""
    required_packages = ['requests']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"缺少必要的包: {', '.join(missing_packages)}")
        response = input("是否尝试自动安装？(y/n): ").strip().lower()
        if response == 'y':
            for package in missing_packages:
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                    print(f"✓ 已安装 {package}")
                except subprocess.CalledProcessError:
                    print(f"✗ 安装 {package} 失败，请手动安装: pip install {package}")
                    return False
        else:
            print(f"请手动安装缺少的包: pip install {' '.join(missing_packages)}")
            return False
    
    return True

class WebSearch:
    """联网搜索功能类"""
    
    def __init__(self):
        self.search_engines = {
            "Google": "https://www.google.com/search?q={}",
            "Bing": "https://www.bing.com/search?q={}",
            "DuckDuckGo": "https://duckduckgo.com/?q={}",
            "百度": "https://www.baidu.com/s?wd={}"
        }
    
    def search_web(self, query: str, engine: str = "Google") -> str:
        """执行联网搜索"""
        if engine not in self.search_engines:
            engine = "Google"
        
        search_url = self.search_engines[engine].format(quote(query))
        
        try:
            # 这里可以添加更复杂的搜索逻辑，比如使用 requests 获取搜索结果
            # 但由于反爬虫机制和复杂度，这里先提供搜索链接
            return f"搜索 '{query}' 的结果:\n搜索链接: {search_url}\n\n您可以在浏览器中查看详细结果，然后将相关信息复制到对话中。"
        except Exception as e:
            return f"搜索时出错: {e}\n您可以直接访问: {search_url}"

class OllamaChatPlatform:
    def __init__(self, ollama_url: str = "http://localhost:11434", history_file: str = "chat_history.json"):
        """
        初始化对话平台
        """
        self.ollama_url = ollama_url.rstrip('/')
        self.history_file = history_file
        self.conversations = {}
        self.current_conversation_id = None
        self.available_models = []
        self.current_model = None
        self.web_searcher = WebSearch()
        self.gui = None
        
        self.load_conversations()
        self.load_available_models()
    
    def set_gui(self, gui):
        """设置GUI引用"""
        self.gui = gui
    
    def load_available_models(self):
        """加载可用的模型并设置默认模型"""
        self.available_models = self.get_available_models()
        if self.available_models:
            self.current_model = self.available_models[0]
            if self.gui:
                self.gui.update_model_display()
            else:
                print(f"✓ 已加载 {len(self.available_models)} 个模型")
                print(f"✓ 当前使用模型: {self.current_model}")
        else:
            if self.gui:
                self.gui.show_warning("没有找到可用的模型", "请运行: ollama pull llama2")
            else:
                print("⚠ 没有找到可用的模型")
                print("请运行: ollama pull llama2")
    
    def get_available_models(self) -> List[str]:
        """获取可用的 Ollama 模型"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=10)
            if response.status_code == 200:
                models_data = response.json()
                models = []
                for model in models_data.get('models', []):
                    model_name = model.get('name', '')
                    models.append(model_name)
                return models
            else:
                if self.gui:
                    self.gui.show_error(f"获取模型列表失败: {response.status_code}")
                else:
                    print(f"获取模型列表失败: {response.status_code}")
                return []
        except Exception as e:
            if self.gui:
                self.gui.show_error(f"连接 Ollama 服务器失败: {e}")
            else:
                print(f"连接 Ollama 服务器失败: {e}")
            return []
    
    def set_model(self, model_name: str) -> bool:
        """设置当前使用的模型"""
        if model_name in self.available_models:
            self.current_model = model_name
            if self.gui:
                self.gui.update_model_display()
                self.gui.show_info(f"已切换到模型: {model_name}")
            else:
                print(f"✓ 已切换到模型: {model_name}")
            return True
        else:
            if self.gui:
                self.gui.show_error(f"模型 '{model_name}' 不可用")
            else:
                print(f"模型 '{model_name}' 不可用")
                print(f"可用模型: {', '.join(self.available_models)}")
            return False
    
    def chat_with_ollama(self, message: str, model: str = None, stream: bool = True, 
                        use_web_search: bool = False, search_engine: str = "Google") -> str:
        """
        与 Ollama 进行对话
        """
        if not self.current_conversation_id:
            if self.gui:
                self.gui.show_warning("请先创建或选择一个对话")
            else:
                print("请先创建或选择一个对话")
            return ""
        
        # 使用当前模型或指定模型
        use_model = model or self.current_model
        if not use_model:
            if self.gui:
                self.gui.show_error("没有可用的模型，请先安装一个模型")
            else:
                print("没有可用的模型，请先安装一个模型")
            return ""
        
        # 如果启用联网搜索，先进行搜索
        enhanced_message = message
        if use_web_search and message.strip():
            if self.gui:
                self.gui.update_status("正在搜索网络...")
            
            search_result = self.web_searcher.search_web(message, search_engine)
            enhanced_message = f"{message}\n\n[网络搜索结果]:\n{search_result}"
            
            if self.gui:
                self.gui.update_status("搜索完成")
        
        # 添加用户消息到对话历史
        user_message = {
            "role": "user",
            "content": message,
            "timestamp": datetime.datetime.now().isoformat(),
            "web_search_used": use_web_search
        }
        self.conversations[self.current_conversation_id]["messages"].append(user_message)
        
        # 准备发送给 Ollama 的消息
        conversation_messages = [
            {"role": msg["role"], "content": msg["content"]} 
            for msg in self.conversations[self.current_conversation_id]["messages"]
        ]
        
        try:
            # 使用正确的 API 端点
            api_url = f"{self.ollama_url}/api/chat"
            
            if self.gui:
                self.gui.update_status(f"使用模型: {use_model}")
            else:
                print(f"使用模型: {use_model}")
            
            if stream:
                # 流式响应
                response = requests.post(
                    api_url,
                    json={
                        "model": use_model,
                        "messages": conversation_messages,
                        "stream": True
                    },
                    stream=True,
                    timeout=120
                )
                
                if response.status_code == 200:
                    if self.gui:
                        self.gui.start_assistant_response()
                    else:
                        print("Ollama: ", end="", flush=True)
                    
                    full_response = ""
                    
                    for line in response.iter_lines():
                        if line:
                            try:
                                data = json.loads(line)
                                if "message" in data and "content" in data["message"]:
                                    content = data["message"]["content"]
                                    if self.gui:
                                        self.gui.append_assistant_response(content)
                                    else:
                                        print(content, end="", flush=True)
                                    full_response += content
                                elif "done" in data and data["done"]:
                                    break
                            except json.JSONDecodeError:
                                continue
                    
                    if not self.gui:
                        print()
                    
                    # 添加助手回复到对话历史
                    assistant_message = {
                        "role": "assistant",
                        "content": full_response,
                        "timestamp": datetime.datetime.now().isoformat()
                    }
                    self.conversations[self.current_conversation_id]["messages"].append(assistant_message)
                    
                    if self.gui:
                        self.gui.finish_assistant_response()
                    
                    return full_response
                else:
                    error_msg = f"Ollama 响应错误: {response.status_code}"
                    if response.text:
                        try:
                            error_data = response.json()
                            error_msg += f" - {error_data.get('error', 'Unknown error')}"
                        except:
                            error_msg += f" - {response.text}"
                    
                    if self.gui:
                        self.gui.show_error(error_msg)
                    else:
                        print(error_msg)
                    return ""
            
            else:
                # 非流式响应
                response = requests.post(
                    api_url,
                    json={
                        "model": use_model,
                        "messages": conversation_messages,
                        "stream": False
                    },
                    timeout=120
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assistant_reply = data["message"]["content"]
                    
                    if self.gui:
                        self.gui.append_message("assistant", assistant_reply)
                    else:
                        print(f"Ollama: {assistant_reply}")
                    
                    # 添加助手回复到对话历史
                    assistant_message = {
                        "role": "assistant",
                        "content": assistant_reply,
                        "timestamp": datetime.datetime.now().isoformat()
                    }
                    self.conversations[self.current_conversation_id]["messages"].append(assistant_message)
                    
                    return assistant_reply
                else:
                    error_msg = f"Ollama 响应错误: {response.status_code}"
                    if response.text:
                        try:
                            error_data = response.json()
                            error_msg += f" - {error_data.get('error', 'Unknown error')}"
                        except:
                            error_msg += f" - {response.text}"
                    
                    if self.gui:
                        self.gui.show_error(error_msg)
                    else:
                        print(error_msg)
                    return ""
        
        except requests.exceptions.Timeout:
            error_msg = "Ollama 响应超时"
            if self.gui:
                self.gui.show_error(error_msg)
            else:
                print(error_msg)
            return ""
        except Exception as e:
            error_msg = f"与 Ollama 通信时出错: {e}"
            if self.gui:
                self.gui.show_error(error_msg)
            else:
                print(error_msg)
            return ""
    
    def load_conversations(self) -> None:
        """从文件加载对话历史"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.conversations = json.load(f)
                if self.gui:
                    self.gui.update_conversation_list()
                else:
                    print(f"已加载 {len(self.conversations)} 个对话")
            except Exception as e:
                if self.gui:
                    self.gui.show_error(f"加载对话历史失败: {e}")
                else:
                    print(f"加载对话历史失败: {e}")
                self.conversations = {}
        else:
            self.conversations = {}
    
    def save_conversations(self) -> None:
        """保存对话历史到文件"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.conversations, f, ensure_ascii=False, indent=2)
            if self.gui:
                self.gui.show_info("对话历史已保存")
            else:
                print("对话历史已保存")
        except Exception as e:
            if self.gui:
                self.gui.show_error(f"保存对话历史失败: {e}")
            else:
                print(f"保存对话历史失败: {e}")
    
    def create_conversation(self, title: str = None) -> str:
        """创建新对话"""
        conversation_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.conversations[conversation_id] = {
            "title": title or f"对话 {conversation_id}",
            "created_at": datetime.datetime.now().isoformat(),
            "messages": []
        }
        self.current_conversation_id = conversation_id
        
        if self.gui:
            self.gui.update_conversation_list()
            self.gui.clear_chat_display()
            self.gui.show_info(f"已创建新对话: {self.conversations[conversation_id]['title']}")
        else:
            print(f"已创建新对话: {self.conversations[conversation_id]['title']}")
        
        return conversation_id
    
    def list_conversations(self) -> None:
        """列出所有对话"""
        if not self.conversations:
            if self.gui:
                self.gui.show_info("暂无对话历史")
            else:
                print("暂无对话历史")
            return
        
        if not self.gui:
            print("\n=== 对话列表 ===")
            for i, (conv_id, conv_data) in enumerate(self.conversations.items(), 1):
                current_indicator = " [当前]" if conv_id == self.current_conversation_id else ""
                print(f"{i}. {conv_data['title']} ({len(conv_data['messages'])} 条消息){current_indicator}")
            print()
    
    def switch_conversation(self, conversation_id: str) -> bool:
        """切换到指定对话"""
        if conversation_id in self.conversations:
            self.current_conversation_id = conversation_id
            
            if self.gui:
                self.gui.update_conversation_list()
                self.gui.display_conversation(conversation_id)
                self.gui.show_info(f"已切换到对话: {self.conversations[conversation_id]['title']}")
            else:
                print(f"已切换到对话: {self.conversations[conversation_id]['title']}")
            
            return True
        else:
            if self.gui:
                self.gui.show_error("对话不存在")
            else:
                print("对话不存在")
            return False
    
    def delete_conversation(self, conversation_id: str) -> bool:
        """删除指定对话"""
        if conversation_id in self.conversations:
            title = self.conversations[conversation_id]['title']
            del self.conversations[conversation_id]
            
            if self.current_conversation_id == conversation_id:
                self.current_conversation_id = None
                if self.gui:
                    self.gui.clear_chat_display()
            
            if self.gui:
                self.gui.update_conversation_list()
                self.gui.show_info(f"已删除对话: {title}")
            else:
                print(f"已删除对话: {title}")
            
            return True
        else:
            if self.gui:
                self.gui.show_error("对话不存在")
            else:
                print("对话不存在")
            return False

class ModernOllamaChatGUI:
    """现代化的 Ollama 对话平台 GUI 界面"""
    
    def __init__(self, platform):
        self.platform = platform
        self.platform.set_gui(self)
        
        self.root = tk.Tk()
        self.root.title("Ollama Chat - AI对话平台")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)
        
        # 设置主题风格
        self.setup_style()
        
        # 当前正在流式输出的消息ID
        self.current_stream_message_id = None
        
        self.setup_ui()
        self.update_conversation_list()
        self.update_model_display()
        
        # 自动创建第一个对话
        if not self.platform.current_conversation_id and self.platform.available_models:
            self.platform.create_conversation("欢迎对话")
    
    def setup_style(self):
        """设置现代化样式"""
        style = ttk.Style()
        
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
        style.configure('Primary.TButton', background='#007acc', foreground='white')
        
        # 输入框样式
        style.configure('Modern.TEntry', fieldbackground='white')
    
    def setup_ui(self):
        """设置用户界面"""
        # 设置窗口图标（如果有）
        try:
            self.root.iconbitmap("ollama_icon.ico")  # 如果有图标文件的话
        except:
            pass
        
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
        
        # 绑定快捷键
        self.root.bind('<Control-n>', lambda e: self.create_conversation())
        self.root.bind('<Control-s>', lambda e: self.platform.save_conversations())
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
        engine_combo['values'] = list(self.platform.web_searcher.search_engines.keys())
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
        
        # 聊天显示区域 - 使用Text控件以获得更好的样式控制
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
        self.model_combo['values'] = self.platform.available_models
        if self.platform.current_model:
            self.model_combo.set(self.platform.current_model)
            self.model_status_label.config(text=f"模型: {self.platform.current_model}")
        else:
            self.model_status_label.config(text="没有可用模型")
    
    def update_conversation_list(self):
        """更新对话列表"""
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
        self.status_var.set(message)
        self.root.update_idletasks()
    
    def on_model_selected(self, event):
        """模型选择事件"""
        model_name = self.model_var.get()
        self.platform.set_model(model_name)
    
    def on_conversation_selected(self, event):
        """对话选择事件"""
        selection = self.conv_listbox.curselection()
        if selection:
            index = selection[0]
            conversation_ids = list(self.platform.conversations.keys())
            if index < len(conversation_ids):
                self.platform.switch_conversation(conversation_ids[index])
    
    def create_conversation(self):
        """创建新对话"""
        title = tk.simpledialog.askstring("新建对话", "请输入对话标题:", parent=self.root)
        self.platform.create_conversation(title)
    
    def delete_current_conversation(self):
        """删除当前对话"""
        if self.platform.current_conversation_id:
            if messagebox.askyesno("确认删除", "确定要删除当前对话吗？"):
                self.platform.delete_conversation(self.platform.current_conversation_id)
    
    def clear_chat_display(self):
        """清空聊天显示"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self.current_conv_label.config(text="未选择对话")
        self.message_count_label.config(text="")
    
    def display_conversation(self, conversation_id: str):
        """显示指定对话的内容"""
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
            
            content_tag = "user_content" if message["role"] == "user" else "assistant_content"
            self.chat_display.insert(tk.END, f"{content}\n\n", content_tag)
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def append_message(self, role: str, content: str):
        """添加消息到聊天显示"""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        role_display = "用户" if role == "user" else "助手"
        
        tag = "user_header" if role == "user" else "assistant_header"
        self.chat_display.insert(tk.END, f"[{timestamp}] {role_display}:\n", tag)
        
        content_tag = "user_content" if role == "user" else "assistant_content"
        self.chat_display.insert(tk.END, f"{content}\n\n", content_tag)
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
        
        # 更新消息计数
        if self.platform.current_conversation_id:
            conv = self.platform.conversations[self.platform.current_conversation_id]
            self.message_count_label.config(text=f"{len(conv['messages'])} 条消息")
    
    def start_assistant_response(self):
        """开始助手响应（流式）"""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] 助手:\n", "assistant_header")
        
        # 记录当前消息的起始位置
        self.current_stream_message_id = self.chat_display.index(tk.END)
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def append_assistant_response(self, content: str):
        """追加助手响应内容（流式）"""
        if self.current_stream_message_id:
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.insert(tk.END, content, "assistant_content_stream")
            self.chat_display.config(state=tk.DISABLED)
            self.chat_display.see(tk.END)
    
    def finish_assistant_response(self):
        """完成助手响应（流式）"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, "\n\n", "assistant_content")
        self.chat_display.config(state=tk.DISABLED)
        self.current_stream_message_id = None
        
        # 更新消息计数
        if self.platform.current_conversation_id:
            conv = self.platform.conversations[self.platform.current_conversation_id]
            self.message_count_label.config(text=f"{len(conv['messages'])} 条消息")
    
    def send_message(self):
        """发送消息"""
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
            self.show_error(f"发送消息时出错: {e}")
    
    def clear_input(self):
        """清空输入框"""
        self.input_text.delete(1.0, tk.END)
    
    def on_input_enter(self, event):
        """输入框回车事件"""
        if event.state & 0x1:  # 按下Control键
            self.input_text.insert(tk.INSERT, '\n')
        else:
            self.send_message()
            return 'break'  # 阻止默认行为
    
    def on_input_shift_enter(self, event):
        """输入框Shift+回车事件"""
        self.input_text.insert(tk.INSERT, '\n')
        return 'break'  # 阻止默认行为
    
    def refresh_models(self):
        """刷新模型列表"""
        self.update_status("正在刷新模型列表...")
        self.platform.load_available_models()
        self.update_status("模型列表已刷新")
    
    def show_settings(self):
        """显示设置对话框"""
        messagebox.showinfo("设置", "设置功能开发中...", parent=self.root)
    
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
    
    def show_info(self, message: str):
        """显示信息对话框"""
        messagebox.showinfo("信息", message, parent=self.root)
    
    def show_warning(self, message: str, detail: str = None):
        """显示警告对话框"""
        if detail:
            messagebox.showwarning("警告", f"{message}\n\n{detail}", parent=self.root)
        else:
            messagebox.showwarning("警告", message, parent=self.root)
    
    def show_error(self, message: str):
        """显示错误对话框"""
        messagebox.showerror("错误", message, parent=self.root)
    
    def run(self):
        """运行GUI"""
        # 配置标签样式
        self.chat_display.tag_configure("user_header", foreground="#1a73e8", font=('Arial', 11, 'bold'))
        self.chat_display.tag_configure("assistant_header", foreground="#34a853", font=('Arial', 11, 'bold'))
        self.chat_display.tag_configure("user_content", font=('Arial', 11))
        self.chat_display.tag_configure("assistant_content", font=('Arial', 11))
        self.chat_display.tag_configure("assistant_content_stream", font=('Arial', 11), background='#f8f9fa')
        
        # 启动时自动聚焦输入框
        self.input_text.focus_set()
        
        self.root.mainloop()


def main():
    """主函数"""
    # 检查必要的包
    if not check_and_install_packages():
        print("必要的包缺失，程序退出")
        return
    
    import sys
    
    platform = OllamaChatPlatform()
    
    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        # 使用命令行界面
        platform.run_cli()
    else:
        # 使用GUI界面
        try:
            gui = ModernOllamaChatGUI(platform)
            gui.run()
        except tk.TclError as e:
            print(f"无法启动GUI: {e}")
            print("正在启动命令行界面...")
            platform.run_cli()


if __name__ == "__main__":
    main()