# code_detector.py
import re
import tkinter as tk
from tkinter import ttk
import textwrap

class CodeDetector:
    """代码检测和格式化类"""
    
    def __init__(self):
        self.code_patterns = {
            'python': (r'```python\s*(.*?)```', 'python'),
            'javascript': (r'```javascript\s*(.*?)```', 'javascript'),
            'java': (r'```java\s*(.*?)```', 'java'),
            'cpp': (r'```cpp\s*(.*?)```', 'cpp'),
            'c': (r'```c\s*(.*?)```', 'c'),
            'html': (r'```html\s*(.*?)```', 'html'),
            'css': (r'```css\s*(.*?)```', 'css'),
            'sql': (r'```sql\s*(.*?)```', 'sql'),
            'bash': (r'```bash\s*(.*?)```', 'bash'),
            'json': (r'```json\s*(.*?)```', 'json'),
            'xml': (r'```xml\s*(.*?)```', 'xml'),
            'markdown': (r'```markdown\s*(.*?)```', 'markdown'),
            'yaml': (r'```yaml\s*(.*?)```', 'yaml'),
            'generic': (r'```(.*?)```', 'text')  # 通用代码块
        }
        
        # 简单的代码高亮颜色配置
        self.code_colors = {
            'python': {'bg': '#f6f8fa', 'fg': '#24292e', 'border': '#e1e4e8'},
            'javascript': {'bg': '#f6f8fa', 'fg': '#24292e', 'border': '#e1e4e8'},
            'java': {'bg': '#f6f8fa', 'fg': '#24292e', 'border': '#e1e4e8'},
            'cpp': {'bg': '#f6f8fa', 'fg': '#24292e', 'border': '#e1e4e8'},
            'c': {'bg': '#f6f8fa', 'fg': '#24292e', 'border': '#e1e4e8'},
            'html': {'bg': '#fff3e6', 'fg': '#8b4513', 'border': '#ffd9b3'},
            'css': {'bg': '#e6f3ff', 'fg': '#0066cc', 'border': '#b3d9ff'},
            'sql': {'bg': '#f0f8ff', 'fg': '#4169e1', 'border': '#87ceeb'},
            'bash': {'bg': '#2d2d2d', 'fg': '#f8f8f2', 'border': '#555555'},
            'json': {'bg': '#fff8e1', 'fg': '#8b6508', 'border': '#ffecb3'},
            'xml': {'bg': '#fff3e6', 'fg': '#8b4513', 'border': '#ffd9b3'},
            'markdown': {'bg': '#f8f8f8', 'fg': '#333333', 'border': '#e0e0e0'},
            'yaml': {'bg': '#f0fff0', 'fg': '#2e8b57', 'border': '#98fb98'},
            'text': {'bg': '#f5f5f5', 'fg': '#333333', 'border': '#dddddd'}
        }
    
    def detect_code_blocks(self, text):
        """
        检测文本中的代码块
        
        Args:
            text: 输入文本
            
        Returns:
            list: 代码块列表，每个代码块包含语言、代码内容和位置信息
        """
        code_blocks = []
        
        for lang, (pattern, lang_name) in self.code_patterns.items():
            matches = re.finditer(pattern, text, re.DOTALL)
            for match in matches:
                code_content = match.group(1).strip()
                code_blocks.append({
                    'language': lang_name,
                    'code': code_content,
                    'start': match.start(),
                    'end': match.end(),
                    'full_match': match.group(0)
                })
        
        # 按位置排序
        code_blocks.sort(key=lambda x: x['start'])
        return code_blocks
    
    def format_text_with_code_blocks(self, text_widget, text, enable_highlighting=True):
        """
        在文本控件中格式化文本，包括代码块
        
        Args:
            text_widget: tkinter Text 控件
            text: 要格式化的文本
            enable_highlighting: 是否启用代码高亮
            
        Returns:
            bool: 是否检测到代码块
        """
        if not enable_highlighting:
            text_widget.insert(tk.END, text)
            return False
        
        code_blocks = self.detect_code_blocks(text)
        
        if not code_blocks:
            text_widget.insert(tk.END, text)
            return False
        
        # 插入文本并格式化代码块
        last_pos = 0
        has_code_blocks = False
        
        for block in code_blocks:
            # 插入代码块前的普通文本
            if block['start'] > last_pos:
                normal_text = text[last_pos:block['start']]
                text_widget.insert(tk.END, normal_text)
            
            # 插入代码块
            self._insert_code_block(text_widget, block['code'], block['language'])
            has_code_blocks = True
            
            last_pos = block['end']
        
        # 插入剩余的普通文本
        if last_pos < len(text):
            text_widget.insert(tk.END, text[last_pos:])
        
        return has_code_blocks
    
    def _insert_code_block(self, text_widget, code, language):
        """插入格式化的代码块"""
        # 获取代码块样式
        colors = self.code_colors.get(language, self.code_colors['text'])
        
        # 插入代码块开始标记
        lang_display = language.upper() if language != 'text' else 'CODE'
        text_widget.insert(tk.END, f'\n┌── {lang_display} ', 'code_header')
        
        # 插入代码内容
        code_start = text_widget.index(tk.END)
        text_widget.insert(tk.END, '\n')
        
        # 格式化代码（添加适当的缩进）
        formatted_code = self._format_code(code, language)
        text_widget.insert(tk.END, formatted_code, f'code_{language}')
        
        code_end = text_widget.index(tk.END)
        text_widget.insert(tk.END, '\n└──\n\n', 'code_footer')
        
        # 为代码块区域添加背景色
        text_widget.tag_add(f'code_bg_{language}', code_start, code_end)
        
        # 配置标签样式
        self._configure_code_tags(text_widget, language, colors)
    
    def _format_code(self, code, language):
        """格式化代码，确保适当的缩进和换行"""
        # 移除多余的空白行
        lines = code.split('\n')
        
        # 找到第一个非空行的缩进
        min_indent = float('inf')
        for line in lines:
            if line.strip():  # 非空行
                indent = len(line) - len(line.lstrip())
                if indent < min_indent:
                    min_indent = indent
        
        # 移除统一的最小缩进
        if min_indent != float('inf'):
            formatted_lines = []
            for line in lines:
                if line.strip():  # 非空行
                    formatted_lines.append(line[min_indent:])
                else:
                    formatted_lines.append('')
            code = '\n'.join(formatted_lines)
        
        # 确保代码以换行符结束
        if not code.endswith('\n'):
            code += '\n'
        
        return code
    
    def _configure_code_tags(self, text_widget, language, colors):
        """配置代码标签的样式"""
        # 代码头标签
        if 'code_header' not in text_widget.tag_names():
            text_widget.tag_configure('code_header', 
                                    foreground='#666666', 
                                    font=('Consolas', 9, 'bold'))
        
        # 代码尾标签
        if 'code_footer' not in text_widget.tag_names():
            text_widget.tag_configure('code_footer', 
                                    foreground='#666666', 
                                    font=('Consolas', 9, 'bold'))
        
        # 代码内容标签
        code_tag = f'code_{language}'
        if code_tag not in text_widget.tag_names():
            text_widget.tag_configure(code_tag, 
                                    foreground=colors['fg'],
                                    font=('Consolas', 10),
                                    background=colors['bg'])
        
        # 代码背景标签
        bg_tag = f'code_bg_{language}'
        if bg_tag not in text_widget.tag_names():
            text_widget.tag_configure(bg_tag, 
                                    background=colors['bg'],
                                    relief='solid',
                                    borderwidth=1)
    
    def extract_code_blocks(self, text):
        """
        提取文本中的所有代码块
        
        Args:
            text: 输入文本
            
        Returns:
            list: 代码块列表，每个包含语言和代码
        """
        code_blocks = self.detect_code_blocks(text)
        return [{'language': block['language'], 'code': block['code']} for block in code_blocks]
    
    def create_code_preview_frame(self, parent, code, language, max_height=300):
        """
        创建代码预览框架
        
        Args:
            parent: 父控件
            code: 代码内容
            language: 编程语言
            max_height: 最大高度
            
        Returns:
            ttk.Frame: 包含代码预览的框架
        """
        frame = ttk.Frame(parent, relief='solid', borderwidth=1)
        
        # 标题栏
        title_frame = ttk.Frame(frame)
        title_frame.pack(fill=tk.X, padx=5, pady=2)
        
        colors = self.code_colors.get(language, self.code_colors['text'])
        lang_display = language.upper() if language != 'text' else 'CODE'
        
        ttk.Label(title_frame, text=lang_display, 
                 font=('Arial', 9, 'bold'),
                 foreground=colors['fg']).pack(side=tk.LEFT)
        
        # 复制按钮
        copy_btn = ttk.Button(title_frame, text="复制", width=6,
                             command=lambda: self._copy_to_clipboard(code))
        copy_btn.pack(side=tk.RIGHT)
        
        # 代码显示区域
        code_frame = ttk.Frame(frame)
        code_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        code_text = tk.Text(code_frame, 
                           wrap=tk.NONE,
                           font=('Consolas', 10),
                           background=colors['bg'],
                           foreground=colors['fg'],
                           relief='flat',
                           borderwidth=0,
                           padx=5,
                           pady=5)
        
        # 添加滚动条
        v_scrollbar = ttk.Scrollbar(code_frame, orient=tk.VERTICAL, command=code_text.yview)
        h_scrollbar = ttk.Scrollbar(code_frame, orient=tk.HORIZONTAL, command=code_text.xview)
        code_text.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        code_text.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        code_frame.grid_rowconfigure(0, weight=1)
        code_frame.grid_columnconfigure(0, weight=1)
        
        # 插入代码
        formatted_code = self._format_code(code, language)
        code_text.insert(1.0, formatted_code)
        code_text.config(state=tk.DISABLED)  # 设为只读
        
        # 设置最大高度
        lines = formatted_code.count('\n') + 1
        line_height = 18  # 估算每行高度
        height = min(lines * line_height + 50, max_height)  # 加上标题和边距
        
        frame.configure(height=height)
        
        return frame
    
    def _copy_to_clipboard(self, text):
        """复制文本到剪贴板"""
        try:
            import pyperclip
            pyperclip.copy(text)
        except ImportError:
            # 如果pyperclip不可用，使用Tkinter的剪贴板
            self.parent.clipboard_clear()
            self.parent.clipboard_append(text)