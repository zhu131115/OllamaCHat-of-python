# file_association.py
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
import threading

class FileAssociationManager:
    """文件关联管理器"""
    
    def __init__(self, platform):
        self.platform = platform
        self.supported_extensions = {
            '.txt': '文本文件',
            '.py': 'Python文件',
            '.js': 'JavaScript文件',
            '.java': 'Java文件',
            '.cpp': 'C++文件',
            '.c': 'C文件',
            '.html': 'HTML文件',
            '.css': 'CSS文件',
            '.md': 'Markdown文件',
            '.json': 'JSON文件',
            '.xml': 'XML文件',
            '.sql': 'SQL文件'
        }
    
    def handle_file_association(self, file_path):
        """
        处理关联文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否成功处理
        """
        if not os.path.exists(file_path):
            return False
        
        try:
            # 获取文件扩展名
            _, ext = os.path.splitext(file_path)
            ext = ext.lower()
            
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 根据文件类型处理
            if ext in self.supported_extensions:
                file_type = self.supported_extensions[ext]
                
                # 创建新对话，以文件名作为标题
                file_name = os.path.basename(file_path)
                conversation_title = f"文件分析: {file_name}"
                
                if not self.platform.current_conversation_id:
                    self.platform.create_conversation(conversation_title)
                else:
                    # 切换到新对话或使用当前对话
                    self.platform.create_conversation(conversation_title)
                
                # 准备消息内容
                message = f"请分析以下{file_type}内容：\n\n文件路径: {file_path}\n文件大小: {len(content)} 字符\n\n文件内容:\n```{ext[1:] if ext else 'text'}\n{content}\n```"
                
                # 在GUI中显示文件信息
                if self.platform.gui:
                    self.platform.gui.show_info(f"已加载文件: {file_name}\n文件类型: {file_type}\n大小: {len(content)} 字符")
                    
                    # 在后台线程中发送分析请求
                    threading.Thread(
                        target=self._send_analysis_request,
                        args=(message,),
                        daemon=True
                    ).start()
                
                return True
            else:
                if self.platform.gui:
                    self.platform.gui.show_warning(f"不支持的文件类型: {ext}")
                return False
                
        except Exception as e:
            if self.platform.gui:
                self.platform.gui.show_error(f"读取文件失败: {e}")
            return False
    
    def _send_analysis_request(self, message):
        """发送文件分析请求"""
        try:
            self.platform.chat_with_ollama(
                message,
                stream=True,
                use_web_search=False
            )
        except Exception as e:
            if self.platform.gui:
                self.platform.gui.show_error(f"分析文件时出错: {e}")
    
    def open_file_dialog(self):
        """打开文件选择对话框"""
        file_path = filedialog.askopenfilename(
            title="选择要分析的文件",
            filetypes=[
                ("所有支持的文件", "*.txt *.py *.js *.java *.cpp *.c *.html *.css *.md *.json *.xml *.sql"),
                ("文本文件", "*.txt"),
                ("Python文件", "*.py"),
                ("JavaScript文件", "*.js"),
                ("Java文件", "*.java"),
                ("C++文件", "*.cpp"),
                ("C文件", "*.c"),
                ("HTML文件", "*.html"),
                ("CSS文件", "*.css"),
                ("Markdown文件", "*.md"),
                ("JSON文件", "*.json"),
                ("XML文件", "*.xml"),
                ("SQL文件", "*.sql"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            return self.handle_file_association(file_path)
        return False
    
    def get_supported_extensions(self):
        """获取支持的文件扩展名列表"""
        return list(self.supported_extensions.keys())
    
    def create_file_association_script(self):
        """创建文件关联脚本（Windows）"""
        if sys.platform != 'win32':
            return False
        
        try:
            script_content = '''@echo off
REM Ollama Chat 文件关联脚本
setlocal

set "APP_PATH=%~dp0main.py"
set "FILE_PATH=%~1"

python "%APP_PATH%" "--file" "%FILE_PATH%"

endlocal
'''
            script_path = os.path.join("AI配置（勿删）", "open_with_ollama_chat.bat")
            
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            return True
        except Exception as e:
            print(f"创建关联脚本失败: {e}")
            return False
    
    def register_file_associations(self):
        """注册文件关联（Windows）"""
        if sys.platform != 'win32':
            return False
        
        try:
            import winreg
            
            # 获取当前脚本目录
            script_path = os.path.abspath(os.path.join("AI配置（勿删）", "open_with_ollama_chat.bat"))
            app_path = os.path.abspath("main.py")
            
            if not os.path.exists(script_path):
                if not self.create_file_association_script():
                    return False
            
            # 注册文件关联
            for ext in self.supported_extensions.keys():
                # 创建文件类型
                file_type = f"OllamaChat{ext[1:].upper()}File"
                prog_id = f"OllamaChat{ext[1:].upper()}"
                
                with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, ext) as key:
                    winreg.SetValue(key, "", winreg.REG_SZ, prog_id)
                
                with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, prog_id) as key:
                    winreg.SetValue(key, "", winreg.REG_SZ, f"{self.supported_extensions[ext]} - Ollama Chat")
                
                with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, f"{prog_id}\\shell\\open\\command") as key:
                    winreg.SetValue(key, "", winreg.REG_SZ, f'"{script_path}" "%1"')
            
            return True
        except Exception as e:
            print(f"注册文件关联失败: {e}")
            return False