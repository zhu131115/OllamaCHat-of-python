import json
import os
import datetime
from typing import List, Dict, Any
import requests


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
        self.load_conversations()
        self.load_available_models()
    
    def load_available_models(self):
        """加载可用的模型并设置默认模型"""
        self.available_models = self.get_available_models()
        if self.available_models:
            self.current_model = self.available_models[0]
            print(f"✓ 已加载 {len(self.available_models)} 个模型")
            print(f"✓ 当前使用模型: {self.current_model}")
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
                print(f"获取模型列表失败: {response.status_code}")
                return []
        except Exception as e:
            print(f"连接 Ollama 服务器失败: {e}")
            return []
    
    def set_model(self, model_name: str) -> bool:
        """设置当前使用的模型"""
        if model_name in self.available_models:
            self.current_model = model_name
            print(f"✓ 已切换到模型: {model_name}")
            return True
        else:
            print(f"模型 '{model_name}' 不可用")
            print(f"可用模型: {', '.join(self.available_models)}")
            return False
    
    def chat_with_ollama(self, message: str, model: str = None, stream: bool = True) -> str:
        """
        与 Ollama 进行对话
        """
        if not self.current_conversation_id:
            print("请先创建或选择一个对话")
            return ""
        
        # 使用当前模型或指定模型
        use_model = model or self.current_model
        if not use_model:
            print("没有可用的模型，请先安装一个模型")
            return ""
        
        # 添加用户消息到对话历史
        user_message = {
            "role": "user",
            "content": message,
            "timestamp": datetime.datetime.now().isoformat()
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
                    timeout=60
                )
                
                if response.status_code == 200:
                    print("Ollama: ", end="", flush=True)
                    full_response = ""
                    
                    for line in response.iter_lines():
                        if line:
                            try:
                                data = json.loads(line)
                                if "message" in data and "content" in data["message"]:
                                    content = data["message"]["content"]
                                    print(content, end="", flush=True)
                                    full_response += content
                                elif "done" in data and data["done"]:
                                    break
                            except json.JSONDecodeError:
                                continue
                    
                    print()
                    
                    # 添加助手回复到对话历史
                    assistant_message = {
                        "role": "assistant",
                        "content": full_response,
                        "timestamp": datetime.datetime.now().isoformat()
                    }
                    self.conversations[self.current_conversation_id]["messages"].append(assistant_message)
                    
                    return full_response
                else:
                    error_msg = f"Ollama 响应错误: {response.status_code}"
                    if response.text:
                        error_data = response.json()
                        error_msg += f" - {error_data.get('error', 'Unknown error')}"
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
                    timeout=60
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assistant_reply = data["message"]["content"]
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
                        error_data = response.json()
                        error_msg += f" - {error_data.get('error', 'Unknown error')}"
                    print(error_msg)
                    return ""
        
        except requests.exceptions.Timeout:
            print("Ollama 响应超时")
            return ""
        except Exception as e:
            print(f"与 Ollama 通信时出错: {e}")
            return ""
    
    # 其他方法保持不变...
    def load_conversations(self) -> None:
        """从文件加载对话历史"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.conversations = json.load(f)
                print(f"已加载 {len(self.conversations)} 个对话")
            except Exception as e:
                print(f"加载对话历史失败: {e}")
                self.conversations = {}
        else:
            self.conversations = {}
    
    def save_conversations(self) -> None:
        """保存对话历史到文件"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.conversations, f, ensure_ascii=False, indent=2)
            print("对话历史已保存")
        except Exception as e:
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
        print(f"已创建新对话: {self.conversations[conversation_id]['title']}")
        return conversation_id
    
    def list_conversations(self) -> None:
        """列出所有对话"""
        if not self.conversations:
            print("暂无对话历史")
            return
        
        print("\n=== 对话列表 ===")
        for i, (conv_id, conv_data) in enumerate(self.conversations.items(), 1):
            current_indicator = " [当前]" if conv_id == self.current_conversation_id else ""
            print(f"{i}. {conv_data['title']} ({len(conv_data['messages'])} 条消息){current_indicator}")
        print()
    
    def switch_conversation(self, conversation_id: str) -> bool:
        """切换到指定对话"""
        if conversation_id in self.conversations:
            self.current_conversation_id = conversation_id
            print(f"已切换到对话: {self.conversations[conversation_id]['title']}")
            return True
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
            
            print(f"已删除对话: {title}")
            return True
        else:
            print("对话不存在")
            return False
    
    def show_current_conversation(self) -> None:
        """显示当前对话内容"""
        if not self.current_conversation_id:
            print("没有当前对话")
            return
        
        conversation = self.conversations[self.current_conversation_id]
        print(f"\n=== {conversation['title']} ===")
        
        for message in conversation["messages"]:
            role = "用户" if message["role"] == "user" else "Ollama"
            timestamp = datetime.datetime.fromisoformat(message["timestamp"]).strftime("%H:%M:%S")
            print(f"[{timestamp}] {role}: {message['content']}")
        
        print()
    
    def run(self) -> None:
        """运行对话平台主循环"""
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


def main():
    """主函数"""
    platform = OllamaChatPlatform()
    platform.run()


if __name__ == "__main__":
    main()