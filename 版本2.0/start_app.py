# start_app.py
import os
import sys
import subprocess
import traceback

def setup_environment():
    """设置运行环境"""
    # 添加当前目录到Python路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    
    # 检查并创建必要的文件夹
    config_folder = "AI配置（勿删）"
    if not os.path.exists(config_folder):
        os.makedirs(config_folder)
        print(f"✓ 已创建配置文件夹: {config_folder}")

def check_dependencies():
    """检查依赖"""
    try:
        import requests
        print("✓ requests 模块可用")
        return True
    except ImportError:
        print("❌ 缺少 requests 模块")
        response = input("是否自动安装？(y/n): ").lower()
        if response == 'y':
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
                print("✓ requests 安装成功")
                return True
            except:
                print("❌ 安装失败，请手动运行: pip install requests")
                return False
        return False

def check_tkinter():
    """检查 tkinter 是否可用"""
    try:
        import tkinter
        print("✓ tkinter 模块可用")
        return True
    except ImportError:
        print("❌ tkinter 不可用，GUI 功能将无法使用")
        print("在 Linux 系统上，可以运行: sudo apt-get install python3-tk")
        return False

def main():
    """主启动函数"""
    print("=" * 50)
    print("Ollama Chat 启动器")
    print("=" * 50)
    
    # 设置环境
    setup_environment()
    
    # 检查依赖
    if not check_dependencies():
        print("❌ 依赖检查失败，程序无法启动")
        input("按回车键退出...")
        return
    
    # 检查 tkinter
    if not check_tkinter():
        print("⚠ 将使用命令行模式")
        use_gui = False
    else:
        use_gui = True
    
    # 检查主文件
    if not os.path.exists("main.py"):
        print("❌ 找不到 main.py 文件")
        input("按回车键退出...")
        return
    
    # 导入并运行主程序
    try:
        print("\n正在启动 Ollama Chat...")
        from main import main as app_main
        
        # 如果没有GUI支持，强制使用命令行模式
        if not use_gui and len(sys.argv) == 1:
            sys.argv.append("--cli")
            
        app_main()
        
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        print("\n详细错误信息:")
        traceback.print_exc()
        print("\n请检查:")
        print("1. 所有必要的文件是否在同一目录下")
        print("2. 是否有文件损坏")
        print("3. Python 环境是否完整")
        input("\n按回车键退出...")

if __name__ == "__main__":
    main()