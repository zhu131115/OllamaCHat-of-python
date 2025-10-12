# main.py - 更新版本，支持毛玻璃GUI
import json
import os
import datetime
import sys
import subprocess
from typing import List, Dict, Any
import requests

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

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

def create_config_folder():
    """创建配置文件夹"""
    config_folder = "AI配置（勿删）"
    if not os.path.exists(config_folder):
        try:
            os.makedirs(config_folder)
            print(f"✓ 已创建配置文件夹: {config_folder}")
            
            # 创建说明文件
            readme_content = """# AI配置文件夹

此文件夹包含 Ollama Chat Pro 程序的配置文件和数据。
请勿删除或修改此文件夹中的内容，否则可能导致程序功能异常。

包含的文件:
- app_settings.json: 应用程序设置
- chat_history.json: 对话历史记录
- open_with_ollama_chat.bat: 文件关联脚本 (Windows)

如需重置程序，可以删除此文件夹，但会丢失所有对话历史和设置。
"""
            with open(os.path.join(config_folder, "README.txt"), 'w', encoding='utf-8') as f:
                f.write(readme_content)
                
        except Exception as e:
            print(f"✗ 创建配置文件夹失败: {e}")
            return False
    return True

def safe_import(module_name, class_name=None):
    """安全导入模块"""
    try:
        module = __import__(module_name)
        if class_name:
            return getattr(module, class_name)
        return module
    except ImportError as e:
        print(f"⚠ 导入 {module_name} 失败: {e}")
        return None

class OllamaChatPlatform:
    def __init__(self, ollama_url: str = "http://localhost:11434", history_file: str = "chat_history.json"):
        """
        初始化对话平台 - 支持毛玻璃GUI版本
        """
        # 创建配置文件夹
        create_config_folder()
        
        # 使用配置文件夹中的路径
        config_folder = "AI配置（勿删）"
        self.ollama_url = ollama_url.rstrip('/')
        self.history_file = os.path.join(config_folder, history_file)
        self.conversations = {}
        self.current_conversation_id = None
        self.available_models = []
        self.current_model = None
        self.web_searcher = None
        self.file_association_manager = None
        self.settings_manager = None
        self.code_detector = None
        self.gui = None
        
        # 安全初始化各个模块
        self._initialize_modules(config_folder)
        
        self.apply_settings()
        self.load_conversations()
        self.load_available_models()
        
        # 处理命令行参数
        self.handle_command_line_args()
    
    def _initialize_modules(self, config_folder):
        """安全初始化各个模块"""
        # 初始化网络搜索
        WebSearch = safe_import('web_search', 'WebSearch')
        if WebSearch:
            self.web_searcher = WebSearch()
            print("✓ 联网搜索功能已加载")
        else:
            print("⚠ 联网搜索功能不可用")
        
        # 初始化文件关联
        FileAssociationManager = safe_import('file_association', 'FileAssociationManager')
        if FileAssociationManager:
            self.file_association_manager = FileAssociationManager(self)
            print("✓ 文件关联功能已加载")
        else:
            print("⚠ 文件关联功能不可用")
        
        # 初始化设置管理
        SettingsManager = safe_import('settings', 'SettingsManager')
        if SettingsManager:
            settings_file = os.path.join(config_folder, "app_settings.json")
            self.settings_manager = SettingsManager(settings_file)
            print("✓ 设置管理功能已加载")
        else:
            print("⚠ 设置管理功能不可用")
        
        # 初始化代码检测
        CodeDetector = safe_import('code_detector', 'CodeDetector')
        if CodeDetector:
            self.code_detector = CodeDetector()
            print("✓ 代码检测功能已加载")
        else:
            print("⚠ 代码检测功能不可用")
    
    def handle_command_line_args(self):
        """处理命令行参数"""
        if len(sys.argv) > 1:
            if sys.argv[1] == "--file" and len(sys.argv) > 2:
                # 文件关联模式
                file_path = sys.argv[2]
                if self.file_association_manager:
                    print(f"处理关联文件: {file_path}")
                    self.file_association_manager.handle_file_association(file_path)
    
    def set_gui(self, gui):
        """设置GUI引用"""
        self.gui = gui
    
    def apply_settings(self):
        """应用设置"""
        if self.settings_manager:
            # 从设置管理器获取配置
            self.ollama_url = self.settings_manager.get("ollama_url", "http://localhost:11434")
    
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
        if use_web_search and message.strip() and self.web_searcher:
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
                    
                    # 自动保存对话
                    if self.settings_manager and self.settings_manager.get("auto_save", True):
                        self.save_conversations()
                    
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
                    
                    # 自动保存对话
                    if self.settings_manager and self.settings_manager.get("auto_save", True):
                        self.save_conversations()
                    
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
    
    def save_on_exit(self):
        """退出时保存"""
        if self.settings_manager and self.settings_manager.get("save_on_exit", True):
            self.save_conversations()
            if self.gui:
                self.gui.show_info("对话已自动保存")
            else:
                print("对话已自动保存")
    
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
                role = "用户" if message["role"] == "user" else "助手"
                timestamp = datetime.datetime.fromisoformat(message["timestamp"]).strftime("%H:%M:%S")
                print(f"[{timestamp}] {role}: {message['content']}")
            
            print()
    
    def run_cli(self):
        """运行命令行界面"""
        print("=== Ollama Chat Pro ===")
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
        print("  /file - 打开文件分析")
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
                        self.save_on_exit()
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
                        if len(parts) > 1 and self.web_searcher:
                            query = ' '.join(parts[1:])
                            result = self.web_searcher.search_web(query)
                            print(result)
                        else:
                            print("请指定搜索查询")
                    
                    elif command == '/file':
                        if self.file_association_manager:
                            self.file_association_manager.open_file_dialog()
                        else:
                            print("文件关联功能不可用")
                    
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

# 添加 main 函数
def main():
    """主函数"""
    # 检查必要的包
    if not check_and_install_packages():
        print("必要的包缺失，程序退出")
        return
    
    # 创建配置文件夹
    create_config_folder()
    
    # 创建平台实例
    platform = OllamaChatPlatform()
    
    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        # 使用命令行界面
        platform.run_cli()
    else:
        # 使用GUI界面
        try:
            ModernOllamaChatGUI = safe_import('gui', 'ModernOllamaChatGUI')
            if ModernOllamaChatGUI:
                gui = ModernOllamaChatGUI(platform)
                gui.run()
            else:
                print("GUI 模块不可用，切换到命令行模式")
                platform.run_cli()
        except Exception as e:
            print(f"无法启动GUI: {e}")
            print("正在启动命令行界面...")
            platform.run_cli()

if __name__ == "__main__":
    main()