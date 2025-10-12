import json
import os
import datetime
from typing import List, Dict, Any
import requests
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import webbrowser
from urllib.parse import quote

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
    
    def show_current_conversation(self) -> None:
        """显示当前对话内容"""
        if not self.current_conversation_id:
            if self.gui:
                self.gui.show_warning("没有当前对话")
            else:
                print("没有当前对话")
            return
        
        if not self.gui:
            conversation = self.conversations[self.current_conversation_id]
            print(f"\n=== {conversation['title']} ===")
            
            for message in conversation["messages"]:
                role = "用户" if message["role"] == "user" else "Ollama"
                timestamp = datetime.datetime.fromisoformat(message["timestamp"]).strftime("%H:%M:%S")
                print(f"[{timestamp}] {role}: {message['content']}")
            
            print()
    
    def run_cli(self) -> None:
        """运行命令行界面"""
        print("=== Ollama 对话平台 ===")
        print("命令列表:")
        print("  /new [标题] - 创建新对话")
        print("  /list - 列出所有对话")
        print("  /switch <编号> - 切换到指定对话")
        print("  /delete <编号> - 删除指定对话")
        print("  /show - 显示当前对话")
        print("  /models - 显示可用模型")
        print("  /model <模型名> - 切换模型")
        print("  /save - 手动保存对话")
        print("  /search <查询> - 联网搜索")
        print("  /exit - 退出程序")
        print("  直接输入消息与 Ollama 对话")
        print()
        
        # 显示模型信息
        if self.available_models:
            print(f"可用模型: {', '.join(self.available_models)}")
            print(f"当前模型: {self.current_model}")
        else:
            print("没有可用的模型")
            print("请运行以下命令安装模型:")
            print("  ollama pull llama2")
            print("  ollama pull codellama")
            print("  ollama pull mistral")
        print()
        
        while True:
            try:
                user_input = input("> ").strip()
                
                if not user_input:
                    continue
                
                if user_input.startswith('/'):
                    parts = user_input.split()
                    command = parts[0]
                    
                    if command == '/exit':
                        self.save_conversations()
                        print("再见！")
                        break
                    
                    elif command == '/new':
                        title = ' '.join(parts[1:]) if len(parts) > 1 else None
                        self.create_conversation(title)
                    
                    elif command == '/list':
                        self.list_conversations()
                    
                    elif command == '/switch':
                        if len(parts) > 1:
                            try:
                                index = int(parts[1]) - 1
                                conversation_ids = list(self.conversations.keys())
                                if 0 <= index < len(conversation_ids):
                                    self.switch_conversation(conversation_ids[index])
                                else:
                                    print("无效的对话编号")
                            except ValueError:
                                print("请输入有效的数字")
                        else:
                            print("请指定要切换的对话编号")
                    
                    elif command == '/delete':
                        if len(parts) > 1:
                            try:
                                index = int(parts[1]) - 1
                                conversation_ids = list(self.conversations.keys())
                                if 0 <= index < len(conversation_ids):
                                    self.delete_conversation(conversation_ids[index])
                                else:
                                    print("无效的对话编号")
                            except ValueError:
                                print("请输入有效的数字")
                        else:
                            print("请指定要删除的对话编号")
                    
                    elif command == '/show':
                        self.show_current_conversation()
                    
                    elif command == '/models':
                        if self.available_models:
                            print("可用模型:")
                            for i, model in enumerate(self.available_models, 1):
                                current_indicator = " [当前]" if model == self.current_model else ""
                                print(f"  {i}. {model}{current_indicator}")
                        else:
                            print("没有可用的模型")
                    
                    elif command == '/model':
                        if len(parts) > 1:
                            model_name = parts[1]
                            self.set_model(model_name)
                        else:
                            print("请指定模型名称")
                    
                    elif command == '/save':
                        self.save_conversations()
                    
                    elif command == '/search':
                        if len(parts) > 1:
                            query = ' '.join(parts[1:])
                            result = self.web_searcher.search_web(query)
                            print(result)
                        else:
                            print("请指定搜索查询")
                    
                    else:
                        print("未知命令")
                
                else:
                    if not self.current_conversation_id:
                        self.create_conversation()
                    
                    if not self.current_model:
                        print("没有可用的模型，请先安装一个模型")
                        continue
                    
                    self.chat_with_ollama(user_input, stream=True)
            
            except KeyboardInterrupt:
                print("\n使用 /exit 命令退出程序")
            except EOFError:
                print("\n使用 /exit 命令退出程序")
            except Exception as e:
                print(f"发生错误: {e}")


