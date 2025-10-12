# code_detector.py
import re
import tkinter as tk
from tkinter import ttk
import textwrap

class CodeDetector:
    """下一代代码检测和格式化类"""
    
    def __init__(self):
        self.code_patterns = {
            'python': (r'```python\s*(.*?)```', 'python'),
            'javascript': (r'```javascript\s*(.*?)```', 'javascript'),
            'js': (r'```js\s*(.*?)```', 'javascript'),
            'java': (r'```java\s*(.*?)```', 'java'),
            'cpp': (r'```cpp\s*(.*?)```', 'cpp'),
            'c': (r'```c\s*(.*?)```', 'c'),
            'html': (r'```html\s*(.*?)```', 'html'),
            'css': (r'```css\s*(.*?)```', 'css'),
            'sql': (r'```sql\s*(.*?)```', 'sql'),
            'bash': (r'```bash\s*(.*?)```', 'bash'),
            'shell': (r'```shell\s*(.*?)```', 'bash'),
            'json': (r'```json\s*(.*?)```', 'json'),
            'xml': (r'```xml\s*(.*?)```', 'xml'),
            'markdown': (r'```markdown\s*(.*?)```', 'markdown'),
            'yaml': (r'```yaml\s*(.*?)```', 'yaml'),
            'toml': (r'```toml\s*(.*?)```', 'toml'),
            'rust': (r'```rust\s*(.*?)```', 'rust'),
            'go': (r'```go\s*(.*?)```', 'go'),
            'php': (r'```php\s*(.*?)```', 'php'),
            'ruby': (r'```ruby\s*(.*?)```', 'ruby'),
            'swift': (r'```swift\s*(.*?)```', 'swift'),
            'kotlin': (r'```kotlin\s*(.*?)```', 'kotlin'),
            'typescript': (r'```typescript\s*(.*?)```', 'typescript'),
            'ts': (r'```ts\s*(.*?)```', 'typescript'),
            'generic': (r'```(.*?)```', 'text')  # 通用代码块
        }
        
        # 扩展的代码高亮颜色配置
        self.code_colors = {
            'python': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#4EC9B0'
            },
            'javascript': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#F7DF1E'
            },
            'java': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#ED8B00'
            },
            'cpp': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#00599C'
            },
            'c': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#00599C'
            },
            'html': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#E44D26'
            },
            'css': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#1572B6'
            },
            'sql': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#4479A1'
            },
            'bash': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#4EAA25'
            },
            'json': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#F7DF1E'
            },
            'xml': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#E44D26'
            },
            'markdown': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#000000'
            },
            'yaml': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#CB171E'
            },
            'rust': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#DEA584'
            },
            'go': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#00ADD8'
            },
            'php': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#777BB4'
            },
            'ruby': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#CC342D'
            },
            'swift': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#F05138'
            },
            'kotlin': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#0095D5'
            },
            'typescript': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#3178C6'
            },
            'text': {
                'bg': '#1e1e1e', 
                'fg': '#d4d4d4', 
                'border': '#404040',
                'accent': '#cccccc'
            }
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
    
    def extract_text_and_blocks(self, text):
        """
        提取文本和代码块，返回结构化数据
        
        Args:
            text: 输入文本
            
        Returns:
            dict: 包含文本片段和代码块的结构化数据
        """
        code_blocks = self.detect_code_blocks(text)
        
        if not code_blocks:
            return {
                'type': 'text_only',
                'content': text,
                'blocks': []
            }
        
        fragments = []
        last_pos = 0
        
        for block in code_blocks:
            # 添加代码块前的文本
            if block['start'] > last_pos:
                text_fragment = text[last_pos:block['start']]
                fragments.append({
                    'type': 'text',
                    'content': text_fragment
                })
            
            # 添加代码块
            fragments.append({
                'type': 'code',
                'language': block['language'],
                'content': block['code'],
                'full_match': block['full_match']
            })
            
            last_pos = block['end']
        
        # 添加剩余的文本
        if last_pos < len(text):
            text_fragment = text[last_pos:]
            fragments.append({
                'type': 'text',
                'content': text_fragment
            })
        
        return {
            'type': 'mixed',
            'fragments': fragments,
            'blocks': code_blocks
        }
    
    def format_message_content(self, text_widget, text, code_bar_system=None):
        """
        格式化消息内容，自动检测并处理代码块
        
        Args:
            text_widget: 文本控件
            text: 要格式化的文本
            code_bar_system: 代码栏系统实例（可选）
            
        Returns:
            bool: 是否检测到代码块
        """
        structured_data = self.extract_text_and_blocks(text)
        
        if structured_data['type'] == 'text_only':
            # 没有代码块，直接插入文本
            text_widget.insert(tk.END, text)
            return False
        
        # 处理混合内容
        has_code_blocks = False
        
        for fragment in structured_data['fragments']:
            if fragment['type'] == 'text':
                # 插入普通文本
                text_widget.insert(tk.END, fragment['content'])
            elif fragment['type'] == 'code' and code_bar_system:
                # 使用代码栏系统插入代码块
                code_bar_system.create_code_bar(
                    text_widget,
                    fragment['content'],
                    fragment['language']
                )
                has_code_blocks = True
        
        return has_code_blocks
    
    def format_text_with_code_blocks(self, text_widget, text, enable_highlighting=True):
        """
        在文本控件中格式化文本，包括代码块（传统方法）
        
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
            self._insert_legacy_code_block(text_widget, block['code'], block['language'])
            has_code_blocks = True
            
            last_pos = block['end']
        
        # 插入剩余的普通文本
        if last_pos < len(text):
            text_widget.insert(tk.END, text[last_pos:])
        
        return has_code_blocks
    
    def _insert_legacy_code_block(self, text_widget, code, language):
        """插入传统格式的代码块（向后兼容）"""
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
        self._configure_legacy_tags(text_widget, language, colors)
    
    def _format_code(self, code, language):
        """格式化代码，确保适当的缩进和换行"""
        # 移除多余的空白行
        lines = code.split('\n')
        
        # 移除首尾空白行
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        
        if not lines:
            return ""
        
        # 找到第一个非空行的缩进
        min_indent = float('inf')
        for line in lines:
            if line.strip():  # 非空行
                indent = len(line) - len(line.lstrip())
                if indent < min_indent:
                    min_indent = indent
        
        # 移除统一的最小缩进
        if min_indent != float('inf') and min_indent > 0:
            formatted_lines = []
            for line in lines:
                if line.strip():  # 非空行
                    if len(line) >= min_indent:
                        formatted_lines.append(line[min_indent:])
                    else:
                        formatted_lines.append(line)
                else:
                    formatted_lines.append('')
            code = '\n'.join(formatted_lines)
        
        # 确保代码以换行符结束
        if not code.endswith('\n'):
            code += '\n'
        
        return code
    
    def _configure_legacy_tags(self, text_widget, language, colors):
        """配置传统代码标签的样式"""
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
    
    def get_supported_languages(self):
        """
        获取支持的语言列表
        
        Returns:
            list: 支持的语言名称列表
        """
        languages = set()
        for pattern_data in self.code_patterns.values():
            languages.add(pattern_data[1])
        return sorted(list(languages))
    
    def analyze_code_complexity(self, code, language):
        """
        分析代码复杂度
        
        Args:
            code: 代码内容
            language: 编程语言
            
        Returns:
            dict: 复杂度分析结果
        """
        lines = code.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        analysis = {
            'line_count': len(lines),
            'non_empty_lines': len(non_empty_lines),
            'character_count': len(code),
            'complexity': 'low'
        }
        
        # 简单的复杂度分析
        if language in ['python', 'java', 'cpp', 'javascript']:
            # 计算一些复杂度指标
            bracket_count = code.count('{') + code.count('}') + code.count('(') + code.count(')')
            control_flow_keywords = 0
            
            keywords = []
            if language == 'python':
                keywords = ['if ', 'for ', 'while ', 'def ', 'class ', 'try:', 'except:']
            elif language in ['java', 'cpp', 'javascript']:
                keywords = ['if ', 'for ', 'while ', 'function ', 'class ', 'try {', 'catch ']
            
            for keyword in keywords:
                control_flow_keywords += code.count(keyword)
            
            analysis['bracket_count'] = bracket_count
            analysis['control_flow_keywords'] = control_flow_keywords
            
            # 简单的复杂度评估
            complexity_score = control_flow_keywords + (bracket_count // 10)
            if complexity_score > 10:
                analysis['complexity'] = 'high'
            elif complexity_score > 5:
                analysis['complexity'] = 'medium'
        
        return analysis
    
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
                 foreground=colors['accent']).pack(side=tk.LEFT)
        
        # 复杂度分析
        analysis = self.analyze_code_complexity(code, language)
        complexity_text = f"{analysis['line_count']} 行 · {analysis['complexity']} 复杂度"
        ttk.Label(title_frame, text=complexity_text,
                 font=('Arial', 8),
                 foreground='#666666').pack(side=tk.RIGHT)
        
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


class AdvancedCodeDetector(CodeDetector):
    """高级代码检测器，提供更多分析功能"""
    
    def __init__(self):
        super().__init__()
        self.setup_advanced_patterns()
    
    def setup_advanced_patterns(self):
        """设置高级检测模式"""
        # 内联代码模式
        self.inline_patterns = {
            'inline_code': (r'`([^`]+)`', 'inline'),
            'bold_text': (r'\*\*([^*]+)\*\*', 'bold'),
            'italic_text': (r'\*([^*]+)\*', 'italic')
        }
    
    def detect_inline_elements(self, text):
        """
        检测内联元素（代码、粗体、斜体等）
        
        Args:
            text: 输入文本
            
        Returns:
            list: 内联元素列表
        """
        inline_elements = []
        
        for element_type, (pattern, style) in self.inline_patterns.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                content = match.group(1)
                inline_elements.append({
                    'type': element_type,
                    'style': style,
                    'content': content,
                    'start': match.start(),
                    'end': match.end(),
                    'full_match': match.group(0)
                })
        
        # 按位置排序
        inline_elements.sort(key=lambda x: x['start'])
        return inline_elements
    
    def extract_all_elements(self, text):
        """
        提取文本中的所有元素（代码块和内联元素）
        
        Args:
            text: 输入文本
            
        Returns:
            dict: 包含所有元素的结构化数据
        """
        code_blocks = self.detect_code_blocks(text)
        inline_elements = self.detect_inline_elements(text)
        
        all_elements = code_blocks + inline_elements
        all_elements.sort(key=lambda x: x['start'])
        
        fragments = []
        last_pos = 0
        
        for element in all_elements:
            # 添加元素前的文本
            if element['start'] > last_pos:
                text_fragment = text[last_pos:element['start']]
                fragments.append({
                    'type': 'text',
                    'content': text_fragment
                })
            
            # 添加元素
            if 'language' in element:  # 代码块
                fragments.append({
                    'type': 'code',
                    'language': element['language'],
                    'content': element['code'],
                    'full_match': element['full_match']
                })
            else:  # 内联元素
                fragments.append({
                    'type': 'inline',
                    'style': element['style'],
                    'content': element['content'],
                    'element_type': element['type']
                })
            
            last_pos = element['end']
        
        # 添加剩余的文本
        if last_pos < len(text):
            text_fragment = text[last_pos:]
            fragments.append({
                'type': 'text',
                'content': text_fragment
            })
        
        return {
            'fragments': fragments,
            'code_blocks': code_blocks,
            'inline_elements': inline_elements
        }
    
    def format_with_advanced_styling(self, text_widget, text, code_bar_system=None):
        """
        使用高级样式格式化文本
        
        Args:
            text_widget: 文本控件
            text: 要格式化的文本
            code_bar_system: 代码栏系统实例
            
        Returns:
            bool: 是否检测到特殊元素
        """
        structured_data = self.extract_all_elements(text)
        
        has_special_elements = False
        
        for fragment in structured_data['fragments']:
            if fragment['type'] == 'text':
                text_widget.insert(tk.END, fragment['content'])
            elif fragment['type'] == 'code' and code_bar_system:
                code_bar_system.create_code_bar(
                    text_widget,
                    fragment['content'],
                    fragment['language']
                )
                has_special_elements = True
            elif fragment['type'] == 'inline':
                # 格式化内联元素
                if fragment['style'] == 'inline':
                    text_widget.insert(tk.END, fragment['content'], 'inline_code')
                elif fragment['style'] == 'bold':
                    text_widget.insert(tk.END, fragment['content'], 'bold_text')
                elif fragment['style'] == 'italic':
                    text_widget.insert(tk.END, fragment['content'], 'italic_text')
                has_special_elements = True
        
        # 配置内联样式标签
        self._configure_inline_tags(text_widget)
        
        return has_special_elements
    
    def _configure_inline_tags(self, text_widget):
        """配置内联样式标签"""
        # 内联代码样式
        if 'inline_code' not in text_widget.tag_names():
            text_widget.tag_configure('inline_code',
                background='#2d2d2d',
                foreground='#e06c75',
                relief='solid',
                borderwidth=1,
                font=('Consolas', 10)
            )
        
        # 粗体文本样式
        if 'bold_text' not in text_widget.tag_names():
            text_widget.tag_configure('bold_text',
                font=('Arial', 11, 'bold')
            )
        
        # 斜体文本样式
        if 'italic_text' not in text_widget.tag_names():
            text_widget.tag_configure('italic_text',
                font=('Arial', 11, 'italic')
            )


# 兼容性包装器
class CodeDetectorWrapper:
    """代码检测器包装器，提供向后兼容性"""
    
    def __init__(self, use_advanced=True):
        if use_advanced:
            self.detector = AdvancedCodeDetector()
        else:
            self.detector = CodeDetector()
    
    def __getattr__(self, name):
        """委托所有方法到底层检测器"""
        return getattr(self.detector, name)