class OllamaChatGUI:
    """Ollama 对话平台的 GUI 界面"""
    
    def __init__(self, platform):
        self.platform = platform
        self.platform.set_gui(self)
        
        self.root = tk.Tk()
        self.root.title("Ollama 对话平台")
        self.root.geometry("1000x700")
        
        # 当前正在流式输出的消息ID
        self.current_stream_message_id = None
        
        self.setup_ui()
        self.update_conversation_list()
        self.update_model_display()
    
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧面板 - 对话列表和控制
        left_frame = ttk.Frame(main_frame, width=250)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_frame.pack_propagate(False)
        
        # 模型信息
        model_frame = ttk.LabelFrame(left_frame, text="模型设置", padding=5)
        model_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.model_var = tk.StringVar()
        self.model_combo = ttk.Combobox(model_frame, textvariable=self.model_var, state="readonly")
        self.model_combo.pack(fill=tk.X)
        self.model_combo.bind('<<ComboboxSelected>>', self.on_model_selected)
        
        self.model_status_label = ttk.Label(model_frame, text="", foreground="gray")
        self.model_status_label.pack(fill=tk.X)
        
        # 搜索设置
        search_frame = ttk.LabelFrame(left_frame, text="联网搜索", padding=5)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.search_var = tk.BooleanVar()
        self.search_check = ttk.Checkbutton(search_frame, text="启用联网搜索", variable=self.search_var)
        self.search_check.pack(anchor=tk.W)
        
        self.engine_var = tk.StringVar(value="Google")
        engine_combo = ttk.Combobox(search_frame, textvariable=self.engine_var, state="readonly", width=10)
        engine_combo['values'] = list(self.platform.web_searcher.search_engines.keys())
        engine_combo.pack(anchor=tk.W, pady=(5, 0))
        
        # 对话列表
        conv_frame = ttk.LabelFrame(left_frame, text="对话列表", padding=5)
        conv_frame.pack(fill=tk.BOTH, expand=True)
        
        # 对话列表工具栏
        conv_toolbar = ttk.Frame(conv_frame)
        conv_toolbar.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(conv_toolbar, text="新建", command=self.create_conversation).pack(side=tk.LEFT)
        ttk.Button(conv_toolbar, text="刷新", command=self.update_conversation_list).pack(side=tk.LEFT)
        ttk.Button(conv_toolbar, text="删除", command=self.delete_current_conversation).pack(side=tk.LEFT)
        
        # 对话列表
        self.conv_listbox = tk.Listbox(conv_frame)
        self.conv_listbox.pack(fill=tk.BOTH, expand=True)
        self.conv_listbox.bind('<<ListboxSelect>>', self.on_conversation_selected)
        
        # 右侧面板 - 聊天显示和输入
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 当前对话标题
        self.current_conv_label = ttk.Label(right_frame, text="未选择对话", font=('Arial', 12, 'bold'))
        self.current_conv_label.pack(anchor=tk.W, pady=(0, 5))
        
        # 聊天显示区域
        chat_frame = ttk.LabelFrame(right_frame, text="对话内容")
        chat_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame, 
            wrap=tk.WORD, 
            state=tk.DISABLED,
            font=('Arial', 10)
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(right_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, pady=(5, 0))
        
        # 输入区域
        input_frame = ttk.Frame(right_frame)
        input_frame.pack(fill=tk.X)
        
        self.input_text = scrolledtext.ScrolledText(input_frame, height=3, wrap=tk.WORD, font=('Arial', 10))
        self.input_text.pack(fill=tk.X, side=tk.LEFT, expand=True)
        self.input_text.bind('<Return>', self.on_input_enter)
        self.input_text.bind('<Shift-Return>', self.on_input_shift_enter)
        
        send_frame = ttk.Frame(input_frame)
        send_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        
        ttk.Button(send_frame, text="发送", command=self.send_message).pack(fill=tk.X)
        ttk.Button(send_frame, text="清空", command=self.clear_input).pack(fill=tk.X, pady=(5, 0))
        
        # 绑定快捷键
        self.root.bind('<Control-n>', lambda e: self.create_conversation())
        self.root.bind('<Control-s>', lambda e: self.platform.save_conversations())
    
    def update_model_display(self):
        """更新模型显示"""
        self.model_combo['values'] = self.platform.available_models
        if self.platform.current_model:
            self.model_combo.set(self.platform.current_model)
            self.model_status_label.config(text=f"已加载 {len(self.platform.available_models)} 个模型")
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
                display_text = "▶ " + display_text
            
            self.conv_listbox.insert(tk.END, display_text)
            self.conv_listbox.itemconfig(tk.END, {'fg': 'blue' if conv_id == self.platform.current_conversation_id else 'black'})
    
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
    
    def display_conversation(self, conversation_id: str):
        """显示指定对话的内容"""
        self.clear_chat_display()
        
        if conversation_id not in self.platform.conversations:
            return
        
        conversation = self.platform.conversations[conversation_id]
        self.current_conv_label.config(text=conversation['title'])
        
        self.chat_display.config(state=tk.NORMAL)
        
        for message in conversation["messages"]:
            role = "用户" if message["role"] == "user" else "助手"
            timestamp = datetime.datetime.fromisoformat(message["timestamp"]).strftime("%H:%M:%S")
            
            # 添加消息头
            self.chat_display.insert(tk.END, f"[{timestamp}] {role}:\n", "message_header")
            
            # 添加消息内容
            content = message['content']
            if message.get('web_search_used'):
                content = "🔍 " + content
            
            self.chat_display.insert(tk.END, f"{content}\n\n", "message_content")
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def append_message(self, role: str, content: str):
        """添加消息到聊天显示"""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        role_display = "用户" if role == "user" else "助手"
        
        self.chat_display.insert(tk.END, f"[{timestamp}] {role_display}:\n", "message_header")
        self.chat_display.insert(tk.END, f"{content}\n\n", "message_content")
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def start_assistant_response(self):
        """开始助手响应（流式）"""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] 助手:\n", "message_header")
        
        # 记录当前消息的起始位置
        self.current_stream_message_id = self.chat_display.index(tk.END)
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def append_assistant_response(self, content: str):
        """追加助手响应内容（流式）"""
        if self.current_stream_message_id:
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.insert(tk.END, content, "message_content")
            self.chat_display.config(state=tk.DISABLED)
            self.chat_display.see(tk.END)
    
    def finish_assistant_response(self):
        """完成助手响应（流式）"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, "\n\n", "message_content")
        self.chat_display.config(state=tk.DISABLED)
        self.current_stream_message_id = None
    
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
        self.chat_display.tag_configure("message_header", foreground="blue", font=('Arial', 10, 'bold'))
        self.chat_display.tag_configure("message_content", font=('Arial', 10))
        
        self.root.mainloop()


def main():
    """主函数"""
    import sys
    
    platform = OllamaChatPlatform()
    
    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        # 使用命令行界面
        platform.run_cli()
    else:
        # 使用GUI界面
        try:
            gui = OllamaChatGUI(platform)
            gui.run()
        except tk.TclError as e:
            print(f"无法启动GUI: {e}")
            print("正在启动命令行界面...")
            platform.run_cli()


if __name__ == "__main__":
    main()